"""Prepare reduced-supply packets with the archived proposal recipe."""

from shutil import copy2
from types import SimpleNamespace
from unittest.mock import patch

import fp1885_run as archive_runner
from ft1578_runtime import ROOT, awake, pin, read, verify, write
from jl1906_intake import ARM_CPU, CASES, CPU_LIMIT, OUT, WORK, begin, checkpoint, cpu, deadline
from nj1606_common import mask
from s83_1739_work import proposal_signature
from se1731_panel import checked, confirm_pushed
from sp1710_search import initial_cores
from wr1784_repair import masks_for


def prefix_diagnostics(case, root, rows):
    """Compute the two diagnostics consumed by 1892 directly at the winner."""
    pulled = [[(old + 1) % case.n for old in row] for row in rows]
    puzzle = SimpleNamespace(case=case, root=root, pulled=pulled)
    cores = [sorted(core) for core in initial_cores(puzzle)]
    conflicts = {str(x): sum(not allowed & (1 << old)
                             for allowed, old in zip(masks_for(root, x, case.n), row, strict=True))
                 for x, row in enumerate(pulled) if x not in case.moves}
    # The fallback's prefix-cores pass reports the same initial cores at this winner.
    return dict(cores=cores, root_conflicting_cells=conflicts)


def prepare(protocol, started, before):
    from jl1906_run import frozen_rank, load, menu_specs, read_starts
    from wt1694_solver import stock

    target = WORK / "lower-proposals"
    prepared, entries = {}, {}
    parent_remaining = lambda: deadline() - awake() + archive_runner.RESERVE
    with patch.multiple(archive_runner, WORK=target, OUT=OUT, remaining=parent_remaining):
        runner, runtime = archive_runner.configure()
        parent_seal = load(protocol["intake"])["archive_seal"]
        for spec in load(parent_seal)["copied_assets"]:
            source = checked(spec)
            dest = runtime.ASSETS / source.name
            if not dest.exists():
                copy2(source, dest)
            verify(spec, dest)

        def local_remaining():
            left = CPU_LIMIT - before - (cpu() - started) - ARM_CPU
            if left <= 150:
                return 0
            return deadline() - awake()

        runtime.remaining = runner.remaining = local_remaining
        runtime.stock.remaining = local_remaining
        for field in ("ASSETS", "WORK", "SOUND_ROOT"):
            assert getattr(runtime, field).is_relative_to(WORK)
        original = runtime.stock.frozen.command

        def worker(phase, cap, *args):
            command = original(phase, cap, *args)
            location = command.index(str(ROOT / "scripts/fp1885_run.py"))
            command[location:location + 1] = [str(ROOT / "scripts/jl1906_lower.py"), str(target)]
            return command

        runtime.stock.frozen.command = worker
        for tag in CASES:
            if local_remaining() <= 0:
                raise TimeoutError("Aggregate CPU budget reached during 480-only proposal preparation")
            name = f"jl1906_480_{tag}"
            source = protocol["decks"][tag]["packet"]
            case = mask(load(source), protocol["lower"]["cuts"])
            path = target / "inputs" / f"{name}.packet.json"
            write(path, case)
            item = prepared[tag] = archive_runner.prepared(f"480_{tag}", path, runtime)
            if tag == "shuffle":
                signature = lambda row: proposal_signature(tuple(checked(row[k]) for k in ("prefix", "domains")))
                assert signature(item) == signature(prepared["S1"])
                starts = s1_starts
            else:
                generated = runner.proposals({name: item}, tags=(name,), state_name=f"{name}_starts")[name]
                starts = read_starts(generated.values())
                if tag == "S1":
                    s1_starts = starts
            diagnostics = prefix_diagnostics(stock.load_case(path), load(item["domains"]), starts[0]["rows"])
            flags = frozen_rank(case, starts, diagnostics, [])
            entries[tag] = menu_specs(tag, 480, item["packet"], starts, flags)
    return entries, prepared


def lower():
    from jl1906_run import panel_at_480, previous_cpu, verified_freeze

    begin("stage4")
    started, before = cpu(), previous_cpu()
    protocol = verified_freeze()
    panel = read(OUT / "stage3.json")
    if panel["status"] != "PASS" or panel["lower_ladder_closed_by_pilot"]:
        checkpoint("stage4", status="GATED", score_600=panel["reads"], cpu_seconds=round(cpu() - started, 6))
        return
    path = OUT / "freeze_480_inputs.json"
    if not path.exists():
        try:
            entries, preparation = prepare(protocol, started, before)
        except TimeoutError as error:
            checkpoint("stage4", status="RESOURCE_STOP", reason=str(error), cpu_seconds=round(cpu() - started, 6))
            return
        checkpoint("stage4_prepare", status="PREPARED", cpu_seconds=round(cpu() - started, 6))
        checkpoint("freeze_480_inputs", status="FROZEN_BEFORE_480_SOLVES", decks=entries,
                   preparation=preparation, cuts=protocol["lower"]["cuts"])
        print("Publish freeze_480_inputs.json and stage4_prepare.json before rerunning lower.", flush=True)
        return
    confirm_pushed(path)
    panel_at_480(read(path)["decks"], started, before)


if __name__ == "__main__":
    import pathlib
    import sys

    archive_runner.WORK = pathlib.Path(sys.argv[1])
    archive_runner.setup_worker(*sys.argv[3:])
