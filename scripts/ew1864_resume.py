"""Resume sealed W4 trials after the native root allocator guard interrupted them."""
from pathlib import Path
from shutil import copy2
from time import process_time
from unittest.mock import patch
import sys

import ew1864_run as trial
import ew1864_reader as reader
from ew1864_runtime import OUT, WORK, ROOT, checkpoint
from ft1578_runtime import pin, read, write
from se1731_panel import checked, confirm_pushed
from sw1791_panel import publish

CONFIGURE = trial.configure
STOCK_FIT = trial.fit
STOCK_SOLVE = trial.solve


def configured():
    runner, runtime = CONFIGURE()
    command = runtime.stock.frozen.command

    def launch(phase, cap, *args):
        argv = command(phase, cap, *args)
        if phase == "tolerant":
            entry = argv.index(str(ROOT / "scripts/ew1864_runtime.py"))
            argv[entry] = str(Path(__file__).resolve())
        return argv

    runtime.stock.frozen.command = launch
    return runner, runtime


def prepare_before_sat(packet, proposals, target, assets, budget, end):
    """Compute identical native masks before any large clause allocation."""
    started = process_time()
    cores = reader.constraints(packet)
    masks = dict.fromkeys(reader.eligible(hits, count) for count in range(reader.MAX_ERRORS + 1)
                          if (hits := reader.hitting_sets(cores, count)))
    outputs = {}
    for mask in masks:
        outputs[mask] = reader.masked_root(packet, target.with_suffix(".initial-root"),
                                          assets / "ew1864_root.dylib", mask, 12)
    left = budget - (process_time() - started)

    def cached(_packet, _target, _assets, mask, _cap):
        return outputs[mask]

    with patch.object(reader, "masked_root", cached):
        return reader.search(packet, proposals, target, assets, left, end)


def worker(limit, phase, *args):
    import sw1791_panel as pinned
    from ew1864_workers import main

    pinned.WORK = WORK
    assert phase == "tolerant"
    with patch.object(reader, "search", prepare_entry):
        main(pinned, limit, phase, *args)


# Retain the original callable while the worker entry redirects the allocation order.
ORIGINAL_SEARCH = reader.search


def prepare_entry(*args):
    with patch.object(reader, "search", ORIGINAL_SEARCH):
        return prepare_before_sat(*args)


def recover_pilot():
    interruption = read(OUT / "STAGE2_RESOURCE_INTERRUPTION.json")
    assert interruption["status"] == "RESTART_BEFORE_GRADING"
    assert not (OUT / "STAGE2_DECISIONS.json").exists()
    baseline = read(OUT / "STAGE2_INPUTS.json")
    plan = read(OUT / "PROTOCOL.json")["modes"]["pilot"]
    previous = {tag: row["charged_upper_bound"] for tag, row in interruption["attempts"].items()}
    prep = {}
    for tag, row in baseline["deck_packets"].items():
        checked(row["packet"])
        if row.get("escrow"):
            # Preserve the escrow digest as written. Grading is still closed.
            assert (ROOT / row["escrow"]["path"]).is_file()
        log = list((WORK / "logs").glob(f"{tag}-root.*.log"))
        if log:
            assert len(log) == 1
            root_done = WORK / "inputs" / f"{tag}.root.tries.json"
            launched = int(log[0].name.split(".")[-2]) / 1e9
            prep[tag] = round(root_done.stat().st_mtime - launched + 3, 6)
    for tag in previous:
        original = WORK / "solve" / f"{tag}.read.json"
        destination = original.with_suffix(".interrupted.json")
        if not destination.exists():
            copy2(original, destination)
    checkpoint("STAGE2_RESUME_PROTOCOL", status="INFRASTRUCTURE_ONLY",
               original_protocol=pin(OUT / "PROTOCOL.json"),
               interruption=pin(OUT / "STAGE2_RESOURCE_INTERRUPTION.json"),
               controller=pin(Path(__file__).resolve()),
               earlier_exact_cpu_upper_bounds=previous, earlier_prep_cpu_upper_bounds=prep,
               choice="Same native prefix masks are evaluated before SAT allocations. "
                      "Reuse all proposal starts from the same packets and restart only interrupted exact reads "
                      "under the original cap minus the conservative charges. No decision or answer had been graded.")
    revision = publish("Record the W4 exact reader allocation-order recovery",
                       [OUT / "STAGE2_RESUME_PROTOCOL.json", OUT / "STAGE2_RESOURCE_INTERRUPTION.json",
                        Path(__file__).resolve()])
    assert confirm_pushed(OUT / "STAGE2_RESUME_PROTOCOL.json") == revision

    def fit(tags, runner, runtime, *, clean=(), precheck=None):
        if clean:
            return STOCK_FIT(tags, runner, runtime, clean=clean, precheck=precheck)
        cases = {}
        for tag in tags:
            prior = previous.get(tag, 0)
            path, _ = trial.paths(tag)
            starts = read(WORK / "solve" / f"{tag}.starts.json")
            assert len(starts) == len(runner.STARTS)
            for row in starts.values():
                checked(row["proposal"])
                checked(row["soft"])
            charge = prep[tag] + prior
            actual_proposals = sum(row["timing"]["cpu_seconds"] for row in starts.values())
            cases[tag] = dict(packet=path, paid=actual_proposals+charge, starts=starts, root_cpu=charge)
        return cases

    def solve(tags, runner, runtime, clean):
        decisions, cases = STOCK_SOLVE(tags, runner, runtime, clean)
        for tag in previous:
            if tag in decisions:
                row, case = decisions[tag], cases[tag]
                charged = previous[tag]
                row.update(retry_exact_cpu=row["exact_cpu"], interrupted_exact_cpu_upper=charged,
                           prep_cpu_is_upper_bound=True)
                row["root_cpu"] -= charged
                row["exact_cpu"] += charged
                case["root_cpu"] -= charged
                case["paid"] -= charged
                assert row["root_cpu"] + row["exact_cpu"] + row["proposal_cpu"] <= trial.BUDGET
        return decisions, cases

    def reuse(stage, protocol):
        assert stage == "pilot"
        return (list(plan), [f"{tag}-{spec['null']}" for tag, spec in plan.items()], baseline["deck_packets"])

    def save(label, **fields):
        if label != "STAGE2_INPUTS":
            checkpoint(label, **fields)

    def begin(label, **fields):
        return start("STAGE2_RESUME" if label == "STAGE2" else label, **fields)

    start = trial.begin
    with patch.multiple(trial, configure=configured, fit=fit, solve=solve, draw=reuse, checkpoint=save, begin=begin):
        return trial.stage("pilot")


if __name__ == "__main__":
    action, *args = sys.argv[1:]
    if action == "worker":
        worker(*args)
    elif action == "pilot":
        recover_pilot()
    elif action == "main":
        assert read(OUT / "STAGE2.json")["status"] == "PASS"
        assert confirm_pushed(OUT / "STAGE2_RESUME_PROTOCOL.json")
        with patch.object(trial, "configure", configured):
            trial.stage("main")
    else:
        raise ValueError(action)
