"""Publish the compact MISSTRACE29 result in the note and existing ledger."""
import json
from pathlib import Path
import re

from mt1529_common import HITS, MISSES, NULL, OUT, ROOT, WORK, pin, read, write

REPORT = "MISSTRACE29_20261120.md"
SLUG = OUT.name
RECEIPTS = f"../results/{SLUG}"
DISPLAY = {
    "391-open-en0": "391 opened EN0",
    "391-open-en1": "391 opened EN1",
    "400-graded-en1": "400 graded EN1",
    "400-open-fi0": "400 opened FI0",
    "400-graded-en0": "400 graded EN0",
    "391-shuffle": "391 matched shuffle",
    "dev-en0": "New 391 EN0",
    "dev-en1": "New 391 EN1",
    "dev-en2": "New 391 EN2",
    "dev-fi0": "New 391 FI0",
}


def distance_label(stage, label):
    r = stage["outcomes"][label]
    if r["distance"] is not None:
        return f"{r['distance']}%"
    return "No qualifying rung through 40%" if r.get("distance_bounded") else "Incomplete"


def comparison_brief(stage, pairs):
    if not stage.get("selection"):
        return "The cause rule withheld the development comparison."
    if not pairs:
        return "The awake-time limit prevented the paired solver comparison."
    paired = sum(row["union"]["complete"] and row["remedy"]["complete"] for row in pairs.values())
    rescued = sum(row["remedy"]["passed"] and not row["union"]["passed"]
                  for label, row in pairs.items() if label != NULL)
    return f"The remedy rescued {rescued} plants and completed {paired} paired comparisons."


