"""Rebuild the frozen joint SAT solver and run the scaled Separator puzzle checks."""

from collections import deque
from math import exp, log
from random import Random
from statistics import linear_regression, median, quantiles
from pathlib import Path
import json
import shutil
import signal
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results/jointred_2035_20261128"
GEN = OUT / "generated"
BUILD = GEN / "build/jx2032"
PREVIOUS = ROOT / "results/jointscale_2032_20261128"
FROZEN_COMMIT = "c09967e91"
AWAKE_CAP = 12600
CLOSEOUT = 240


def runtime():
    sys.path[:0] = [str(BUILD), str(BUILD.parent)]
    import ft1578_runtime as rt
    rt.ROOT = ROOT
    return rt


def preflight():
    sys.path.insert(0, str(ROOT / "scripts"))
    import ft1578_runtime as rt
    rt.environment(GEN / "tmp")
    actual = rt.free_disk()
    if not (OUT / "START.json").exists():
        rt.write(OUT / "START.json", dict(start_utc=rt.utc(), start_awake=rt.awake(),
                                          cap_awake_s=AWAKE_CAP, worker_limit=2,
                                          clock="CLOCK_UPTIME_RAW", initial_free_bytes=actual))
    started("ARCHIVE")
    old = rt.read(PREVIOUS / "FREEZE.json")
    import pysat
    import pysolvers
    assert pysat.__version__ == old["backend_version"]
    rt.verify(old["backend_module"], Path(pysolvers.__file__))
    BUILD.mkdir(parents=True, exist_ok=True)
    rebuilt = []
    for spec in old["sources"]:
        source = ROOT / spec["frozen"]["path"]
        dest = BUILD / source.name
        if source.is_file():
            rt.verify(spec["frozen"], source)
            shutil.copyfile(source, dest)
        else:
            with dest.open("wb") as output:
                subprocess.run(["git", "show", f"{FROZEN_COMMIT}:{spec['source']['path']}"],
                               cwd=ROOT, stdout=output, check=True)
        rebuilt.append(rt.verify(spec["frozen"], dest))
    # Load the copied files even though the bootstrap used the checkout runtime.
    del sys.modules["ft1578_runtime"]
    rt = runtime()
    import jx2032_run as old_run
    old_run.BUILD = BUILD.parent
    archive = old_run.archived()
    expected = rt.read(PREVIOUS / "STAGE0_ARCHIVE.json")
    assert (archive["tag"], archive["cells"], archive["messages"]) == (
        expected["tag"], expected["cells"], expected["messages"])
    mark("ARCHIVE", status="pass", frozen_commit=FROZEN_COMMIT,
         build_sources=rebuilt, replay=archive, free_bytes=actual)
    started("TOYS")
    from jx2032_oracle import audit
    toy = audit(check)
    expected = rt.read(PREVIOUS / "STAGE0.json")
    assert json.loads(json.dumps(toy)) == expected["toy"]
    mark("TOYS", status="pass", sheets=len(toy), reset_move_pairs=expected["enumeration_pairs"],
         legal_named_keys=expected["named_key_count"], learned_clauses=expected["checked_clauses"],
         oracle=toy)


def check():
    import ft1578_runtime as rt
    now = rt.awake()
    if now >= deadline():
        raise TimeoutError("3.5-hour measured awake limit, less the closeout reserve")
    return now


def deadline():
    import ft1578_runtime as rt
    return rt.read(OUT / "START.json")["start_awake"] + AWAKE_CAP - CLOSEOUT


def mark(label, **row):
    import ft1578_runtime as rt
    record = dict(utc=rt.utc(), awake_s=round(rt.awake()-rt.read(OUT / "START.json")["start_awake"], 3),
                  **row)
    rt.write(OUT / f"{label}.json", record)
    print(label, record.get("status"), record["awake_s"], flush=True)


def started(label, **row):
    check()
    mark(label + "_START", status="running", **row)


PACKETS, ANSWERS, RUNS = (GEN / name for name in ("packets", "answers", "runs"))
PILOT_CAP, LADDER_CAP, MULTIPLICITY_CAP = 600, 900, 300


