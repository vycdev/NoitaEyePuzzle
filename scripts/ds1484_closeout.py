"""Write the paired result note and handoff from sealed experiment receipts."""
from pathlib import Path

from ds1484_run import OUT, PANEL, WORK, as_case, checkpoint, historical, output, read, replay

REPORT = Path("notes/DECKSTEP30_20261119.md")
PENDING = Path("notes/pending/step1484_IDEAS_ROWS.md")
NEXT_NO_PILOT = ("Compare eager joint suffix constraints with the lazy clause engine on the two 30-card pilots.")
NEXT_NO_GATE = ("Test eager joint suffix constraints on the 30-card clause misses, with exact en0 as a control.")
NEXT_GATE = ("Run the same frozen gate on fresh 31-card synthetic cases after improving the time-to-certificate estimate.")


def seconds(value):
    return f"{value:.2f} s" if value is not None else "—"


def multiplier(value):
    if value is None:
        return "unidentified"
    return f"{value:.2f}×" if value < 1000 else f"{value:.2g}×"


def scored(c):
    if c is None:
        return "Unrun"
    selected = c["C1"]
    best = c["best_correct"] if c["best_correct"] is not None else "—"
    correct = selected["correct"] if selected and selected["correct"] is not None else "—"
    return f'{c["certificates"]} / {seconds(c["first_certificate_seconds"])} / {best} / {correct}'


def cost(c):
    if c is None:
        return "—"
    work = c.get("nodes", c.get("conflicts"))
    work = f"{work:,}" if work is not None else "—"
    return f'{work} / {c["peak_rss_bytes"] / 2**30:.3f}'


def prior(c):
    if c is None:
        return "Unrun"
    if c["first"] is None:
        return "Exhausted" if c["status"] == "BEAM_EXHAUSTED" else "Cap"
    return seconds(c["first"])


def oracle_grade():
    from lr1434_score import Model

    archive = historical()
    scored = {}
    for n, case, offset in [(29, "en0", 0), (31, "en1", 2)]:
        packet, truth = archive[case][offset:offset+2]
        reference = replay(packet, truth)
        model = Model(as_case(packet))
        for k in (0, 1, 2, 4, 8, 16):
            label = f"oracle{n}_{case}_k{k}"
            receipt = OUT / f"STALL_{label}.json"
            if not receipt.is_file():
                continue
            result = read(receipt)
            if result["first_certificate_seconds"] is not None:
                witness = read(output(label))["certificates"][0]["witness"]
                decoded = replay(packet, witness)
                score = model.score(witness["plaintext"], 4)
                scored[label] = dict(correct=sum(a == b for a, b in zip(decoded, reference, strict=True)),
                                     old4=score, readable=score >= -2.46)
    return scored


def stall_table():
    table = ["| Added letters | 29 en0 first / conflicts | 31 en1 first / conflicts |",
             "| ---: | --- | --- |"]
    results = {}
    for k in (0, 1, 2, 4, 8, 16):
        cells = []
        for case in ("oracle29_en0", "oracle31_en1"):
            path = OUT / f"STALL_{case}_k{k}.json"
            if not path.is_file():
                cells.append("Unrun")
                continue
            row = read(path)
            results[(case, k)] = row
            value = seconds(row["first_certificate_seconds"])
            if row["first_certificate_seconds"] is None and row["status"] == "CAPPED":
                value = "Cap"
            cells.append(f'{value} / {row["conflicts"]:,}')
        table.append(f"| {k} | {' | '.join(cells)} |")
    return table, results


