"""Independently verify and optionally lift candidates from the W415 chart walk."""

import argparse
import subprocess
from collections import Counter
from itertools import pairwise, product
from random import Random

from support import ANCHOR, GEN, OUT, ROOT, complete_witness, cpu, load, save, sha
from fixed_chart import history
from guarded import engine, model_holds, timed_solve
from onehot import decode
from calibrate import as_packet, bases, frames

SOURCE = ROOT / "scripts/work/W415/chart_walk.cpp"
EXE = GEN / "chart_walk"
PHASES = (0, 1, 2)


def compile_walk():
    subprocess.run(["clang++", "-std=c++17", "-O3", "-Wall", "-Wextra",
                    str(SOURCE), "-o", str(EXE)], check=True)


def input_rows(frame):
    lines = [str(len(frame))]
    for row in frame.values():
        lines.append(f"{len(row)} " + " ".join(str(g) for _, triple in row for g in triple))
    return "\n".join(lines) + "\n"


def text_chart(chart):
    return " ".join(map(str, chart)) + "\n"


def substitutions(tape, chart, path):
    edits = 0
    for (_, word), (before, after) in zip(tape, pairwise(path), strict=True):
        target = Counter((0, 1, 2))
        target[before] += 1
        target[after] -= 1
        actual = Counter(chart[g] for g in word)
        edits += sum((actual - target).values())
    return edits


def independent_score(frame, chart, exhaustive=False):
    score = 0
    for tape in frame.values():
        if exhaustive:
            score += min(substitutions(tape, chart, path)
                         for path in product(range(3), repeat=len(tape) + 1))
            continue
        profiles = [Counter(chart[g] for g in triple) for _, triple in tape]
        best = {0: 0, 1: 0, 2: 0}
        for profile in profiles:
            best = {
                out: min(cost + sum(max(0, profile[c] - 1 - (c == current) + (c == out))
                                    for c in range(3)) for current, cost in best.items())
                for out in range(3)
            }
        score += min(best.values())
    return score


def qualification(pinned):
    rng = Random(415399)
    count = 0
    labels = (0, 1, 2, ANCHOR)
    examples = [(triple,) for triple in product(labels, repeat=3)]
    examples.extend(tuple(tuple(rng.choice(labels) for _ in range(3)) for _ in range(3))
                    for _ in range(24))
    for example in examples:
        frame = {"0:0": tuple((3 * i, triple) for i, triple in enumerate(example))}
        charts = []
        for assignment in product(range(3), repeat=3):
            chart = pinned.copy()
            for glyph, color in zip(labels[:3], assignment, strict=True):
                chart[glyph] = color
            charts.append(chart)
        data = input_rows(frame) + str(len(charts)) + "\n" + "".join(map(text_chart, charts))
        run = subprocess.run([EXE, "score"], input=data, text=True, capture_output=True,
                             check=True, timeout=10)
        values = list(map(int, run.stdout.splitlines()))
        expected = [independent_score(frame, chart, exhaustive=True) for chart in charts]
        assert values == expected
        assert values == [independent_score(frame, chart) for chart in charts]
        count += len(values)
    return count


def witness_from_chart(frame, chart):
    if set(chart) != {0, 1, 2}:
        return None
    chart = dict(enumerate(chart))
    paths = {key: history(row, chart) for key, row in frame.items()}
    if not all(path is not None for path in paths.values()):
        return None
    return {"chart": chart, "states": paths}


def walk(frame, pinned, seed, cap):
    start = cpu()
    native_cap = min(2.5, max(0.1, cap - 0.5))
    run = subprocess.run([EXE, str(seed), str(native_cap)],
                         input=input_rows(frame) + text_chart(pinned),
                         text=True, capture_output=True, check=True, timeout=45)
    scores, chart = [list(map(int, row.split())) for row in run.stdout.splitlines()]
    score, proposals, resets = scores
    assert len(chart) == len(pinned) and chart[ANCHOR] == 0
    assert independent_score(frame, chart) == score
    result = {"seed": seed, "cost": score, "proposals": proposals, "restarts": resets,
              "native_and_score_cpu_seconds": cpu() - start, "status": "UNKNOWN"}
    witness = witness_from_chart(frame, chart)
    if 1 <= score <= 6 and cap - (cpu() - start) > 2.4:
        primary, independent, _, flags, states, lemmas = bases(frame)
        with engine(primary + lemmas, proof=False) as kernel:
            kernel.set_phases([v if c == chart[g] else -v
                               for g, variables in flags.items() for c, v in enumerate(variables)])
            answer = timed_solve(kernel, [], min(2, max(0.1, cap - (cpu() - start) - 0.2)))
            if answer is True:
                model = kernel.get_model()
                model_holds(independent, (), model)
                witness = decode(model, flags, states)
                result["from"] = "guided Glucose42"
    if witness:
        result.update(status="SAT", replay=complete_witness(frame, witness))
        result.setdefault("from", "native chart walk")
    return result, witness


def schedule():
    for index in range(8):
        for phase in PHASES:
            yield f"positive_{index:02}", 62, phase
    for cutoff in (62, 61):
        for index in range(16):
            for arm in ("hist", "euler"):
                for phase in PHASES:
                    yield f"{arm}_{index:02}", cutoff, phase


