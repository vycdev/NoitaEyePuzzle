"""Freeze, run, seal and grade the step 2075 synthetic Separator panels."""

import argparse
from pathlib import Path
from statistics import median

from sw2075_setup import (BASELINE, OUT, PROGRAM, ROOT, VERSION, WORK, awake, begin, check,
                          checkpoint, dev_cases, pin, read, verify, write)
from br2061_grade import grade
from dr2012_model import CELLS, MIN_CORRECT, N, SPACE, support
from ft1578_runtime import interruptible
from sw2075_panel import SEEDS, SIZES, TAGS, extension, gate, inputs, pilot, seed
from sw2075_solver import solve
from sz1996_practice import digest

PROTOCOL = OUT / "PROTOCOL.json"


def freeze(end):
    correctness = read(OUT / "STAGE0.json")
    assert correctness and correctness["status"] == "PASS" and not PROTOCOL.exists()
    files = [ROOT / "scripts" / ("sw2075_" + name + ".py") for name in ("setup", "panel", "solver", "run")]
    knobs = dict(cap=1200, slice=10.7, top_k=3, native_top=24, tables=correctness["tables"],
                 site_screen="All move-legal sites from the same starting deck. Native arm A, initial exact "
                 "descent with up to the fixed slice per site, no kicks. Rank by final S, then site ascending.",
                 refinement="Native frozen K, warm-start from each scout deck in order. Equal shares of "
                 "remaining CPU across unattempted top-three sites, with rollover and five CPU seconds "
                 "reserved per sheet for overhead. Stop at the first independently replay-verified zero "
                 "in rank order, after every scout. On failure keep the lowest score and first on a tie.",
                 budget="Sum of reaped native user and system CPU time. Two native processes at most.",
                 reader_seed="First eight SHA-256 bytes, little endian, of namespace/sheet/site/arm/reader",
                 packet="Nine raw glyph bodies, unmarked starting deck, pull move, limits and RNG seed. "
                 "Native trials get the candidate site and zero known letters. No truth fields.",
                 leak_rule=correctness["restriction"])
    check(end)
    checkpoint("PROTOCOL", status="FROZEN", version=VERSION, baseline=BASELINE, program=pin(PROGRAM),
               sources=list(map(pin, files)), known_letters=0, seeds=SEEDS, knobs=knobs,
               inputs=inputs(), stage0=pin(OUT / "STAGE0.json"),
               pilot=dict(dev_sheets={label: spec for label, _, spec in dev_cases()}, errors=24,
                          required_rank_one=6, required_reads=5),
               gate=dict(name="P19", tag_sizes=dict(zip(TAGS, SIZES, strict=True)), errors=24,
                         controls=["Histogram/opening-matched synthetic W4 using frozen generator with up to "
                                   "four attempts per parent in tag order and its parent's input deck and move.",
                                   "No-double glyph shuffle of the same fresh parent, with the same deck and move.",
                                   "Independent legal Separator key of the same support encrypting that parent's "
                                   "text. Supply the parent's deck and move.",
                                   "A separately drawn fresh size-12 practice sheet with its 24-card scramble. "
                                   "Supply an independently drawn different legal move of the same size."],
                         required_reads=3, wrong_site_zero_allowed=False, control_keys_allowed=0,
                         read=f"At least {MIN_CORRECT}/{CELLS} correct names and an independently verified "
                         "legal named key re-encrypting all nine bodies. Count fully identical texts separately.",
                         sealing="Commit packet and evaluator hashes before running. Seal all native input and "
                         "output file hashes before reading any evaluator answer for grading."),
               extension=dict(site_errors=[32, 48], site_slice=6.5, site_cap=650, edits=[1, 2, 4],
                              edits_deck_errors=16, edits_cap=160, total_cap=1800,
                              edits_rule="Sample disjoint pull-entry transpositions within the moved support "
                              "and require original size and legal planted reader bank."))


