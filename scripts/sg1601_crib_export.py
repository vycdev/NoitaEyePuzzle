"""Materialize only the frozen W4 practice prefixes in an isolated process."""

import hashlib
import json
import os
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
VAULT = ROOT.with_name("NoitaEyePuzzle-lane3") / "generated/gp1581"
WORK = ROOT / "generated/sg1601"
OUT = ROOT / "results/w4gate960b_1601_20261122"
ROOTS = tuple(f"W4-29-{root}-floor" for root in ("EN0", "FI0", "EN1", "FI1"))
LENGTHS = (98, 102, 117, 101, 136, 123, 118, 119, 113)
CUTS = (92, 95, 110, 94, 127, 115, 110, 111, 106)
TOY = VAULT / "development/W4-29-ENdev-floor.answer.json"


def guard(reads, writes):
    def audit(event, args):
        if event == "open":
            path, _, flags = args
            mode = flags & os.O_ACCMODE
            allowed = writes if mode == os.O_WRONLY else reads if mode == os.O_RDONLY else ()
            if not isinstance(path, (str, bytes, Path)) or Path(os.fsdecode(path)).resolve() not in allowed:
                raise PermissionError("File outside the crib exporter allowlist")

    sys.addaudithook(audit)


def mask(plaintext):
    assert tuple(map(len, plaintext)) == LENGTHS
    crib = [body[:cut] + [None] * (size - cut)
            for body, size, cut in zip(plaintext, LENGTHS, CUTS, strict=True)]
    assert all(type(letter) is int and 0 <= letter < 27
               for body, cut in zip(crib, CUTS, strict=True) for letter in body[:cut])
    return crib


def encode(crib):
    return (json.dumps({"crib": crib}, indent=2) + "\n").encode()


def counts():
    return dict(cuts=CUTS, supplied=sum(CUTS), missing=sum(LENGTHS) - sum(CUTS), messages=len(CUTS))


def toy():
    guard({TOY.resolve()}, set())
    plain = json.loads(TOY.read_bytes())["plaintext"]
    serialized = encode(mask(plain))
    direct = [[plain[m][t] if t < CUTS[m] else None for t in range(size)]
              for m, size in enumerate(LENGTHS)]
    assert json.loads(serialized) == {"crib": direct}
    return counts() | {"sha256": hashlib.sha256(serialized).hexdigest()}


def export():
    sources = {root: VAULT / f"sealed/{root}.answer.json" for root in ROOTS}
    cribs = {root + suffix: WORK / f"cribs/{root}{suffix}.json"
             for root in ROOTS for suffix in ("", "-shuffle")}
    receipt = OUT / "CRIBS.json"
    destinations = (*cribs.values(), receipt)
    assert not any(path.exists() for path in destinations)
    os.umask(0o077)
    (WORK / "cribs").mkdir(exist_ok=True)
    guard({path.resolve() for path in sources.values()}, {path.resolve() for path in destinations})
    payloads = {}
    for root, source in sources.items():
        content = encode(mask(json.loads(source.read_bytes())["plaintext"]))
        payloads[root] = payloads[root + "-shuffle"] = content
    hashes = {}
    for cell, content in payloads.items():
        with cribs[cell].open("xb") as stream:
            stream.write(content)
        hashes[cell] = hashlib.sha256(content).hexdigest()
    result = counts() | {"sha256": hashes}
    with receipt.open("x") as stream:
        json.dump(result, stream, indent=2)
        stream.write("\n")
    return result


if __name__ == "__main__":
    try:
        action, = sys.argv[1:]
        result = {"toy": toy, "export": export}[action]()
        print(json.dumps(result))
    except Exception:
        raise SystemExit("Crib exporter failed") from None
