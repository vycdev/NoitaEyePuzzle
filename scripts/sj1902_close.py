"""Record the step 1902 practice result and retain the sealed comparison inputs."""

import os
from pathlib import Path
from shutil import copy2, rmtree
import sys
from time import process_time
from unittest.mock import patch

import sj1902_intake as intake
import sj1902_run as blind
from ft1578_runtime import ROOT, awake, environment, pin, read, verify, write
from se1731_panel import checked
from wr1784_runtime import push

OUT, WORK = intake.OUT, intake.WORK
REPORT = ROOT / "notes/SEALJM_20261127.md"
PENDING = ROOT / "notes/pending/step1902_IDEAS_ROWS.md"
receipt, checkpoint = intake.receipt, intake.checkpoint


def label(status):
    words = {
        "LEGAL_KEY": "Legal key",
        "PROVED_KEYLESS": "Proved keyless in A",
        "CAPPED": "Capped",
        "PROPOSER_INCOMPLETE": "Proposer incomplete",
    }
    return words[status]


def link(name, title):
    return f"[{title}](../results/{OUT.name}/{receipt(name).name})"


def outcome_sentence(grade, cases):
    if not grade:
        return "FAIL, sealed panel incomplete."
    read_count = grade["reads"]
    counts = ", ".join(f"{tag} {cases[tag]['correct']:,}/1,027" if cases[tag]["correct"] is not None
                       else f"{tag} no key" for tag in intake.FINNISH)
    return f"**{grade['status']} · {read_count}/4 reads at 480 supplied letters.** {counts}."


def diagnosis(tag, case):
    d = case["diagnostic"]
    if d["truly_wrong_unflagged"] is None:
        return f"- {tag} had no complete menu. Arm A membership and held-row errors remain unknown."
    wrong = d["unflagged_wrong_rows"]
    arm = d["arm_A"]
    method = arm.get("method", "opened search reached its cap")
    detail = {
        "NO_QUALIFYING_KEY": ("The blind run proved arm A keyless." if method == "full-arm blind keylessness"
                              else f"Arm A had no qualifying key by {method}."),
        "QUALIFYING_KEY": f"An arm A qualifying key exists by {method}.",
        "UNKNOWN_AT_OPENED_CAP": f"A qualifying key in arm A remains unknown. The {method}.",
    }[arm["status"]]
    union = d["membership"]["B"]
    union_detail = ("A joint exact-text replay existed in the full 19-start union."
                    if union["status"] == "EXACT_TEXT_WITNESS" else
                    f"The opened union check constructed no joint witness. "
                    f"Rows {d['missing_union_without_one_row_replay']} also lacked a one-row "
                    "replacement with the planted reset, text and other rows held.")
    reset = d.get("fixed_reset")
    reset_detail = (f" Holding the replayed moves and planted reset fixed, the remaining "
                    f"row's {reset['trials']} choices yielded {reset['legal']} keys."
                    if reset else "")
    if d.get("exact_text_status") == "PROVED_KEYLESS":
        detail += " The opened exact-text search proved keylessness for the planted text."
    held = ("held no truly wrong rows" if not wrong else
            f"held one truly wrong row ({wrong[0]})" if len(wrong) == 1 else
            f"held {len(wrong)} truly wrong rows {wrong}")
    return (f"- {tag} {held}. "
            f"{detail} {union_detail}{reset_detail}")


def next_task(grade):
    if not grade:
        return "Complete the frozen 480-letter Finnish panel with the original packets and full case budgets."
    if grade["status"] == "PASS":
        return "Test the frozen joint solver on a fresh sealed Finnish W4 panel at 360 supplied letters."
    misses = [d["diagnostic"] for d in grade["decks"].values() if not d["read"]]
    if not misses:
        return "Diagnose the legal or unresolved matched shuffle under the frozen arm A constraints."
    if all(d["truly_wrong_unflagged"] is None for d in misses):
        return "Measure which frozen 19-start proposal stages prevent completion at 480 supplied letters."
    missing_choices = sum(bool(d.get("missing_union_without_one_row_replay")) for d in misses)
    if missing_choices >= 2:
        return "Test whether exact prefix constraints can supply the missing replay-critical move choices on the opened 480-letter Finnish misses."
    if any(d["membership"]["B"]["status"] == "EXACT_TEXT_WITNESS" for d in misses if "membership" in d):
        return "Test a ciphertext-only held-row release rule on fresh Finnish W4 practice decks at 480."
    if any(d.get("truly_wrong_unflagged") for d in misses):
        return "Measure whether a ciphertext-only row release can restore a joint replay on the opened 480-letter misses."
    if any(d.get("missing_union_without_one_row_replay") for d in misses):
        return "Test proposal coverage for the missing replay-critical rows on fresh Finnish W4 practice decks at 480."
    return "Test stronger prefix propagation on the 480-letter capped Finnish practice cases."