def git_freeze():
    plan = read(PROTOCOL)
    assert plan and plan["status"] == "FROZEN"
    for spec in (plan["program"], plan["stage0"], *plan["sources"], *plan["knobs"]["tables"]):
        verify(spec)
    return plan


def panel(stage, tasks, plan, end, fragments=None):
    parent = WORK / stage.lower()
    commitments = {}
    for label, task in tasks.items():
        check(end)
        solver, evaluator = parent / "solver" / label, parent / "evaluator"
        solver.mkdir(parents=True, exist_ok=True)
        evaluator.mkdir(exist_ok=True)
        packet, answer = solver / "packet.json", evaluator / f"{label}.json"
        assert not packet.exists() and not answer.exists()
        write(packet, task["packet"])
        write(answer, task)
        cap, slice_s = plan["knobs"]["cap"], plan["knobs"]["slice"]
        if stage == "STAGE3":
            ext = plan["extension"]
            cap = ext["edits_cap"] if "site" in task["packet"] else ext["site_cap"]
            slice_s = ext["site_slice"]
        commitments[label] = dict(cap=cap, slice=slice_s, packet=pin(packet), answer=pin(answer))
    if fragments is not None:
        write(parent / "fragments.json", fragments)
    checkpoint(f"{stage}_INPUTS", status="COMMITTED_BEFORE_RUN", protocol=pin(PROTOCOL),
               sheets=commitments, fragments=pin(parent / "fragments.json") if fragments is not None else None)
    # Only the packet pins and budgets go into the runner.
    specs = {label: {k: spec[k] for k in ("packet", "cap", "slice")} for label, spec in commitments.items()}
    sealed = {}

    def save(label, folder, result):
        path = folder / "sealed.json"
        write(path, result)
        sealed[label] = pin(path)
        checkpoint(f"{stage}_PROGRESS", status="RUNNING", sealed=sealed)
        print(label, "solver CPU seconds", result["cpu_s"], flush=True)

    del tasks
    solve(specs, plan["knobs"], end, save)
    assert sealed.keys() == commitments.keys()
    seal = checkpoint(f"{stage}_SEAL", status="SEALED_BEFORE_GRADING", sheets=sealed)
    rows = {}
    for label, spec in commitments.items():
        check(end)
        data = read(ROOT / verify(spec["answer"])["path"])
        result = read(ROOT / verify(seal["sheets"][label])["path"])
        rows[label] = grade_sheet(label, data, result, parent / "evaluator")
    return rows


def grade_sheet(label, data, result, evaluator):
    case, packet = data["case"], data["packet"]
    selected = result["selected"]
    site = selected["site"]
    pure = [r for r in result["jobs"] if r["arm"] == "A"]
    refinements = [r for r in result["jobs"] if r["arm"] == "K"]
    if pure:
        assert len(pure) == result["legal_count"] and len({r["site"] for r in pure}) == len(pure)
    actual = None if data["control"] else case["key"]["sites"][SPACE]
    spec = dict(case=case, move=packet["move"], deck=packet["deck"], site=site,
                reader_seed=seed(label, site, selected["arm"], "reader"),
                arm=selected["arm"], errors=data["errors"], role=data["role"])
    rated, deck, certificate = grade(spec, dict(selected, answer_sha256=digest(spec)))
    assert bool(result["zero_sites"]) == (selected["score"] == 0) == rated["legal_key"]
    final = evaluator / f"{label}.final.json"
    write(final, dict(final_deck=deck, final_site=site, score=selected["score"],
                      named_certificate=certificate, selected=selected))
    return dict(cpu_s=result["cpu_s"], legal_count=result["legal_count"],
                wrong_site_zeros=[s for s in result["zero_sites"] if actual is not None and s != actual],
                zero_sites=result["zero_sites"], control=data["control"],
                ranks=result["rank"], planted_site=actual,
                planted_rank=result["rank"].index(actual) + 1 if actual in result["rank"] else None,
                winning_site=site, score=selected["score"], legal_key=rated["legal_key"],
                initial_wrong=rated.get("initial_wrong"), wrong_left=rated.get("wrong_left"),
                correct_chars=rated["correct_chars"], read=rated["exact_read"], identical=rated["exact_text"],
                replayed_bodies=rated["replayed_bodies"], certified_differences=rated["certified_differences"],
                scout_scores={str(r["site"]): r["score"] for r in pure},
                repairs=[{key: r[key] for key in ("site", "score", "cpu_s", "cap")} for r in refinements],
                move_support=support(dict(row=packet["move"])),
                move_edits=case.get("move_edits"), final=pin(final))


