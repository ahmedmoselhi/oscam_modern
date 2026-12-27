#!/usr/bin/env python3
"""Update OSCam to the latest upstream tag and refresh the OSCam-Emu patch.

The script preserves the repository's local commits (everything on top of the
previous upstream tag), drops the old "Update OSCam-Emu (oscam-emu.patch)"
commit, rebases the local commits onto the new upstream tag, then refreshes and
applies the requested OSCam-Emu patch variant before replaying the remaining
local commits.
"""

from __future__ import annotations

import argparse
import datetime
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

DEFAULT_UPSTREAM_URL = "https://git.streamboard.tv/common/oscam.git"
DEFAULT_PATCH_REPO_URL = "https://github.com/speedy005/oscam-emu-patch.git"
DEFAULT_EMU_REPO_URL = "https://github.com/speedy005/Oscam-emu.git"

EMU_BRANCHES = {
    "803": "emu-803",
    "802": "emu-802",
    "standard": "master",
}

REPO_ROOT = Path(__file__).resolve().parents[2]

FTAB_LINE_RE = re.compile(
    r"^(\s*)(FTAB_[A-Za-z0-9_]+)(\s*=\s*)(0x[0-9A-Fa-f]+|\d+)(\s*,?)(.*)$"
)
FTAB_VALUE_RE = re.compile(r"\bFTAB_[A-Za-z0-9_]+\s*=\s*(0x[0-9A-Fa-f]+|\d+)")

PATCH_DIFF_ARGS = [
    "diff",
    "--cached",
    "--binary",
    "--full-index",
    "--no-color",
    "--no-ext-diff",
    "--no-renames",
    "--unified=3",
]


class UpdateError(RuntimeError):
    pass


def run(cmd, *, cwd=None, check=True, text=True):
    print("+", " ".join(str(part) for part in cmd), flush=True)
    env = os.environ.copy()
    env.setdefault("GIT_TERMINAL_PROMPT", "0")
    result = subprocess.run(
        [str(part) for part in cmd],
        cwd=str(cwd) if cwd else None,
        env=env,
        text=text,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
    )
    if check and result.returncode != 0:
        if text:
            if result.stdout:
                sys.stderr.write(result.stdout)
            if result.stderr:
                sys.stderr.write(result.stderr)
        raise UpdateError(
            "Command failed with exit code %s: %s"
            % (result.returncode, " ".join(str(part) for part in cmd))
        )
    return result


def git(*args, cwd=None, check=True, text=True):
    return run(["git", *args], cwd=cwd or REPO_ROOT, check=check, text=text)


def set_output(key, value):
    output_path = os.environ.get("GITHUB_OUTPUT")
    if output_path:
        with open(output_path, "a", encoding="utf-8") as handle:
            handle.write(f"{key}={value}\n")


def parse_patch_header(data):
    if isinstance(data, bytes):
        text = data.decode("utf-8", errors="replace")
    else:
        text = data
    fields = {}
    for line in text.splitlines()[:50]:
        if line.strip() == "---":
            break
        match = re.match(r"^([A-Za-z][A-Za-z0-9 _-]*):\s*(.*)$", line)
        if match:
            fields[match.group(1).strip().lower()] = match.group(2).strip()
    return fields


def header_matches_target(fields, target_tag, target_sha):
    base_commit = fields.get("patch base commit", "").strip().lower()
    if base_commit:
        return base_commit == target_sha.lower()
    version = fields.get("patch version", "")
    if not version:
        return False
    return (
        re.search(
            r"(?:^|[^0-9])%s(?:[^0-9]|$)" % re.escape(target_tag), version
        )
        is not None
    )


def detect_variant(current_patch):
    fields = parse_patch_header(current_patch) if current_patch else {}
    branch = fields.get("patch emu branch", "")
    if branch == "master":
        return "standard"
    match = re.search(r"emu-(\d+)", branch)
    if match:
        return match.group(1)
    version = fields.get("patch version", "")
    if re.search(r"(?:^|-)standard(?:\s|\(|$)", version):
        return "standard"
    match = re.search(r"-(\d+)\s*(?:\(|$)", version)
    if match:
        return match.group(1)
    return "803"