def bytes_under(path):
    return sum(file.stat().st_size for file in path.rglob("*") if file.is_file())


def retain(frozen, decisions):
    kept = [verify(case[field]) for case in frozen["packets"].values() for field in ("packet", "mask")]
    for spec in frozen["vaults"].values():
        blind.locked(ROOT / spec["path"])
        assert (ROOT / spec["path"]).stat().st_size == spec["bytes"]
        kept.append(spec)
    sources = read(receipt("SOURCES"))["selected"]
    kept.extend(verify(book["raw"]) for book in sources.values())
    kept.extend(verify(item["key"]) for item in decisions.values() if item["key"])
    for phase in ("STAGE2", "STAGE3"):
        grade = read(receipt(phase))
        if grade and "decks" in grade:
            for case in grade["decks"].values():
                diagnostic = case["diagnostic"]
                if diagnostic and isinstance(diagnostic.get("arm_A"), dict):
                    witness = diagnostic["arm_A"].get("witness")
                    if witness:
                        kept.append(verify(witness))
    opened = read(receipt("STAGE2_OPENED")) or {}
    fixed = read(receipt("STAGE2_FIXED_RESET")) or {}
    final = read(receipt("OPENED_FINAL")) or {}
    for result in (*opened.get("results", {}).values(), fixed, final.get("result", {})):
        if result.get("witness"):
            kept.append(verify(result["witness"]))
    retained_paths = {ROOT / spec["path"] for spec in kept}
    removed = 0
    for name in ("inputs", "solve", "logs", "tmp", "assets"):
        path = WORK / name
        if path.exists():
            removed += bytes_under(path)
            rmtree(path)
    for path in (WORK / "sources").iterdir():
        if path not in retained_paths:
            removed += path.stat().st_size
            path.unlink()
    return checkpoint("RETENTION", "RECORDED", retained=kept,
                      kept_bytes=sum(spec["bytes"] for spec in kept), removed_bytes=removed,
                      regeneration=dict(
                          inputs="The retained public source bytes and sealed draw seeds reproduce the "
                                 "packets with sj1902_intake.generate. Evaluator access is needed for seeds.",
                          methods=["scripts/sj1902_intake.py", "scripts/sj1902_run.py",
                                   "scripts/sj1902_grade.py"],
                          replay="Regenerate each case's starts, unions and solver output from its "
                                 "retained packet. Use the original Mac environment and pinned "
                                 "step 1896 assets. No vault access is needed.",
                          commands=[f"python -B scripts/sj1902_close.py replay {case}" for case in decisions],
                          draw_seeds=frozen["vaults"], native=frozen["assets"]))


