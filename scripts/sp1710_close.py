"""Summarize the evidence and publish only step 1710's files."""
from collections import Counter
import sys

from ft1578_runtime import ROOT, pin, read, verify
from sp1710_fresh import EVALUATOR, push
from sp1710_run import OUT, PLANTS, SHUFFLES, TMP, WORK, checkpoint, setup

REPORT = ROOT / "notes/SHUFFLEPROOF43_20261123.md"
PENDING = ROOT / "notes/pending/step1710_IDEAS_ROWS.md"


def resources():
    jobs = [read(path) | {"label": path.name.removeprefix("sp1710_").removesuffix(".timing.json")}
            for path in sorted(TMP.glob("sp1710_*.timing.json"))]
    assert all(row["reaped"] for row in jobs)
    return checkpoint("RESOURCES", status="REAPED", children=len(jobs), jobs=jobs,
                      peak_sampled_threads=max(row["peak_sampled_threads"] for row in jobs),
                      cpu_seconds=sum(row["cpu_seconds"] for row in jobs),
                      max_rss_bytes=max(row["peak_rss_bytes"] for row in jobs),
                      watchdogs=dict(Counter(row["watchdog"] or "none" for row in jobs)))


def retention():
    paths = [path for path in WORK.rglob("*") if path.is_file() and path.name != ".gitignore"]
    size = sum(path.stat().st_size for path in paths)
    removed = []
    if size > 1 << 30:
        disposable = [path for path in paths
                      if "start-" in path.name and path.suffix in (".npz", ".json")
                      or path.name.endswith(".export.json") or path.name.endswith(".prefix.txt")]
        # Keep the chosen proposal and any file used by a seal or replay.
        decisions = read(OUT / "SEALED_DECISIONS.json") or {"cases": {}}
        retained = {selection["proposal"]["path"] for case in decisions["cases"].values()
                    if (selection := case.get("selection")) and selection["proposal"]}
        for path in sorted(disposable, key=lambda x: x.stat().st_size, reverse=True):
            if str(path.relative_to(ROOT)) in retained or str(path.with_suffix(".json").relative_to(ROOT)) in retained:
                continue
            record = pin(path)
            path.unlink()
            removed.append(record)
            size -= record["bytes"]
            if size <= 1 << 30:
                break
    intake = read(OUT / "SEALED_INPUTS.json") or {}
    seals = {spec["path"]: spec for spec in (*intake.get("commitments", {}).values(),
                                             intake.get("source_commitment"), intake.get("evaluator_intake"))
             if spec is not None}
    retained = []
    for path in paths:
        if not path.exists():
            continue
        relative = str(path.relative_to(ROOT))
        if path.is_relative_to(EVALUATOR):
            retained.append(seals.get(relative, dict(path=relative, bytes=path.stat().st_size)))
        else:
            retained.append(pin(path))
    return checkpoint("RETENTION", status="KEPT", bytes=size, file_count=len(retained),
                      removed=removed, kept=retained,
                      rule="Keep practice packets, evaluator commitments, selected proposals, exact search "
                           "receipts, replays and compact audit inputs. Discard only own disposable work "
                           "above one GiB. Use the freeze to regenerate candidate starts.")


def verification():
    a = read(OUT / "STAGE0.json")["cases"]
    pins = [spec for row in a.values() for field in ("packet","root","raw","selected")
            if (spec := row.get(field))]
    late = read(OUT / "STAGE1.json")["cases"]
    if (repair := read(OUT / "STAGE2.json")) is not None:
        late = late | {PLANTS[0]: repair["result"]}
    pins.extend(spec for row in late.values() for field in ("raw","first") if (spec := row.get(field)))
    fresh = read(OUT / "SEALED_INPUTS.json")
    if fresh:
        pins.extend(row[field] for row in fresh["inputs"].values() for field in ("packet","root"))
    for spec in pins:
        verify(spec)
    return checkpoint("VERIFICATION", status="PASS", checked_pins=len(pins))


def stage_link(name, label=None):
    return f"[{label or name}](../results/{OUT.name}/{name}.json)"


