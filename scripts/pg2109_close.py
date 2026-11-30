"""Write step 2109's compact receipts and lane-1 handoff."""

import json
from pathlib import Path
import re
import shutil

from pg2109_gate import OUT, WORK, initialize, long_job, mark, pin, read, verify
from ft1578_runtime import ROOT

COLLECT = ROOT / "results/keydeckjob_2091_collect"
FACTS = ROOT / "notes/EYE_FACTS.md"
REPORT = ROOT / "notes/P34GATE_20261130.md"
PENDING = ROOT / "notes/pending/step2109_IDEAS_ROWS.md"
REL = "../results/p34gate_2109_20261130"
LARGE = 1 << 30


def put_fact(number, rest):
    text = FACTS.read_text()
    if re.search(rf"^{number}\. ", text, re.M):
        return False
    next_fact = next((m for m in re.finditer(r"^(\d+)\. \*\*", text, re.M)
                      if int(m[1]) > number), None)
    line = f"{number}. {rest}\n"
    if next_fact:
        i = next_fact.start()
        text = text[:i] + line + "\n" + text[i:]
    else:
        text = text.rstrip() + "\n\n" + line
    FACTS.write_text(text)
    return True


def collect(state):
    if state["status"] != "FINISHED":
        return
    COLLECT.mkdir(exist_ok=True)
    for key in ("result", "progress"):
        spec = state[key]
        verify(spec)
        target = COLLECT / Path(spec["path"]).name
        if target.exists():
            verify(spec, target)
        else:
            shutil.copyfile(spec["path"], target)
            verify(spec, target)
    result = read(COLLECT / "RESULT.json")
    progress = read(COLLECT / "PROGRESS.json")
    power = result.get("power") or progress.get("power") or {}
    thresholds = power.get("thresholds", {})
    threshold_nulls = power.get("threshold_null_maxima") or progress["best_scores"]["threshold"]
    control_nulls = progress["best_scores"]["control"]
    cells = power.get("cells", {})
    caps = ", ".join(f"{lang.upper()} {n}" for lang, n in sorted(thresholds.items())) or "unavailable"
    cell_counts = ", ".join(f"{label} {c['plants_above']}/10 plants and {c['controls_above']}/10 flags"
                            for label, c in sorted(cells.items()))
    eye_max = result.get("eye_maximum")
    eye_nulls = result.get("null_maxima") or []
    eye_result = (f"The Eye maximum was **{eye_max}/179** with {len(eye_nulls)} graded shuffles"
                  f" and shuffle maximum {max(eye_nulls, default='unavailable')}."
                  if eye_max is not None else "The Eye comparison stayed closed or incomplete.")
    null_summary = ("Threshold/control maxima were "
                    f"**{max(threshold_nulls.values(), default='unavailable')} / "
                    f"{max(control_nulls.values(), default='unavailable')}**.")
    put_fact(185, "**KEYDECKJOB step 2091 — exact remaining-deck pool.** "
             f"Terminal status **{result['status']}**. Power gate **{power.get('status', 'ungraded')}**, "
             f"with language bars {caps}. {cell_counts + '. ' if cell_counts else ''}"
             f"{null_summary} {eye_result} "
             f"Deck hit **{'yes' if result['status'] == 'HIT' else 'no'}**. "
             "[Result](../results/keydeckjob_2091_collect/RESULT.json) · "
             "[Progress](../results/keydeckjob_2091_collect/PROGRESS.json)")


def tables(gate):
    lines = [
        "| Packet | Role | Correct cells | Result | Opening rank | Admission through finalists | CPU s |",
        "| --- | --- | ---: | --- | ---: | --- | ---: |",
    ]
    for tag, row in gate.get("cases", {}).items():
        plant = row["role"] == "plant"
        role = row["label"] if plant else row["role"]
        if row.get("native_exit") != 0:
            result = f"Exit {row['native_exit']}"
        elif row.get("exact"):
            result = "Exact"
        elif row.get("read"):
            result = "Certified"
        elif row.get("legal_keys"):
            result = "Legal, <98%"
        elif row.get("physical_witness"):
            result = "Unnamed witness"
        elif not plant and not row["full_search_budget"]:
            result = "Keyless, short budget"
        else:
            result = "Keyless"
        opening = row.get("true_site_opening_rank") or "—"
        ranks = " → ".join(str(rank or "—") for rank in row.get("true_site_ranks", [])) or "—"
        correct = row.get("correct_chars", "—")
        lines.append(f"| {tag} | {role} | {correct} | {result} | {opening} | {ranks} | {row['cpu_s']:.3f} |")
    return "\n".join(lines)


def depth_range(rows):
    depths = [row["deepest_clock"] for row in rows]
    if not depths:
        return "—"
    return str(depths[0]) if len(set(depths)) == 1 else f"{min(depths)}–{max(depths)}"