def save_sheet(label, packet, answer=None):
    import ft1578_runtime as rt
    p_path = PACKETS / f"{label}.json"
    rt.write(p_path, packet)
    saved = dict(packet=rt.pin(p_path))
    if answer is not None:
        a_path = ANSWERS / f"{label}.json"
        rt.write(a_path, answer)
        saved["evaluator"] = rt.pin(a_path)
    return saved


def degeneracy():
    from itertools import pairwise
    import ft1578_runtime as rt
    from jr2035_model import scan_unrestricted
    from jx2032_model import encrypt, random_key, reencrypt, seed, width

    spec = rt.read(PREVIOUS / "DIAGNOSTIC_INPUTS.json")["inputs"]["diagnostic-27-en"]["packet"]
    rt.verify(spec)
    packet = rt.read(ROOT / spec["path"])
    n, k, cap = (packet[name] for name in ("n", "readers", "word_cap"))
    assert n == k == 27 and not packet["separated"]
    draw_seed = seed("jr2035/27-reader-degeneracy")
    rng = Random(draw_seed)
    rows = []
    for _ in range(3):
        key = random_key(rng, n, k, width(n), separated=False)
        text = scan_unrestricted(packet["ciphertext"], key)
        assert encrypt(text, **key) == packet["ciphertext"]
        longest = max(len(word) for body in text for word in bytes(body).split(bytes([k-1])))
        doubles = sum(a == b == k-1 for row in text for a, b in pairwise(row))
        legal = reencrypt(packet, key) is not None
        assert legal == (longest <= cap and doubles == 0)
        rows.append(dict(deck=key["deck"], row=key["row"], readers=k, cells=sum(map(len, text)),
                         replay=True, longest_letter_run=longest, double_spaces=doubles, legal=legal))
    mark("DEGENERACY", status="complete", packet=spec, seed=draw_seed, rows=rows,
         decodes=len(rows), satisfy_space_rules=sum(row["legal"] for row in rows))


def stage0():
    import ft1578_runtime as rt
    from jr2035_model import RUNGS, classes, frame, practice
    from jr2035_solver import schedule_clause
    from jx2032_model import CO_PROTOCOL, GEOMETRY, corpus, inverse, source_specs
    from jx2032_v1 import BACKEND, Formula
    from pysat.solvers import Solver

    assert all(rt.read(OUT / f"{label}.json")["status"] == "pass" for label in ("ARCHIVE", "TOYS"))
    started("STAGE0")
    old = rt.read(PREVIOUS / "FREEZE.json")
    sources = {}
    for label, spec in old["sources_spec"].items():
        assert spec == source_specs()[label]
        corpus(label)
        sources[label] = spec
    rt.verify(old["geometry"], GEOMETRY)
    rt.verify(old["source_archive_protocol"], CO_PROTOCOL)
    degeneracy()

    merge = {lang: {str(frame(n)["readers"]): classes(lang, frame(n)["readers"])[1] for n in RUNGS}
             for lang in ("en", "fi")}
    mark("GENERATOR", status="frozen before draws", sources=sources,
         merge_method="Least-loaded deterministic frequency merge on book zero. Full alphabet is identity.",
         merges=merge, space_rule="No adjacent spaces or runs longer than 20 letters",
         frames=[frame(n) for n in RUNGS], counting_rule="Step 2032 nominal banks, deck, named readers, support and derangement")
    rows = []
    for band, n in enumerate(RUNGS):
        for lang in ("en", "fi"):
            check()
            label = f"check-{n}-{lang}"
            packet, answer, source = practice(n, label, lang, 0, band, check)
            with Solver(name=BACKEND) as solver:
                formula = Formula(solver, packet, (frame(n)["moved"],))
                traces = [[answer["sites"][token] for token in body] for body in answer["plaintext"]]
                projection = formula.projection(inverse(answer["row"]), inverse(answer["deck"]), traces)
                bank = set(answer["sites"])
                assumptions = [*projection, *(lit if p in bank else -lit
                                               for p, lit in enumerate(formula.bank))]
                assert solver.solve(assumptions=assumptions)
                assert not list(formula.links(*formula.values(solver.get_model())))
                if not rows:
                    block = schedule_clause(formula, (traces, bank))
                    assert all(solver.get_model()[abs(lit)-1] == -lit for lit in block)
                    formula.add(block)
                    assert not solver.solve(assumptions=assumptions)
            rows.append(dict(label=label, source=source, roundtrip=True, joint_chart=True,
                             **save_sheet(label, packet, answer)))
    mark("STAGE0", status="pass", roundtrips=len(rows), sheets=rows, space_block_control="pass")


