#ifndef OSCAM_ECM_LOGGING_H
#define OSCAM_ECM_LOGGING_H

enum ecm_option_result
{
	ECM_OPTION_OTHER,
	ECM_OPTION_VALID,
	ECM_OPTION_INVALID
};

enum ecm_option_result ecm_logging_option(struct s_ecm_logging *options, const char *name, const char *value);
bool ecm_logging_valid(const struct s_ecm_logging *options);
void ecm_logging_activate(const struct s_ecm_logging *options);
void ecmbin_reload(void);
void ecm_logging_record(const struct s_reader *reader, const ECM_REQUEST *request, const uint8_t *cw);
extern const struct s_cardreader cardreader_ecmbin;
extern const struct s_cardsystem reader_ecmbin;

#endif