def summary(rows):
    plants = [r for r in rows.values() if not r["control"]]
    controls = [r for r in rows.values() if r["control"]]
    return dict(rows=rows, cpu_s=round(sum(r["cpu_s"] for r in rows.values()), 6),
                median_legal_sites=median(r["legal_count"] for r in rows.values()),
                plants=len(plants), rank_one=sum(r["planted_rank"] == 1 for r in plants),
                reads=sum(r["read"] for r in plants), identical=sum(r["identical"] for r in plants),
                wrong_site_zero_sheets=sum(bool(r["wrong_site_zeros"]) for r in plants),
                controls=len(controls), control_keys=sum(r["legal_key"] for r in controls))


def run():
    plan = git_freeze()
    end = begin("STAGE1")
    pilot_stats = summary(panel("STAGE1", pilot(), plan, end))
    thresholds = plan["pilot"]
    passed = (pilot_stats["rank_one"] >= thresholds["required_rank_one"]
              and pilot_stats["reads"] >= thresholds["required_reads"])
    checkpoint("STAGE1", status="PASS" if passed else "FAIL", **pilot_stats)
    if not passed:
        checkpoint("STAGE2", status="NOT_RUN_PILOT_FAILED")
        checkpoint("STAGE3", status="NOT_RUN_PILOT_FAILED")
        return

    end = begin("STAGE2")
    tasks, fragments = gate(plan["inputs"], end)
    gate_stats = summary(panel("STAGE2", tasks, plan, end, fragments))
    passed = (gate_stats["reads"] >= plan["gate"]["required_reads"]
              and gate_stats["wrong_site_zero_sheets"] == gate_stats["control_keys"] == 0)
    checkpoint("STAGE2", status="P19_PASS" if passed else "P19_FAIL", **gate_stats)

    if end - awake() < plan["extension"]["total_cap"] + 60:
        checkpoint("STAGE3", status="NOT_RUN_TIME_RESERVATION", remaining_awake_s=round(end - awake(), 3))
        return
    end = begin("STAGE3")
    tasks, fragments = extension(plan["inputs"], fragments, end)
    ext_stats = summary(panel("STAGE3", tasks, plan, end, fragments))
    assert ext_stats["cpu_s"] <= plan["extension"]["total_cap"]
    checkpoint("STAGE3", status="REPORT_ONLY", **ext_stats)


def retained():
    begin("RETAINED", reserve=45)
    files = [pin(path) for path in sorted(WORK.rglob("*")) if path.is_file()]
    total = sum(row["bytes"] for row in files)
    assert total < 1 << 30
    checkpoint("RETAINED", status="KEPT", files=len(files), bytes=total,
               manifest_sha256=digest(files), build=[pin(PROGRAM), pin(PROTOCOL)],
               answer_and_deck_dirs=[str(path.relative_to(ROOT))
                                     for path in sorted(WORK.glob("stage*/evaluator"))],
               recipe="Use the pinned setup and run scripts with the protocol's draw namespace, source inputs "
               "and retained packet and seal indexes. CPU timing and wall-clock deadline fields vary on replay.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("action", choices=("freeze", "run", "retain"))
    action = parser.parse_args().action
    interruptible()
    if action == "freeze":
        freeze(begin("FREEZE"))
    elif action == "run":
        try:
            run()
        except Exception as exc:
            checkpoint("RUN_ERROR", status="INTERRUPTED", error=repr(exc))
            raise
    else:
        retained()