def definitions():
    from jr2035_model import RUNGS
    pilot = [dict(n=n, lang=lang, band=2+i, control=True, label=f"pilot-{n}-{lang}")
             for i, n in enumerate(RUNGS[:2]) for lang in ("en", "fi")]
    ladder = {str(n): [dict(n=n, lang=lang, band=4+2*i+j, control=j==0,
                            label=f"rung-{n}-{lang}{j+1}")
                       for j in range(2) for lang in ("en", "fi")]
              for i, n in enumerate(RUNGS)}
    return dict(pilot=pilot, ladder=ladder)


def freeze():
    import ft1578_runtime as rt
    assert rt.read(OUT / "STAGE0.json")["status"] == "pass"
    check()
    paths = [rt.pin(Path(__file__).resolve()), rt.pin(ROOT / "scripts/jr2035_model.py"),
             rt.pin(ROOT / "scripts/jr2035_solver.py")]
    for item in paths:
        shutil.copyfile(ROOT / item["path"], BUILD.parent / Path(item["path"]).name)
        rt.verify(item, BUILD.parent / Path(item["path"]).name)
    mark("FREEZE", status="frozen", solver="jx2032-v1", commit_source=FROZEN_COMMIT,
         software=paths, generator=rt.pin(OUT / "GENERATOR.json"),
         original_build=[rt.pin(BUILD / Path(item["frozen"]["path"]).name)
                         for item in rt.read(PREVIOUS / "FREEZE.json")["sources"]],
         search_inputs=["nine synthetic glyph bodies", "deck size", "reader count",
                        "move size", "reader separation and word limits"],
         budgets_cpu_s=dict(pilot=PILOT_CAP, ladder=LADDER_CAP, multiplicity=MULTIPLICITY_CAP),
         pilot_gate="All four shuffles keyless (unsat or CPU-capped) and at least one of two "
                    "plants recovered at either rung. Start the ladder at the smallest passing pilot rung.",
         ladder_gate="At least three of four recoveries to continue. Report any shuffle witness.",
         success="Legal nine-body replay and exact planted reading under one global bijection, "
                 "spaces fixed. Track exact coordinate key and different-text legal witnesses separately.",
         seals="Packets and evaluator keys separate. Seal worker output hashes before grading.",
         interval="OLS of log rung medians on deck size. Use a conditional within-rung bootstrap "
                  "of successful cases for the 95% interval. Single-worker CPU per sheet.",
         multiplicity="Rebuild a successful chart with saved external lazy clauses, block its "
                      "physical space schedule, then run for 300 additional CPU seconds. "
                      "Backend-internal clauses are rebuilt.",
         case_plan=definitions())


def draw(phase, rows, cap):
    from jr2035_model import frame, practice
    from jx2032_model import shuffle
    jobs, records = [], {}
    for row in rows:
        label, n, lang, band = [row[k] for k in ("label", "n", "lang", "band")]
        packet, answer, source = practice(n, label, lang, 1, band, check)
        records[label] = save_sheet(label, packet, answer) | dict(source=source)
        job = dict(label=label, packet=str(PACKETS / f"{label}.json"), widths=[frame(n)["moved"]],
                   role="practice", cap=cap, capture=cap==LADDER_CAP)
        jobs.append(job)
        if row["control"]:
            control_label = label+"-shuffle"
            control, detail = shuffle(packet, control_label)
            records[control_label] = save_sheet(control_label, control) | dict(source=detail, parent=label)
            jobs.append(job | dict(label=control_label, packet=str(PACKETS / f"{control_label}.json"),
                                   role="shuffle", capture=False))
    mark(phase + "_INPUTS", status="sealed inputs", cases=records)
    return jobs


