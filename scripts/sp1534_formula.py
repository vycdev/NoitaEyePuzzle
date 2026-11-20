"""Export and solve the frozen eager Noita practice-puzzle clauses."""
from array import array
from contextlib import ExitStack
from pathlib import Path
import sys

from pysat.solvers import Solver

from cg1426_pool import peak_rss
from cl1466_engine import load_case
from ds1484_packets import replay
from kn25_1493_eager import build
from sc1409_replay_io import pin, read, text_hash, write
from sc1409_replay_sat import TRUE, awake
from sc1409_sat import SEED

WORK = Path("generated/sp1534")
OUT = Path("results/satport29_1534_20261120")
FORMULAS = WORK / "formulas"
CERTS = WORK / "certificates"
CASES = {
    "391_EN0": ("k391_1525/fresh/solver", "fresh_en0", 391),
    "400_EN1": ("k718_1520/fresh_run/fresh_solver", "fresh_en1", 400),
    "360_P3": ("fd1530/solver", "P3_360", 360),
    "360_P1": ("fd1530/solver", "P1_360", 360),
    "400_EN0": ("k718_1520/fresh_run/fresh_solver", "fresh_en0", 400),
    "360_shuffle": ("fd1530/solver", "shuffle_360", 360),
    "385_wrong_control": ("fd1530/solver", "P2_385", 385),
}
PILOT = ("kissat404", "cadical300", "maplechrono", "glucose42")
TOY_BACKENDS = ("cadical195", *PILOT, "lingeling")
GIB = 1 << 30


def files(label):
    folder, stem, _ = CASES[label]
    base = Path("generated") / folder / "inputs" / stem
    return base.with_suffix(".txt"), base.with_suffix(".root.json")


class ClauseSink:
    """A packed clause list. Each signed little-endian int32 clause ends in zero."""
    def __init__(self, stream):
        self.stream = stream
        self.buffer = array("i")
        self.clauses = self.literals = 0

    def add_clause(self, clause):
        self.buffer.extend(clause)
        self.buffer.append(0)
        self.clauses += 1
        self.literals += len(clause)
        if len(self.buffer) >= 262_144:
            self.flush()

    def flush(self):
        self.buffer.tofile(self.stream)
        del self.buffer[:]


def export(label, case, root):
    assert sys.byteorder == "little" and array("i").itemsize == 4
    base = FORMULAS / label
    binary = base.with_suffix(".clauses")
    with binary.open("wb") as stream:
        sink = ClauseSink(stream)
        enc = build(sink, case, root, "E+P")
        sink.flush()
    counts = enc.formula.counts()
    assert counts["clauses"] == sink.clauses and counts["literals"] == sink.literals
    assert binary.stat().st_size == 4 * (sink.clauses + sink.literals)
    assert not enc.deferred
    mapping = dict(counts=counts, families=enc.formula.family_counts(), phases=enc.formula.phases)
    if enc.names is not None:
        edges = {edge: idx for idx, edge in enumerate(enc.letters)}
        mapping.update(
            q=enc.names.forward, moves=[move.inverse for move in enc.moves],
            letters=[enc.letters[edge] for edge in edges],
            paths=[[edges[edge] for edge in path[1:]] for path in enc.paths],
        )
    index = base.with_suffix(".json")
    write(index, mapping)
    return dict(cnf=pin(binary), variable_map=pin(index), counts=counts,
                families=mapping["families"], phases=len(mapping["phases"]))


def add_export(solver, label):
    data = array("i")
    data.frombytes((FORMULAS / f"{label}.clauses").read_bytes())
    clause = []
    for lit in data:
        if lit:
            clause.append(lit)
        else:
            solver.add_clause(clause)
            clause = []
    assert not clause


