"""Run the bounded controls and one-worker pilot for step 1829."""

import argparse
from random import Random
import subprocess
import sys
from time import sleep

from bw1829_job import ASSETS, PILOT_CPU, load_manifest, relative, run_suite
from bw1829_prepare import ENGLISH, FINNISH, OUT, WORK, begin, checkpoint
from ft1578_runtime import Child, ROOT, awake, environment, interruptible, pin, read, verify, write

CONTROL_DIR = WORK / "controls"
CONTROL_BUDGET = {"toy": 12, FINNISH: 120}


def toy(end):
    from fm1577_common import encrypt

    folder = CONTROL_DIR / "toy-input"
    folder.mkdir(parents=True, exist_ok=True)
    packet, root, first, answer = [folder / f"{name}.json"
                                    for name in ("packet", "root", "first", "answer")]
    if not root.exists():
        from os import getpid

        rng = Random(1829)
        text = [[rng.randrange(2) for _ in range(18)] for _ in range(9)]
        q, rows, sites = [4, 2, 0, 1, 3], [list(range(5)), [0, 2, 1, 3, 4]], [0, 2]
        write(packet, dict(n=5, a=2, sites=sites, lm="-", source_model="-",
                           names=list(enumerate(q)), moves=list(enumerate(rows)),
                           crib=[line[:8] + [None] * 10 for line in text],
                           ciphertext=encrypt(text, q, rows, sites)))
        write(first, dict(guess=dict(q=q, T=rows), margins=[0, 0], rankings=[[row] for row in rows]))
        write(answer, dict(q=q, T=rows, plaintext=text))
        request = folder / "request.json"
        write(request, dict(parent=getpid(), phase="root", packet=relative(packet), root=relative(root),
                            assets=relative(ASSETS)))
        child = Child("bw1829_worker.py", ("launch", request, 10), folder / "root.log", min(15, end - awake()))
        timing = child.wait()
        if timing["returncode"]:
            raise RuntimeError((timing, (folder / "root.log").read_text()))
    assert read(root)["root_complete"] and read(root)["root_consistent"]
    return dict(packet=pin(packet), root=pin(root), first=pin(first), answer=pin(answer), menus=[], toy=True)


def run_controls():
    end = begin(1)
    manifest = load_manifest()
    cases = {"toy": toy(end), FINNISH: manifest["cases"][FINNISH]}
    return run_suite(CONTROL_DIR / "runs", cases, CONTROL_BUDGET, 1, end)


def compact(row):
    """Keep time-spaced samples, both third boundaries, and every slice end."""
    total = row["cpu_used_seconds"]
    elapsed = 0.0
    last = -30
    output = []
    previous = None
    marks = [total / 3, 2 * total / 3]
    for source in row["slices"]:
        trail = []
        for index, point in enumerate(source["curve"]):
            time = elapsed + point["cpu_seconds"]
            point = dict(point, cumulative_cpu_seconds=round(time, 5))
            while marks and time >= marks[0]:
                if previous and previous not in trail:
                    trail.append(previous)
                marks.pop(0)
                trail.append(point)
            if time >= last + 30 or index in {0, len(source["curve"]) - 1}:
                if point not in trail:
                    trail.append(point)
                last = time
            previous = point
        output.append(dict(source, curve=trail))
        elapsed += source["timing"]["cpu_seconds"]
    return dict(row, slices=output)


def stats(row):
    total = row["cpu_used_seconds"]
    points = [(0, {"rows_fixed": row["initial_rows_fixed"], "conflicts_learned": 0})]
    elapsed = 0
    for part in row["slices"]:
        points.extend((elapsed + point["journal_cpu_seconds"], point) for point in part["curve"]
                      if point["journal_cpu_seconds"] is not None)
        elapsed += part["timing"]["cpu_seconds"]
    boundary = 2 * total / 3
    time, at = max(((t, point) for t, point in points if t <= boundary), key=lambda x: x[0])
    _, final = points[-1]
    rates = {key: (final.get(key, 0) - at.get(key, 0)) / (total - boundary) if total > 0 else 0
             for key in ("rows_fixed", "conflicts_learned")}
    return dict(window_start_cpu=boundary, baseline_sample_cpu=time, end_cpu=total,
                baseline={key: at.get(key, 0) for key in rates},
                final={key: final.get(key, 0) for key in rates}, rates_per_cpu_second=rates)