def run_jobs(jobs, stop):
    import ft1578_runtime as rt

    queue, active, done = deque(jobs), {}, {}
    try:
        while queue or active:
            while queue and len(active) < 2 and rt.awake() < stop:
                job = queue.popleft()
                label = job["label"]
                folder = RUNS / label
                folder.mkdir()
                output = folder / "result.json"
                path = folder / "job.json"
                rt.write(path, job | dict(output=str(output), deadline=stop))
                active[label] = (rt.Child("jr2035_run.py", ["worker", path], folder / "worker.log",
                                          stop-rt.awake()), output, job["cap"])
            if not active:
                break
            for label, (child, output, cap) in list(active.items()):
                receipt = child.poll()
                if receipt is None:
                    continue
                del active[label]
                row = rt.read(output) or {}
                used = receipt["cpu_seconds"]
                code = receipt["returncode"]
                if receipt["watchdog"] == "memory":
                    row.update(status="memory limit", partial_statistics=True)
                elif receipt["watchdog"] == "time" or (rt.awake() >= stop and used < cap-1):
                    row.update(status="awake deadline", partial_statistics=True)
                elif code in (-signal.SIGXCPU, -signal.SIGKILL) and used >= cap-1:
                    if row.get("status") != "key":
                        row.update(status="cap", partial_statistics=True)
                elif code:
                    raise RuntimeError(f"{label} exited {code}. See {output.parent/'worker.log'}")
                row.update(cpu_process_s=used, worker=receipt, cpu_cap_s=cap)
                rt.write(output, row)
                done[label] = row
                print(label, row.get("status"), round(used,3), flush=True)
            if active:
                time.sleep(1)
    finally:
        for child, _, _ in active.values():
            child.poll("interrupted")
    return done


def grade(phase, jobs, done):
    import ft1578_runtime as rt
    from jx2032_model import equivalence, reencrypt

    mark(phase+"_SEAL", status="outputs sealed before grading",
         outputs={label: rt.pin(RUNS/label/"result.json") for label in done})
    rows = []
    for job in jobs:
        label = job["label"]
        packet = rt.read(job["packet"])
        row = (done.get(label) or dict(status="awake deadline")) | dict(
            label=label, role=job["role"], n=packet["n"], cap_cpu_s=job["cap"])
        witness = row.pop("witness", None)
        row.update(legal_key=False, equivalent=False, exact_key=False, alternative=False)
        if witness is not None:
            assert row["status"] == "key"
            assert sum(a != b for a, b in enumerate(witness["row"])) == job["widths"][0]
            decoded = reencrypt(packet, witness)
            assert decoded is not None
            row["legal_key"] = True
            row["replayed_bodies"] = len(decoded)
            row["replayed_cells"] = sum(map(len, decoded))
            if job["role"] == "practice":
                answer = rt.read(ANSWERS/f"{label}.json")
                naming = equivalence(decoded, answer["plaintext"], packet["readers"])
                row["equivalent"] = naming is not None
                row["alternative"] = naming is None
                row["exact_key"] = (naming is not None and
                                    all(witness[k] == answer[k] for k in ("deck", "row")) and
                                    set(witness["sites"]) == set(answer["sites"]) and
                                    all(witness["sites"][a] == answer["sites"][b] for a, b in naming.items()))
                space = packet["readers"]-1
                row["space_matches"] = sum((a==space) == (b==space)
                                           for x, y in zip(decoded, answer["plaintext"], strict=True)
                                           for a, b in zip(x, y, strict=True))
        rows.append(row)
    return rows


def totals(rows):
    practice = [r for r in rows if r["role"] == "practice"]
    shuffles = [r for r in rows if r["role"] == "shuffle"]
    timings = [r["cpu_process_s"] for r in practice if r["equivalent"]]
    return dict(practice=len(practice), recovered=len(timings), exact_keys=sum(r["exact_key"] for r in practice),
                alternatives=sum(r["alternative"] for r in practice),
                shuffles=len(shuffles), shuffle_keys=sum(r["legal_key"] for r in shuffles),
                all_shuffles_keyless=all(r["status"] in ("cap", "unsat") for r in shuffles),
                complete=all(r["status"] in ("cap", "unsat", "key") for r in rows),
                practice_caps=sum(r["status"] == "cap" for r in practice),
                shuffle_caps=sum(r["status"] == "cap" for r in shuffles),
                recovered_cpu_s=timings,
                cpu_process_s=sum(r.get("cpu_process_s", 0) for r in rows))


