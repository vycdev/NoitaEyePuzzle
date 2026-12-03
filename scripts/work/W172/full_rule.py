"""Fresh two-mask power and holdout-origin controls on the frozen W172 geometry."""

from collections import Counter
from hashlib import sha256
import json
from math import sqrt
from pathlib import Path
import random
from runpy import run_path
from time import perf_counter

from edge_plants import ALIASES, LABELS, LENGTHS, CAP, coverage, generate, geometry, non_double, one_edit, positions
from experiment import overlay
from observable17 import build
from primary import digest, rows, utc, write, write_row
from replay_edges import check_plant, masks_from_physical_indices


ROOT = Path(__file__).resolve().parents[3]
HERE = Path(__file__).resolve().parent
OUT = ROOT / "results/work/W172"
BULK = ROOT / "generated/work_W172"
SEED = "W172|fullrule|"
LAYOUTS = 96
SCORING_LIMIT = 1800
ALTERNATIVES = {
    "clock17_weak": (17, .50, (0,) * 9),
    "clock34_weak": (34, .50, (0,) * 9),
    "clock17_E4_only": (17, .70, (0,) * 7 + (1, 1)),
    "clock34_E4_only": (34, .70, (0,) * 7 + (1, 1)),
}
ALIGNED = {17: "clock17_copies", 34: "clock34_copies"}
ARMS = {
    "neither": None, "copy_only": None,
    **{arm: period for period, arm in ALIGNED.items()},
    **{arm: spec[0] for arm, spec in ALTERNATIVES.items()},
}