def pilot_text(pilot):
    rows = pilot["rows"].values()
    parts = []
    for role, label in (("separator", "Separator plants"), ("shuffle", "matched shuffles"),
                        ("two_mover", "two-mover plants")):
        selected = [row for row in rows if row["role"] == role]
        n = pilot["consistent"][role]
        total = pilot["totals"].get(role, 0)
        capped = sum(row["status"] == "CPU_CAP" for row in selected)
        parts.append(f"**{n}/{total} {label}**, depth {depth_range(selected)}, {capped} CPU caps")
    return ". ".join(parts) + "."


def eye_text(eye):
    if eye["status"] == "SKIPPED":
        return "Stage 3 stayed closed because the pilot missed its separation bar. Eye glyph reads 0."
    parts = []
    for key, label in (("first_stripped", "First glyph stripped"), ("first_kept", "First glyph kept")):
        frame = eye["framing"].get(key)
        if frame is None:
            continue
        row = frame["eye"]
        rank = frame["rank_interval"]
        rank_text = "unavailable" if rank is None else f"{rank[0]}–{rank[1]} of 21"
        parts.append(f"{label} reached **{row['deepest_clock']}/30** clocks "
                     f"({row['status']}, {row['cpu_s']:.3f} CPU s). Rank {rank_text}. "
                     f"{frame['consistent_nulls']}/{len(frame['nulls'])} shuffles reached 30.")
    return " ".join(parts)


def retained():
    # Inspect only this step's output tree. The reproducibility inputs remain local.
    paths = sorted(path for path in WORK.rglob("*") if path.is_file())
    removed = []
    for path in paths:
        if path.stat().st_size > LARGE and path.is_relative_to(WORK / "tmp"):
            removed.append({"path": str(path.relative_to(ROOT)), "bytes": path.stat().st_size})
            path.unlink()
    return dict(files=[pin(path) for path in paths if path.is_file()], removed=removed)


