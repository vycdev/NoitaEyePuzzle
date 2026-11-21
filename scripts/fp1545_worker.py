"""Measure the frozen E+P puzzle loop through its CaDiCaL interface."""
from array import array
from collections import Counter
from hashlib import sha256
from pathlib import Path
import json
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "generated/sd1540/solver/scripts"))
import kn25_1493_eager as engine
from sc1409_replay_io import pin, read, write

awake = engine.awake


class EndProbe(Exception):
    """The requested call count was recorded, with its controller actions."""


def search(packet, root, output, deadline, invoked, cap_calls, mode):
    started = awake()
    invoked, deadline, cap_calls = float(invoked), float(deadline), int(cap_calls)
    output = Path(output)
    module = pin(Path(sys.modules["pysolvers"].__file__))
    write(output.with_suffix(".module.json"), module)
    case, root = engine.load_case(packet), read(root)
    inputs_seconds = awake() - started
    timers = Counter()
    pending = []
    calls = 0
    last_counters = None
    initial_hash = sha256()
    initial = True
    ended = None
    native = engine.Cadical300
    original_build, original_decode, original_write = engine.build, engine.decode, engine.write

    def timed(category, function, *args, **kwargs):
        start = awake()
        try:
            return function(*args, **kwargs)
        finally:
            timers[category] += awake() - start

    def record(kind, lits):
        pending.append([kind, sha256(array("i", lits).tobytes()).hexdigest()])

    with output.with_suffix(".trace.jsonl").open("w", buffering=1 << 18) as trace:
        def emit(row):
            trace.write(json.dumps(row, separators=(",", ":")) + "\n")
            if calls % 64 == 0:
                trace.flush()

        def finish_call():
            if calls:
                emit(dict(call=calls, after=pending.copy()))
            else:
                emit(dict(input_clause_sha256=initial_hash.hexdigest() if mode == "probe" else None,
                          setup_hints=pending.copy()))
            pending.clear()

        class TracedSolver(native):
            def add_clause(self, clause, *args, **kwargs):
                if initial:
                    if mode == "probe":
                        packed = array("i", clause)
                        packed.append(0)
                        initial_hash.update(packed)
                    return super().add_clause(clause, *args, **kwargs)
                record("clause", clause)
                return timed("add_clause", super().add_clause, clause, *args, **kwargs)

            def delete(self):
                return timed("solver_delete", super().delete)

            def set_phases(self, literals=()):
                literals = list(literals)
                for lit in literals:
                    record("hint", (lit,))
                return timed("set_phases", super().set_phases, literals)

            def solve_limited(self, *args, **kwargs):
                nonlocal calls, last_counters
                timed("trace", finish_call)
                if cap_calls and calls >= cap_calls:
                    raise EndProbe
                t = awake()
                cpu = time.process_time()
                result = super().solve_limited(*args, **kwargs)
                timers["search_cpu"] += time.process_time() - cpu
                timers["search"] += awake() - t
                calls += 1
                last_counters = timed("trace", self.accum_stats)
                timed("trace", emit, dict(call=calls, counters=last_counters, result=result))
                return result

        def build(*args):
            nonlocal initial
            enc = original_build(*args)
            initial = False
            original_fixed, original_block = enc.fixed, enc.block_text
            def fixed(*xs):
                label = "initial_fixed" if not timers["initial_fixed"] else "fixed_collection"
                return timed(label, original_fixed, *xs)

            enc.fixed = fixed
            enc.block_text = lambda *xs: timed("blocking_inclusive", original_block, *xs)
            return enc

        engine.Cadical300 = TracedSolver
        engine.build = build
        engine.decode = lambda *args: timed("decode_and_replay", original_decode, *args)
        engine.write = lambda *args: timed("snapshot_write", original_write, *args)
        ended = "engine_return"
        try:
            engine.solve(case, root, output, deadline, 400, started, invoked, "E+P")
        except EndProbe:
            ended = "probe_complete"
        finally:
            if ended != "probe_complete":
                timed("trace", finish_call)

    raw = read(output)
    write(output.with_suffix(".profile.json"), dict(
        calls=calls, ended=ended, child_seconds=awake() - invoked,
        input_read_seconds=inputs_seconds, in_engine=timers,
        build_and_root_inclusive=raw["build_and_root_seconds"],
        startup_seconds=raw["solver_startup_seconds"], counters=last_counters or raw["sat"],
        module=module, mode=mode))


class Export:
    """Store the exact ordered formula as little-endian int32, zero-delimited."""
    def __init__(self, stream):
        self.buffer = array("i")
        self.stream = stream

    def add_clause(self, clause):
        self.buffer.extend(clause)
        self.buffer.append(0)
        if len(self.buffer) >= 262_144:
            self.flush()

    def flush(self):
        self.buffer.tofile(self.stream)
        del self.buffer[:]


def raw_search(packet, root, output, deadline, matched_formula=None):
    assert sys.byteorder == "little" and array("i").itemsize == 4
    output, deadline = Path(output), float(deadline)
    case, root = engine.load_case(packet), read(root)
    if matched_formula:
        from sc1409_sat import CountOnly
        formula = Path(matched_formula)
        enc = engine.build(CountOnly(), case, root, "E+P")
    else:
        formula = output.with_suffix(".clauses")
        with formula.open("wb") as stream:
            sink = Export(stream)
            enc = engine.build(sink, case, root, "E+P")
            sink.flush()
    counts, phases = enc.formula.counts(), enc.formula.phases
    del enc
    assert formula.stat().st_size == 4 * (counts["clauses"] + counts["literals"])
    assembly = pin(formula)
    with engine.Cadical300() as solver:
        solver.configure({"seed": engine.SEED})
        data = array("i")
        with formula.open("rb") as stream:
            data.fromfile(stream, formula.stat().st_size // 4)
        clause = []
        for lit in data:
            if lit:
                clause.append(lit)
            else:
                solver.add_clause(clause)
                clause = []
        del data
        assert not clause
        solver.set_phases(phases)
        assert solver.propagate() == (True, [])
        start = awake()
        cpu = time.process_time()
        assert deadline - start > 60
        trace = []
        if matched_formula:
            for call in range(1, 201):
                solver.conf_budget(240)
                solver.dec_budget(max(12_000, 2 * counts["variables"]))
                result = solver.solve_limited()
                trace.append(dict(call=call, counters=solver.accum_stats(), result=result))
                assert result is None
        else:
            solver.conf_budget(48_000)
            result = solver.solve_limited()
        elapsed = awake() - start
        stats = solver.accum_stats()
        write(output, dict(formula=assembly, counts=counts, hints=len(phases),
                           seconds=elapsed, cpu_seconds=time.process_time() - cpu,
                           counters=stats, result=result, trace=trace,
                           conflicts_per_second=stats["conflicts"] / elapsed))


if __name__ == "__main__":
    action, *args = sys.argv[1:]
    if action == "check":
        from rd1543_worker import check
        check("plain", 1409, *args)
    elif action == "toys":
        from rd1543_worker import toys
        toys("plain", 1409, *args)
    else:
        {"search": search, "raw": raw_search}[action](*args)
