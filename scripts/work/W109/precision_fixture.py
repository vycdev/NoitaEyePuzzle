"""Generate answer-free precision packets and a commitment to their suffixes."""

from hashlib import sha256

from common import DISCLOSED, GENERATED, ORDER, RESULTS, TOTAL, digest, read_json, write_json
from dose import DOSES as COVERAGE_DOSES, form_tables, load_templates
from prepare import BOOKS, draw_source, glyph_trace, inverse, multiplier_pool, opaque_id, read_runes, rng_for


COHORT = "precision"
CASES_PER_LANGUAGE = 16


def build_precision():
    main = [
        item for item in read_json(RESULTS / "main_replay.json")["cases"].values()
        if item["arm"] == "parker"
    ]
    coverage = [item for language in BOOKS for item in read_json(RESULTS / f"dose_cases_{language}.json")]
    earlier_slopes = {tuple(case["plant"]["slopes"]) for case in main} | {
        tuple(case["slopes"]) for case in coverage
    }
    earlier_templates = {case["template"] for case in coverage}
    squares, _, eligible = multiplier_pool()
    pool = [pair for pair in eligible if pair not in earlier_slopes]
    templates = [(i, base) for i, base in enumerate(load_templates()) if i not in earlier_templates]
    packets, answers, books = {}, {}, {}
    for language in BOOKS:
        runes, books[language] = read_runes(language)
        occupied = {}
        for case in main:
            if case["language"] == language:
                old = case["source_letter_offset"]
                occupied.setdefault(case["source_rune"], []).append((old, old + TOTAL))
        for case in coverage:
            if case["language"] == language:
                old = case["offset"]
                occupied.setdefault(case["rune"], []).append((old, old + COVERAGE_DOSES[-1]))
        for case in range(1, CASES_PER_LANGUAGE + 1):
            rune, offset, source = draw_source(
                runes, occupied, TOTAL, rng_for(COHORT, language, case, "source")
            )
            q, n = pool.pop(rng_for(COHORT, language, case, "multiplier").randrange(len(pool)))
            template, (a, unshifted) = templates.pop(
                rng_for(COHORT, language, case, "template").randrange(len(templates))
            )
            rng = rng_for(COHORT, language, case, "chart")
            alphabet = sorted(set(source))
            mapping = dict(zip(alphabet, rng.sample(range(ORDER), len(alphabet))))
            shift = rng.randrange(ORDER)
            glyphs = rng.sample(range(ORDER), ORDER)
            reset = glyphs[rng.randrange(ORDER)]
            axes = {"row": inverse(glyphs), "letter": list(range(ORDER)), "symbol": glyphs}
            tables = form_tables(a, unshifted, q, n, shift, axes, squares, replay=False)
            letters = [mapping[char] for char in source]
            for arm in ("quadratic", "sparse"):
                states = glyph_trace(tables[arm], reset, letters)
                packet = opaque_id(COHORT, language, case, f"{arm}/packet-id")
                law = {
                    "quadratic": [(shift + (q if d in squares else n) * d) % ORDER for d in range(ORDER)],
                    "sparse": [(y + shift) % ORDER for y in unshifted],
                }[arm]
                packets[packet] = {
                    "chart": axes["row"], "glyphs": states[:DISCLOSED + 1], "labels": letters[:DISCLOSED],
                }
                answers[packet] = {
                    "language": language, "case": case, "rune": rune, "offset": offset, "arm": arm,
                    "source_sha256": sha256(source.encode()).hexdigest(), "reset": reset,
                    "template": template, "slopes": (q, n), "shift": shift,
                    "glyphs": states, "labels": letters, "theta": law,
                }
        for intervals in occupied.values():
            ordered = sorted(intervals)
            assert all(left[1] <= right[0] for left, right in zip(ordered, ordered[1:]))
    omitted = {"books": books, "cases": answers}
    return {"packets": packets, "commitment": digest(omitted)}, omitted


if __name__ == "__main__":
    packet, _ = build_precision()
    write_json(GENERATED / "precision_packets.json", packet)
    print(f"{len(packet['packets'])} packets, canonical SHA-256 {digest(packet)}")
    print(f"omitted-data commitment {packet['commitment']}")