def finish():
    intake.begin("CLOSEOUT", 10)
    close_start = process_time()
    frozen = read(receipt("PROTOCOL"))
    grade = read(receipt("STAGE2"))
    assert grade and grade["status"] in ("PASS", "FAIL")
    opened = read(receipt("STAGE2_OPENED")) or {}
    fixed = read(receipt("STAGE2_FIXED_RESET")) or {}
    final = read(receipt("OPENED_FINAL")) or {}
    for case, result in opened.get("results", {}).items():
        grade["decks"][case]["diagnostic"]["arm_A"] = result
        grade["decks"][case]["diagnostic"]["exact_text_status"] = result["exact_text_status"]
    if final:
        grade["decks"][final["case"]]["diagnostic"]["arm_A"] = final["result"]
    if fixed:
        diagnostic = grade["decks"][fixed["case"]]["diagnostic"]
        diagnostic["fixed_reset"] = fixed
        if fixed["status"] == "QUALIFYING_KEY":
            diagnostic["arm_A"] = fixed | {"method": "opened fixed-reset replay"}
    english = read(receipt("STAGE3"))
    stages = ["STAGE1"] + (["STAGE3_BLIND"] if english and "decks" in english else [])
    for stage in stages:
        assert read(receipt(stage + "_PUSH"))["commit"]
    decisions = {
        case: read(receipt(f"DECISION_{case}"))
        for stage in stages for case in read(receipt(stage))["decisions"]
    }
    retention = read(receipt("RETENTION"))
    if retention is None:
        retention = retain(frozen, decisions)
    else:
        for item in retention["retained"]:
            if item in frozen["vaults"].values():
                blind.locked(ROOT / item["path"])
            else:
                verify(item)
    sources = read(receipt("SOURCES"))
    finnish_cpu = sum(decisions[case]["solver_cpu_seconds"] for case in frozen["stage1_cases"])
    solver_cpu = sum(d["solver_cpu_seconds"] for d in decisions.values())
    proposer_cpu = sum(d["proposal_cpu_seconds"] for d in decisions.values())
    correction = read(receipt("GUARD_CORRECTION"))
    earlier_cpu = (correction["first_invocation_measured_worker_cpu_seconds"] +
                   correction["correction_invocation_cpu_seconds"]) if correction else 0
    measured = (
        read(receipt("INTAKE"))["cpu_seconds"] +
        read(receipt("DESIGN_PUSH"))["invocation_cpu_seconds"] +
        read(receipt("STAGE0"))["freeze_invocation_cpu_seconds"] +
        sum(read(receipt(stage + "_PUSH"))["invocation_cpu_seconds"] for stage in stages) +
        grade["cpu_seconds"] +
        opened.get("cpu_seconds", 0) +
        fixed.get("cpu_seconds", 0) +
        final.get("cpu_seconds", 0) +
        (english.get("cpu_seconds", 0) if english else 0) +
        earlier_cpu +
        process_time() - close_start
    )
    next_action = next_task(grade)
    tracked = checkpoint(
        "TRACKED_ROW", grade["status"], date="2026-11-27", step=1902,
        solver="1896 CaDiCaL joint 19-start W4 menu union, arm A",
        version=intake.REVISION, supply=480, result=f"{grade['reads']}/4 reads",
        correct={case: data["correct"] for case, data in grade["decks"].items()},
        budget=dict(proposal_cpu_per_case=1100, solver_cpu_per_case=1500,
                    awake=12600, workers=2),
        finnish_solver_cpu_seconds=finnish_cpu, solver_cpu_seconds=solver_cpu,
        proposer_cpu_seconds=proposer_cpu, total_measured_cpu_seconds=measured,
        shuffles={case: ctrl["status"] for case, ctrl in grade["shuffles"].items()},
        source_audit_revision=sources["revision"], eye_run_authorized=False,
        next=next_action)

    summary = outcome_sentence(grade, grade["decks"])
    silence = ("All declared shuffles met the control rule." if all(
        d["qualifying_control"] for d in grade["shuffles"].values()) else
        "The declared shuffles failed the control rule.")
    lines = ["# Sealed Finnish W4 menu-union panel · Step 1902", "", summary, "",
             f"Started {read(receipt('START'))['utc']} UTC. The audit checked "
             f"{sources['paths_examined']:,} committed provenance records. "
             "Four different Finnish editions had no recorded prior draw. The in-flight "
             "step 1901 used a different solver and its source use could not be audited. "
             + link("SOURCES", "Source audit"), "",
             "The frozen solver replayed a 115-letter singleton toy. The generator's separate "
             "known-key control replayed 1,027 letters across all nine messages. "
             + link("PREFLIGHT", "Preflight"), "",
             f"Design `{frozen['design_commit'][:9]}` reached origin before the final draw. "
             f"Input and vault pins reached origin at `{read(receipt('STAGE0'))['freeze_commit'][:9]}` "
             f"before proposals. Blind decisions reached origin at "
             f"`{read(receipt('STAGE1_PUSH'))['commit'][:9]}` before the digest-verified lift. "
             "The frozen 1887 allocation and 1876 copy ties supplied each practice packet. "
             "Each shuffle preserved the crib, sites, copy windows and per-message glyph counts, "
             "and ran its own 19 proposals. The 1896 sizing check admitted arm A. "
             + link("PROTOCOL", "Frozen protocol") + " · " + link("LIFT_FINNISH", "Vault lift"), "",
             "| Case | Effective supply | Flagged rows | Domain product after propagation¹ | Arm A | Correct letters | Solver CPU s |",
             "| --- | ---: | ---: | ---: | --- | ---: | ---: |"]
    for case in decisions:
        d = decisions[case]
        status = label(d["status"])
        g = grade["decks"].get(case) or ((english or {}).get("decks", {}).get(case)) or {}
        score = f"{g['correct']:,}/1,027" if g.get("correct") is not None else "—"
        if g.get("read"):
            status = "Read"
        product = d["domain_product"]
        formatted_product = ("—" if product is None else f"{product:,}" if product < 100000
                             else f"{float(product):.3e}")
        lines.append(f"| {case} | {frozen['packets'][case]['supply']['effective']} | {len(d['flags'])} | "
                     f"{formatted_product} | {status} | {score} | {d['solver_cpu_seconds']:.2f} |")
    lines += ["", ("¹ The displayed product comes from the final searched domain or the rank tier "
                   "that produced a key. Early prefix refutations have zero feasible choices. "
                   "Exact products and row IDs are in the per-case decisions."), "",
              f"{silence} " + link("STAGE2", "Finnish grades and opened checks")]
    if any(case["certificate"] is not None for case in grade["decks"].values()):
        lines.append("Step 1887 Check A certified the recovered letter differences by exact nine-message replay.")
    if grade["status"] == "PASS":
        lines += ["", "The best sealed Finnish practice result moved from 720 to 480 supplied letters."]
    misses = [(case, g) for case, g in grade["decks"].items() if not g["read"]]
    if misses:
        lines += ["", *(diagnosis(case, g) for case, g in misses), ""]
    if opened:
        lines.append(link("STAGE2_OPENED", "Supplemental arm A membership check"))
    if fixed:
        lines.append(link("STAGE2_FIXED_RESET", "Opened fixed-reset row check"))
    if final:
        trials = (final.get("neighborhood") or {}).get("trials")
        if trials:
            lines.append(f"The opened fixed-reset check tested {trials:,} schedules in its declared "
                         "one-, two- and three-row neighborhoods. "
                         + link("OPENED_FINAL", "Final opened membership check"))
        else:
            lines.append(link("OPENED_FINAL", "Final opened membership check"))
    if correction:
        overrun = decisions["S1"]["timing"]["overrun_seconds"]
        lines += ["", f"S1 returned no key and ran {overrun:.2f} CPU seconds past its ceiling before "
                  "the native SAT batch yielded. S1 counts as capped. The Mac CPU sampler treated "
                  "hardware ticks as nanoseconds. The verified conversion enforced the same ceiling "
                  "on later readers. The first blind controller's CPU "
                  "was unavailable after the stop. The total includes its measured worker CPU. "
                  + link("GUARD_CORRECTION", "Budget record")]
    if english and "decks" in english:
        lines += ["", f"The separately sealed English deck read at {english['reads']}/2 supplies. "
                  + link("STAGE3", "English diagnostic")]
        if receipt("ENGLISH_GRADE_WIRING").exists():
            lines.append("The evaluator wrapped the single English answer record in its case mapping "
                         "after rechecking the same vault digest. "
                         + link("ENGLISH_GRADE_WIRING", "Grading adapter"))
        lines += ["", *(diagnosis(case, g) for case, g in english["decks"].items() if not g["read"])]
    else:
        lines += ["", f"The English diagnostic was skipped. {english['reason'] if english else 'No diagnostic ran.'}"]
    retained_witnesses = any("witnesses/" in item["path"] for item in retention["retained"])
    kept_types = ("packets, masks, matched shuffles, relocked vaults, selected public source bytes "
                  "and replay witnesses" if retained_witnesses else
                  "packets, masks, matched shuffles, relocked vaults and selected public source bytes")
    lines += ["", f"Finnish arm A used {finnish_cpu:.2f} CPU seconds. Through closeout, the run recorded "
              f"{solver_cpu:.2f} solver and {measured:.2f} total measured CPU seconds. "
              f"The closeout checkpoint was at {intake.elapsed():.1f} awake seconds. "
              "The Eye Messages have no 480-letter crib. This practice panel authorizes no Eye run.", "",
              f"Kept the {kept_types} for future comparisons ({retention['kept_bytes']:,} bytes). "
              f"Removed {retention['removed_bytes']:,} bytes of task scratch, including all "
              "proposal starts and menu unions. " + link("RETENTION", "Retention manifest"), "",
              f"NEXT: {next_action}", ""]
    REPORT.write_text("\n".join(lines))
    counts = ", ".join(f"{tag} {case['correct']:,}/1,027" if case["correct"] is not None
                       else f"{tag} no key" for tag, case in grade["decks"].items())
    plain = (f"The sealed Finnish panel returned {grade['status']} at 480 supplied letters "
             f"with {grade['reads']} of 4 reads ({counts}).")
    pending = [
        "<!-- BEGIN_SEALJM_1902 -->", "## Step 1902 · SEALJM", "",
        f"{plain} {silence}", "",
        "| Tier / step | Hypothesis and expected observation | Test | Result |",
        "| --- | --- | --- | --- |",
        f"| 1 / 1902 sealed | At least three fresh Finnish decks should read at 480 supplied letters. | "
        f"Four unseen W4 decks, 1887 allocation, 1876 copy ties and independent shuffle proposals. | "
        f"{grade['status']}, {grade['reads']}/4 reads. {silence} [Report](../SEALJM_20261127.md) |",
        "",
        "| UTC date | Step | Solver and version | Known letters and result | Budget |",
        "| --- | --- | --- | --- | --- |",
        f"| 2026-11-27 | 1902 | 1896 W4 joint menu union, arm A, `{intake.REVISION[:9]}` | "
        f"480 supplied, {grade['status']}, {grade['reads']}/4 reads | "
        f"19 starts, 1,100 proposal and 1,500 solver CPU s per case. "
        f"{finnish_cpu:.2f} Finnish solver CPU s. [Receipt](../../results/{OUT.name}/TRACKED_ROW.json) |",
        "", "<!-- END_SEALJM_1902 -->", "",
    ]
    PENDING.parent.mkdir(parents=True, exist_ok=True)
    PENDING.write_text("\n".join(pending))
    checkpoint("CLOSEOUT", "COMPLETE", recorded=pin(receipt("TRACKED_ROW")),
               retention=pin(receipt("RETENTION")), report=pin(REPORT), ledger=pin(PENDING),
               measured_cpu_seconds=tracked["total_measured_cpu_seconds"])
    revision = push("Report the step 1902 sealed Finnish W4 panel",
                    [REPORT, PENDING, OUT, Path(__file__).resolve()] +
                    ([ROOT / "scripts/sj1902_opened.py"] if opened or fixed else []) +
                    ([ROOT / "scripts/sj1902_sparse_replay.cpp"] if final else []))
    print("Report on origin main", revision, flush=True)


