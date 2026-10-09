"""Verify (or fetch) the six pinned source files in the community scope audit.

No third-party source is executed. Default mode is offline verification.
"""
import argparse
import hashlib
import json
from pathlib import Path
from urllib.request import urlopen


ROOT = Path(__file__).resolve().parents[1]
AUDIT = ROOT / "results/community_gctak_scope_v1"
REVISION = "9751313b6a68758e5f033689014514b88bf0bc7f"
BASE = ("https://raw.githubusercontent.com/hansborr/"
        f"noita-eye-puzzle-scratchpad/{REVISION}/src/attack/gak_attack/")
NAMES = ("mod.rs", "solver/mod.rs", "generator/mod.rs",
         "hidden_state_solver/mod.rs", "lymm_deck/mod.rs", "lymm_deck/spec.rs")


def verify(data, row):
    assert len(data) == row["bytes"], row["path"]
    assert hashlib.sha256(data).hexdigest() == row["sha256"], row["path"]
    blob = b"blob " + str(len(data)).encode("ascii") + b"\0" + data
    assert hashlib.sha1(blob).hexdigest() == row["git_blob_sha1"], row["path"]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--fetch", action="store_true",
                        help="Download missing public source files; existing files must match.")
    args = parser.parse_args()
    receipt = json.loads((AUDIT / "REVIEW.json").read_text(encoding="utf8"))
    assert receipt["source_revision"] == REVISION
    rows = receipt["source_files"]
    assert tuple(row["path"] for row in rows) == NAMES
    output = AUDIT / "generated"
    if args.fetch:
        output.mkdir(exist_ok=True)
    for row in rows:
        target = output / row["path"].replace("/", "_")
        if target.exists():
            data = target.read_bytes()
        elif args.fetch:
            with urlopen(BASE + row["path"], timeout=30) as response:
                data = response.read(row["bytes"] + 1)
            verify(data, row)
            with target.open("xb") as handle:
                handle.write(data)
        else:
            raise FileNotFoundError(f"Missing {target}; use --fetch to obtain pinned sources.")
        verify(data, row)
    print(json.dumps({"status": "PASS_SOURCE_HASHES", "files": len(rows),
                      "bytes": sum(row["bytes"] for row in rows),
                      "third_party_code_executed": False}))


if __name__ == "__main__":
    main()
