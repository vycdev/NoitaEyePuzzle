"""Run the paired CPU-budget ladder on the four compact-rule practice cells."""
from collections import Counter
from itertools import product
from math import log10
from statistics import linear_regression, median

import ts1816_run as run
from ts1816_run import CAPS, LANGUAGES, OUT, WORK, data, elapsed, ordinary, record, rt, stage


def cases():
    return [(lang, group, i) for lang in LANGUAGES
            for group, count in (("W4", 4), ("other", 1), ("true", 2))
            for i in range(count)]


def packet(rule, lang, group, i):
    label = f"trackscale1816/ladder/{rule}/{group}"
    if group == "true":
        cipher, sites, _, _, meta = data.plant(rule, label, lang, i)
    else:
        pair, meta = data.controls(label, lang, i)
        cipher, sites = pair["W4" if group == "W4" else "advance"], None
    return cipher, sites, meta


def summary(rows):
    depths = [r["farthest_nodes"] for r in rows]
    capped_depths = [r["farthest_nodes"] for r in rows if r["verdict"] == "CAPPED"]
    verdicts = Counter(r["verdict"] for r in rows)
    return dict(count=len(rows), median_depth=median(depths) if depths else None,
                depth_range=[min(depths), max(depths)] if depths else None,
                capped_median_depth=median(capped_depths) if capped_depths else None,
                verdicts=verdicts, cpu_seconds=round(sum(r["cpu_seconds"] for r in rows), 6))


def cell_summary(rows):
    cells = {}
    for lang, group in product(LANGUAGES, ("controls", "true")):
        key = f"{lang}/{group}"
        cells[key] = summary([r for r in rows if r["lang"] == lang and
                              (r["group"] == "true") == (group == "true")])
    complete = len(rows) == len(cases()) and not any(r["awake_capped"] for r in rows)
    powered = complete and all(
        cells[f"{lang}/controls"]["verdicts"].get("INFEASIBLE", 0) >= 4 and
        cells[f"{lang}/true"]["verdicts"].get("FEASIBLE", 0) >= 1 for lang in LANGUAGES)
    return dict(total=summary(rows), cells=cells, complete=complete, passed_bar=powered)


def promotion(current, reference):
    if not current["complete"]:
        return False
    total = current["total"]
    if any(total["verdicts"].get(v, 0) for v in ("INFEASIBLE", "FEASIBLE")):
        return True
    depth = total["median_depth"]
    return depth > reference and 10 * depth >= 11 * reference


def log_fits(rungs, rules):
    output = {}
    for rule in rules:
        points = [(rung["cap"], rung["rules"][rule]["total"]["median_depth"])
                  for rung in rungs if rule in rung["rules"] and rung["rules"][rule]["complete"]]
        if len(points) < 2:
            continue
        x, y = zip(*points, strict=True)
        fit = linear_regression(list(map(log10, x)), y)
        predictions = [fit.intercept + fit.slope * log10(b) for b in x]
        sum_residuals = sum((a - b) ** 2 for a, b in zip(y, predictions, strict=True))
        sum_squares = sum((a - sum(y)/len(y)) ** 2 for a in y)
        output[rule] = dict(points=list(points), slope_reads_per_decade=round(fit.slope, 4),
                            intercept=round(fit.intercept, 4),
                            r_squared=round(1 - sum_residuals / sum_squares, 4) if sum_squares else None)
    return output