def replay_case(case):
    """Rebuild one discarded case in an isolated task-local directory."""
    from sj1902_watchdog import sampled_cpu

    frozen = read(receipt("PROTOCOL"))
    spec = frozen["packets"][case]
    verify(spec["packet"])
    verify(spec["mask"])
    scratch = WORK / "reproductions" / case
    scratch.mkdir(parents=True)
    assets = scratch / "assets"
    assets.mkdir()
    for name, asset in read(intake.PRIOR_FREEZE)["assets"].items():
        target = assets / name
        copy2(checked(asset), target)
        verify(frozen["assets"][name], target)
    for pin_spec in frozen["code"]:
        verify(pin_spec)
    environment(scratch / "tmp")
    deadline = awake() + 4200

    def remaining():
        return deadline - awake()

    with (patch.multiple(blind, WORK=scratch, SCRIPT=Path(__file__).resolve()),
          patch.object(intake, "remaining", remaining),
          patch.object(blind.joint.prior.paired, "task_info", sampled_cpu),
          patch.dict(os.environ, SJ1902_REPLAY_WORK=str(scratch))):
        blind.configure()
        tag = blind.start_id(case)
        entry = blind.joint.prior.prepare(tag, spec)
        proposals = blind.joint.prior.paired.proposals({tag: entry}, "replay")[tag]
        assert proposals["status"] == "COMPLETE"
        domains = blind.joint.domains(tag, read(checked(spec["packet"])),
                                      read(checked(spec["mask"]))["mask"], proposals)
        with patch.multiple(blind.joint, remaining=remaining, RESERVE=blind.RESERVE, task_info=sampled_cpu):
            raw, timing = blind.joint.invoke_solver(
                spec["packet"], domains["arms"]["A"]["input"], case, "A")
        write(scratch / "replay.json", dict(domains=domains, proposals=proposals, solver=raw, timing=timing))


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "worker":
        blind.ties.WORK = Path(os.environ["SJ1902_REPLAY_WORK"])
        blind.ties.worker(*sys.argv[2:])
    elif len(sys.argv) == 3 and sys.argv[1] == "replay":
        replay_case(sys.argv[2])
    else:
        environment(WORK / "tmp")
        finish()
