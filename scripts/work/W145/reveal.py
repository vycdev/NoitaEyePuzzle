"""Score the sealed W145 decisions against the committed, withheld plant data."""

import argparse
from collections import Counter, defaultdict
from hashlib import sha256
from itertools import chain
from time import process_time

from audit import load_sealed
from prepare import BOOKS, read_runes
from settings import DISCLOSE, GENERATED, LENGTH, ORDER, RESULTS, corrected_chart, digest, read_json, write_json
from verify import physical_tables, unpack


def planted_key(parameters):
    q, n, shift = parameters
    return tuple(
        (shift + d * (q if pow(d, (ORDER - 1) // 2, ORDER) == 1 else n)) % ORDER
        for d in range(ORDER)
    )


def planted_replay(packet, answer, runes):
    chart = answer["chart"]
    ranks = answer["ranks"]
    assert answer["chart"] == corrected_chart(packet["chart"], answer["fault"])
    altered = []
    for i, (window, source) in enumerate(zip(packet["windows"], answer["windows"])):
        start = source["offset"]
        passage = runes[source["rune"]][start:start + LENGTH]
        assert len(passage) == LENGTH and sha256(passage.encode()).hexdigest() == source["sha256"]
        assert [ranks[name] for name in source["names"]] == source["ranks"]
        key = planted_key(source["key"])
        forward, inverse = physical_tables(chart, ranks, key)
        states = source["glyphs"]
        names = source["names"]
        assert states[:DISCLOSE + 1] == window["glyphs"]
        assert all(forward[name][s] == t and inverse[name][t] == s and s != t
                   for s, name, t in zip(states, names, states[1:]))
        conditioned = 0
        for reset in range(ORDER):
            current = reset
            for name in names:
                after = forward[name][current]
                if after == current:
                    break
                current = after
            else:
                conditioned += 1
        assert conditioned == source["legal_resets"]
        altered.extend((i, j, got) for j, (got, actual) in enumerate(zip(window["names"], names))
                       if got != actual)
    if answer["arm"] == "edited":
        index, replacement = answer["edit"]
        assert altered == [(0, index, replacement)]
        source = answer["windows"][0]
        start = source["offset"]
        word = runes[source["rune"]][start:start + LENGTH]
        assert index == next(j for j in range(1, DISCLOSE - 1) if word[j] in word[:j])
        alphabet = sorted(set(word[:DISCLOSE]))
        expected_letter = alphabet[(alphabet.index(word[index]) + 1) % len(alphabet)]
        expected_position = word[:DISCLOSE].index(expected_letter)
        assert replacement == source["names"][expected_position]
    else:
        assert not altered
    keys = [tuple(w["key"]) for w in answer["windows"]]
    if answer["arm"] == "mixed":
        assert len(set(keys)) == 2 and keys[0] == keys[1] == keys[2] != keys[3]
    else:
        assert len(set(keys)) == 1
    return LENGTH * len(packet["windows"])


def verify_menu(packet, report):
    taken = set(chain.from_iterable(window["glyphs"] for window in packet["windows"]))
    missing = [g for g in range(ORDER) if g not in taken][:2]
    choices = [[]] + sorted([g, unused] for unused in missing for g in taken)
    assert report["menu"] == choices


def categorize_trials(trials):
    return {state.lower(): [i for i, item in enumerate(trials) if item["status"] == state]
            for state in ("SAT", "UNKNOWN", "UNSAT")}


def compare(calls, truth):
    totals = Counter()
    for window, targets in zip(calls, truth):
        assert len(window) == len(targets)
        for actual, expected in zip(window, targets):
            if actual is None:
                totals["abstain"] += 1
            else:
                totals["correct" if actual == expected else "wrong"] += 1
    return {kind: totals[kind] for kind in ("correct", "wrong", "abstain")}


def summarize_packet(packet, report, answer):
    verify_menu(packet, report)
    chart_index = report["menu"].index(answer["fault"])
    joined = categorize_trials(report["joined"])
    separate = [categorize_trials(window) for window in report["separate"]]
    separate_intersection = sorted(set.intersection(*(set(window["sat"]) for window in separate)))
    potential_intersection = sorted(set.intersection(
        *(set(window["sat"] + window["unknown"]) for window in separate)
    ))
    oracle = report["joined"][chart_index]
    suffix_truth = [w["glyphs"][DISCLOSE + 1:] for w in answer["windows"]]
    predictions = compare(report["predictions"], suffix_truth)
    unique_correct = joined["sat"] == [chart_index] and not joined["unknown"]
    for i, prediction in enumerate(report["predictions"]):
        for j, glyph in enumerate(prediction):
            if glyph is not None:
                assert joined["sat"] and not joined["unknown"]
                assert all(report["joined"][idx]["projection"]["cells"][i][j] == ["unanimous", glyph]
                           for idx in joined["sat"])
    result = {
        "language": answer["language"], "case": answer["case"], "arm": answer["arm"],
        "chart_fault": answer["fault"], "menu_size": len(report["menu"]),
        "joined_sat_corrections": [report["menu"][i] for i in joined["sat"]],
        "joined_unknown_corrections": [report["menu"][i] for i in joined["unknown"]],
        "separate_sat_counts": [len(window["sat"]) for window in separate],
        "separate_unknown_counts": [len(window["unknown"]) for window in separate],
        "separate_generating_status": [window[chart_index]["status"] for window in report["separate"]],
        "separate_intersection": [report["menu"][i] for i in separate_intersection],
        "separate_possible_intersection_size": len(potential_intersection),
        "correct_chart_oracle": oracle["status"], "unique_generating_correction": unique_correct,
        "predictions": predictions, "qualifies": unique_correct and predictions["correct"] >= 8
        and not predictions["wrong"],
    }
    if oracle["status"] == "SAT":
        prospective = [[glyph for status, glyph in window] for window in oracle["projection"]["cells"]]
        result["oracle_predictions"] = compare(prospective, suffix_truth)
        result["oracle_cell_statuses"] = dict(Counter(
            status for window in oracle["projection"]["cells"] for status, _ in window
        ))
        inferred_ranks, _ = unpack(oracle["witness"])
        gauge = answer["ranks"][min(inferred_ranks)]
        normalized = {name: (answer["ranks"][name] - gauge) % ORDER for name in inferred_ranks}
        result["normalized_rank_matches"] = sum(inferred_ranks[b] == r for b, r in normalized.items())
        result["observed_names"] = len(normalized)
        result["rank_identification"] = oracle["projection"]["ranks"]["state"]
        if answer["arm"] == "shared" and result["rank_identification"].startswith("unique"):
            assert inferred_ranks == normalized
        if answer["arm"] == "edited":
            result["edit"] = answer["edit"]
            result["first_rank_witness_changes"] = sorted(b for b in inferred_ranks if inferred_ranks[b] != normalized[b])
    return result


def summarize(rows, audit):
    out = {}
    for arm in ("shared", "edited", "mixed"):
        group = [r for r in rows if r["arm"] == arm]
        predictions = Counter()
        for row in group:
            predictions.update(row["predictions"])
        out[arm] = {
            "cases": len(group),
            "joined_witness": sum(bool(r["joined_sat_corrections"]) for r in group),
            "joined_potential": sum(bool(r["joined_sat_corrections"] or r["joined_unknown_corrections"])
                                    for r in group),
            "joint_unique_generating": sum(r["unique_generating_correction"] for r in group),
            "generating_chart_supported": sum(r["correct_chart_oracle"] == "SAT" for r in group),
            "separate_confirmed_per_window": sum(
                status == "SAT" for r in group for status in r["separate_generating_status"]),
            "separate_unknown_per_window": sum(
                status == "UNKNOWN" for r in group for status in r["separate_generating_status"]),
            "same_correction_separate_possible": sum(r["separate_possible_intersection_size"] > 0 for r in group),
            "separate_unique_generating": sum(r["separate_intersection"] == [r["chart_fault"]]
                                               and r["separate_possible_intersection_size"] == 1 for r in group),
            "rank_identification": dict(Counter(
                r["rank_identification"] for r in group if "rank_identification" in r
            )),
            "qualifying": sum(r["qualifies"] for r in group),
            "predictions": dict(predictions),
        }
    shared = out["shared"]
    mixed = out["mixed"]
    shared_rows = [r for r in rows if r["arm"] == "shared"]
    potential_shared = 0
    for row in shared_rows:
        if sum(c != row["chart_fault"] for c in row["joined_sat_corrections"]):
            continue
        oracle_might_work = (
            row["correct_chart_oracle"] == "UNKNOWN"
            or row["correct_chart_oracle"] == "SAT"
            and row["oracle_predictions"]["correct"] + row["oracle_cell_statuses"].get("UNKNOWN", 0) >= 8
            and not row["oracle_predictions"]["wrong"]
        )
        potential_shared += oracle_might_work
    if (shared["qualifying"] >= 12 and not shared["predictions"]["wrong"]
            and mixed["joined_potential"] <= 2 and not audit.get("unanimity_audit_unknown")):
        verdict = "TOOL"
    elif potential_shared < 12 or mixed["joined_witness"] > 2 or shared["predictions"]["wrong"]:
        verdict = "NOTHING"
    else:
        verdict = "UNCLEAR"
    out["verdict"] = verdict
    out["potential_shared_qualifying"] = potential_shared
    return out


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("seal_sha256")
    args = parser.parse_args()
    start = process_time()
    public, seal = load_sealed("main", args.seal_sha256)
    audit = read_json(RESULTS / "main_audit.json")
    assert audit["seal_sha256"] == args.seal_sha256
    omitted_path = GENERATED / "main_omitted.json"
    assert sha256(omitted_path.read_bytes().removesuffix(b"\n")).hexdigest() == public["commitment"]
    omitted = read_json(omitted_path)
    for answer in omitted["cases"].values():
        answer["ranks"] = {int(name): rank for name, rank in answer["ranks"].items()}
    assert public["packets"].keys() == omitted["cases"].keys() == seal["packets"].keys()
    runes = {}
    for language in BOOKS:
        runes[language], checksum = read_runes(language)
        assert checksum == omitted["books"][language]
    cases = []
    spans = defaultdict(list)
    planted_moves = 0
    for label, answer in omitted["cases"].items():
        packet = public["packets"][label]
        planted_moves += planted_replay(packet, answer, runes[answer["language"]])
        cases.append(summarize_packet(packet, seal["packets"][label], answer))
        if answer["arm"] == "shared":
            for excerpt in answer["windows"]:
                spans[answer["language"], excerpt["rune"]].append(excerpt["offset"])
    for starts in spans.values():
        assert all(right - left >= LENGTH for left, right in zip(sorted(starts), sorted(starts)[1:]))
    for language in BOOKS:
        for arm in ("shared", "mixed", "edited"):
            selected = [r for r in cases if r["language"] == language and r["arm"] == arm]
            assert len(selected) == 8 and sum(bool(r["chart_fault"]) for r in selected) == 4
    totals = summarize(cases, audit["full"])
    output = {"seal_sha256": args.seal_sha256, "public_sha256": digest(public),
              "omitted_sha256": public["commitment"], "planted_moves": planted_moves,
              "checker_cpu_seconds": seal["cpu_seconds"], "checker_counts": seal["counts"],
              "unique_separate_rows": seal["unique_separate_rows"],
              "reveal_cpu_seconds": process_time() - start,
              "totals": totals, "cases": cases}
    write_json(RESULTS / "main_receipt.json", output)
    print(totals)


if __name__ == "__main__":
    main()
