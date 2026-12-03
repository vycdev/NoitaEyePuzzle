"""Reveal committed labels after sealing, then replay all W109 evidence."""

from collections import Counter
import sys
from time import perf_counter

from check import field_rows, transitions
from common import DISCLOSED, GENERATED, ORDER, RESULTS, ROOT, TOTAL, digest, read_json, write_json
from prepare import build_main
from verify_cells import repair_oracle, replay_differences, replay_latin, replay_squares

sys.path.insert(0, str(ROOT / "scripts/work/W077"))
from correction import possible_repairs, replays


def replay_plant(packet, answer):
    chart = packet["chart"]
    reset = answer["case_parameters"]["reset"]
    assert answer["glyphs"][0] == reset
    assert len(answer["glyphs"]) == TOTAL + 1 and len(answer["letters"]) == TOTAL
    glyph_by_field = dict(zip(chart, range(ORDER)))
    q, n = answer["case_parameters"]["slopes"]
    shift = answer["case_parameters"]["shift"]
    theta = [
        (shift + d * (q if pow(d, (ORDER - 1) // 2, ORDER) == 1 else n)) % ORDER
        for d in range(ORDER)
    ]
    assert len(set(theta)) == len({(a - d) % ORDER for d, a in enumerate(theta)}) == ORDER

    # Build complete columns from differences, not from W076's row/column evaluator.
    observed_letters = set(answer["letters"])
    full_columns = {}
    for letter in observed_letters:
        if answer["arm"] == "parker":
            column = {(letter - d) % ORDER: (letter - d + a) % ORDER for d, a in enumerate(theta)}
        else:
            column = {x: (x + letter) % ORDER for x in range(ORDER)}
        assert len(column) == len(set(column.values())) == ORDER
        full_columns[letter] = column

    state = chart[reset]
    trail = [reset]
    for b in answer["letters"]:
        state = full_columns[b][state]
        trail.append(glyph_by_field[state])
    assert trail == answer["glyphs"] and trail[:DISCLOSED + 1] == packet["glyphs"]
    full = field_rows(transitions(trail, answer["letters"]), chart)
    if answer["arm"] == "parker":
        assert replays(full, theta)
    return full


def replay_packet(packet, report, answer):
    full = replay_plant(packet, answer)
    kinds = answer["candidate_ids"]
    assert set(kinds.values()) == packet["candidates"].keys() == report["candidates"].keys()
    prefix_letters = answer["letters"][:DISCLOSED]
    assert packet["candidates"][kinds["clean"]] == prefix_letters
    assert packet["candidates"][kinds["shift"]] == prefix_letters[1:] + prefix_letters[:1]
    if "edit" in kinds:
        index = answer["edit_index"]
        menu = sorted(set(prefix_letters))
        changed = packet["candidates"][kinds["edit"]]
        assert [i for i, (a, b) in enumerate(zip(prefix_letters, changed)) if a != b] == [index]
        ranks = [answer["rank_map"][char] for char in answer["alphabet"] if answer["rank_map"][char] in menu]
        old = prefix_letters[index]
        assert changed[index] == ranks[(ranks.index(old) + 1) % len(ranks)]
        assert index == next(
            i for i in range(1, DISCLOSED - 1) if prefix_letters[:i].count(prefix_letters[i]) >= 3
        )

    details = {}
    passed, rejected = [], []
    replayed_squares = replayed_conflicts = 0
    for kind, candidate in kinds.items():
        labels = packet["candidates"][candidate]
        rows = transitions(packet["glyphs"], labels)
        charted = field_rows(rows, packet["chart"])
        evidence = report["candidates"][candidate]
        edges = replay_differences(charted, evidence["differences"])
        replayed_conflicts += len(edges)
        assert not bool(edges) == evidence["pass"]
        (passed if evidence["pass"] else rejected).append(candidate)
        latin = replay_latin(rows, evidence["latin"])
        square = evidence["commutator"]
        assert latin == (square is not None)
        if latin:
            replayed_squares += replay_squares(rows, square)
        details[kind] = {
            "pass": evidence["pass"], "conflict_pairs": len(edges),
            "conflict_kinds": [name for name, result in evidence["differences"].items() if result["count"]],
            "defined": square["defined"] if latin else None,
            "noncyclic_witnesses": square["failures"] if latin else None,
            "support": evidence["support"],
        }
        if kind == "edit" and answer["arm"] == "parker":
            assert all(index in pair for pair in edges)
            options = possible_repairs(charted, menu, sorted(edges))
            assert options == repair_oracle(charted, menu)
            old_repair = (index, prefix_letters[index])
            assert old_repair in options
            d = (full[index][1] - full[index][0]) % ORDER
            details[kind].update({
                "edit_index": index, "original_rank": old_repair[1], "decoy_rank": labels[index],
                "original_difference_multiplicity": sum((b - s) % ORDER == d for s, b, _ in full[:DISCLOSED]),
                "repair_options": options,
            })

    assert report["ranking"] == [sorted(passed), sorted(rejected)]
    heldout = None
    if answer["arm"] == "parker":
        partial = {(b - s) % ORDER: (t - s) % ORDER for s, b, t in full[:DISCLOSED]}
        predictions = [
            (i, (s + partial[(b - s) % ORDER]) % ORDER, t)
            for i, (s, b, t) in enumerate(full[DISCLOSED:], DISCLOSED)
            if (b - s) % ORDER in partial
        ]
        heldout = {"determined": len(predictions), "correct": sum(y == t for _, y, t in predictions)}
        assert heldout["determined"] == heldout["correct"]
    return {
        "language": answer["language"], "case": answer["case"], "arm": answer["arm"],
        "source_rune": answer["rune"], "source_letter_offset": answer["offset"],
        "source_sha256": answer["source_sha256"],
        "plant": answer["case_parameters"], "disclosure": details,
        "clean_unique": passed == [kinds["clean"]], "heldout": heldout,
        "replayed_commutator_witnesses": replayed_squares, "replayed_difference_pairs": replayed_conflicts,
    }


def summarize(cases):
    totals = {}
    for arm in ("parker", "cyclic"):
        for language in ("en", "fi", "all"):
            section = Counter()
            for case in cases.values():
                if case["arm"] != arm or (language != "all" and case["language"] != language):
                    continue
                section["cases"] += 1
                section["clean_unique"] += case["clean_unique"]
                if case["heldout"] is not None:
                    section["heldout_determined"] += case["heldout"]["determined"]
                    section["heldout_correct"] += case["heldout"]["correct"]
                for kind in ("clean", "edit", "shift"):
                    if kind not in case["disclosure"]:
                        section[f"{kind}_missing"] += 1
                        continue
                    item = case["disclosure"][kind]
                    section[f"{kind}_passes"] += item["pass"]
                    section[f"{kind}_witnesses"] += bool(item["noncyclic_witnesses"])
                    section[f"{kind}_invalid_latin"] += item["defined"] is None
                    section[f"{kind}_zero_defined"] += item["defined"] == 0
                    section[f"{kind}_defined_squares"] += item["defined"] or 0
                    section[f"{kind}_failing_squares"] += item["noncyclic_witnesses"] or 0
                    if "repair_options" in item:
                        section["edit_unique_repair"] += len(item["repair_options"]) == 1
            totals[f"{arm}_{language}"] = section
    return totals


def main():
    start = perf_counter()
    if len(sys.argv) != 2:
        raise SystemExit("Pass the separately recorded canonical SHA-256 of the sealed rankings.")
    sealed = read_json(RESULTS / "main_sealed.json")
    assert digest(sealed) == sys.argv[1]
    saved = read_json(GENERATED / "main_packets.json")
    assert digest(saved) == sealed["input_sha256"]

    # Reconstruct the omitted material only after checking the hash of the sealed rankings.
    reconstructed, omitted = build_main()
    assert saved == reconstructed and digest(omitted) == saved["commitment"]
    cases = {
        packet_id: replay_packet(case, sealed["packets"][packet_id], omitted["cases"][packet_id])
        for packet_id, case in saved["packets"].items()
    }
    for language in omitted["books"]:
        source_intervals = [
            (case["source_rune"], case["source_letter_offset"]) for case in cases.values()
            if case["language"] == language and case["arm"] == "parker"
        ]
        for (rune, start1), (next_rune, start2) in zip(sorted(source_intervals), sorted(source_intervals)[1:]):
            assert rune != next_rune or start2 >= start1 + TOTAL

    totals = summarize(cases)
    p, c = totals["parker_all"], totals["cyclic_all"]
    incomplete = (
        p["cases"] != 16 or c["cases"] != 16 or p["clean_passes"] != 16
        or c["clean_invalid_latin"] > 0
        or any(section[f"{kind}_missing"] for section in (p, c) for kind in ("clean", "edit", "shift"))
    )
    qualified = p["clean_unique"] >= 12 and p["clean_witnesses"] >= 10 and c["clean_witnesses"] == 0
    verdict = "UNCLEAR" if incomplete or c["clean_witnesses"] else ("TOOL" if qualified else "NOTHING")
    receipt = {
        "verdict": verdict, "totals": totals, "cases": cases, "book_sha256": omitted["books"],
        "seal_sha256": digest(sealed), "packet_sha256": digest(saved), "answer_commitment": saved["commitment"],
        "audit_counts": {
            "full_trace_rows": TOTAL * len(cases),
            "difference_pairs_replayed": sum(case["replayed_difference_pairs"] for case in cases.values()),
            "commutator_witnesses_replayed": sum(case["replayed_commutator_witnesses"] for case in cases.values()),
        },
        "seconds": perf_counter() - start,
    }
    write_json(RESULTS / "main_replay.json", receipt)
    print(f"verdict {verdict} in {receipt['seconds']:.3f} seconds")
    for group in ("parker_all", "cyclic_all"):
        print(f"{group} {dict(totals[group])}")
    print(f"audit {receipt['audit_counts']}")


if __name__ == "__main__":
    main()