def checks():
    end = begin(1)
    subprocess_log = CONTROL_DIR / "interrupted-controller.log"
    CONTROL_DIR.mkdir(exist_ok=True)
    progress = CONTROL_DIR / "runs/PROGRESS.json"
    prior = CONTROL_DIR / "INTERRUPT.json"
    toy_receipt = CONTROL_DIR / "runs/toy/slice-0001/RECEIPT.json"
    if not prior.exists():
        with subprocess_log.open("w") as log:
            child = subprocess.Popen([sys.executable, "-B", __file__, "controls"], cwd=ROOT,
                                     stdout=log, stderr=subprocess.STDOUT)
            try:
                fi_active = CONTROL_DIR / f"runs/{FINNISH}/slice-0001/ACTIVE.json"
                while awake() < end and child.poll() is None:
                    journal = read(fi_active.with_name("sample.json")) or {}
                    if toy_receipt.is_file() and journal.get("best_supplied_hits") and journal["conflicts_learned"]:
                        saved = pin(toy_receipt)
                        child.terminate()
                        rc = child.wait(timeout=10)
                        exact = read(toy_receipt)["certificate"]
                        assert rc != 0 and exact["correct"] == exact["letters"]
                        write(prior, dict(signal="SIGTERM", controller_returncode=rc,
                                          toy_slice=saved, progress=read(progress)["cases"][FINNISH]))
                        break
                    sleep(.25)
                else:
                    raise RuntimeError(f"Never observed the controls at a resumable checkpoint. See {subprocess_log}")
            finally:
                if child.poll() is None:
                    child.terminate()
                    child.wait(timeout=10)
    stopped = read(prior)
    verify(stopped["toy_slice"])
    fi_interrupted = CONTROL_DIR / f"runs/{FINNISH}/slice-0001/RECEIPT.json"
    interrupted = read(fi_interrupted)
    assert interrupted["verdict"] == "INTERRUPTED", interrupted
    result = run_controls()
    verify(stopped["toy_slice"])
    assert result["cases"]["toy"]["slices_finished"] == 1
    # Calibration uses a continuous Finnish control. The interrupted repeat
    # separately verifies ownership, saved state, and no repeated toy slice.
    manifest = load_manifest()
    clean = run_suite(CONTROL_DIR / "calibration", {FINNISH: manifest["cases"][FINNISH]},
                      {FINNISH: CONTROL_BUDGET[FINNISH]}, 1, end)
    finnish = clean["cases"][FINNISH]
    resumed = result["cases"][FINNISH]
    assert resumed["certificate"]["qualifies"], resumed
    restored = resumed["slices"][1]["started_from"]
    assert restored["candidate_restored"] and (restored["proved_conflicts_restored"] or
                                               restored["suffix_explanations_restored"]), restored
    assert finnish["certificate"]["qualifies"], finnish
    toy_case = result["cases"]["toy"]
    control = dict(toy=compact(toy_case), finnish=compact(finnish),
                   resumed_finnish=compact(resumed), interruption=stopped,
                   thresholds={key: max(stats(toy_case)["rates_per_cpu_second"][key],
                                        stats(finnish)["rates_per_cpu_second"][key])
                               for key in ("rows_fixed", "conflicts_learned")},
                   rates={"toy": stats(toy_case), FINNISH: stats(finnish)})
    write(WORK / "CONTROL.json", control)
    checkpoint("STAGE1", status="PASS", **control)
    print("Stage 1 exact toy and Finnish controls, with a no-repeat restart", flush=True)


def freeze():
    begin(2)
    assert read(OUT / "STAGE1.json")["status"] == "PASS"
    manifest = load_manifest()
    control = read(WORK / "CONTROL.json")
    checkpoint("GO_RULE", status="FROZEN_BEFORE_ENGLISH", reader=manifest["reader"],
               order=manifest["order"], pilot_cpu_per_english=PILOT_CPU, workers=1, hard_memory_gib=5,
               thresholds_per_cpu_second=control["thresholds"],
               calibration={"toy": control["rates"]["toy"], FINNISH: control["rates"][FINNISH]},
               go="GO on any physically replayed English legal key, or an English case with zero memory caps "
                  "and at least 899 CPU seconds where either new fixed rows or new learned conflicts per CPU "
                  "second in its last third strictly exceeds the corresponding maximum observed control rate.",
               fixed_rows="Supplied rows, rows fixed in the root, and new globally forced rows found by the frozen repair planner.",
               learned_conflicts="Distinct saved prefix/hidden-route cores, proved scoped conflicts and "
                                  "frozen logical suffix explanations. Native SAT counters are telemetry.",
               window="Last worker observation at or before the two-thirds CPU boundary to the final count. "
                      "The denominator is one third of measured child CPU from wait4.",
               cap_meaning="A cap leaves existence unresolved. Shorter historical scopes do not count as proofs.",
               pins=[pin(path) for path in sorted((ROOT / "scripts").glob("bw1829_*.py"))] +
                    [pin(WORK / "MANIFEST.json"), pin(OUT / "STAGE1.json")])


def pilot():
    end = begin(2)
    rule_path = OUT / "GO_RULE.json"
    rule = read(rule_path)
    assert rule["status"] == "FROZEN_BEFORE_ENGLISH"
    for spec in rule["pins"]:
        verify(spec)
    manifest = load_manifest()
    cases = {tag: manifest["cases"][tag] for tag in rule["order"] if tag in ENGLISH}
    answer = run_suite(WORK / "runs", cases, dict.fromkeys(cases, PILOT_CPU), 1, end,
                       progress=WORK / "PROGRESS.json", result=WORK / "PILOT.json")
    rates = {tag: stats(row) for tag, row in answer["cases"].items()}
    legal = [tag for tag, row in answer["cases"].items() if row["verdict"] == "LEGAL_KEY"]
    rising = [tag for tag, row in answer["cases"].items()
              if row["cpu_used_seconds"] >= PILOT_CPU - 1 and not row["memory_caps"]
              and any(rate > rule["thresholds_per_cpu_second"][key]
                      for key, rate in rates[tag]["rates_per_cpu_second"].items())]
    decision = dict(go=bool(legal or rising), legal=legal, rising=rising,
                    order=rule["order"], rule=pin(rule_path))
    write(WORK / "GO.json", decision)
    checkpoint("STAGE2", status="GO" if decision["go"] else "NO_GO" if answer["complete"] else "AWAKE_CAP",
               decision=decision, rates=rates, cases={tag: compact(row) for tag, row in answer["cases"].items()})
    print("Stage 2", decision, flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("controls", "checks", "freeze", "pilot"))
    args = parser.parse_args()
    environment(WORK / "tmp")
    interruptible()
    {"controls": run_controls, "checks": checks, "freeze": freeze, "pilot": pilot}[args.stage]()


if __name__ == "__main__":
    main()