def stage1(frozen):
    started("STAGE1", cap_cpu_s=PILOT_CAP, jobs=8)
    jobs = draw("PILOT", frozen["case_plan"]["pilot"], PILOT_CAP)
    rows = grade("PILOT", jobs, run_jobs(jobs, deadline()))
    rungs = {str(n): totals([r for r in rows if r["n"] == n]) for n in (31, 39)}
    passing = [int(n) for n, row in rungs.items() if row["recovered"] >= 1]
    passed = bool(passing) and all(row["all_shuffles_keyless"] for row in rungs.values())
    mark("STAGE1", status="pass" if passed else "stop", pilot_pass=passed,
         lowest_passing_n=min(passing) if passed else None, rungs=rungs, rows=rows)
    return min(passing) if passed else None


def projection(passing):
    if len(passing) < 2:
        return dict(status="unavailable", reason="fewer than two passing four-sheet rungs")
    sizes = [n for n, _ in passing]
    recovered = [row["recovered_cpu_s"] for _, row in passing]
    # A passing rung has at most one unrecovered sheet. Its four-sheet median is observed
    # when the cap is later than all successful reads, or when a competing reading ends it.
    times = [median(samples if len(samples) == 4 else sorted(samples)[1:])
             for samples in recovered]
    slope, intercept = linear_regression(sizes, [log(t) for t in times])
    rng = Random(2035)
    draws = []
    for _ in range(2000):
        y = []
        for samples in recovered:
            picked = sorted(rng.choices(samples, k=len(samples)))
            y.append(log(median(picked if len(picked) == 4 else picked[1:])))
        a, b = linear_regression(sizes, y)
        draws.append(exp(83*a+b))
    qs = quantiles(draws, n=100, method="inclusive")
    value = exp(83*slope+intercept)
    return dict(status="fit", passing_sizes=sizes, median_cpu_s=times,
                slope=slope, intercept=intercept, predicted_83_cpu_s=value,
                interval_95_cpu_s=[(qs[1]+qs[2])/2, (qs[96]+qs[97])/2],
                predicted_single_sheet_hours=value/3600,
                interval_method="Conditional within-rung case bootstrap. Wide extrapolation and "
                                "between-rung model error are outside this interval.")


def stage2(frozen, lowest):
    from jr2035_model import RUNGS

    started("STAGE2")
    if lowest is None:
        mark("STAGE2", status="gated", rungs={}, highest_passing_n=None, fit=projection([]))
        return None, []
    rungs, passing, selected, ended = {}, [], [], "complete"
    for n in RUNGS[RUNGS.index(lowest):]:
        stop = deadline() - (MULTIPLICITY_CAP+45 if passing else 0)
        if check() >= stop:
            ended = "awake deadline"
            break
        phase = f"RUNG_{n}"
        started(phase, cap_cpu_s=LADDER_CAP, jobs=6)
        jobs = draw(phase, frozen["case_plan"]["ladder"][str(n)], LADDER_CAP)
        rows = grade(phase, jobs, run_jobs(jobs, stop))
        result = rungs[str(n)] = totals(rows)
        mark(phase, status="complete" if result["complete"] else "incomplete",
             rows=rows, summary=result)
        if not result["complete"]:
            ended = "awake deadline" if any(r["status"] == "awake deadline" for r in rows) else "worker limit"
            break
        if result["recovered"] < 3:
            break
        passing.append((n, result))
        selected = [r["label"] for r in rows if r["equivalent"]][:2]
    fit = projection(passing)
    highest = passing[-1][0] if passing else None
    mark("STAGE2", status=ended, rungs=rungs, highest_passing_n=highest, fit=fit)
    if fit["status"] == "fit" and fit["predicted_single_sheet_hours"] <= 40:
        mark("LONGJOB_PROPOSAL", status="draft for lane 3", solver="jx2032-v1", n=83,
             workers=2, fit=fit, scope="Synthetic only. One worker per sheet, two sheets in parallel.")
    return highest, selected