def main():
    oracle = rt.read(OUT / "STAGE1.json")
    assert oracle["status"] == "COMPLETE" and oracle["oracle_gate"]
    limit = stage(2, 4800)
    cpu_start = run.used_cpu()
    rules = rt.read(OUT / "ORACLE_FREEZE.json")["rules"]
    for entry in rt.read(OUT / "PINS.json")["tracker"]:
        rt.verify(entry)
    for entry in rt.read(OUT / "PINS.json")["supplements"]:
        rt.verify(entry)
    rt.verify(rt.read(OUT / "STAGE0.json")["binary"])
    record("LADDER_FREEZE", "FROZEN_BEFORE_DRAW", caps=list(CAPS), rules=rules, tier="B",
           seed_namespace="EXACTTRACK1814/trackscale1816/ladder",
           packet_pairing="Reuse each exact rule/language/group/index packet across all rungs.",
           other_rule="pure advance, the step 1814 comparator",
           labels_per_language=dict(W4=4, other=1, true=2),
           reference_for_first_promotion="Zero assigned reads before the first capped decision.",
           promotion_rule="A full rule cell advances for any rejection or exact completion, or a median-depth increase of at least 10% over its previous complete rung.",
           cap_600_rule_limit=2, cap_600_priority="Frozen rule order among promoted rules.",
           schedule="Ascending budget, then frozen rule order, then EN and FI in W4/other/true order. Start a decision only with its full nominal budget left in awake time. Preserve partial cells, which earn no power or promotion. Stop at first completed rung with passing power or when no rules promote.",
           pass_bar="Each language needs >=4/5 rejected controls and >=1/2 exactly re-encrypting plants.",
           ladder_runner=rt.pin(run.ROOT / "scripts/ts1816_ladder.py"))
    active, previous_depth = rules.copy(), dict.fromkeys(rules, 0)
    packet_hashes, all_rows, rungs = {}, [], []
    status, passing = "COMPLETE_NO_POWER", []
    for cap in CAPS:
        if not active:
            break
        if cap == 600:
            active = active[:2]
        if elapsed() >= limit:
            status = "TIME_LIMIT_NO_POWER"
            break
        record(f"RUNG_{cap}_START", "RUNNING", cap=cap, rules=active,
               stage_deadline_awake_seconds=limit)
        rung = dict(cap=cap, eligible=active.copy(), rules={}, unstarted=[])
        rungs.append(rung)
        promoted = []
        for rule in active:
            rows = []
            for lang, group, i in cases():
                if limit - elapsed() < cap + 1:
                    status = "TIME_LIMIT_NO_POWER"
                    break
                run.tick(limit)
                cipher, sites, meta = packet(rule, lang, group, i)
                digest = data.digest_packet(cipher)
                identity = rule, lang, group, i
                assert packet_hashes.setdefault(identity, digest) == digest
                if limit - elapsed() < cap + .1:
                    status = "TIME_LIMIT_NO_POWER"
                    break
                row = ordinary(cipher, rule, cap, limit, sites)
                assert group != "true" or row["verdict"] != "INFEASIBLE", (identity, row)
                awake_capped = row["verdict"] == "CAPPED" and elapsed() >= limit
                rows.append(dict(rule=rule, lang=lang, group=group, index=i, cap=cap,
                                 cipher_sha256=digest, awake_capped=awake_capped, **meta, **row))
                all_rows.append(rows[-1])
                rt.write(WORK / "ladder_progress.json", dict(rungs=rungs, rows=all_rows))
            if rows:
                cell = cell_summary(rows)
                rung["rules"][rule] = cell
                if cell["passed_bar"]:
                    passing.append(rule)
                if promotion(cell, previous_depth[rule]):
                    promoted.append(rule)
                    previous_depth[rule] = cell["total"]["median_depth"]
                print(f"{cap}s {rule}: {cell['total']}", flush=True)
            else:
                rung["unstarted"].append(rule)
        rung["promoted"] = promoted
        rung["pooled"] = summary([r for r in all_rows if r["cap"] == cap])
        complete = all(r in rung["rules"] and rung["rules"][r]["complete"] for r in active)
        if not complete:
            status = "TIME_LIMIT_NO_POWER"
        record(f"RUNG_{cap}", "COMPLETE" if complete else "TIME_LIMIT", **rung)
        if passing:
            status = "POWER_BAR_PASSED"
            break
        if status == "TIME_LIMIT_NO_POWER":
            break
        active = promoted
    record("STAGE2", status, rungs=rungs, rows=all_rows, log_budget_fits=log_fits(rungs, rules),
           passing_rules=passing, passing_budget=rungs[-1]["cap"] if passing else None,
           cpu_seconds=round(run.used_cpu() - cpu_start, 6))


if __name__ == "__main__":
    main()
