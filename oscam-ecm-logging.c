#define MODULE_LOG_PREFIX "ecmlog"
#include "globals.h"
#include "oscam-ecm-logging.h"
#include "reader-common.h"

#include <dirent.h>
#include <sys/file.h>

#define ECM_CW_LENGTH 16
#define ECMBIN_MAX_BYTES (32u * 1024u * 1024u)
#define ECMBIN_MAX_FILES 1024

struct ecmbin_entry
{
	uint64_t hash;
	uint32_t offset;
};

struct ecmbin_file
{
	uint16_t caid;
	uint16_t srvid;
	size_t count;
	uint8_t *records;
	struct ecmbin_entry *entries;
};

struct ecmbin_index
{
	uint32_t start;
	uint32_t end;
	size_t count;
	size_t bytes;
	struct ecmbin_file files[ECMBIN_MAX_FILES];
};

static pthread_mutex_t ecm_lock = PTHREAD_MUTEX_INITIALIZER;
static struct s_ecm_logging active;
static struct ecmbin_index *index_active;

// The reader reload path can also be entered through SIGHUP.
static void lock_options(sigset_t *previous)
{
	sigset_t mask;
	sigemptyset(&mask);
	sigaddset(&mask, SIGHUP);
	pthread_sigmask(SIG_BLOCK, &mask, previous);
	pthread_mutex_lock(&ecm_lock);
}

static void unlock_options(const sigset_t *previous)
{
	pthread_mutex_unlock(&ecm_lock);
	pthread_sigmask(SIG_SETMASK, previous, NULL);
}

static bool valid_path(const char *path)
{
	return !*path || (path[0] == '/' && !strpbrk(path, "\r\n"));
}

static bool valid_range(uint32_t start, uint32_t end, const char *path)
{
	if(!*path && start == 0 && end == 0)
		{ return true; }
	return start < end && end <= MAX_ECM_SIZE;
}

bool ecm_logging_valid(const struct s_ecm_logging *options)
{
	return valid_path(options->record_path) && valid_path(options->bin_path)
		&& valid_range(options->record_start, options->record_end, options->record_path)
		&& valid_range(options->bin_start, options->bin_end, options->bin_path);
}

enum ecm_option_result ecm_logging_option(struct s_ecm_logging *options, const char *name, const char *value)
{
	char *path = NULL;
	uint32_t *offset = NULL;
	if(!strcmp(name, "ecmcwlogdir")) { path = options->record_path; }
	else if(!strcmp(name, "ecmbin_folder")) { path = options->bin_path; }
	else if(!strcmp(name, "record_ecm_start_byte")) { offset = &options->record_start; }
	else if(!strcmp(name, "record_ecm_end_byte")) { offset = &options->record_end; }
	else if(!strcmp(name, "ecmbin_start_byte")) { offset = &options->bin_start; }
	else if(!strcmp(name, "ecmbin_end_byte")) { offset = &options->bin_end; }
	else { return ECM_OPTION_OTHER; }

	if(path)
	{
		if(!valid_path(value) || strlen(value) >= sizeof(options->record_path))
			{ return ECM_OPTION_INVALID; }
		cs_strncpy(path, value, sizeof(options->record_path));
	}
	else
	{
		if(!*value) { value = "0"; }
		if(strspn(value, "0123456789") != strlen(value))
			{ return ECM_OPTION_INVALID; }
		unsigned long number = strtoul(value, NULL, 10);
		if(number > MAX_ECM_SIZE) { return ECM_OPTION_INVALID; }
		*offset = number;
	}
	return ECM_OPTION_VALID;
}

void ecm_logging_activate(const struct s_ecm_logging *options)
{
	sigset_t previous;
	lock_options(&previous);
	active = *options;
	unlock_options(&previous);
}

static struct s_ecm_logging get_options(void)
{
	sigset_t previous;
	lock_options(&previous);
	struct s_ecm_logging options = active;
	unlock_options(&previous);
	return options;
}

