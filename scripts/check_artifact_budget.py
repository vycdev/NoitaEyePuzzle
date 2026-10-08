"""Check staged results metadata without reading any research inputs or answers."""

from pathlib import PurePosixPath
import subprocess
import sys


MAX_BLOB = 1024 * 1024
MAX_ADDED = 5 * MAX_BLOB
GENERATED_SUFFIXES = (".tar", ".tar.gz", ".tgz", ".zip", ".7z", ".exe", ".dll", ".o", ".obj")


def git(*args):
    return subprocess.check_output(["git", *args])


def main():
    # --no-renames treats renamed generated files as additions too. NUL framing
    # supports paths with whitespace; cat-file -s reads size metadata only.
    raw = git("diff", "--cached", "--no-renames", "--name-status", "-z", "--diff-filter=ACMRT")
    parts = raw.split(b"\0")
    if parts and parts[-1] == b"":
        parts.pop()
    if len(parts) % 2:
        raise RuntimeError("Unexpected staged name-status format")
    errors = []
    added_bytes = 0
    count = 0
    largest = 0
    for raw_status, raw_path in zip(parts[::2], parts[1::2]):
        path = raw_path.decode("utf-8")
        is_added = raw_status in (b"A", b"T")
        if is_added and path.lower().endswith(GENERATED_SUFFIXES):
            errors.append(f"{path}: generated binary/archive; stage its manifest and regeneration code instead")
        if not path.startswith("results/"):
            continue
        count += 1
        size = int(git("cat-file", "-s", ":" + path))
        largest = max(largest, size)
        if size > MAX_BLOB:
            errors.append(f"{path}: {size:,} bytes exceeds the 1 MiB results-blob limit")
        if is_added:
            added_bytes += size
            if "generated" in PurePosixPath(path).parts:
                errors.append(f"{path}: generated output; stage its manifest and regeneration code instead")
    if added_bytes > MAX_ADDED:
        errors.append(f"New results total {added_bytes:,} bytes exceeds the 5 MiB commit limit")
    print(f"Staged results: {count} files; new {added_bytes:,} bytes; largest {largest:,} bytes.")
    if errors:
        for error in errors:
            print("FAIL: " + error, file=sys.stderr)
        return 1
    print("PASS: artifact budget (metadata only; historical unchanged blobs not inspected).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
