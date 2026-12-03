"""Audit closely related keys and measure shared-key predictions under mixed schedules."""

import argparse
from collections import Counter, defaultdict
from time import process_time

from audit import load_sealed
from followup_review import open_omitted, packet_result, replay_plant
from reveal import planted_key
from screen import JOIN_LIMITS, decision
from settings import DISCLOSE, ORDER, RESULTS, chart_rows, digest, write_json
from verify import physical_tables, rank_groups, replay_physical, sealed_audit, verify_corner


def trail(reset, names, forward, reverse):
    glyphs = [reset]
    for name in names:
        glyph = forward[name][glyphs[-1]]
        assert reverse[name][glyph] == glyphs[-1]
        glyphs.append(glyph)
    return glyphs


def first_change(a, b):
    return next((i for i in range(len(a)) if a[i] != b[i]), None)


def no_double(glyphs):
    return all(s != t for s, t in zip(glyphs, glyphs[1:]))


def verify_pair(arms, packets, predictions):
    metadata = arms["early_shared"][1]
    chart = metadata["chart"]
    ranks = dict(metadata["ranks"])
    base = planted_key(metadata["base_parameters"])
    alternate = tuple(metadata["other_key"])
    base_tables = physical_tables(chart, ranks, base)
    other_tables = physical_tables(chart, ranks, alternate)
    letters = metadata["windows"][-1]["names"]
    groups = Counter()
    for initial in range(ORDER):
        normal = trail(initial, letters, *base_tables)
        mixed = trail(initial, letters, *other_tables)
        if no_double(normal) and no_double(mixed):
            at = first_change(normal, mixed)
            groups["same" if at is None else "early" if at <= DISCLOSE else "late"] += 1
    assert {k: groups[k] for k in ("same", "early", "late")} == metadata["eligible_resets"]
    for phase in ("early", "late"):
        common_id, shared = arms[f"{phase}_shared"]
        mixed_id, mixed = arms[f"{phase}_mixed"]
        assert shared["windows"][:3] == mixed["windows"][:3]
        normal_path = shared["windows"][-1]["glyphs"]
        mixed_path = mixed["windows"][-1]["glyphs"]
        assert normal_path[0] == mixed_path[0]
        if phase == "late":
            assert packets[common_id] == packets[mixed_id]
            assert predictions[common_id] == predictions[mixed_id]
        else:
            assert packets[common_id] != packets[mixed_id]
        assert first_change(normal_path, mixed_path) == shared["first_divergence"] == mixed["first_divergence"]
    return groups


def diagnose_mixed(answer, packet, record, deadline):
    chart = answer["chart"]
    ranks = dict(answer["ranks"])
    base = planted_key(answer["base_parameters"])
    alternate = tuple(answer["other_key"])
    rows = chart_rows(packet["windows"], chart)
    fails = {}
    for family, key in (("base", base), ("near", alternate)):
        fails[family] = sum(t != (s + key[(ranks[b] - s) % ORDER]) % ORDER for s, b, t in rows)
    corrected = record["joined"][record["menu"].index(answer["fault"])]
    result = {"generating_key_mismatches_on_joined_prefix": fails}
    if corrected["status"] == "SAT":
        witness_ranks = dict(corrected["witness"]["ranks"])
        gauge = ranks[min(witness_ranks)]
        result["witness_matches_observed_true_ranks"] = all(
            rank == (ranks[name] - gauge) % ORDER for name, rank in witness_ranks.items()
        )
        result["witness_key_sha256"] = digest(corrected["witness"]["key"])
        result["third_joined_key_required_at_true_ranks"] = all(fails.values()) and result[
            "witness_matches_observed_true_ranks"
        ]

    full_windows = [{"glyphs": w["glyphs"], "names": w["names"]} for w in answer["windows"]]
    full_rows = chart_rows(full_windows, chart)
    full_status = decision(full_rows, ORDER, deadline, JOIN_LIMITS)
    if full_status["status"] == "SAT":
        replay_physical(chart, full_windows, full_status["witness"])
    if full_status["status"] == "UNSAT":
        groups, reason = rank_groups(full_rows, ORDER)
        if full_status["reason"] == "complete_search":
            verify_corner(full_rows, groups, ORDER, full_status, deadline)
        else:
            assert reason == full_status["reason"]
    result["full_mixed_true_chart"] = full_status
    return result