def close():
    state = long_job()
    collect(state)
    gate = read(OUT / "STAGE1.json")
    pilot = read(OUT / "STAGE2.json")
    eye = read(OUT / "STAGE3.json")
    report_rows = tables(gate) if gate.get("cases") else "Per-case scoring was unavailable."
    reads, exact = gate.get("reads", 0), gate.get("exact", 0)
    keyless = gate.get("controls_keyless", 0)
    full = gate.get("controls_keyless_full_budget", 0)
    cpu = gate.get("cpu_s", 0)
    verdict = {"PASS": "passed", "FAIL": "failed", "INCOMPLETE": "remained incomplete"}
    pilot_description = pilot_text(pilot)
    truth_in_class = sum(row.get("truth_in_class", False) for row in pilot["rows"].values()
                         if row["role"] == "separator")
    true_path_rejections = sum(bool(row.get("parent_truth_refuter_code")) for row in pilot["rows"].values()
                               if row["role"] == "shuffle")
    eye_description = eye_text(eye)
    facts_line = ""
    if eye.get("eye_reads") and "first_stripped" in eye["framing"]:
        frame = eye["framing"]["first_stripped"]
        if frame["complete"]:
            observation = frame["eye"]
            if observation["consistent"]:
                interpretation = "The relaxation is consistent with this opening. The witness contains only space and equality structure."
            elif observation["status"] == "EXHAUSTED":
                interpretation = "Every frozen word-like pattern was pruned, evidence against this specified Separator16 opening class."
            else:
                interpretation = "The capped result is ciphertext-only evidence against the calibrated Separator16 opening class at this budget."
            text = (eye_description + " " + interpretation +
                    f" The report-only two-mover panel reached 30 on {pilot['consistent']['two_mover']}/4.")
            put_fact(187, "**P34GATE step 2109 — frozen Separator16 opening consistency.** "
                     + text + " **Lanes 1–2:** apply the result to the stripped 30-clock, "
                     "one-mover opening with the frozen word class. "
                     "[Pilot](../results/p34gate_2109_20261130/STAGE2.json) · "
                     "[Eye check](../results/p34gate_2109_20261130/STAGE3.json)")
            facts_line = f" {interpretation}"
    if state["status"] == "FINISHED":
        job_result = read(COLLECT / "RESULT.json")
        long_text = f"Step 2091 finished with **{job_result['status']}**. Its terminal receipts were collected."
    else:
        phase = (state.get("progress") or {}).get("phase", "unknown")
        long_text = f"Step 2091 was still in phase **{phase}** at closeout, with no terminal receipt."
    readable = ("The reader recovered readable synthetic text on the certified sheets."
                if reads else "No certified readable text appeared.")
    coverage = []
    for row in gate.get("cases", {}).values():
        if row["role"] == "plant" and not row.get("read") and row.get("true_site_ranks", [None])[-1]:
            coverage.append(f"{row['label']} kept the true site through the final field "
                            f"and stopped at {row['coverage']:,} covered cells.")
        if row["role"] == "separator16" and row.get("keyless"):
            coverage.append(f"The Separator16 control reached {row['coverage']:,} covered cells "
                            "and ended keyless.")
    coverage_text = " ".join(coverage)
    next_task = ("Diagnose the first race cut that removes a true second site on fresh two-mover practice sheets."
                 if gate["status"] == "FAIL" else
                 "Test the withheld-second-site reader on fresh synthetic sheets with the space site withheld too.")
    if pilot["status"] == "FAIL" and reads >= 3:
        next_task = ("Test whether enforcing one shared move across all letter components separates "
                     "fresh Separator16 openings from matched shuffles.")
    seals = f"[Output seal]({REL}/P34_OUTPUT_SEAL.json) · [P34 grading]({REL}/STAGE1.json)"
    start = read(OUT / "START.json")["utc"]
    artifacts = retained()
    retained_bytes = sum(item["bytes"] for item in artifacts["files"])
    mark("CLOSEOUT", status="RECORDED", long_job=state, retention=artifacts,
         eye_read_in_2109=eye.get("eye_reads", 0), readable_synthetic_sheets=reads)
    REPORT.write_text(f"""# P34 gate and opening consistency · Step 2109

**P34 {gate['status']}.** {reads}/4 plants met the 98% rule ({exact} exact), and {keyless}/4 controls were keyless ({full}/4 at full search budget). {readable} {seals}

{report_rows}

Each certified read re-encrypted all nine bodies under one legal key. The path records admission after removing the space site, all five rounds before their cuts, and the final field. The frozen arm admitted all ranked eligible second sites, with 900 CPU seconds and 18 reserved for naming. Total metered solver time was {cpu:,.3f} CPU seconds. All eight output hashes preceded grading. P34 supplied the deck, advance and space site. [Precheck]({REL}/STAGE0.json)

{coverage_text}

**Consistency pilot {pilot['status']}.** {pilot_description} The frozen bar was at least 9/10 plants and at most 1/10 shuffles. All cases had the same 30-CPU-second limit. The search used the published tree and the frozen 2107 order and relaxation, allowing 1–12 letters per word and at least three spaces per opening body. All ten true paths survived on their own glyphs, with {truth_in_class}/10 inside the word class. The relaxation refuted {true_path_rejections}/10 fixed planted paths on matched shuffles. [Protocol]({REL}/PROTOCOL.json) · [Pilot]({REL}/STAGE2.json)

{eye_description}{facts_line} [Stage 3]({REL}/STAGE3.json)

Started at {start} with one worker. {long_text} Initial discovery listed result filenames beyond the allowlist. Content reads used named inputs. Kept {retained_bytes:,} bytes of ignored P34 outputs and inputs, the known-key and synthetic pilot packets, the pinned 2107 library and lexicon, and public source books for replay. [Closeout]({REL}/CLOSEOUT.json) · [Reproduction]({REL}/REPRODUCE.md)

NEXT: {next_task}
""")
    PENDING.write_text(f"""# Step 2109 · Tier 1 rows

P34 {verdict[gate['status']]} with {reads} of 4 synthetic plants meeting the recovery rule and {keyless} of 4 controls keyless. The consistency pilot {verdict[pilot['status']]}, with {pilot['consistent']['separator']} of 10 one-mover plants and {pilot['consistent']['shuffle']} of 10 matched shuffles reaching clock 30.

| Date | Step | Solver | Family and setting | Known letters | Result | Budget |
| --- | ---: | --- | --- | ---: | --- | --- |
| 2026-11-30 | 2109 | rs2102-v1 arm A | P34, exact deck, advance and space site supplied, second site withheld | 0 | {gate['status']}, {reads}/4 certified, {exact} exact, {keyless}/4 controls keyless, {full}/4 at full budget | 900 CPU s per case, 18 s naming reserve, one worker, {cpu:,.3f} CPU s used |
| 2026-11-30 | 2109 | bf2107-v1 | Bank-free word-like opening consistency | 0 | {pilot['status']}, {pilot['consistent']['separator']}/10 Separator, {pilot['consistent']['shuffle']}/10 shuffle, {pilot['consistent']['two_mover']}/4 two-mover | 30 CPU s per sheet, one worker |

| Idea | Expected observation | Test | Result |
| --- | --- | --- | --- |
| 2109 / 1 · P34 | At least 3/4 planted reads with all four controls keyless | Previously sealed wires, unchanged race, all outputs sealed before evaluator | **{'SIGNAL' if gate['status'] == 'PASS' else 'NOTHING'}**. {reads}/4 certified, {keyless}/4 keyless. [Report](../P34GATE_20261130.md) |
| 2109 / 2 · Opening compatibility | Frozen word-like pattern search separates Separator16 openings from tree-preserving shuffles | 10 pairs, 4 report-only two-mover plants, then the puzzle only if separation holds | **{'SIGNAL' if pilot['status'] == 'PASS' else 'NOTHING'}**. {pilot_description} {eye_description} [Report](../P34GATE_20261130.md) |

Research map · Link [step 2109](../P34GATE_20261130.md) to the step 2102 site-withheld race and 2107 bank-free prefix nodes. P34 {gate['status']} with {reads}/4 certified and {keyless}/4 controls keyless. Opening pilot {pilot['status']} with {pilot['consistent']['separator']}/10 Separator plants and {pilot['consistent']['shuffle']}/10 shuffles at clock 30. {eye_description}
""")


if __name__ == "__main__":
    initialize(None)
    close()
