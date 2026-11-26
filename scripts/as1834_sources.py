"""Restore the exact audited public book editions for step 1834."""

from hashlib import sha256
from pathlib import Path
from urllib.request import Request, urlopen
import json
import re

from nj1775_run import parse_body

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results/alphasize_1834_20261126"
WORK = OUT / "generated"
MANIFEST = ROOT / "results/driftrule_1810_20261126/SOURCES_FINAL.json"


def digest(data):
    return sha256(data).hexdigest()


def books():
    return json.loads(MANIFEST.read_text())["selected"]


def read_books(restore=False, check=lambda: None):
    output = {}
    for language, specs in books().items():
        for spec in specs:
            check()
            raw = spec["raw"]
            path = WORK / "sources" / Path(raw["path"]).name
            if not path.exists():
                if not restore:
                    raise FileNotFoundError(path)
                request = Request(spec["url"], headers={"User-Agent": "Noita puzzle prose research"})
                with urlopen(request, timeout=15) as response:
                    payload = response.read(raw["bytes"] + 1)
                if len(payload) != raw["bytes"] or digest(payload) != raw["sha256"]:
                    raise ValueError(f"Public edition differs from the raw pin for PG{spec['id']}")
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_bytes(payload)
            payload = path.read_bytes()
            assert len(payload) == raw["bytes"] and digest(payload) == raw["sha256"]
            # read_text supplies the same universal-newline handling as step 1810.
            contents = path.read_text(encoding=spec["encoding"])
            _, plain = parse_body(contents)
            assert digest(plain.encode()) == spec["normalized_sha256"]
            # The old folded form drops punctuation and Finnish diacritics.
            # Run the new mapping on the body of the verified raw edition.
            _, body, _ = re.split(
                r"^\*\*\*[^\S\n]*(?:START|END) OF [^\n]+\*\*\*[^\S\n]*$",
                contents, maxsplit=2, flags=re.M)
            output[language, spec["id"]] = body
            if restore:
                print(f"PG{spec['id']} verified ({len(payload)} bytes)", flush=True)
    return output


if __name__ == "__main__":
    read_books(restore=True)
