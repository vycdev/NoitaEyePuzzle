"""Audit the composed swaps independently and score all chart error locations."""

import argparse
from collections import Counter
from time import process_time

from audit import load_sealed
from followup_review import open_omitted, replay_plant
from reveal import verify_menu
from settings import ORDER, RESULTS, chart_rows, corrected_chart, digest, write_json
from verify import AuditLimit, rank_groups, replay_physical, verify_corner

AUDIT_CPU = 240


def verify_atlas(public, seal, deadline):
    checked = Counter()
    for tag, record in seal["packets"].items():
        packet = public["packets"][tag]
        windows = packet["windows"]
        used = sorted({glyph for window in windows for glyph in window["glyphs"]})
        observed = set()
        restrictions = {}
        assert packet["charts"].keys() == record["charts"].keys()
        for chart_id, indices in record["charts"].items():
            reported = packet["charts"][chart_id]
            verify_menu({"chart": reported, "windows": windows}, record)
            assert len(indices) == len(set(indices)) == len(record["menu"])
            for index, correction in zip(indices, record["menu"]):
                # Compose the whole coordinate permutation before restricting to observed glyphs.
                chart = corrected_chart(reported, correction)
                projection = tuple(chart[glyph] for glyph in used)
                assert restrictions.setdefault(index, projection) == projection
                checked["mapping_pairs"] += 1
                if index in observed:
                    continue
                observed.add(index)
                trial = record["restrictions"][index]
                if trial["status"] == "SAT":
                    replay_physical(chart, windows, trial["witness"])
                    checked["positive_witnesses"] += 1
                elif trial["status"] == "UNKNOWN":
                    checked["primary_unknown"] += 1
                elif process_time() >= deadline:
                    checked["independent_unknown"] += 1
                else:
                    rows = chart_rows(windows, chart)
                    groups, reason = rank_groups(rows, ORDER)
                    if reason is None:
                        assert trial["reason"] == "complete_search"
                        try:
                            verify_corner(rows, groups, ORDER, trial, min(deadline, process_time() + .2))
                        except AuditLimit:
                            checked["independent_unknown"] += 1
                        else:
                            checked["confirmed_exhaustion"] += 1
                    else:
                        assert reason == trial["reason"]
                        checked["structural_rejections"] += 1
        assert observed == set(range(len(record["restrictions"])))
        assert len(set(restrictions.values())) == len(restrictions)
    return dict(checked)


def classify(case, public, record, runes):
    dose = case["dose"]
    windows = public["windows"]
    assert {len(w["glyphs"]) - 1 for w in windows} == {dose}
    checked_moves = replay_plant({"chart": case["chart"], "windows": windows}, {**case, "fault": []}, runes)
    assert case["faults"].keys() == public["charts"].keys()
    visits = Counter(glyph for window in windows
                     for left, right in zip(window["glyphs"], window["glyphs"][1:]) for glyph in (left, right))
    counts = Counter()
    by_degree = {name: Counter() for name in ("identity", "1", "2", "3", "4+")}
    ambiguous_examples = []
    for chart_id, fault in case["faults"].items():
        reported = public["charts"][chart_id]
        assert case["chart"] == corrected_chart(reported, fault)
        index = record["menu"].index(fault)
        scores = [record["restrictions"][k]["status"] for k in record["charts"][chart_id]]
        assert scores[index] != "UNSAT"
        alternatives = [record["menu"][i] for i, status in enumerate(scores)
                        if status == "SAT" and i != index]
        bits = "identity" if not fault else str(visits[fault[0]]) if visits[fault[0]] <= 3 else "4+"
        if alternatives:
            outcome = "ambiguous"
            if len(ambiguous_examples) < 3:
                ambiguous_examples.append({"fault": fault, "competing_corrections": alternatives,
                                           "degree": bits})
        elif "UNKNOWN" in scores:
            outcome = "unknown"
        else:
            assert scores[index] == "SAT"
            outcome = "unique"
        counts[outcome] += 1
        by_degree[bits][outcome] += 1
    total = sum(counts.values())
    return {"language": case["language"], "case": case["case"], "dose": dose,
            "reported_faults": total, "unique": counts["unique"], "ambiguous": counts["ambiguous"],
            "unknown": counts["unknown"], "unique_fraction": counts["unique"] / total,
            "possible_unique_fraction": (counts["unique"] + counts["unknown"]) / total,
            "bins": {k: dict(v) for k, v in by_degree.items()}, "examples": ambiguous_examples,
            "planted_moves": checked_moves}


def summarize(cases, audit):
    totals = {}
    for dose in (28, 36):
        group = [c for c in cases if c["dose"] == dose]
        assert len(group) == 16
        by_degree = {name: Counter() for name in ("identity", "1", "2", "3", "4+")}
        for case in group:
            for label, bin_ in case["bins"].items():
                by_degree[label].update(bin_)
        totals[dose] = {
            k: sum(case[k] for case in group) for k in ("reported_faults", "unique", "ambiguous", "unknown")
        }
        totals[dose]["robust_plants"] = sum(c["unique_fraction"] >= .95 for c in group)
        totals[dose]["possible_robust_plants"] = sum(c["possible_unique_fraction"] >= .95 for c in group)
        totals[dose]["bins"] = {k: dict(v) for k, v in by_degree.items()}
    at36 = totals[36]
    if at36["robust_plants"] >= 12 and not audit.get("independent_unknown"):
        outcome = "MET"
    elif at36["possible_robust_plants"] < 12:
        outcome = "FAILED"
    else:
        outcome = "UNKNOWN"
    return {"by_dose": totals, "qualification": outcome}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("seal_sha256")
    args = parser.parse_args()
    start = process_time()
    public, seal = load_sealed("atlas", args.seal_sha256)
    audit = verify_atlas(public, seal, start + AUDIT_CPU - 10)
    audit_cpu = process_time() - start
    omitted, runes = open_omitted(public, "atlas")
    cases = [classify(answer, public["packets"][k], seal["packets"][k], runes[answer["language"]])
             for k, answer in omitted["cases"].items()]
    totals = summarize(cases, audit)
    output = {"seal_sha256": args.seal_sha256, "public_sha256": digest(public),
              "omitted_sha256": public["commitment"], "checker_cpu_seconds": seal["cpu_seconds"],
              "audit": audit, "audit_cpu_seconds": audit_cpu, "review_total_cpu_seconds": process_time() - start,
              "counts": seal["counts"], "totals": totals, "cases": cases}
    write_json(RESULTS / "atlas_receipt.json", output)
    print(totals)
    print(f"audit {audit} in {audit_cpu:.3f} CPU s")


if __name__ == "__main__":
    main()