def build_with_origins(period, mass, rng, origins):
    labels = rng.sample(range(LABELS), LABELS)
    charts = {p: [tuple(labels[j // p] for j in range(q * LABELS, (q + 1) * LABELS))
                  for q in range(p)] for p in (17, 34)}
    packet = []
    for length, origin in zip(LENGTHS, origins):
        body = []
        for t in range(length):
            while True:
                preferred = rng.random() < mass
                refined = rng.random() < .60
                chart = 34 if refined and period == 34 else 17
                in_phase = rng.choice(charts[chart][(t + origin) % chart])
                background = rng.randrange(LABELS)
                chosen = in_phase if preferred else background
                if not body or body[-1] != chosen:
                    body.append(chosen)
                    break
        packet.append(tuple(body))
    return tuple(packet)


def validate_carrier():
    total = 0
    for i in range(16):
        for period in (17, 34):
            for mass in (.50, .70):
                for shift in (0, 1):
                    seed = f"{SEED}builder-replay|{i}|{period}|{mass}|{shift}"
                    origins = (0,) * 6 + (shift,) * 3
                    assert build_with_origins(period, mass, random.Random(seed), origins) == (
                        build(period, mass, random.Random(seed), shifted=bool(shift)))
                    total += 1
    return total


def more_arms(alias, index, donor, edit):
    packet_group = {}
    attempts = {}
    seed = f"{SEED}{alias}|{index}|clock"
    for arm, (period, mass, origins) in ALTERNATIVES.items():
        rng = random.Random(seed)
        for attempt in range(1, CAP + 1):
            carrier = build_with_origins(period, mass, rng, origins)
            combined = overlay(carrier, (donor,))
            patched = one_edit(combined, donor.registration.receiver, *edit)
            if all(map(non_double, patched)):
                packet_group[arm], attempts[arm] = patched, attempt
                break
        else:
            raise TimeoutError(f"Adjacent-equality cap for {alias}/{index}/{arm}")
    return packet_group, attempts


def full_decision(tests):
    if any("unknown" in row for row in tests.values()):
        return "UNKNOWN"
    call = tests["8"]["call"]
    if call is None or call != tests["4"]["call"]:
        return None
    for region in ("early", "late"):
        same_equal, same_total, overall_equal, overall_total = tests["8"]["regional_counts"][region][str(call)]
        if not same_total or not overall_total:
            return "UNKNOWN"
        if same_equal * overall_total <= overall_equal * same_total:
            return None
    return call


def wilson(successful, count):
    if not count:
        return None
    p = successful / count
    z = 1.959963984540054
    scale = 1 + z * z / count
    center = p + z * z / (2 * count)
    radius = z * sqrt(p * (1 - p) / count + z * z / (4 * count * count))
    return ((center - radius) / scale, (center + radius) / scale)


def summarize(joined):
    report = {}
    for alias in ALIASES:
        results = {arm: {row["index"]: row["tests"] for row in joined
                         if row["alias"] == alias and row["arm"] == arm}
                   for arm in ARMS}
        summary = {}
        decisions = {arm: {index: full_decision(row) for index, row in group.items()}
                     for arm, group in results.items()}
        for arm, group in results.items():
            available = decisions[arm]
            true_period = ARMS[arm]
            outcome = Counter(available.values())
            score8 = Counter(case["8"]["call"] if "unknown" not in case["8"] else "UNKNOWN"
                             for case in group.values())
            completed = len(group) - outcome["UNKNOWN"]
            successes = (outcome[17] + outcome[34]) if true_period is None else outcome[true_period]
            summary[arm] = {"completed": completed, "full_success_or_false_flags": successes,
                            "four_outcomes_8": [score8[value] for value in (17, 34, None, "UNKNOWN")],
                            "four_outcomes_full": [outcome[value] for value in (17, 34, None, "UNKNOWN")],
                            "descriptive_wilson_95": wilson(successes, completed)}
        specificity = all(summary[arm]["completed"] == LAYOUTS and summary[arm]["full_success_or_false_flags"] <= 6
                          for arm in ("copy_only", "neither"))
        contrasts = {}
        for period in (17, 34):
            aligned = decisions[ALIGNED[period]]
            alternate = decisions[f"clock{period}_E4_only"]
            common = sorted(aligned.keys() & alternate.keys())
            a_only = sum(aligned[i] == period and alternate[i] != period for i in common)
            b_only = sum(aligned[i] != period and alternate[i] == period for i in common)
            score_aligned = summary[ALIGNED[period]]["full_success_or_false_flags"]
            score_shifted = summary[f"clock{period}_E4_only"]["full_success_or_false_flags"]
            complete = all(summary[arm]["completed"] == LAYOUTS
                           for arm in (ALIGNED[period], f"clock{period}_E4_only"))
            contrasts[period] = {
                "aligned_only_correct": a_only, "shifted_only_correct": b_only, "paired_layouts": len(common),
                "indistinguishable_by_rule": complete and min(score_aligned, score_shifted) >= 72
                and abs(a_only - b_only) * 10 <= LAYOUTS,
            }
        report[alias] = {"arms": summary, "false_flag_allowance_met": specificity, "paired_origin_contrasts": contrasts,
                         "sensitive": {arm: specificity and summary[arm]["completed"] == LAYOUTS
                                       and summary[arm]["full_success_or_false_flags"] >= 72
                                       for arm in ("clock17_copies", "clock34_copies", "clock17_weak", "clock34_weak")}}
    return report


def main():
    start, clock = utc(), perf_counter()
    prefrozen = run_path(str(HERE / "run.py"))
    primary = json.loads((OUT / "synthetic.json").read_text())
    assert digest(prefrozen["native_null"].LIBRARY) == primary["compiler"]["library_sha256"]
    protocol = (ROOT / "notes/work/WORK_W172.md").read_text().split("### Follow-up C", 1)[1].split("\n#", 1)[0].strip()
    write(OUT / "full_rule_freeze.json", {"utc": start, "protocol_sha256": sha256(protocol.encode()).hexdigest(),
                                        "primary_freeze_sha256": digest(OUT / "freeze.json"),
                                        "script_sha256": digest(Path(__file__)), "seed": SEED})
    checked = validate_carrier()
    base, edges, masks = geometry()
    masks_from_physical_indices(base, masks)
    keys, support = generate(base, edges, stage=SEED, count=LAYOUTS)
    keys.sort(key=lambda result: (result[1], result[0]))
    packet_path = BULK / "full_rule_packets.jsonl"
    truth_path = BULK / "full_rule_truth.jsonl"
    with packet_path.open("x") as packets_out, truth_path.open("x") as truth_out:
        for alias, index, layout, donor, primary_packets, attempts, edit in keys:
            added, other_attempts = more_arms(alias, index, donor, edit)
            packets = {**primary_packets, **added}
            retries = {**attempts, **other_attempts}
            full_coverage = coverage(layout, masks, edit)
            check_plant(layout, donor, edit, packets, masks, full_coverage, alias, positions(base))
            order = list(ARMS)
            random.Random(f"{SEED}{alias}|{index}|order").shuffle(order)
            batch, truth = [], []
            for arm in order:
                case = sha256(f"{SEED}{alias}|{index}|{arm}".encode()).hexdigest()[:20]
                batch.append({"case": case, "packet": packets[arm]})
                truth.append({"case": case, "alias": alias, "index": index, "arm": arm, "attempts": retries[arm]})
            write_row(packets_out, batch)
            write_row(truth_out, truth)
    predictions_path = BULK / "full_rule_predictions.jsonl"
    integer_path = BULK / "full_rule_integer_references.jsonl"
    symbols = {width: prefrozen["Compare"](cells) for width, cells in masks.items()}
    completed = 0
    scoring_start = perf_counter()
    with predictions_path.open("x") as out, integer_path.open("x") as integer_refs:
        for batch in rows(packet_path):
            if perf_counter() - scoring_start >= SCORING_LIMIT:
                break
            for entry in batch:
                identity = entry["case"]
                outcomes = {width: comparison.score_packet(entry["packet"], f"{SEED}{identity}|guard{width}",
                                                           integer_refs, check_margins=False)
                            for width, comparison in symbols.items()}
                write_row(out, {"case": identity, "tests": outcomes})
            completed += 1
            if completed % 16 == 0:
                print(f"Completed {completed}/{len(keys)} matched full-rule layouts", flush=True)
    bulk = {path.name: {"sha256": digest(path), "bytes": path.stat().st_size}
            for path in (packet_path, truth_path, predictions_path, integer_path)}
    write(OUT / "full_rule_seal.json", {"utc": utc(), "layouts_completed": completed, "bulk": bulk})
    truth = {row["case"]: row for batch in rows(truth_path) for row in batch}
    joined = [dict(row, **truth[row["case"]]) for row in rows(predictions_path)]
    assert len(joined) == completed * len(ARMS) and digest(predictions_path) == bulk[predictions_path.name]["sha256"]
    report = summarize(joined)
    write(OUT / "full_rule.json", {"utc_start": start, "utc_end": utc(), "seconds": perf_counter() - clock,
                                 "scoring_seconds": perf_counter() - scoring_start, "carrier_replays": checked,
                                 "layouts_per_alias": LAYOUTS, "completed_layouts": completed, "support": support,
                                 "summary": report, "bulk": bulk})
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
