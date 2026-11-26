"""Restore the four public sources already audited for step 1810."""
from hashlib import sha256
import json
from urllib.error import URLError
from urllib.request import Request, urlopen

from fm1863_pins import ROOT, OUT, WORK, age, pin, record

from nj1775_run import parse_body

AUDIT = "results/driftrule_1810_20261126/SOURCES_FINAL.json"


def restore(spec):
    identifier, encoding = spec["id"], spec["encoding"]
    target = WORK / "sources" / f"fm1863_{identifier}.txt"
    original = spec["url"]
    mirrors = (
        original,
        original.replace("mirrors.xmission.com/gutenberg", "gutenberg.pglaf.org"),
        original.replace("mirrors.xmission.com/gutenberg", "mirror.csclub.uwaterloo.ca/gutenberg"),
        f"https://www.gutenberg.org/cache/epub/{identifier}/pg{identifier}.txt",
        f"https://www.gutenberg.org/files/{identifier}/{identifier}-0.txt",
    )
    errors = []
    cached = target.read_bytes() if target.is_file() else None
    for url in mirrors:
        age()
        try:
            if cached is None:
                with urlopen(Request(url, headers={"User-Agent": "Noita puzzle research"}), timeout=18) as response:
                    raw = response.read(4_000_001)
            else:
                raw = cached
            if not 1000 < len(raw) <= 4_000_000:
                raise ValueError("unexpected public eBook size")
            for codec in dict.fromkeys((encoding, "utf-8-sig", "latin-1")):
                try:
                    _, body = parse_body(raw.decode(codec).replace("\r\n", "\n"))
                    if sha256(body.encode()).hexdigest() == spec["normalized_sha256"]:
                        break
                except (ValueError, UnicodeError):
                    continue
            else:
                raise ValueError("public edition does not match the normalized 1810 body")
            if cached is None:
                target.write_bytes(raw)
            # Step 1810 reserved/probed edges of word thirds. Use the middle
            # fifth of the last third and inherit only the public framing.
            words = body.split()
            third = words[2 * len(words) // 3:]
            lower, upper = 2 * len(third) // 5, 3 * len(third) // 5
            segment = " ".join(third[lower:upper])
            assert len(segment) > 2 * 1027
            return segment, dict(
                id=identifier, title=spec["audited_catalogue_title"], url=url, codec=codec,
                source=pin(target), normalized_sha256=spec["normalized_sha256"],
                exact_raw_match=sha256(raw).hexdigest() == spec["raw"]["sha256"],
                words_in_final_third=len(third), interval_zero_based=[lower, upper],
                segment_sha256=sha256(segment.encode()).hexdigest(), fallback_errors=errors,
            )
        except (OSError, URLError, ValueError) as error:
            errors.append(f"{url}: {error}")
    raise RuntimeError(f"Could not restore audited source {identifier}: {errors}")


def all_books():
    specs = json.loads((ROOT / AUDIT).read_text())["selected"]
    bodies, receipts = {}, []
    for lang, entries in specs.items():
        assert len(entries) == 2
        for spec in entries:
            body, receipt = restore(spec)
            bodies[spec["id"]] = body
            receipts.append(dict(language=lang, **receipt))
            print(lang, spec["id"], "restored", flush=True)
    return specs, bodies, receipts


if __name__ == "__main__":
    record("SOURCES_START", raw_eye_reads=0)
    _, _, receipts = all_books()
    record("SOURCES", status="PASS", historical_audit=pin(ROOT / AUDIT), books=receipts,
           raw_eye_reads=0)
