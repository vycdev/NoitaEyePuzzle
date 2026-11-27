"""Run one finite Separator SAT case under the pre-exec private-VM ceiling."""
from contextlib import nullcontext
import ctypes
import gzip
from pathlib import Path
import resource
import signal
import sys
from time import process_time

from ft1578_runtime import pin, read, utc, write
from mf1956_intake import WORK
from mf1956_fixed import FixedSeparator
from mf1956_model import Separator
from mf1956_toys import validate


def check_limit():
    library = ctypes.CDLL(str(WORK / "mf1956_vm.dylib"))
    library.sh1723_reserved_vm.restype = ctypes.c_uint64
    soft, hard = resource.getrlimit(resource.RLIMIT_AS)
    private = hard - library.sh1723_reserved_vm()
    assert soft == hard and 0 < private <= 5 << 30, (soft, hard, private)
    return private


def build(case, archive=None):
    n = case["n"]
    given = dict(case["move"])
    if (len(given) == n or
            sum(d != s for d, s in case["move"]) == case["width"]):
        move = [given.get(d, d) for d in range(n)]
        assert sorted(move) == list(range(n))
        assert sum(d != s for d, s in enumerate(move)) == case["width"]
        return FixedSeparator(case, move, archive)
    return Separator(case, archive)


def next_key(model, progress=lambda: None, observe=lambda *args: None, cut_log=None):
    while True:
        progress()
        model.solver.conf_budget(1000)
        result = model.solver.solve_limited()
        if result is None:
            continue
        if not result:
            return None
        assignment = bytearray(v > 0 for v in [0, *model.solver.get_model()])
        q, move, plain = model.extract(assignment)
        added = model.complete(assignment, move, cut_log)
        if added == 0:
            return q, move, plain
        observe(q, move, added)


def initial_domains(model):
    if isinstance(model, FixedSeparator):
        return dict(move_images=[[src] for src in model.move],
                    reset_positions_by_glyph=[
                        [d for d, mask in enumerate(model.reset_domains) if mask >> g & 1]
                        for g in range(model.n)
                    ], attempted=0, removed=0, complete=True)
    return dict(move_images=[list(row) for row in model.moves],
                reset_positions_by_glyph=[list(range(model.n)) for _ in range(model.n)],
                attempted=0, removed=0, complete=False)


def audit(model, previous, seconds):
    """Keep every literal except those refuted by root unit propagation."""
    deadline = process_time() + seconds
    attempt, removed = 0, 0
    groups = [
        (previous["move_images"], lambda d, s: model.moves[d][s]),
        (previous["reset_positions_by_glyph"], lambda g, pos: model.reset_map[pos][g]),
    ]
    complete = True
    for arrays, lookup in groups:
        for i, old in enumerate(arrays):
            survivors = []
            for j, value in enumerate(old):
                if process_time() >= deadline:
                    survivors.extend(old[j:])
                    complete = False
                    break
                literal = lookup(i, value)
                if literal is not None:
                    attempt += 1
                    if not model.solver.propagate(assumptions=[literal])[0]:
                        removed += 1
                        continue
                survivors.append(value)
            arrays[i] = survivors
    previous.update(attempted=attempt, removed=removed, complete=complete)
    return previous