void ecm_logging_record(const struct s_reader *reader, const ECM_REQUEST *request, const uint8_t *cw)
{
	if(!reader || reader->typ == R_ECMBIN || !request || !cw)
		{ return; }
	struct s_ecm_logging options = get_options();
	if(!options.record_path[0] || request->ecmlen <= 0 ||
		options.record_end > (unsigned)request->ecmlen)
		{ return; }

	int directory = open(options.record_path, O_RDONLY | O_DIRECTORY | O_CLOEXEC);
	if(directory < 0) { cs_log("Cannot open ECM/CW log directory"); return; }
	char name[32];
	snprintf(name, sizeof(name), "%04X@%04X.ecmcw", request->caid, request->srvid);
	int fd = openat(directory, name, O_WRONLY | O_APPEND | O_CREAT | O_NOFOLLOW | O_NONBLOCK | O_CLOEXEC, 0600);
	close(directory);
	if(fd < 0) { cs_log("Cannot open ECM/CW log file"); return; }

	struct stat st;
	if(flock(fd, LOCK_EX) == 0 && fstat(fd, &st) == 0 && S_ISREG(st.st_mode) && st.st_nlink == 1)
	{
		char line[2 * (MAX_ECM_SIZE + ECM_CW_LENGTH) + sizeof(" #CW \n")];
		char *end = line;
		for(uint32_t i = options.record_start; i < options.record_end; i++)
			{ end += snprintf(end, 3, "%02X", request->ecm[i]); }
		memcpy(end, " #CW ", 5);
		end += 5;
		for(size_t i = 0; i < ECM_CW_LENGTH; i++)
			{ end += snprintf(end, 3, "%02X", cw[i]); }
		*end++ = '\n';
		size_t length = end - line;
		ssize_t written;
		do { written = write(fd, line, length); } while(written < 0 && errno == EINTR);
		if(written != (ssize_t)length)
		{
			if(written > 0 && ftruncate(fd, st.st_size) != 0)
				{ cs_log("Cannot restore the ECM/CW log after a short write"); }
			cs_log("Incomplete ECM/CW log write");
		}
	}
	close(fd);
}

static void free_index(struct ecmbin_index *index)
{
	if(index)
	{
		for(size_t i = 0; i < index->count; i++)
			{
			free(index->files[i].records);
			free(index->files[i].entries);
		}
		free(index);
	}
}

static uint64_t ecmbin_hash(const uint8_t *data, size_t length)
{
	uint64_t hash = UINT64_C(14695981039346656037);
	for(size_t i = 0; i < length; i++)
		{ hash = (hash ^ data[i]) * UINT64_C(1099511628211); }
	return hash;
}

static int entry_compare(const void *left, const void *right)
{
	const struct ecmbin_entry *a = left;
	const struct ecmbin_entry *b = right;
	if(a->hash != b->hash) { return a->hash < b->hash ? -1 : 1; }
	return a->offset < b->offset ? -1 : a->offset != b->offset;
}

static bool load_file(struct ecmbin_index *index, int directory, const char *name, unsigned caid, unsigned srvid)
{
	if(index->count == ECMBIN_MAX_FILES) { return false; }
	for(size_t i = 0; i < index->count; i++)
	{
		if(index->files[i].caid == caid && index->files[i].srvid == srvid)
			{ return false; }
	}
	int fd = openat(directory, name, O_RDONLY | O_NOFOLLOW | O_NONBLOCK | O_CLOEXEC);
	if(fd < 0) { return false; }
	struct stat st;
	size_t stride = index->end - index->start + ECM_CW_LENGTH;
	if(fstat(fd, &st) != 0 || !S_ISREG(st.st_mode) || st.st_size <= 0 ||
		(uint64_t)st.st_size > ECMBIN_MAX_BYTES - index->bytes || st.st_size % stride)
	{
		close(fd);
		return false;
	}
	size_t size = (size_t)st.st_size;
	uint8_t *records = malloc(size);
	if(!records) { close(fd); return false; }
	size_t read_bytes = 0;
	while(read_bytes < size)
	{
		ssize_t n = read(fd, records + read_bytes, size - read_bytes);
		if(n < 0 && errno == EINTR) { continue; }
		if(n <= 0) { break; }
		read_bytes += n;
	}
	uint8_t extra;
	ssize_t tail = read(fd, &extra, 1);
	close(fd);
	if(read_bytes != size || tail != 0) { free(records); return false; }
	size_t count = size / stride;
	struct ecmbin_entry *entries = malloc(count * sizeof(*entries));
	if(!entries) { free(records); return false; }
	for(size_t i = 0; i < count; i++)
	{
		entries[i].offset = i * stride;
		entries[i].hash = ecmbin_hash(records + entries[i].offset, stride - ECM_CW_LENGTH);
	}
	qsort(entries, count, sizeof(*entries), entry_compare);
	index->files[index->count++] = (struct ecmbin_file){ caid, srvid, count, records, entries };
	index->bytes += size;
	return true;
}