def main():
    start = cpu()
    parser = argparse.ArgumentParser()
    parser.add_argument("--qualify", action="store_true")
    args = parser.parse_args()
    pinned_receipt = load(OUT / "eye_replay.json")
    pinned_path = ROOT / "results/work/W392/accepted_upper.json"
    assert sha(pinned_path) == pinned_receipt["witness_sha256"]
    chart = load(pinned_path)["chart"]
    pinned = [chart[str(g)] for g in range(83)]
    controls = OUT / "chart_walk_qualification.json"
    if args.qualify:
        compile_walk()
        receipt = {"qualification_costs": qualification(pinned), "source_sha256": sha(SOURCE),
                   "executable_sha256": sha(EXE), "cpu_seconds": cpu() - start}
        save(controls, receipt)
        print(receipt, flush=True)
        return
    target = OUT / "chart_walk.json"
    assert not target.exists()
    screen = load(OUT / "screen.json")
    assert len(screen["queries"]) == 216 and len(pinned_receipt["proofs"]) == 3
    packet_path = GEN / "masked_packets.json"
    assert sha(packet_path) == screen["packet_sha256"]
    bundles = {name: frames(as_packet(packet), (61, 62))
               for name, packet in load(packet_path).items()}
    qualification_receipt = load(controls)
    late = load(OUT / "later.json")
    alternate = load(OUT / "alternate.json")
    sealed = load(OUT / "sealed.json")
    grade = {(r["packet"], r["cutoff"], r["phase"]): r for r in screen["queries"]}
    for source in (sealed, alternate):
        for trial in source["queries"]:
            if trial["status"] in ("SAT", "UNSAT"):
                grade[trial["packet"], trial["cutoff"], trial["phase"]] = trial
    alternate_qualification = load(OUT / "alternate_qualification.json")["cpu_seconds"]
    preparation = qualification_receipt["cpu_seconds"] + late["cpu_seconds"] + alternate_qualification
    late_seeds = {}
    for trial in sorted(late["records"], key=lambda record: -record["cutoff"]):
        if trial["status"] == "SAT":
            late_seeds[trial["packet"], trial["phase"]] = trial
    cap = max(0, min(400,
                     2800 - (screen["cpu_seconds"] - screen["check_cpu_seconds"]) - preparation
                     - alternate["search_cpu_seconds"] - 5,
                     4200 - screen["cpu_seconds"] - pinned_receipt["cpu_seconds"] - preparation
                     - alternate["cpu_seconds"] - sealed["cpu_seconds"] - 20))
    assert sha(SOURCE) == qualification_receipt["source_sha256"]
    assert sha(EXE) == qualification_receipt["executable_sha256"]
    result = {"qualification_costs": qualification_receipt["qualification_costs"], "cap": cap,
              "source_sha256": sha(SOURCE), "queries": []}
    witnesses = {}
    seen = set()
    for i, (name, cutoff, phase) in enumerate(schedule()):
        left = cap - (cpu() - start)
        if left < 3:
            break
        if name not in bundles or grade[name, cutoff, phase]["status"] != "UNKNOWN":
            continue
        if any(grade[name, cutoff, p]["status"] == "SAT" or (name, cutoff, p) in witnesses
               for p in PHASES):
            continue
        frame = bundles[name][cutoff, phase]
        tape_key = (name, phase, tuple(frame.items()))
        reference = witnesses.get((name, 62, phase)) if cutoff == 61 else None
        if reference is not None:
            exact = witness_from_chart(frame, [reference["chart"][g] for g in range(83)])
            if exact:
                trial = {"status": "SAT", "replay": complete_witness(frame, exact), "from": "fixed chart replay"}
                method = exact
            else:
                trial = method = None
        else:
            trial = method = None
        if trial is None:
            if tape_key in seen:
                continue
            initial = pinned
            late_candidate = late_seeds.get((name, phase))
            if late_candidate:
                source = GEN / late_candidate["witness"]
                assert sha(source) == late_candidate["witness_sha256"]
                colors = load(source)["chart"]
                alternate = [colors[str(g)] for g in range(83)]
                if independent_score(frame, alternate) < independent_score(frame, pinned):
                    initial = alternate
            trial, method = walk(frame, initial, 415300 + i, min(5, left - 0.25))
            if initial is not pinned:
                trial["late_seed"] = late_candidate["witness"]
            seen.add(tape_key)
        if method:
            out = GEN / f"walk_{name}_c{cutoff}_p{phase}_witness.json"
            save(out, method)
            witnesses[name, cutoff, phase] = method
            trial.update(witness=out.name, witness_sha256=sha(out))
        result["queries"].append({"packet": name, "phase": phase, "cutoff": cutoff, **trial})
        result["cpu_seconds"] = cpu() - start
        save(target, result)
        print(name, cutoff, phase, trial["status"], trial.get("cost"), flush=True)
    result["cpu_seconds"] = cpu() - start
    save(target, result)


if __name__ == "__main__":
    main()
