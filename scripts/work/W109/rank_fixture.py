"""Generate rank-hidden packets and retain the metadata only after a commitment."""

from hashlib import sha256
from time import perf_counter

from common import DISCLOSED, GENERATED, ORDER, TOTAL, digest, read_json, write_json
from join_fixture import LENGTH as JOIN_LENGTH, pool_after_precision
from prepare import (
    BOOKS, draw_source, glyph_trace, inverse, make_attributions, make_tables, multiplier_pool,
    opaque_id, read_runes, rng_for,
)


CASES = 16
COHORT = "rank"


def pool_after_join():
    historical, after_precision = pool_after_precision()
    joined = read_json(GENERATED / "join_omitted.json")["cases"].values()
    used = set()
    for entry in joined:
        if entry["arm"] != "shared":
            continue
        used.add(tuple(entry["slopes"]))
        used.add(tuple(entry["other_slopes"]))
        intervals, _ = historical[entry["language"]]
        for window in entry["windows"]:
            old = window["offset"]
            intervals.setdefault(window["rune"], []).append((old, old + JOIN_LENGTH))
    pool = [pair for pair in after_precision if pair not in used]

    return historical, pool


def build_rank():
    squares, _, _ = multiplier_pool()
    historical, pool = pool_after_join()

    packets, cases, books, missing = {}, {}, {}, []
    for language in BOOKS:
        runes, books[language] = read_runes(language)
        occupied, _ = historical[language]
        for case in range(1, CASES + 1):
            rune, offset, source = draw_source(
                runes, occupied, TOTAL, rng_for(COHORT, language, case, "source")
            )
            q, n = pool.pop(rng_for(COHORT, language, case, "multiplier").randrange(len(pool)))
            rng = rng_for(COHORT, language, case, "chart")
            alphabet = sorted(set(source))
            mapping = dict(zip(alphabet, rng.sample(range(ORDER), len(alphabet))))
            shift = rng.randrange(ORDER)
            glyphs = rng.sample(range(ORDER), ORDER)
            reset = glyphs[rng.randrange(ORDER)]
            chart = inverse(glyphs)
            codes = dict(zip(alphabet, rng_for(COHORT, language, case, "symbols").sample(range(ORDER), len(alphabet))))
            rank_by_code = {codes[letter]: mapping[letter] for letter in alphabet}
            axes = {"row": chart, "letter": list(range(ORDER)), "symbol": glyphs}
            table = make_tables(q, n, shift, axes, ORDER, squares)["parker"]
            ranks = [mapping[letter] for letter in source]
            legal_starts = []
            for start in range(ORDER):
                state = start
                for rank in ranks:
                    step = table[state][rank]
                    if state == step:
                        break
                    state = step
                else:
                    legal_starts.append(start)
            chosen = (
                rng_for(COHORT, language, case, "no-double-reset").choice(legal_starts) if legal_starts else None
            )
            attributions, edit = make_attributions(list(source[:DISCLOSED]))
            if chosen is None:
                missing.append({"language": language, "case": case, "arm": "no_double"})
            for arm, start in (("ordinary", reset), ("no_double", chosen)):
                if start is None:
                    continue
                trail = glyph_trace(table, start, ranks)
                identity = opaque_id(COHORT, language, case, f"{arm}/packet-id")
                candidate_ids = {
                    kind: opaque_id(COHORT, language, case, f"{arm}/candidate-id/{kind}")
                    for kind in sorted(attributions)
                }
                packets[identity] = {
                    "chart": chart, "glyphs": trail[:DISCLOSED + 1],
                    "candidates": {
                        candidate_ids[kind]: [codes[letter] for letter in test]
                        for kind, test in attributions.items()
                    },
                }
                cases[identity] = {
                    "language": language, "case": case, "arm": arm, "rune": rune, "offset": offset,
                    "source_sha256": sha256(source.encode()).hexdigest(), "slope": (q, n), "shift": shift,
                    "legal_no_double_starts": legal_starts, "glyphs": trail, "edit": edit,
                    "rank_by_code": rank_by_code, "codes": [codes[letter] for letter in source],
                    "candidate_ids": candidate_ids,
                }
        for intervals in occupied.values():
            sorted_intervals = sorted(intervals)
            assert all(a[1] <= b[0] for a, b in zip(sorted_intervals, sorted_intervals[1:]))
    omitted = {"books": books, "cases": cases, "missing": missing}
    return {"packets": packets, "commitment": digest(omitted)}, omitted


if __name__ == "__main__":
    start = perf_counter()
    public, _ = build_rank()
    write_json(GENERATED / "rank_packets.json", public)
    print(f"{len(public['packets'])} rank packets in {perf_counter() - start:.3f}s")
    print(f"public SHA-256 {digest(public)}")
    print(f"omitted-data commitment {public['commitment']}")