def latest_upstream_tag(upstream_url):
    result = git("ls-remote", "--tags", "--refs", upstream_url, "refs/tags/*")
    numeric_tags = []
    for line in result.stdout.splitlines():
        parts = line.split("\t")
        if len(parts) != 2 or not parts[1].startswith("refs/tags/"):
            continue
        name = parts[1][len("refs/tags/") :]
        if name.isdigit():
            numeric_tags.append((int(name), name))
    if not numeric_tags:
        raise UpdateError(f"No numeric OSCam tags found at {upstream_url}")
    return max(numeric_tags)[1]


def cherry_pick_commits(commits, label):
    for sha in commits:
        subject = git("log", "-1", "--format=%s", sha).stdout.strip()
        result = git("cherry-pick", "--no-edit", "--empty=drop", sha, check=False)
        if result.returncode == 0:
            continue
        unmerged = [
            line
            for line in git("diff", "--name-only", "--diff-filter=U")
            .stdout.splitlines()
            if line
        ]
        git("cherry-pick", "--abort", check=False)
        details = ", ".join(unmerged) if unmerged else (
            result.stderr.strip() or result.stdout.strip() or "unknown files"
        )
        raise UpdateError(
            f"Conflict while replaying {label} commit {sha[:12]} "
            f"({subject}); conflicting files: {details}"
        )


def resolve_ftab_conflicts(path):
    """Resolve enum conflicts where both sides added FTAB bit flags."""
    text = path.read_text(encoding="utf-8")
    lines = text.splitlines(keepends=True)
    used_values = {int(match.group(1), 0) for match in FTAB_VALUE_RE.finditer(text)}

    output = []
    found = False
    index = 0
    while index < len(lines):
        line = lines[index]
        if not line.startswith("<<<<<<< "):
            output.append(line)
            index += 1
            continue
        found = True
        ours = []
        theirs = []
        index += 1
        while index < len(lines) and not lines[index].startswith("======="):
            ours.append(lines[index])
            index += 1
        if index >= len(lines):
            raise UpdateError(f"Malformed conflict marker in {path}")
        index += 1
        while index < len(lines) and not lines[index].startswith(">>>>>>> "):
            theirs.append(lines[index])
            index += 1
        if index >= len(lines):
            raise UpdateError(f"Malformed conflict marker in {path}")
        index += 1

        def parse_side(block, side_name):
            parsed = []
            for raw in block:
                if not raw.strip():
                    continue
                match = FTAB_LINE_RE.match(raw.rstrip("\n"))
                if not match:
                    raise UpdateError(
                        f"Unsupported conflict in {path} ({side_name} side): {raw.strip()}"
                    )
                parsed.append((raw, match))
            return parsed

        parsed_ours = parse_side(ours, "ours")
        parsed_theirs = parse_side(theirs, "theirs")

        names = {match.group(2) for _, match in parsed_ours}
        merged = [raw for raw, _ in parsed_ours]
        for raw, match in parsed_theirs:
            name = match.group(2)
            value = int(match.group(4), 0)
            if name in names:
                continue
            if value in used_values:
                new_value = 1
                while new_value in used_values:
                    new_value <<= 1
                raw = (
                    raw[: match.start(4)]
                    + f"0x{new_value:X}"
                    + raw[match.end(4) :]
                )
                value = new_value
            used_values.add(value)
            names.add(name)
            merged.append(raw)
        output.extend(merged)

    if not found:
        raise UpdateError(f"No conflict blocks found in {path}")
    resolved = "".join(output)
    if "<<<<<<<" in resolved or ">>>>>>>" in resolved:
        raise UpdateError(f"Unresolved conflict markers remain in {path}")
    path.write_text(resolved, encoding="utf-8")


