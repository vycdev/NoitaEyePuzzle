"""Recreate the frozen protocol snapshots from the published W283 note."""

import hashlib

from primary283 import OUT, RESULTS, ROOT, read


def main():
    manifest = read(RESULTS / "manifest.json")
    note = (ROOT / "notes/work/WORK_W283.md").read_bytes()
    start = note.index(b"## Test as fixed before running\n")
    recorded = manifest["protocol_header"].encode("utf-8") + b"\n\n" + note[start:]
    snapshots = {}
    for relative, expected in manifest["frozen_protocols"].items():
        payload = recorded[:expected["bytes"]]
        assert hashlib.sha256(payload).hexdigest() == expected["sha256"], relative
        snapshots[ROOT / relative] = payload

    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / ".gitignore").write_text("*\n", encoding="utf-8")
    for path, data in snapshots.items():
        if path.exists():
            assert path.read_bytes() == data, path
        else:
            path.write_bytes(data)
    print(f"Verified {len(snapshots)} frozen W283 protocol snapshots.")


if __name__ == "__main__":
    main()