static struct ecmbin_index *load_index(const struct s_ecm_logging *options)
{
	DIR *dir = opendir(options->bin_path);
	if(!dir) { return NULL; }
	struct ecmbin_index *index = calloc(1, sizeof(*index));
	if(!index) { closedir(dir); return NULL; }
	index->start = options->bin_start;
	index->end = options->bin_end;
	bool valid = true;
	while(valid)
	{
		errno = 0;
		struct dirent *entry = readdir(dir);
		if(!entry) { valid = errno == 0; break; }
		const char *name = entry->d_name;
		if(strlen(name) != 13 || name[4] != '@' || strcmp(name + 9, ".bin") ||
			strspn(name, "0123456789abcdefABCDEF") != 4 ||
			strspn(name + 5, "0123456789abcdefABCDEF") != 4)
			{ continue; }
		unsigned caid = strtoul(name, NULL, 16);
		unsigned srvid = strtoul(name + 5, NULL, 16);
		valid = load_file(index, dirfd(dir), name, caid, srvid);
	}
	closedir(dir);
	if(!valid) { free_index(index); return NULL; }
	return index;
}

void ecmbin_reload(void)
{
	struct s_ecm_logging options = get_options();
	struct ecmbin_index *next = options.bin_path[0] ? load_index(&options) : NULL;
	if(options.bin_path[0] && !next)
	{
		cs_log("Cannot load ECMBIN directory or invalid binary data. Keeping the previous index.");
		return;
	}
	sigset_t previous;
	lock_options(&previous);
	if(!strcmp(active.bin_path, options.bin_path) && active.bin_start == options.bin_start && active.bin_end == options.bin_end)
	{
		struct ecmbin_index *old = index_active;
		index_active = next;
		next = old;
	}
	unlock_options(&previous);
	free_index(next);
}

static int32_t ecmbin_do_ecm(struct s_reader *UNUSED(reader), const ECM_REQUEST *request, struct s_ecm_answer *answer)
{
	int32_t result = ERROR;
	sigset_t previous;
	lock_options(&previous);
	struct ecmbin_index *index = index_active;
	if(index && request->ecmlen > 0 && index->end <= (unsigned)request->ecmlen)
	{
		size_t length = index->end - index->start;
		const uint8_t *key = request->ecm + index->start;
		uint64_t hash = ecmbin_hash(key, length);
		for(size_t i = 0; i < index->count; i++)
		{
			const struct ecmbin_file *file = &index->files[i];
			if(file->caid != request->caid || file->srvid != request->srvid) { continue; }
			size_t lower = 0, upper = file->count;
			while(lower < upper)
			{
				size_t mid = lower + (upper - lower) / 2;
				if(file->entries[mid].hash < hash) { lower = mid + 1; }
				else { upper = mid; }
			}
			for(size_t pos = lower; pos < file->count && file->entries[pos].hash == hash; pos++)
			{
				const uint8_t *record = file->records + file->entries[pos].offset;
				if(!memcmp(record, key, length))
				{
					memcpy(answer->cw, record + length, ECM_CW_LENGTH);
					result = OK;
					break;
				}
			}
			break;
		}
	}
	unlock_options(&previous);
	return result;
}

static int32_t ecmbin_close(struct s_reader *UNUSED(reader))
{
	return 0;
}

const struct s_cardreader cardreader_ecmbin =
{
	.desc = "ecmbin",
	.typ = R_ECMBIN,
	.close = ecmbin_close,
};

const struct s_cardsystem reader_ecmbin =
{
	.desc = "ecmbin",
	.caids = (const uint16_t[]){ 0 },
	.do_ecm = ecmbin_do_ecm,
};