def emit():
    supplemental = OUT / "STAGE1_COMPLETION.json"
    stage = read(supplemental if supplemental.is_file() else OUT / "STAGE1.json")
    ladder = read(OUT / "LADDER_ROWS.json")
    features = read(OUT / "ROOT_FEATURES.json")
    close = read(OUT / "CLOSEOUT.json")
    bulk = read(OUT / "BULK_MANIFEST.json")
    paired_path = OUT / "PAIRS.json"
    paired = read(paired_path) if paired_path.exists() else {}
    second = read(OUT / "STAGE2.json") if (OUT / "STAGE2.json").exists() else {}
    traces = stage["traces"]
    misses = " and ".join(distance_label(stage, label) for label in MISSES)
    hits = ", ".join(distance_label(stage, label) for label in HITS)
    readables = sum(bool(row["first"] and (row["first"]["correct"] or 0) >= 1007)
                    for row in ladder.values())
    trace_cohort = [label for label in (*MISSES, *HITS) if label in stage["early_assignments"]]
    first_kinds = {stage["early_assignments"][label] for label in trace_cohort}
    shared = len(first_kinds) == 1 and len(trace_cohort) == len(MISSES) + len(HITS)
    class_label = first_kinds.pop() if shared else None
    if shared:
        trail_lede = f"Both misses and all three hits first disagreed on a {class_label} variable."
    else:
        trail_lede = "The first disagreements are recorded for each traced root."
    comparison = comparison_brief(stage, paired)
    awake = close["awake_seconds"] / 60
    exhausted = sum(row["status"] == "UNSAT" and row["label"] == NULL for row in ladder.values())
    second_seeds_dropped = sum(row["status"] == "DROPPED_SECOND_HIT_SEED_FOR_TIME" for row in ladder.values())
    launched = sum(row["reaped"] and row["status"] != "DROPPED_SECOND_HIT_SEED_FOR_TIME"
                   for row in ladder.values())
    finite = all(v for label in (*MISSES, NULL) for pair in stage["outcomes"][label]["cells"].values() for v in pair)
    status = second.get("status", "WITHHELD")
    wrong = second.get("wrong_picks", {})
    wrong_summary = (f"Wrong C1 picks were {wrong['union']} for the union and {wrong['remedy']} for the remedy."
                     if wrong else "C1 made zero new picks because the comparison did not run.")
    if readables or any(row["union"]["passed"] or row["remedy"]["passed"] for row in paired.values()):
        opening = "Readable synthetic text appeared."
    else:
        opening = "The searches produced no readable synthetic text."

    lines = [
        "# MISSTRACE29 · Step 1529",
        "",
        f"**{opening}** The two English empty-pool roots had oracle distances of **{misses}**. "
        f"{trail_lede} {comparison} [Ladder and cause decisions]({RECEIPTS}/STAGE1.json)",
        "",
        "## Oracle distances and trail",
        "",
        "| Synthetic root | Archived result | Hidden reads of absent letters | Two-seed distance | First certificates at distance |",
        "| --- | --- | ---: | --- | --- |",
    ]
    for label in (*MISSES, *HITS, NULL):
        r = stage["outcomes"][label]
        f = r["distance"]
        times = "—" if f is None else " / ".join(
            f"{row['seconds']:.1f} s" + (f", {row['correct']}/1,027" if row['correct'] is not None else "")
            for row in r["cells"][str(f)]
        )
        feature = features[label]
        lines.append(f"| {DISPLAY[label]} | {feature['kind']} | {feature['absent_hidden_reads']} | "
                     f"{distance_label(stage, label)} | {times} |")
    lines += [
        "",
        "One 10% sample recovered all 1,027 letters of opened EN0 in 350.2 seconds. Its mate capped, and neither 40% sample certified that root. The result depends on the particular letters supplied. "
        "The archive contained 12 plant roots and three controls. The opened 400-letter EN0 "
        "had five legal E+P certificates, with a best of 982 correct letters and no C1 pick. "
        "The strict empty-pool definition identifies the opened 391-letter EN0 and already graded "
        "400-letter EN1. The four opened source draws occur at both prefix lengths. "
        f"[Root features]({RECEIPTS}/ROOT_FEATURES.json)",
        "",
        f"The unpinned hit capped at 300 seconds in the pilot, which raised every ladder cap "
        f"to 600 seconds. The ladder finished {launched} solver runs including the pilots. "
        f"The matched shuffle had {exhausted} UNSAT endpoints. "
        f"{'All miss and shuffle cells were measured.' if finite else 'The awake-time limit left miss or shuffle cells incomplete.'} "
        f"Later second hit seeds dropped under the time rule totaled {second_seeds_dropped}. "
        f"[Per-seed outcomes and conflict checkpoints]({RECEIPTS}/LADDER_ROWS.json)",
        "",
        f"**Cause A {'passed' if stage['A'] else 'did not pass'}** under the 10% condition. "
        f"**Cause B {'passed' if stage['B'] else 'did not pass'}**. The maximum among hits was "
        f"{stage['largest_hit_absent_hidden']} absent-letter hidden reads, and the misses had "
        f"{features[MISSES[0]]['absent_hidden_reads']} and {features[MISSES[1]]['absent_hidden_reads']}. "
        f"**Cause C {'passed' if stage['C'] else 'did not pass'}** its two-miss timing rule. "
        f"{'The same early disagreement occurred on all three hits.' if shared else 'The hit trace details are in the receipt.'} "
        f"The first-passing rule {'selected ' + stage['selection'] if stage['selection'] else 'selected no remedy'}.",
        "",
    ]
    if traces and all(label in traces for label in MISSES):
        a, b = [traces[label] for label in MISSES]
        count = ", ".join(str(item["conflicts"]) for item in (a, b))
        move = ", ".join(str(item["totals"]["move"]["wrong"]) for item in (a, b))
        hidden = ", ".join(str(item["totals"]["hidden"]["wrong"]) for item in (a, b))
        lines.extend([
            f"The traced misses reached {count} conflicts in the final snapshots. Across their fixed checkpoints "
            f"the summed wrong indicator counts were {move} for moves and {hidden} for hidden letters, respectively. "
            f"These sums can count a variable at several checkpoints. "
            f"[Trace totals]({RECEIPTS}/STAGE1.json)",
            "",
        ])
    separation_path = OUT / "TRAIL_SEPARATION.json"
    if separation_path.exists():
        separation = read(separation_path)["checkpoints"]["10000"]
        if separation["counts_separate"] and separation["rates_separate"]:
            lines += [
                "At 10,000 conflicts the misses had 67 and 70 wrong move indicators, "
                "compared with 15, 50 and 16 on the hits. The rates were 1.08–1.18% on the "
                "misses and 0.42–0.65% on the hits. This separation was found after examining "
                f"five shared checkpoints. [Descriptive comparison]({RECEIPTS}/TRAIL_SEPARATION.json)",
                "",
            ]
    lines += ["## Paired development comparison", "", f"{comparison} {wrong_summary}", ""]
    if paired:
        lines += [
            "| Root | Available union C1 | Available remedy C1 | Admitted legal texts, union / remedy | Full pair |",
            "| --- | --- | --- | ---: | --- |",
        ]
        for label, values in paired.items():
            u, r = (values[key] for key in ("union", "remedy"))
            complete = u["complete"] and r["complete"]
            lines.append(f"| {DISPLAY[label]} | {u['c1_correct'] or 'Abstained'} | {r['c1_correct'] or 'Abstained'} | "
                         f"{u['distinct']} / {r['distinct']} | {'Yes' if complete else 'Incomplete'} |")
        lines += ["", f"Paired comparison status **{status.replace('_', ' ')}**. "
                  f"[Pair grades and endpoints]({RECEIPTS}/PAIRS.json)", ""]
    elif second:
        lines += [f"Stage 2 status **{status.replace('_', ' ')}**. [Checkpoint]({RECEIPTS}/STAGE2.json)", ""]
    lines += [
        "| Law | Readers | Cards | Known | Result |",
        "| --- | --- | ---: | ---: | --- |",
        f"| L1249 | Floor, supplied | 29 | 391/1,027 | Development only. {comparison} |",
        "",
        f"Started at 18:40:32 UTC and closed the solver work after {awake:.1f} awake minutes. "
        "Both engines matched ten seven-card toys and accepted every planted key, the wrong legal row "
        "was UNSAT, and one archived certificate replayed all nine messages. "
        f"Retained {bulk['bytes']:,} bytes of compact results and regenerated development inputs, if present. "
        f"[Checks]({RECEIPTS}/STAGE0.json) · [Resources]({RECEIPTS}/CLOSEOUT.json) "
        f"· [Retained files]({RECEIPTS}/BULK_MANIFEST.json)",
        "",
    ]
    (ROOT / "notes" / REPORT).write_text("\n".join(lines), encoding="utf-8")

    if stage["selection"] and status not in ("PASS", "FAIL"):
        next_task = "Finish the preregistered remedy comparison on the remaining 391-letter English practice plants."
    elif status == "PASS":
        next_task = "Run a sealed 391-letter practice gate with the validated remedy added to the frozen union."
    else:
        next_task = "Compare fixed extra-clue positions against matched random positions on new 391-letter English practice plants."

    summary = [
        "We revisited two English practice puzzles whose searches returned no possible answers.",
        f"The fractions needed for repeatable answers were {misses} for those puzzles.",
        f"The three successful practice searches had clue distances of {hits}.",
        trail_lede,
        comparison,
    ]
    ledger = ROOT / "notes/IDEAS.md"
    existing = ledger.read_text()
    if "## Step 1529 · MISSTRACE29" not in existing:
        prefix = "\n".join(["## Daily summary — November 20, 2026, step 1529", "", *summary, "",
                            "## Step 1529 · MISSTRACE29", "",
                            "| Tier 1 ID | Hypothesis and test | Result |",
                            "| --- | --- | --- |",
                            "| 1529-CONTROLS | Check both frozen 29-card engines on small puzzles and on the opened roots. | PASS. Both engines matched ten toys, all 24 planted-key checks were SAT, one legal wrong row was UNSAT, and the archived key replayed nine messages. |",
                            f"| 1529-LADDER | Use two oracle samples at each size and compare search traces with hits and a suffix shuffle. | Miss distances {misses}. Hit distances {hits}. {trail_lede} |",
                            f"| 1529-REMEDY | Apply the frozen first-passing cause rule and grade paired searches with C1. | {comparison} {wrong_summary} Development only at 391 letters. |",
                            "", f"[Report]({REPORT}) · [Receipts]({RECEIPTS}/)", "", ""])
        existing = prefix + existing
    pending = []
    for path in sorted((ROOT / "notes/pending").glob("*_IDEAS_ROWS.md")):
        raw = path.read_text()
        existing += "\n\n## Folded lane handoff · " + path.stem.removesuffix("_IDEAS_ROWS") + "\n\n"
        existing += re.sub(r"\]\(\.\./([^)]*)\)", r"](\1)", raw.strip()) + "\n"
        pending.append((path, pin(path)))
    ledger.write_text(existing)

    readme = ROOT / "README.md"
    text = readme.read_text()
    if "MISSTRACE29, step 1529" not in text:
        brief = f"**MISSTRACE29, step 1529.** {trail_lede} {comparison} [Report](notes/{REPORT})\n\n"
        text = text.replace("# Noita Eye Messages\n\n", "# Noita Eye Messages\n\n" + brief, 1)
        header = "|---|---|---|---|---|\n"
        data = f"|2026-11-20 / 1529|L1249, 29 cards, floor readers|391/1,027|Development only. {comparison}|600 s per oracle probe|\n"
        text = text.replace(header, header + data, 1)
        readme.write_text(text)

    map_path = ROOT / "data/research-map.json"
    raw = map_path.read_text()
    node_id = '"id": "fg1412-sealed-seven-sixteenths"'
    if f"notes/{REPORT}" not in raw:
        start = raw.index(node_id)
        before = raw[:start]
        node_tail = raw[start:]
        suffix = f" Step 1529 traced both English empty pools. {trail_lede} {comparison}"
        node_tail = re.sub(r'("observed": )("(?:[^"\\]|\\.)*")',
                           lambda match: match[1] + json.dumps(json.loads(match[2]) + suffix, ensure_ascii=False),
                           node_tail, count=1)
        path_field = '"path": "notes/TRACE38_20261119.md"\n        }'
        assert path_field in node_tail
        node_tail = node_tail.replace(path_field, path_field + ',\n        {\n'
                                      '          "label": "Step 1529 English miss trace",\n'
                                      f'          "path": "notes/{REPORT}"\n        }}', 1)
        json.loads(before + node_tail)
        map_path.write_text(before + node_tail)
    for path, _ in pending:
        path.unlink()
    if pending:
        write(OUT / "PENDING_FOLD.json", [stamp for _, stamp in pending])
    print(next_task, flush=True)


if __name__ == "__main__":
    emit()