class Projection:
    def __init__(self, label, case):
        self.case = case
        mapping = read(FORMULAS / f"{label}.json")
        self.phases = mapping["phases"]
        self.variables = mapping["counts"]["variables"]
        self.q = self.moves = self.letters = self.paths = None
        if "q" in mapping:
            convert = lambda rows: [{int(k): v for k, v in row.items()} for row in rows]
            self.q = convert(mapping["q"])
            self.moves = [convert(rows) for rows in mapping["moves"]]
            self.letters = convert(mapping["letters"])
            self.paths = mapping["paths"]

    def key_literals(self, key):
        assert self.q is not None
        n = self.case.n
        yield from (choices[glyph] for choices, glyph in zip(self.q, key["q"], strict=True))
        for rows, move in zip(self.moves, key["T"], strict=True):
            yield from (choices[(site + 1) % n] for choices, site in zip(rows, move, strict=True))

    def text_block(self, text):
        seen = set()
        clause = []
        for crib, path, line in zip(self.case.crib, self.paths, text, strict=True):
            for known, edge, letter in zip(crib, path, line, strict=True):
                if known is None and edge not in seen:
                    seen.add(edge)
                    clause.append(-self.letters[edge][letter])
        return [lit for lit in clause if lit != -TRUE]

    def decode(self, model):
        assert self.q is not None
        values = bytearray(self.variables + 1)
        for lit in model:
            if 0 < lit <= self.variables:
                values[lit] = 1

        def selected(choices):
            return next(index for index, lit in choices.items()
                        if lit == TRUE or (lit > TRUE and values[lit]))

        n = self.case.n
        key = dict(q=[selected(row) for row in self.q],
                   T=[[(selected(row) - 1) % n for row in move] for move in self.moves],
                   plaintext=[[selected(self.letters[edge]) for edge in path] for path in self.paths])
        assert all(key["q"][i] == glyph for i, glyph in self.case.names.items())
        assert all(key["T"][i] == row for i, row in self.case.moves.items())
        replay(self.case.packet(), key)
        return key


def loaded_solver(stack, backend, label, projection, clauses):
    solver = stack.enter_context(Solver(name=backend))
    if backend.startswith("cadical"):
        solver.configure({"seed": SEED})
    add_export(solver, label)
    for clause in clauses:
        solver.add_clause(clause)
    if backend != "kissat404":
        solver.set_phases(projection.phases)
    return solver


def models(label, case, backend, *, block_keys=False, units=(), stop=float("inf")):
    """Enumerate projected keys or distinct texts, with one solver in memory."""
    projection = Projection(label, case)
    blocks = [[lit] for lit in dict.fromkeys(units) if lit != TRUE]
    incremental = backend != "kissat404"
    with ExitStack() as stack:
        solver = None
        while awake() < stop:
            if solver is None:
                solver = loaded_solver(stack, backend, label, projection, blocks)
            if not solver.solve():
                return
            key = projection.decode(solver.get_model())
            yield key
            if block_keys:
                clause = [-lit for lit in projection.key_literals(key) if lit != TRUE]
            else:
                clause = projection.text_block(key["plaintext"])
            if incremental:
                solver.add_clause(clause)
            else:
                blocks.append(clause)
                stack.close()
                solver = None
        raise TimeoutError("Wall-clock solve limit reached between models")


def solve(label, backend, job, launched, stop):
    case = load_case(files(label)[0])
    elapsed = lambda: awake() - launched
    meta = WORK / f"{job}.state.json"
    progress = dict(label=label, backend=backend, status="SEARCHING", cap=400)
    write(meta, progress)
    found = set()
    status = "UNSAT"
    try:
        with (CERTS / f"{job}.jsonl").open("x") as stream:
            for key in models(label, case, backend, stop=stop):
                digest = text_hash(key["plaintext"])
                assert digest not in found
                seconds = elapsed()
                rss = peak_rss()
                if awake() >= stop or rss >= 4 * GIB:
                    status = "CAPPED" if awake() >= stop else "MEMORY"
                    break
                import json
                line = dict(witness=key, seconds=seconds, peak_rss_bytes=rss, text_sha256=digest)
                stream.write(json.dumps(line, separators=(",", ":")) + "\n")
                stream.flush()
                found.add(digest)
                status = "EXHAUSTED"
                if len(found) == 400:
                    status = "TEXT_LIMIT"
                    break
    except TimeoutError:
        status = "CAPPED"
    except (AssertionError, KeyError, IndexError, StopIteration):
        write(meta, dict(progress, status="MODEL_OR_REPLAY_ERROR"))
        raise
    write(meta, dict(progress, status=status, certificates=len(found), elapsed_seconds=elapsed(),
                     peak_rss_bytes=peak_rss()))


def export_root(label):
    packet, root = files(label)
    case = load_case(packet)
    assert (case.n, case.a, sum(map(len, case.crib))) == (29, 27, 1027)
    assert sum(x is not None for line in case.crib for x in line) == CASES[label][2]
    result = export(label, case, read(root))
    write(WORK / f"{label}.export.json", dict(packet=pin(packet), root=pin(root), **result))


if __name__ == "__main__":
    action, *args = sys.argv[1:]
    if action == "export":
        export_root(*args)
    else:
        assert action == "solve"
        label, backend, job, launched, stop = args
        solve(label, backend, job, float(launched), float(stop))