def solve_case(case_path, result_path, mode, cap):
    guard = check_limit()
    case = read(case_path)
    started = process_time()
    model = build(case)
    if mode == "second":
        model.block_replay(read(case_path.with_name("blocked_replay.json")))
    search_start = process_time()
    domains = initial_domains(model)
    best = (0, 0)
    relaxed = 0
    checkpoints_at = (min(10, cap * .12), cap * .48, max(cap * .51, cap - 13))
    audit_index = 0
    saved_at = -100.0
    witnesses = []
    log_path = result_path.with_name("cuts.txt")

    def save(status):
        stats = model.solver.accum_stats()
        shape = model.shape()
        write(result_path, dict(
            status=status, cpu_at_worker_start=started, search_start_cpu=search_start,
            search_cpu_seconds=round(process_time() - search_start, 6),
            build_cpu_seconds=round(search_start - started, 6),
            private_vm_limit_bytes=guard, at_utc=utc(), shape=shape, solver=stats,
            invalid_relaxed_candidates=relaxed, best_connected_physical_cells=best[0],
            deepest_connected_clock=best[1], witness_count=len(witnesses),
            exhausted=status in ("KEYLESS", "EXHAUSTED", "NO_SECOND"),
        ))

    def progress():
        nonlocal saved_at, audit_index, domains
        elapsed = process_time() - search_start
        if audit_index < len(checkpoints_at) and elapsed >= checkpoints_at[audit_index]:
            if isinstance(model, Separator):
                domains = audit(model, domains, min(3.0, cap * .02))
                write(result_path.with_name("domains.json"), {
                    **domains, "search_cpu_seconds": round(process_time() - search_start, 6),
                    "meaning": "Sound superset after unit propagation of grounded clauses",
                })
            audit_index += 1
        if elapsed - saved_at >= 5:
            save("SEARCHING")
            if cut_log is not None:
                cut_log.flush()
            saved_at = elapsed

    def observe(q, move, added):
        nonlocal relaxed, best
        relaxed += 1
        cells, clock = model.physical_prefix(q, move)
        best = max(best[0], cells), max(best[1], clock)

    with log_path.open("w") if isinstance(model, Separator) else nullcontext() as cut_log:
        save("SEARCHING")
        write(result_path.with_name("domains.json"), {
            **domains, "search_cpu_seconds": 0, "meaning": "Input-level domains before SAT",
        })
        signal.setitimer(signal.ITIMER_PROF, cap)
        while True:
            key = next_key(model, progress, observe, cut_log)
            if key is None:
                status = "NO_SECOND" if mode == "second" else ("EXHAUSTED" if witnesses else "KEYLESS")
                break
            q, row, plain = key
            best = len(model.cells), max(map(len, plain))
            witnesses.append(dict(q=q, separator_row=row, plaintext=plain))
            write(result_path.with_name("witnesses.json"), witnesses)
            if mode != "count":
                status = "SECOND_CLASS" if mode == "second" else "KEY"
                break
            model.block_key(q, row)
        signal.setitimer(signal.ITIMER_PROF, 0)
        save(status)


def export_model(case_path, target, log_path):
    guard = check_limit()
    with gzip.open(target, "wt", compresslevel=3) as archive:
        model = build(read(case_path), archive)
        blocked = case_path.with_name("blocked_replay.json")
        if blocked.is_file():
            model.block_replay(read(blocked))
        if isinstance(model, Separator):
            transitions = {row[0]: row[1:] for row in model.transitions}
            with log_path.open() as log:
                for line in log:
                    i, dest, source = map(int, line.split())
                    space, base, out = transitions[i]
                    model.f.equal_bits(base[source], out[dest], [-space, -model.moves[dest][source]])
    write(target.with_name("model.json"), dict(
        dimacs_header=f"p cnf {model.f.variables} {model.f.clauses}", clause_body=pin(target),
        input=pin(case_path), private_vm_limit_bytes=guard,
    ))


def toys(target):
    check_limit()
    write(target, dict(status="RUNNING", at_utc=utc()))
    trials = validate(build, next_key, lambda rows: write(target, dict(status="RUNNING", trials=rows)))
    write(target, dict(status="PASS", at_utc=utc(), trials=trials, count=len(trials)))


def memory_probe(target):
    import errno
    import mmap

    private = check_limit()
    with mmap.mmap(-1, 4 << 30):
        try:
            with mmap.mmap(-1, 1 << 30):
                raise AssertionError("A simultaneous mapping escaped the 5 GiB guard")
        except OSError as error:
            assert error.errno == errno.ENOMEM, error
    with mmap.mmap(-1, 1 << 20) as scratch:
        scratch[0] = 1
    write(target, dict(status="PASS", usable_private_ceiling_bytes=private,
                       both_limits=resource.getrlimit(resource.RLIMIT_AS),
                       probe="4 GiB mapping accepted, second 1 GiB mapping denied with ENOMEM",
                       utc=utc()))


if __name__ == "__main__":
    phase, *args = sys.argv[1:]
    if phase == "solve":
        solve_case(Path(args[0]), Path(args[1]), args[2], float(args[3]))
    elif phase == "export":
        export_model(*map(Path, args))
    elif phase == "toys":
        toys(Path(args[0]))
    elif phase == "memory":
        memory_probe(Path(args[0]))
    else:
        raise SystemExit(phase)