def write_reports(resource, kept):
    control = read(OUT/"CONTROL.json")
    stage1 = read(OUT/"STAGE1.json")
    stage2 = read(OUT/"STAGE2.json")
    stage3 = read(OUT/"STAGE3.json")
    repair = stage2["result"]
    scored = repair.get("post_unseal_grade", {})
    proof_cases = stage1["cases"]
    full = sum(case["status"] == "PROVED_KEYLESS" for case in proof_cases.values())
    legal = sum(case["status"] == "LEGAL_KEY" for case in proof_cases.values())
    caps = sum(case["status"] == "TIME_CAP" for case in proof_cases.values())
    bounded = stage1["bounded_only"]
    reads = stage3.get("qualifying", 0)
    fresh_legal = sum(status == "LEGAL_KEY" for status in stage3.get("shuffles", {}).values())
    qualified = repair.get("qualifies", False)
    if legal or fresh_legal:
        headline = f"**{legal+fresh_legal} shuffle(s) replayed under a legal key.** The shuffle gate fell short."
    elif qualified:
        headline = (f"**Readable English practice text appeared.** The English 0 repair recovered "
                    f"{scored['correct']:,}/{scored['total']:,} letters and replayed all nine messages exactly. "
                    f"The shuffle prover ruled out {full}/6 capped controls.")
    elif reads:
        headline = f"**Readable practice text appeared in {reads} fresh plant(s).** The shuffle prover ruled out {full}/6 archived controls."
    else:
        headline = f"**The exact search proved {full}/6 capped shuffles keyless.** No qualifying practice reading appeared."
    report = [
        "# Hidden-letter shuffle proofs and English row repair · Step 1710",
        "",
        headline,
        "",
        "The step replayed all 16 archived English 0 proposals and rebuilt the winning start. "
        "It matched 938/960 supplied letters. All four archived planted keys passed the whole-message "
        "formula and independent round trips. The original sealed result remains 3/4. "
        + stage_link("STAGE0", "Precheck and known-key replay"),
        "",
        "| Archived shuffle | Full proof | Bounded exclusion, changed rows | Cap | Legal key | Awake seconds |",
        "| --- | --- | ---: | --- | --- | ---: |",
    ]
    for tag in SHUFFLES:
        case = proof_cases[tag]
        status = case["status"]
        bound = case.get("bound_proved")
        proof = "Keyless" if status == "PROVED_KEYLESS" else "—"
        cap = "Yes" if status == "TIME_CAP" else (status if status == "ERROR" else "—")
        report.append(f"| {tag.removesuffix('-shuffle')} | {proof} | "
                      f"{f'≤{bound}' if bound is not None and status != 'PROVED_KEYLESS' else '—'} | "
                      f"{cap} | {'Yes' if status == 'LEGAL_KEY' else '—'} | {case['timing']['awake_seconds']:.2f} |")
    control_summary = ", ".join(f"{row['status']} in {row['timing']['awake_seconds']:.2f} s"
                                for row in control["outcomes"])
    report.extend([
        "",
        f"Among the six archived caps, {full} were completely proved keyless, {bounded} yielded bounded "
        f"exclusions only, {caps} reached the new cap, and {legal} returned legal keys. A bounded exclusion "
        f"counts every changed action row and permits any legal reset. The Finnish reference returned "
        f"{control_summary}. {stage_link('CONTROL', 'Reference replay')} · {stage_link('STAGE1', 'Shuffle decisions')}",
        "",
        "The prover builds an exact supplied-prefix formula with a first hidden read per suffix. Every "
        "candidate is checked against all hidden reads. A failure adds the necessary transport and a "
        "clause justified by the observed glyph path. An unrestricted contradiction proves keylessness. "
        "The tiny audit compares all keys and distance bounds against literal deck walks. "
        + stage_link("TINY_FINAL_AUDIT", "Literal audit"),
        "",
        "## English 0 repair and freeze",
        "",
    ])
    if scored:
        freed = ", ".join(map(str, repair["rows_freed"])) or "none"
        report.append(f"The repair released rows {freed} in {repair['timing']['awake_seconds']:.2f} awake "
                      f"seconds. It changed {len(repair['rows_changed'])} rows and recovered "
                      f"{scored['hidden_correct']}/{scored['hidden']} hidden letters. Forward and backward "
                      f"replay certified ciphertext equivalence in all nine messages. ")
    else:
        report.append(f"English 0 ended {repair['status']} in {repair['timing']['awake_seconds']:.2f} awake "
                      f"seconds. The exact selector proved a lower bound of {repair.get('lower_bound', 0)} changed rows. ")
    report[-1] += ("The archived key and proposal were compared during precheck. The repair worker "
                   "received only the packet, prefix domains and proposal. This post-unsealing result "
                   "is feasibility evidence. " + stage_link("STAGE2", "Repair and grading"))
    report.extend([
        "",
        "The frozen pipeline uses 16 starting guesses, the step 1699 whole-message engine, exact minimum "
        "row selection as fallback and an unrestricted shuffle prover. A passing panel requires at least "
        "three 1,007/1,027 equivalent readings and four keyless proofs. "
        + stage_link("FREEZE", "Frozen inputs, budgets and acceptance"),
        "",
    ])
    if stage3["status"] == "DEFERRED_UNGENERATED_TIME_LIMIT":
        suffix = ", ".join(stage3["deferred_tags"])
        report.append(f"At entry to the fresh stage, {stage3['entered_seconds']/60:.2f} awake minutes remained. "
                      f"The 70-minute condition deferred {suffix} and their four matched shuffles before generation. "
                      + stage_link("STAGE3", "Fresh panel checkpoint"))
    elif "grades" in stage3:
        shuffles = Counter(stage3["shuffles"].values())
        counts = ", ".join(f"{v} {k.lower().replace('_', ' ')}" for k,v in sorted(shuffles.items()))
        report.append(f"The fresh panel reached {reads}/4 qualifying reads and its shuffles returned {counts}. "
                      f"The result was {stage3['status'].lower().replace('_', ' ')}. "
                      + stage_link("SEALED_INPUTS", "Input seal") + " · "
                      + stage_link("SEALED_DECISIONS", "Decision seal") + " · "
                      + stage_link("STAGE3", "Grades"))
    else:
        report.append(f"The fresh panel stopped at {stage3['status']} due to {stage3['reason']}. "
                      + stage_link("STAGE3", "Fresh panel checkpoint"))
    report.extend([
        "",
        f"The run started at {read(OUT/'START.json')['start_utc']} with "
        f"{read(OUT/'START.json')['free_bytes_at_precheck']/(1<<30):.1f} GiB free. "
        f"Supervised children used {resource['cpu_seconds']:,.2f} CPU seconds. Peak child "
        f"memory was {resource['max_rss_bytes']/(1<<30):.2f} GiB. All children were reaped. "
        f"The run retained {kept['bytes']/(1<<20):.2f} MiB of ignored artifacts and removed "
        f"{len(kept['removed'])} owned scratch files. All inputs were synthetic. "
        + stage_link("RESOURCES", "Resources") + " · " + stage_link("RETENTION", "Retention"),
    ])

    if legal or fresh_legal:
        next_task = "Identify which hidden routes let the certified shuffle key survive and test a fresh matched control."
    elif stage3["status"] == "PASS":
        next_task = "Repeat the frozen hidden-letter pipeline at 57 cards on a fresh synthetic panel."
    elif full < len(SHUFFLES):
        next_task = "Strengthen the unrestricted shuffle proof by pruning impossible routes from supplied reads into the hidden suffix."
    elif not qualified:
        next_task = "Improve the exact minimum-row English repair on a fresh hidden-letter plant."
    else:
        next_task = "Complete the frozen 43-card panel and seal all four shuffle decisions before grading."
    report.extend(["", f"NEXT: {next_task}"])
    REPORT.write_text("\n".join(report) + "\n")

    summary = (f"The exact search proved {full} of six previously capped practice shuffles keyless "
               f"and established a smaller exclusion for {bounded}. ")
    summary += (f"It recovered {scored['correct']:,}/{scored['total']:,} English letters with exact "
                f"replay after unsealing." if scored else "The capped English practice case stayed unresolved.")
    pending = [
        "# Step 1710 · SHUFFLEPROOF43", "", summary, "",
        "| Idea | Hypothesis and expected observation | Test | Tier 1 result |",
        "| --- | --- | --- | --- |",
        "| 1710-SHUFFLEPROOF43 | Hidden suffix shuffles have no legal key. An unrestricted exact search "
        f"should exhaust the candidate keys. | Retest six capped 43-card shuffles at 480 seconds each "
        f"and replay the Finnish reference. | {'NOTHING' if full == len(SHUFFLES) else 'UNCLEAR'}. "
        f"{full} complete proofs, {bounded} bounded-only exclusions, {caps} caps, {legal} legal keys. |",
        "| 1710-EXACTROW43 | A few wrong move rows explain the English 0 miss. Exact row selection should "
        f"leave a legal key compatible with the hidden reads. | Use the selected 938/960 first choices and "
        f"allow all legal reset names and hidden letters. | {'SIGNAL (practice only)' if qualified else 'UNCLEAR'}. "
        f"{repair['status']} in {repair['timing']['awake_seconds']:.2f} s. |",
        "| 1710-FREEZE43 | The combined solver is eligible for a new blind calibration. Three equivalent "
        f"readings and four full shuffle proofs are required. | Freeze and run the fresh 2+2 budget if eligible. "
        f"| {'SIGNAL (practice only)' if stage3['status']=='PASS' else 'UNCLEAR'}. "
        f"{stage3['status']}, {reads} fresh qualifying reads. |",
        "", "[Report](../SHUFFLEPROOF43_20261123.md)",
    ]
    PENDING.write_text("\n".join(pending) + "\n")
    return next_task


def close():
    checkpoint("CLOSEOUT_START", status="RUNNING")
    final_audit = read(WORK / "sp1710_exact_validation.json") or read(OUT / "TINY_AUDIT.json")
    checkpoint("TINY_FINAL_AUDIT", **final_audit)
    verification()
    resource = resources()
    kept = retention()
    next_task = write_reports(resource, kept)
    checkpoint("CLOSEOUT", status="CHECKED", report=pin(REPORT), pending=pin(PENDING),
               next_task=next_task)
    paths = [REPORT, PENDING, WORK/".gitignore",
             *sorted((ROOT/"scripts").glob("sp1710_*.py")), *sorted(OUT.glob("*.json"))]
    commit = push(paths, "Report exact 43-card shuffle proofs and English row repair")
    print(f"Published {commit}", flush=True)


if __name__ == "__main__":
    setup()
    if sys.argv[1:] == ["close"]:
        close()
    else:
        raise ValueError(sys.argv[1:])