def stage3(n, selected):
    import ft1578_runtime as rt
    from jr2035_model import frame
    from jx2032_model import equivalence, reencrypt

    started("STAGE3")
    if n is None:
        mark("STAGE3", status="gated", reason="no passing four-sheet rung",
             tested_sheets=0, readings_observed=None)
        return
    jobs = []
    for label in selected:
        baseline = RUNS/label/"result.json"
        learned = RUNS/label/"lazy_clauses.json"
        jobs.append(dict(label=label+"-multiplicity", packet=str(PACKETS/f"{label}.json"),
                         baseline=str(baseline), learned=str(learned), widths=[frame(n)["moved"]],
                         cap=MULTIPLICITY_CAP))
        assert baseline.is_file() and learned.is_file()
    done = run_jobs(jobs, deadline())
    mark("MULTIPLICITY_SEAL", status="outputs sealed before grading",
         outputs={label: rt.pin(RUNS/label/"result.json") for label in done})
    rows = []
    for job in jobs:
        packet = rt.read(job["packet"])
        first = rt.read(job["baseline"])["witness"]
        result = done.get(job["label"]) or dict(status="awake deadline")
        readings = [reencrypt(packet, first)]
        assert readings[0] is not None
        for witness in result.pop("witnesses", []):
            assert sum(a != b for a, b in enumerate(witness["row"])) == job["widths"][0]
            text = reencrypt(packet, witness)
            assert text is not None
            assert all(equivalence(text, seen, packet["readers"]) is None for seen in readings)
            readings.append(text)
        rows.append(result | dict(label=job["label"], readings=len(readings),
                                  different_schedule_readings=len(readings)-1))
    alternative = any(row["readings"] > 1 for row in rows)
    mark("STAGE3", status="complete" if all(r["status"] in ("cap", "unsat") for r in rows)
         else "incomplete", n=n, rows=rows, tested_sheets=len(rows),
         readings_observed=sum(r["readings"] for r in rows),
         has_distinct_reading=alternative, ranking_needed=alternative,
         inference="An alternative disproves uniqueness on its sheet. Exhausting scheduled alternatives "
                   "only proves uniqueness of the space schedule, and caps leave even that unresolved.")


def retention():
    import ft1578_runtime as rt

    if (GEN/"tmp").exists():
        shutil.rmtree(GEN/"tmp")
    groups = {}
    for name in ("build", "packets", "answers", "runs"):
        files = [rt.pin(path) for path in sorted((GEN/name).rglob("*")) if path.is_file()]
        groups[name] = dict(bytes=sum(row["bytes"] for row in files), file_count=len(files), files=files)
    size = sum(group["bytes"] for group in groups.values())
    mark("RETAINED", status="retained", owned_bytes=size, groups=groups,
         large_disposable_scratch_remaining=False)


def main():
    command = sys.argv[1]
    if command == "preflight":
        preflight()
        return
    rt = runtime()
    if command == "worker":
        from jr2035_solver import worker
        worker(rt.read(sys.argv[2]))
        return
    rt.environment(GEN/"tmp")
    for directory in (PACKETS, ANSWERS, RUNS):
        directory.mkdir(parents=True, exist_ok=True)
    if command == "stage0":
        stage0()
        return
    if command == "freeze":
        freeze()
        return
    if command == "retention":
        retention()
        return
    if command != "run":
        raise ValueError(command)
    frozen = rt.read(OUT/"FREEZE.json")
    for spec in frozen["software"]:
        rt.verify(spec)
        rt.verify(spec, BUILD.parent/Path(spec["path"]).name)
    for spec in frozen["original_build"]:
        rt.verify(spec)
    rt.verify(frozen["generator"])
    rt.interruptible()
    phase = "STAGE1"
    try:
        lowest = stage1(frozen)
        phase = "STAGE2"
        highest, selected = stage2(frozen, lowest)
        phase = "STAGE3"
        stage3(highest, selected)
    except TimeoutError as error:
        mark(phase, status="awake deadline", reason=str(error))
    retention()


if __name__ == "__main__":
    main()