def resolve_readme_conflict(path):
    """Keep the emu README while preserving the local WebIf script section."""
    ours = git("show", ":2:README.md").stdout
    theirs = git("show", ":3:README.md").stdout

    lines = ours.splitlines()
    heading_index = None
    for i, line in enumerate(lines):
        if "WebIf script integration example" in line:
            heading_index = i
            break

    if heading_index is None:
        content = theirs
    else:
        body_start = heading_index + 1
        if (
            body_start < len(lines)
            and lines[body_start].strip()
            and set(lines[body_start].strip()) == {"="}
        ):
            body_start += 1
        body_end = len(lines)
        for i in range(body_start, len(lines)):
            if (
                lines[i].strip() == "---"
                and i + 1 < len(lines)
                and not lines[i + 1].strip()
            ):
                body_end = i
                break
        body = "\n".join(lines[body_start:body_end]).strip("\n")
        section = "## 🧩 WebIf script integration example\n\n%s\n" % body
        anchor = "## 🤝 Credits & Upstream Projects"
        if anchor in theirs:
            content = theirs.replace(anchor, section + "\n---\n\n" + anchor, 1)
        else:
            content = theirs.rstrip("\n") + "\n\n---\n\n" + section

    path.write_text(content, encoding="utf-8")


def generate_refreshed_patch(
    tmp_dir,
    variant,
    emu_repo_url,
    target_tag,
    target_sha,
):
    emu_branch = EMU_BRANCHES.get(variant, f"emu-{variant}")
    emu_ref = f"refs/remotes/oscam-emu-source/{emu_branch}"
    git(
        "fetch",
        "--no-tags",
        "--force",
        emu_repo_url,
        f"+refs/heads/{emu_branch}:{emu_ref}",
    )
    emu_sha = git("rev-parse", emu_ref).stdout.strip()
    patch_version = f"2.26.12-{target_tag}-{variant}"
    version_match = re.search(
        r'#define\s+CS_VERSION\s+"([^"]+)"',
        git("show", f"{target_sha}:globals.h").stdout,
    )
    if version_match:
        patch_version = f"{version_match.group(1)}-{variant}"

    worktree = tmp_dir / "emu-merge"
    git("worktree", "add", "--detach", str(worktree), target_sha)
    try:
        result = git(
            "merge", "--no-commit", "--no-ff", "--no-edit", emu_sha,
            cwd=worktree,
            check=False,
        )
        unmerged = [
            line
            for line in git(
                "diff", "--name-only", "--diff-filter=U", cwd=worktree
            ).stdout.splitlines()
            if line
        ]
        if result.returncode != 0 and not unmerged:
            raise UpdateError(
                f"Failed to merge {emu_branch} into {target_tag}: "
                f"{result.stderr.strip() or result.stdout.strip()}"
            )
        for conflicted in unmerged:
            if os.path.basename(conflicted) == "oscam-config.h":
                resolve_ftab_conflicts(worktree / conflicted)
                git("add", "-f", conflicted, cwd=worktree)
            else:
                raise UpdateError(
                    f"Unresolved merge conflict in {conflicted} while merging "
                    f"{emu_branch} into {target_tag}"
                )

        remaining = [
            line
            for line in git(
                "diff", "--name-only", "--diff-filter=U", cwd=worktree
            ).stdout.splitlines()
            if line
        ]
        if remaining:
            raise UpdateError(
                "Unresolved merge conflicts after auto-resolution: "
                + ", ".join(remaining)
            )

        git("add", "-A", cwd=worktree)
        diff = git(
            *PATCH_DIFF_ARGS,
            target_sha,
            "--",
            ".",
            ":(exclude).github/**",
            ":(exclude).gitlab/**",
            ":(exclude)oscam-emu-banner.png",
            cwd=worktree,
            text=False,
        ).stdout
        header = (
            f"patch version: {patch_version} ({target_sha[:8]})\n"
            f"patch date: "
            f"{datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%d %H:%M:%S UTC')}\n"
            f"patch base commit: {target_sha}\n"
            f"patch emu repository url: {emu_repo_url}\n"
            f"patch emu branch: {emu_branch}\n"
            f"patch emu source commit: {emu_sha}\n"
            "patch refreshed by: github workflow\n"
            "---\n"
        ).encode("utf-8")
        patch_bytes = header + diff
        source = f"refreshed {emu_branch} ({emu_sha[:8]}) against {target_tag}"
        return patch_bytes, source, patch_version
    finally:
        git("worktree", "remove", "--force", str(worktree), check=False)
        git("worktree", "prune", check=False)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--upstream-url", default=DEFAULT_UPSTREAM_URL)
    parser.add_argument("--patch-repo-url", default=DEFAULT_PATCH_REPO_URL)
    parser.add_argument("--emu-repo-url", default=DEFAULT_EMU_REPO_URL)
    parser.add_argument(
        "--variant",
        choices=["803", "802", "standard"],
        default=None,
        help="OSCam-Emu patch variant (default: detected from oscam-emu.patch)",
    )
    parser.add_argument(
        "--target-tag",
        default="",
        help="Upstream OSCam tag to update to (default: latest numeric tag)",
    )
    parser.add_argument(
        "--branch",
        default="",
        help="Local update branch name (default: update/oscam-<tag>)",
    )
    parser.add_argument(
        "--force",
        action="store_true",
        help="Refresh even if already on the latest upstream tag",
    )
    args = parser.parse_args()

    if git("status", "--porcelain").stdout.strip():
        raise UpdateError("Working tree must be clean before updating")

    original_head = git("rev-parse", "HEAD").stdout.strip()
    current_patch_result = git("show", "HEAD:oscam-emu.patch", check=False)
    current_patch = current_patch_result.stdout if current_patch_result.returncode == 0 else ""
    current_fields = parse_patch_header(current_patch) if current_patch else {}
    variant = args.variant or detect_variant(current_patch)
    print(f"Using OSCam-Emu patch variant: {variant}")

    git("fetch", "--force", "--no-tags", args.upstream_url, "+refs/tags/*:refs/tags/*")
    target_tag = args.target_tag.strip() or latest_upstream_tag(args.upstream_url)
    target_lookup = git(
        "rev-parse", "--verify", "--quiet", f"refs/tags/{target_tag}^{{commit}}",
        check=False,
    )
    if target_lookup.returncode != 0:
        git(
            "fetch",
            "--no-tags",
            args.upstream_url,
            f"+refs/tags/{target_tag}:refs/tags/{target_tag}",
        )
        target_lookup = git(
            "rev-parse", "--verify", f"refs/tags/{target_tag}^{{commit}}"
        )
    target_sha = target_lookup.stdout.strip()

    merge_base_result = git("merge-base", "HEAD", target_sha, check=False)
    if merge_base_result.returncode != 0:
        raise UpdateError("Current branch is not related to upstream OSCam history")
    base_sha = merge_base_result.stdout.strip()

    already_on_tag = (
        git("merge-base", "--is-ancestor", target_sha, "HEAD", check=False).returncode
        == 0
    )
    patch_matches = header_matches_target(current_fields, target_tag, target_sha)
    if already_on_tag and patch_matches and not args.force:
        print(
            f"OSCam is already at tag {target_tag} and oscam-emu.patch matches "
            f"that tag; nothing to do."
        )
        set_output("updated", "false")
        set_output("target_tag", target_tag)
        set_output("target_commit", target_sha)
        set_output("variant", variant)
        set_output("patch_version", current_fields.get("patch version", ""))
        set_output("patch_source", "already up to date")
        return 0

    all_commits = [
        line
        for line in git(
            "rev-list", "--reverse", "--first-parent", f"{base_sha}..{original_head}"
        ).stdout.splitlines()
        if line
    ]
    patch_commits = [
        line
        for line in git(
            "log", "--format=%H", "--reverse", f"{base_sha}..{original_head}",
            "--", "oscam-emu.patch",
        ).stdout.splitlines()
        if line
    ]
    patch_commit = patch_commits[-1] if patch_commits else None
    if patch_commit and patch_commit in all_commits:
        patch_index = all_commits.index(patch_commit)
        pre_commits = all_commits[:patch_index]
        post_commits = all_commits[patch_index + 1 :]
    else:
        pre_commits = all_commits
        post_commits = []
    print(
        f"Rebasing {len(pre_commits)} pre-patch and {len(post_commits)} "
        f"post-patch local commit(s) onto {target_tag} ({target_sha[:8]})"
    )

    branch = args.branch.strip() or f"update/oscam-{target_tag}"
    git("checkout", "-B", branch, target_sha)
    cherry_pick_commits(pre_commits, "pre-patch")

    tmp_dir = Path(tempfile.mkdtemp(prefix="oscam-update-"))
    try:
        patch_repo = tmp_dir / "patch-repo"
        run(
            [
                "git",
                "clone",
                "--quiet",
                "--depth",
                "1",
                args.patch_repo_url,
                str(patch_repo),
            ]
        )
        candidate_name = (
            "oscam-emu.patch" if variant == "standard" else f"oscam-emu-{variant}.patch"
        )
        candidate_path = patch_repo / candidate_name
        patch_bytes = None
        patch_source = ""
        patch_version = ""

        if candidate_path.is_file():
            candidate_bytes = candidate_path.read_bytes()
            candidate_fields = parse_patch_header(candidate_bytes)
            if header_matches_target(candidate_fields, target_tag, target_sha):
                patch_bytes = candidate_bytes
                patch_header = candidate_bytes.split(b"\n---\n", 1)[0].decode(
                    "utf-8", errors="replace"
                )
                version_match = re.search(
                    r"^patch version:\s*(.+)$", patch_header, re.M
                )
                patch_version = version_match.group(1).strip() if version_match else ""
                patch_rev = run(
                    ["git", "-C", str(patch_repo), "rev-parse", "HEAD"]
                ).stdout.strip()[:8]
                patch_source = f"official {candidate_name} @ {patch_rev}"

        if patch_bytes is None:
            print(
                f"No up-to-date {candidate_name} in the patch repository for "
                f"{target_tag}; generating a refreshed patch."
            )
            patch_bytes, patch_source, patch_version = generate_refreshed_patch(
                tmp_dir,
                variant,
                args.emu_repo_url,
                target_tag,
                target_sha,
            )

        patch_file = REPO_ROOT / "oscam-emu.patch"
        patch_file.write_bytes(patch_bytes)
        apply_result = git("apply", "--3way", str(patch_file), check=False)
        unmerged = [
            line
            for line in git("diff", "--name-only", "--diff-filter=U")
            .stdout.splitlines()
            if line
        ]
        if unmerged:
            for conflicted in unmerged:
                if conflicted == "README.md":
                    resolve_readme_conflict(REPO_ROOT / conflicted)
                    git("add", "README.md")
                else:
                    git("reset", "--hard", "HEAD", check=False)
                    git("clean", "-fd", check=False)
                    raise UpdateError(
                        f"Unresolved patch conflict in {conflicted} while "
                        f"applying oscam-emu.patch for {target_tag}"
                    )
        elif apply_result.returncode != 0:
            raise UpdateError(
                "Failed to apply oscam-emu.patch: "
                + (apply_result.stderr.strip() or apply_result.stdout.strip())
            )

        remaining = [
            line
            for line in git("diff", "--name-only", "--diff-filter=U")
            .stdout.splitlines()
            if line
        ]
        if remaining:
            raise UpdateError(
                "Unresolved patch conflicts: " + ", ".join(remaining)
            )

        git("add", "-A")
        git("add", "-f", "oscam-emu.patch")
        commit_message = (
            "Update OSCam-Emu (oscam-emu.patch)\n\n"
            f"Refresh emu patch to {patch_version} for OSCam {target_tag} "
            f"({variant}) using {patch_source}.\n"
        )
        git("commit", "-m", commit_message)
        cherry_pick_commits(post_commits, "post-patch")

        print("\nUpdate ready on branch %s:" % branch)
        print(git("log", "--oneline", "--decorate", f"{target_sha}..HEAD").stdout)

        set_output("updated", "true")
        set_output("target_tag", target_tag)
        set_output("target_commit", target_sha)
        set_output("branch", branch)
        set_output("variant", variant)
        set_output("patch_version", patch_version)
        set_output("patch_source", patch_source)
        return 0
    finally:
        shutil.rmtree(tmp_dir, ignore_errors=True)


if __name__ == "__main__":
    try:
        sys.exit(main())
    except UpdateError as error:
        print(f"ERROR: {error}", file=sys.stderr)
        sys.exit(1)
