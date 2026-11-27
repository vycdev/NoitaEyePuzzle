"""Small synthetic-only check of the practice construction before freezing."""

from collections import Counter
from random import Random

from pg1955_practice import (Advance, LAWS, Match, Sources, audit, old, seed, target,
                             with_local_sources)
from pg1955_runtime import checkpoint, start, tick


def main():
    start("DEV")
    with with_local_sources():
        sources = Sources()
    matched = Match(target())
    rows = {}
    for law in LAWS:
        tick()
        key = old.key(law, seed(f"development/{law}/bank"), seed(f"development/{law}/moves"))
        mover = Advance(key)
        attempts = []
        counts = Counter()
        for i in range(5):
            result = matched.draw(sources, Random(seed(f"development/{law}/{i}")), i % 4,
                                  key, mover)
            attempts.append(result[-1] if result else None)
            if result:
                text, cipher, _, links, _ = result
                assert old.prior.old.roundtrip(text, key) == cipher
                counts.update(audit(text, cipher, key, links))
        rows[law] = dict(attempts=attempts, audit=dict(counts))
        print(law, rows[law], flush=True)
    checkpoint("DEV", status="COMPLETE", results=rows, raw_eye_reads=0)


if __name__ == "__main__":
    main()