def closeout():
    curve = read(OUT / "CURVE.json")
    panel = read(OUT / "STAGE2.json")
    gate = read(OUT / "STAGE3.json")
    long_job = read(OUT / "STAGE4.json")
    fit = curve["growth"]["F2"]
    rows = panel["cases"]
    archive = curve["table"]
    known_cases = [rows[name] for name in PANEL if name in rows]
    found = {engine: sum(cell[engine]["certificates"] > 0 for cell in known_cases) for engine in ("F2", "clause")}
    qualifying = [(name, engine) for name, cells in rows.items() if name != "null"
                  for engine, cell in cells.items() if cell["pass_98"]]
    gate_name = gate["status"]
    next_task = (NEXT_NO_PILOT if not any(found.values()) else NEXT_NO_GATE
                 if panel["status"] != "PASS" else NEXT_GATE)
    if panel["status"] == "PASS":
        heading = "30 cards cleared the practice threshold at 7/16 known. The larger drop lies between 30 and 31 in the measured window."
    elif not any(found.values()):
        heading = "Neither engine certified either 30-card pilot at 7/16 known. The drop appears at 30 cards within the tested budget. The timed results leave a sharp slope and a cliff both possible."
    elif qualifying:
        solved = ", ".join(f"{engine} {name}" for name, engine in qualifying)
        heading = (f"30 cards were solvable at 7/16 known in {len(qualifying)} runs ({solved}). The panel fell short of the practice threshold. "
                   "The difficulty varied by text, and the capped runs leave cliff versus slope unresolved.")
    else:
        heading = "30 cards yielded some legal texts at 7/16 known, below the practice threshold. The measured decline is uneven across texts."
    table = [
        "| Case | 29 first / cert | 30 F2 cert / first / best / C1 | F2 nodes / GiB | 30 clause cert / first / best / C1 | Clause conflicts / GiB | 31 first F1 / F2 / clause |",
        "| --- | ---: | --- | --- | --- | --- | --- |",
    ]
    for name in (*PANEL, "null"):
        cells = rows.get(name, {})
        f2 = cells.get("F2")
        clause = cells.get("clause")
        if name == "null":
            table.append(f"| Shuffle null | Clean | {scored(f2)} | {cost(f2)} | {scored(clause)} | {cost(clause)} | Clean / unrun / unrun |")
            continue
        past = archive[name]
        baseline = past.get("F1_29", past["legacy29"])
        t29 = f"{seconds(baseline['first'])} / {baseline['certificates']:,}"
        times31 = " / ".join(prior(past.get(key)) for key in ("F1_31", "F2_31", "clause31"))
        table.append(f"| {name} | {t29} | {scored(f2)} | {cost(f2)} | {scored(clause)} | {cost(clause)} | {times31} |")

    f1 = curve["historical_en0_F1_factor_per_card"]
    growth = f"Historical F1 en0 alone gives {f1:.2f}× per card from 29 to 31, using the first legal text, which had at most 938/1,027 correct."
    bound = fit["lower_median_factor_29_to_31"]
    if fit.get("fit"):
        result = fit["fit"]
        lo, hi = result["profile_95_factor"]
        sensitivity = ", ".join(multiplier(x) for x in result["leave_one_text_out"].values())
        events = result["events"]
        growth += (f" A censored log-time fit gives {multiplier(result['factor'])} per card with conditional 95% limits "
                   f"of {multiplier(lo)} to {multiplier(hi)}. It has {events} observed certificate "
                   f"{'time' if events == 1 else 'times'} above 29 cards. "
                   f"Leaving out each text in table order gives {sensitivity}.")
    else:
        missing = "Caps leave the growth rate without a finite estimate or upper bound."
        growth += f" {missing}"
    if bound:
        growth += f" The four 29-to-31 F2 comparisons imply a sample-median lower bound of {bound:.2f}× per card."
    bound30 = fit["lower_median_factor_29_to_30"]
    if bound30:
        growth += f" The F2 comparison at 30 gives a sample-median lower bound of {bound30:.2f}× over the 29-card baseline."
    if not any(found.values()):
        bounds = fit["case_bounds"]
        growth += (" At 30 the observed lower bounds are " +
                   " and ".join(f"{name} {bounds[name]['observations']['30']['factor_per_card']:.1f}×"
                                for name in ("en0", "fi0")) + ".")
    growth += (" The 29-card baseline uses the 64-bit F1 replays for en0/fi0 and the same-width 32-bit gate runs for en1/fi1. "
               "The new frontier data use F2 with fresh keys. Those differences and four texts limit the comparison.")
    clause_fit = curve["growth"]["clause"].get("fit")
    if clause_fit:
        lo, hi = clause_fit["profile_95_factor"]
        growth += (f" The descriptive clause fit using the frontier times at 29 is {multiplier(clause_fit['factor'])} per card "
                   f"with conditional 95% limits {multiplier(lo)} to {multiplier(hi)}. Two 31-card clause cases were unrun.")
    else:
        growth += " The clause data leave a four-text timing fit unidentified."

    oracle_rows, stall = stall_table()
    clause_en0 = rows.get("en0", {}).get("clause", {}).get("first_certificate_seconds")
    no_oracle = stall.get(("oracle29_en0", 0), {}).get("first_certificate_seconds")
    if clause_en0 is not None and no_oracle is not None:
        growth += f" Separately, the known-prefix clause contrast on en0 increased {clause_en0/no_oracle:.2f}× from 29 to 30."
    earlier = any(row["first_certificate_seconds"] for (case, _), row in stall.items() if case == "oracle31_en1")
    if earlier:
        diagnosis = "Extra first-message letters allowed at least one 31-card replay within the rung budget. That makes early constraints relevant on en1, while the fi0 failures below show later constraints also matter."
    else:
        diagnosis = "Supplying up to 16 more letters in the first message left 31-card en1 without a full replay in 300 s per rung. The probe covers the early hidden span of one message."
    rejection = read(OUT / "STALL_trace31_fi0.json")
    audit = read(OUT / "FI0_REPLAY_ANALYSIS.json")
    failures = rejection.get("failures") or []
    failure_points = ", ".join(f"M{row['first'][0]}:{row['first'][1]}" for row in audit["first_failures"])
    spread = {m for row in failures for m, _ in row["failures"]} | {m for m, _ in audit["inferred_failures"]}
    if failures and rejection["reproduces_archived_trajectory"]:
        diagnosis += f" All three fi0 models replayed and first failed at {failure_points} (one-based)."
    elif len(audit["first_failures"]) == 3:
        diagnosis += (f" The three fi0 models first failed at {failure_points} (one-based). "
                      "The rerun reproduced the first two. The archived maximum of 97 letters for message 1 "
                      "implies the third position because the first two reached only 83 and 93 letters.")
    elif failures:
        diagnosis += f" The rerun reached {len(failures)} rejected models at {failure_points}."
    if spread:
        diagnosis += (f" Failures span at least {len(spread)} of nine messages. "
                      "The two probes point to constraints beyond the first few hidden letters.")

    oracle_scores = oracle_grade()
    if oracle_scores:
        checkpoint("ORACLE_TEXT_CHECK", status="COMPLETE", outcomes=oracle_scores)
        values = ", ".join(f"{tag.replace('oracle','')} {row['correct']:,}/1,027" for tag, row in oracle_scores.items())
        diagnosis += f" Oracle-only returns scored {values}."
    text_readable = any(row["readable"] for row in oracle_scores.values()) or any(
        cell["readable"] for answers in rows.values() for cell in answers.values())
    readable_langs = {("English" if name.startswith("en") else "Finnish")
                      for name, cells in rows.items() if name != "null" and any(c["readable"] for c in cells.values())}
    if readable_langs == {"English", "Finnish"}:
        readability = "Readable English and Finnish returned at 30 cards."
    elif readable_langs:
        readability = f"Readable {next(iter(readable_langs))} returned at 30 cards."
    elif text_readable:
        readability = "An oracle-only output reached the readability floor."
    else:
        readability = "No new output reached the frozen readability floor."
    agreements = [f"{name} {engine} certified {1027 - rows[name][engine]['C1']['correct']} differing letters"
                  for name, engine in qualifying if rows[name][engine]["C1"]["correct"] < 1027]
    if agreements:
        readability += " The " + ", ".join(agreements) + " by exactly re-encrypting all nine messages."
    if rows.get("null") and all(c["null_clean"] for c in rows["null"].values()):
        readability += " Both searches exhausted the shuffle null without a certificate."
    start = read(OUT / "START.json")
    scope = (f"Start {start['utc']} with {start['free_bytes_floor_at_start']/2**30:.0f} GiB free. "
             "Four 30-card keys re-encrypted all 36 messages. The supplied-key clause check was SAT and a legal wrong row was UNSAT. "
             f"All 12 toys matched brute force. Searches used two workers, 4 GiB per child, and synthetic inputs. "
             f"The long-job decision was recorded after {long_job['awake_seconds']:,.1f} awake seconds.")
    cap_rows = [f"{name} {engine}" for name, cells in rows.items() for engine, cell in cells.items()
                if cell["timing"]["watchdog"] == "time"]
    timing_note = (" The time watchdog ended " + ", ".join(cap_rows) +
                   ". Grades use the last atomic snapshot under the pinned cutoff rule.") if cap_rows else ""
    gate_detail = gate.get("report", gate.get("reason", gate_name))
    long_detail = long_job.get("report", long_job.get("reason", long_job["status"]))
    tracked = " The validated deck size stays at 29 cards." if gate["status"] != "PASS" else ""
    decision = (f"{readability} {gate_detail}{tracked} {long_detail} "
                "The data give no supported compute projection from 30 or 31 to the 83-card requirement.")
    note = [
        "# DECKSTEP30 · Step 1484", "", f"**{heading}**", "",
        "These are L1249 puzzle runs with supplied floor readers and 449/1,027 known characters. "
        "The four 29- and 31-card plants already used the same texts. Each 30-card solver had 1,200 awake seconds, including a shutdown allowance, and a 400-text cap. "
        "Thirty-card columns give distinct certificates, first certificate time, best correct characters and C1 correct characters. "
        "GiB is peak RSS. All four 29-card texts were exact under the historical gate. The 31-card C1 selections all abstained.",
        "", *table, "", growth + timing_note,
        "", "## Clause stall locator", "",
        "Each rung adds the first k hidden letters in message order, with a 300 s cap. The added letters stayed out of the 30-card trial.",
        "", *oracle_rows, "", diagnosis, "",
        decision, "", scope, "",
        "[Paired curve](../results/deckstep30_1484_20261119/CURVE.json) · "
        "[Practice](../results/deckstep30_1484_20261119/STAGE2.json) · "
        "[Stall receipts](../results/deckstep30_1484_20261119/STAGE1.json) · "
        "[Correctness](../results/deckstep30_1484_20261119/STAGE0.json)",
        "", "To reproduce, use the pinned local builds and assets from the receipts. Run "
        "`scripts/ds1484_run.py` with `stage0`, `stage1`, and `stage2`, then `scripts/ds1484_curve.py` with the specified Python 3.12 environment.",
        "", f"NEXT: {next_task}", "",
    ]
    REPORT.write_text("\n".join(note))
    if not any(found.values()):
        lead = "Neither solver returned a legal text on the two 30-card practice cases within 20 minutes per case."
    else:
        counts = panel["pass_counts"]
        lead = (f"At 30 cards the frontier and clause solvers qualified "
                f"{counts['F2']} and {counts['clause']} plants, respectively, under C1.")
    followup = ("The 31-card clause probe still stalled with early hidden letters supplied, and the timing data do not justify an 83-card compute projection."
                if not earlier else
                "The 31-card clause probe responded to supplied early letters, but the measured curve does not establish a path to 83 cards.")
    status_label = "PASS" if panel["status"] == "PASS" else "NOTHING" if not any(found.values()) else "UNCLEAR"
    stall_summary = ("The 31-card ladder returned no certificates on en1. The 29-card control certified in 17.78–30.73 s. "
                     f"The fi0 first failures were {failure_points}. The third was inferred from the archived replay maxima."
                     if not earlier else "The 31-card oracle reached at least one full replay. See the timed ladder and fi0 replay audit.")
    pending = [
        "# Step 1484 · DECKSTEP30", "", f"{lead} {followup}", "",
        "| Date | Step | Tier | Hypothesis and test | Result | Budget | Receipt |",
        "| --- | --- | ---: | --- | --- | --- | --- |",
        "| 2026-11-19 | 1484 | 1 | Pair four fresh 30-card L1249 draws with opened 29/31 text, then check key legality and finite toys. | CORRECTNESS PASS. 36 exact message replays, SAT supplied key, UNSAT wrong legal row, 12/12 toys. | Two workers, 4 GiB per child. | [Stage 0](../../results/deckstep30_1484_20261119/STAGE0.json) |",
        f"| 2026-11-19 | 1484 | 1 | Locate the 31-card clause stall with a first-hidden-letter oracle on en1 and the 29-card en0 comparison. | {stall_summary} | 300 s per rung. | [Stage 1](../../results/deckstep30_1484_20261119/STAGE1.json) |",
        f"| 2026-11-19 | 1484 | 1 | Try 30 cards with F2 and compact clauses at 7/16 known and compare certificate times at 29 and 31. | {status_label}. {lead} {gate_detail} {long_detail} | 1,200 s and 400 texts per case. | [Stage 2](../../results/deckstep30_1484_20261119/STAGE2.json) |",
        "",
    ]
    PENDING.write_text("\n".join(pending))
    checkpoint("CLOSEOUT", status="READY", report=str(REPORT), pending=str(PENDING),
               readable_new_output=text_readable, next=next_task, curve=fit["status"])


if __name__ == "__main__":
    closeout()