def summarize(rows, missing):
    summary = {}
    for arm in ("early_shared", "early_mixed", "late_shared", "late_mixed"):
        group = [r for r in rows if r["arm"] == arm]
        predictions = Counter()
        for row in group:
            predictions.update(row["predictions"])
        totals = {
            "cases": len(group),
            "joined_sat": sum(bool(r["sat_corrections"]) for r in group),
            "joined_potential": sum(bool(r["sat_corrections"] or r["unknown_corrections"]) for r in group),
            "generating_chart_supported": sum(r["generating_chart"] == "SAT" for r in group),
            "unique_generating": sum(r["unique_generating"] for r in group),
            "qualified": sum(r["qualifies"] for r in group),
            "predictions": dict(predictions),
            "cases_with_wrong_calls": sum(bool(r["predictions"]["wrong"]) for r in group),
        }
        if arm.endswith("mixed"):
            totals["full_mixed_true_chart"] = dict(Counter(r["full_mixed_true_chart"]["status"] for r in group))
            totals["third_keys_at_true_ranks"] = sum(r.get("third_joined_key_required_at_true_ranks", False)
                                                    for r in group)
        summary[arm] = totals
    early = summary["early_mixed"]
    if early["joined_sat"] > 2:
        early_specificity = "FAILED"
    elif early["joined_potential"] + len(missing) <= 2:
        early_specificity = "MET"
    else:
        early_specificity = "UNKNOWN"
    summary["early_specificity"] = early_specificity
    summary["late_indistinguishability_witnessed"] = bool(summary["late_mixed"]["cases_with_wrong_calls"])
    return summary


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("seal_sha256")
    args = parser.parse_args()
    start = process_time()
    public, seal = load_sealed("close", args.seal_sha256)
    audit = sealed_audit(public, seal, start + 35)
    audit_cpu = process_time() - start
    omitted, runes = open_omitted(public, "close")
    grouped = defaultdict(dict)
    cases = []
    moves = 0
    for label, answer in omitted["cases"].items():
        packet = public["packets"][label]
        record = seal["packets"][label]
        arm = answer["arm"]
        grouped[answer["language"], answer["case"]][arm] = label, answer
        moves += replay_plant(packet, answer, runes[answer["language"]])
        result = packet_result(packet, record, answer)
        result.update(arm=arm, first_divergence=answer["first_divergence"], trade_size=answer["trade_size"])
        if arm.endswith("mixed"):
            result.update(diagnose_mixed(answer, packet, record, start + 60))
        cases.append(result)
    opportunities = []
    for (language, case), arms in sorted(grouped.items()):
        groups = verify_pair(arms, public["packets"], {k: r["predictions"] for k, r in seal["packets"].items()})
        opportunities.append({"language": language, "case": case, **groups})
    summary = summarize(cases, omitted["missing"])
    output = {"seal_sha256": args.seal_sha256, "public_sha256": digest(public),
              "omitted_sha256": public["commitment"], "checker_cpu_seconds": seal["cpu_seconds"],
              "audit": audit, "audit_cpu_seconds": audit_cpu, "review_cpu_seconds": process_time() - start,
              "moves_replayed": moves, "menu": seal["counts"], "missing": omitted["missing"],
              "totals": summary, "eligibility": opportunities, "cases": cases}
    write_json(RESULTS / "close_receipt.json", output)
    print(summary)
    print(f"audit {audit} in {audit_cpu:.3f} CPU s")


if __name__ == "__main__":
    main()
