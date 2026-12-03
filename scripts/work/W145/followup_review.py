"""Audit and evaluate the frozen depth and closely related key experiments."""

import argparse
from collections import Counter, defaultdict
from hashlib import sha256
from time import process_time

from audit import load_sealed
from prepare import BOOKS, read_runes
from reveal import compare, planted_key, verify_menu
from settings import GENERATED, ORDER, RESULTS, corrected_chart, digest, read_json, write_json
from verify import physical_tables, sealed_audit


def replay_plant(packet, answer, runes):
    chart = answer["chart"]
    ranks = dict(answer["ranks"])
    assert sorted(chart) == list(range(ORDER)) and len(set(ranks.values())) == len(ranks)
    assert chart == corrected_chart(packet["chart"], answer["fault"])
    base = planted_key(answer["base_parameters"])
    other = tuple(answer.get("other_key", []))
    if other:
        assert sum(a != b for a, b in zip(base, other)) == answer["trade_size"]
    base_tables = physical_tables(chart, ranks, base)
    key_tables = physical_tables(chart, ranks, other) if other else None
    moves = 0
    for i, (window, source) in enumerate(zip(packet["windows"], answer["windows"])):
        start = source["offset"]
        letters = source["names"]
        excerpt = runes[source["rune"]][start:start + len(letters)]
        assert sha256(excerpt.encode()).hexdigest() == source["sha256"]
        assert [ranks[b] for b in letters] == source["ranks"]
        glyphs = source["glyphs"]
        assert len(glyphs) == len(letters) + 1 and len(letters) >= len(window["names"])
        assert glyphs[:len(window["glyphs"])] == window["glyphs"]
        assert letters[:len(window["names"])] == window["names"]
        forward, inverse = key_tables if i == 3 and answer.get("arm", "").endswith("mixed") else base_tables
        for s, b, t in zip(glyphs, letters, glyphs[1:]):
            assert forward[b][s] == t and inverse[b][t] == s and s != t
            moves += 1
    return moves


def packet_result(packet, record, answer):
    verify_menu(packet, record)
    dose = len(packet["windows"][0]["glyphs"]) - 1
    assert dose == answer["dose"]
    choice = record["menu"].index(answer["fault"])
    truth = [w["glyphs"][dose + 1:dose + 9] for w in answer["windows"]]
    result = {
        "language": answer["language"], "case": answer["case"], "dose": dose,
        "fault": answer["fault"], "menu_size": len(record["menu"]),
        "status_counts": dict(Counter(t["status"] for t in record["joined"])),
        "sat_corrections": [c for c, t in zip(record["menu"], record["joined"]) if t["status"] == "SAT"],
        "unknown_corrections": [c for c, t in zip(record["menu"], record["joined"]) if t["status"] == "UNKNOWN"],
        "generating_chart": record["joined"][choice]["status"],
        "predictions": compare(record["predictions"], truth),
    }
    result["unique_generating"] = result["sat_corrections"] == [answer["fault"]] and not result["unknown_corrections"]
    result["qualifies"] = (result["unique_generating"] and result["predictions"]["correct"] >= 8
                           and not result["predictions"]["wrong"])
    oracle_projection = record["joined"][choice].get("projection")
    if oracle_projection:
        result["rank_status"] = oracle_projection["ranks"]["state"]
        result["projection_status"] = dict(Counter(
            status for window in oracle_projection["cells"] for status, _ in window
        ))
    return result


def depth_summary(cases):
    totals = {}
    for dose in sorted({c["dose"] for c in cases}):
        rows = [c for c in cases if c["dose"] == dose]
        assert len(rows) == 16 and sum(bool(r["fault"]) for r in rows) == 8
        predictions = Counter()
        for row in rows:
            predictions.update(row["predictions"])
        totals[dose] = {
            "unique_generating": sum(r["unique_generating"] for r in rows),
            "qualified": sum(r["qualifies"] for r in rows),
            "correct_generating": sum(r["generating_chart"] == "SAT" for r in rows),
            "chart_caps": sum(len(r["unknown_corrections"]) for r in rows),
            "cell_caps": sum(r.get("projection_status", {}).get("UNKNOWN", 0) for r in rows),
            "chart_candidates": sum(r["menu_size"] for r in rows),
            "rank_status": dict(Counter(r["rank_status"] for r in rows if "rank_status" in r)),
            "predictions": dict(predictions),
        }
    designated = (totals[36]["qualified"] >= 12 and totals[36]["qualified"] - totals[28]["qualified"] >= 3
                  and not totals[36]["predictions"]["wrong"] and not totals[28]["predictions"]["wrong"])
    return {"by_dose": totals, "designated_comparison_met": designated}


def open_omitted(public, cohort):
    path = GENERATED / f"{cohort}_omitted.json"
    assert sha256(path.read_bytes().removesuffix(b"\n")).hexdigest() == public["commitment"]
    answered = read_json(path)
    assert answered["cases"].keys() == public["packets"].keys()
    runes = {}
    for language in BOOKS:
        runes[language], checksum = read_runes(language)
        assert checksum == answered["books"][language]
    return answered, runes


def review_depth(public, seal):
    answered, runes = open_omitted(public, "depth")
    cases, source_sets = [], defaultdict(set)
    moves = 0
    for label, answer in answered["cases"].items():
        packet = public["packets"][label]
        moves += replay_plant(packet, answer, runes[answer["language"]])
        cases.append(packet_result(packet, seal["packets"][label], answer))
        for source in answer["windows"]:
            begin = source["offset"]
            source_sets[answer["language"], source["rune"]].add((begin, begin + len(source["names"])))
    assert sum(map(len, source_sets.values())) == 64
    for spans in source_sets.values():
        assert all(left[1] <= right[0] for left, right in zip(sorted(spans), sorted(spans)[1:]))
    return {"totals": depth_summary(cases), "cases": cases, "plant_moves_replayed": moves}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("seal_sha256")
    args = parser.parse_args()
    start = process_time()
    public, seal = load_sealed("depth", args.seal_sha256)
    audit = sealed_audit(public, seal, start + 95)
    audit_cpu = process_time() - start
    detail = review_depth(public, seal)
    result = {"seal_sha256": args.seal_sha256, "public_sha256": digest(public),
              "omitted_sha256": public["commitment"], "checker_cpu_seconds": seal["cpu_seconds"],
              "audit": audit, "audit_cpu_seconds": audit_cpu, "review_cpu_seconds": process_time() - start,
              **detail}
    write_json(RESULTS / "depth_receipt.json", result)
    print(result["totals"])
    print(f"audit {audit} in {audit_cpu:.3f} CPU s")


if __name__ == "__main__":
    main()
