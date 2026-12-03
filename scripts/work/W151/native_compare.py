"""Check the frozen native sequence across two compiler optimization levels."""

from collections import defaultdict
from pathlib import Path
import random

import native_null
from conditional import BODY_STARTS, flatten, guards
from phase import LENGTHS, SPLIT, TEST, positions
from primary import BULK, OUT, context, digest, rows, utc, write


def draws(library, row, cells, law, seed):
    native_null.kernel.cache_clear()
    native_null.LIBRARY = library
    blocks = defaultdict(lambda: defaultdict(list))
    for b, allowed in enumerate(cells):
        for t in allowed:
            block, group = (b, t >= SPLIT) if law == "uniform" else (b in TEST, t % 17)
            blocks[block][group].append(BODY_STARTS[b] + t)
    body = [b for b, length in enumerate(LENGTHS) for _ in range(length)]
    result, attempts = native_null.batch(flatten(row), body, [list(block.values()) for block in blocks.values()],
                                         32, random.Random(seed))
    return list(result), attempts


def main():
    before = utc()
    _, _, _, runs, _, _ = context()
    cells = positions(runs)
    native = BULK / "conditioned_shuffle.dylib"
    alternate = BULK / "conditioned_shuffle_O0.dylib"
    checks = []
    packet = rows(BULK / "conditional_packets.jsonl")
    tags = rows(BULK / "conditional_tags.jsonl")
    for _ in range(4):
        case = next(packet)
        tag = next(tags)
        assert case["case"] == tag["case"]
        protected = guards(cells, tag["annotations"]["5"])
        scores = tuple(tuple(t for t in row if t not in protected[b]) for b, row in enumerate(cells))
        for law in ("uniform", "harmonic"):
            seed = f"W151|native-compare|{case['case']}|{law}"
            first, a = draws(native, case["packet"], scores, law, seed)
            second, b = draws(alternate, case["packet"], scores, law, seed)
            assert first == second and a == b
            checks.append({"case": case["case"], "law": law, "draws": 32, "attempts": a})
    write(OUT / "native_compare.json", {
        "start_utc": before, "end_utc": utc(), "check_sha256": digest(Path(__file__)),
        "unoptimized_sha256": digest(alternate), "optimized_sha256": digest(native),
        "checks": checks,
    })
    print(f"Identical at -O0 and -O3 on {sum(r['draws'] for r in checks)} synthetic packet draws", flush=True)


if __name__ == "__main__":
    main()
