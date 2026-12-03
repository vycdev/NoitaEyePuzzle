"""Generate short natural cribs whose wrong attributions are individually legal."""

from hashlib import sha256
from time import perf_counter, process_time

from common import GENERATED, ORDER, RESULTS, TOTAL, digest, read_json, write_json
from prepare import BOOKS, draw_source, glyph_trace, inverse, make_tables, multiplier_pool, opaque_id, read_runes, rng_for

CASES = 16
WINDOWS = 4
LENGTH = 48
DISCLOSE = 36
MAX_DECOY_CALLS = 128
CPU_LIMIT = 300
COHORT = "join"


def case_history(lang):
    main = [
        c for c in read_json(RESULTS / "main_replay.json")["cases"].values()
        if c["language"] == lang and c["arm"] == "parker"
    ]
    dose = read_json(RESULTS / f"dose_cases_{lang}.json")
    precision = [
        c for c in read_json(RESULTS / "precision_replay.json")["cases"].values()
        if c["language"] == lang and c["arm"] == "quadratic"
    ]
    occupied = {}
    for case in main:
        old = case["source_letter_offset"]
        occupied.setdefault(case["source_rune"], []).append((old, old + TOTAL))
    for cohort, size in ((dose, 768), (precision, TOTAL)):
        for case in cohort:
            old = case["offset"]
            occupied.setdefault(case["rune"], []).append((old, old + size))
    used = {tuple(c["plant"]["slopes"]) for c in main} | {tuple(c["slopes"]) for c in dose}
    return occupied, used


def build_decoys(rows, rng, deadline):
    from complete import orthomorphism_completion, verify_key
    from screen import difference_audit
    from repair import replace_letter

    alphabet = sorted({b for _, b, _ in rows})
    menu = [(i, b) for i, (_, old, _) in enumerate(rows) for b in alphabet if b != old]
    rng.shuffle(menu)
    selected, calls = [], 0
    for i, b in menu:
        if calls >= MAX_DECOY_CALLS or process_time() >= deadline:
            break
        altered = replace_letter(rows, i, b)
        partial, issues = difference_audit(altered, ORDER)
        if any(record["count"] for record in issues.values()):
            continue
        calls += 1
        status, key, _ = orthomorphism_completion(partial, ORDER)
        if status == "SAT":
            verify_key(altered, key)
            selected.append({"row": i, "rank": b, "key_hex": bytes(key).hex()})
            if len(selected) == 2:
                break
    return selected, calls


def pool_after_precision():
    _, _, eligible = multiplier_pool()
    historical = {lang: case_history(lang) for lang in BOOKS}
    used = set().union(*(pairs for _, pairs in historical.values()))
    pool = [pair for pair in eligible if pair not in used]
    # Recreate the preceding private precision draws from their frozen independent streams.
    for lang in BOOKS:
        for i in range(1, 17):
            pool.pop(rng_for("precision", lang, i, "multiplier").randrange(len(pool)))


    return historical, pool


def build_join():
    start = process_time()
    squares, _, _ = multiplier_pool()
    historical, pool = pool_after_precision()

    packets, truth, books = {}, {}, {}
    for lang in BOOKS:
        runes, books[lang] = read_runes(lang)
        occupied, _ = historical[lang]
        for case in range(1, CASES + 1):
            sources = [
                draw_source(runes, occupied, LENGTH, rng_for(COHORT, lang, case, f"source/{i}"))
                for i in range(1, WINDOWS + 1)
            ]
            q, n = pool.pop(rng_for(COHORT, lang, case, "multiplier/shared").randrange(len(pool)))
            qq, nn = pool.pop(rng_for(COHORT, lang, case, "multiplier/mixed").randrange(len(pool)))
            rng = rng_for(COHORT, lang, case, "chart")
            alphabet = sorted(set("".join(src for _, _, src in sources)))
            ranks = dict(zip(alphabet, rng.sample(range(ORDER), len(alphabet))))
            shift = rng.randrange(ORDER)
            glyphs = rng.sample(range(ORDER), ORDER)
            resets = [glyphs[rng.randrange(ORDER)] for _ in sources]
            chart = inverse(glyphs)
            axes = {"row": chart, "letter": list(range(ORDER)), "symbol": glyphs}
            common = make_tables(q, n, shift, axes, ORDER, squares)["parker"]
            extra = make_tables(qq, nn, shift, axes, ORDER, squares)["parker"]
            for arm in ("shared", "mixed"):
                packet_id = opaque_id(COHORT, lang, case, f"{arm}/packet-id")
                windows, omitted = [], []
                for i, ((rune, offset, source), reset) in enumerate(zip(sources, resets), 1):
                    letters = [ranks[char] for char in source]
                    mixed = arm == "mixed" and i == WINDOWS
                    trail = glyph_trace(extra if mixed else common, reset, letters)
                    observed = [(chart[x], b, chart[y]) for x, b, y in zip(trail, letters, trail[1:])][:DISCLOSE]
                    variants, calls = build_decoys(
                        observed, rng_for(COHORT, lang, case, f"{arm}/{i}/edits"), start + CPU_LIMIT
                    )
                    options = []
                    correct = opaque_id(COHORT, lang, case, f"{arm}/{i}/candidate-id/0")
                    options.append((correct, letters[:DISCLOSE]))
                    for count, edit in enumerate(variants, 1):
                        altered = letters[:DISCLOSE]
                        altered[edit["row"]] = edit["rank"]
                        identity = opaque_id(COHORT, lang, case, f"{arm}/{i}/candidate-id/{count}")
                        options.append((identity, altered))
                        edit["candidate"] = identity
                    assert len(dict(options)) == len(options)
                    windows.append({"glyphs": trail[:DISCLOSE + 1], "options": dict(options)})
                    omitted.append({
                        "source_sha256": sha256(source.encode()).hexdigest(), "rune": rune, "offset": offset,
                        "glyphs": trail, "letters": letters, "clean": correct,
                        "decoys": variants, "completion_calls": calls,
                    })
                assert packet_id not in packets
                packets[packet_id] = {"chart": chart, "windows": windows}
                truth[packet_id] = {
                    "language": lang, "case": case, "arm": arm, "windows": omitted,
                    "slopes": (q, n), "other_slopes": (qq, nn), "shift": shift,
                }
            if case % 8 == 0:
                print(f"generated {lang} {case}/{CASES} paired join cases", flush=True)
        for intervals in occupied.values():
            ordered = sorted(intervals)
            assert all(left[1] <= right[0] for left, right in zip(ordered, ordered[1:]))

    omitted = {"books": books, "cases": truth}
    return {"packets": packets, "commitment": digest(omitted)}, omitted


if __name__ == "__main__":
    start = perf_counter()
    packet, sealed = build_join()
    write_json(GENERATED / "join_packets.json", packet)
    # Keep the committed suffixes outside the checker input path.
    write_json(GENERATED / "join_omitted.json", sealed)
    candidates = sum(len(w["options"]) for p in packet["packets"].values() for w in p["windows"])
    print(f"{len(packet['packets'])} packets and {candidates} isolated candidates in {perf_counter() - start:.3f}s")
    print(f"public SHA-256 {digest(packet)}")
    print(f"omitted-data commitment {packet['commitment']}")
