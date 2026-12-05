"""One exact phase formula for multiple row-local suffix cutoffs."""

from itertools import combinations
from threading import Event, Thread
from time import process_time

from common import ANCHOR, LABELS, clause_set
from onehot import decode, one_hot
from pysat.solvers import Glucose42
from shadow import exact_signed


class Guarded:
    def __init__(self, rows, first, last, labels=LABELS, anchor=ANCHOR):
        self.rows = rows
        self.labels = labels
        self.anchor = anchor
        self.first = first
        self.last = last
        self.flags = {g: (3*i+1, 3*i+2, 3*i+3) for i, g in enumerate(labels)}
        next_var = 3 * len(labels) + 1
        self.states = {}
        for key, row in rows.items():
            stop = next_var + 3 * (len(row) + 1)
            self.states[key] = [tuple(range(i, i + 3)) for i in range(next_var, stop, 3)]
            next_var = stop
        starts = sorted({raw for row in rows.values() for raw, _ in row})
        self.gates = {raw: v for v, raw in enumerate(starts, next_var)}
        self.top = next_var + len(self.gates) - 1
        self.clauses = self.encode()

    def encode(self):
        clauses = [c for bits in self.flags.values() for c in one_hot(bits)]
        clauses.extend(c for path in self.states.values() for bits in path for c in one_hot(bits))
        clauses.extend(tuple(bits[c] for bits in self.flags.values()) for c in range(3))
        clauses.append((self.flags[self.anchor][0],))
        clauses.extend((v,) for raw, v in self.gates.items() if raw >= self.last)
        for key, row in self.rows.items():
            states = self.states[key]
            for i, (raw, _) in enumerate(row):
                gate = self.gates[raw]
                for width in range(1, min(2, len(row) - i) + 1):
                    glyphs = [g for _, triple in row[i:i + width] for g in triple]
                    for c in range(3):
                        slots = [*(self.flags[g][c] for g in glyphs), states[i + width][c], -states[i][c]]
                        clauses.extend((-gate, *clause) for clause in exact_signed(slots, width + 1))
        return list(dict.fromkeys(clauses))

    def units(self, cutoff):
        assert self.first <= cutoff <= self.last
        return [v if raw >= cutoff else -v for raw, v in self.gates.items()]

    def witness(self, model, remaining):
        original = decode(model, self.flags, self.states)
        original["states"] = {key: original["states"][key][-(len(row) + 1):]
                              for key, row in remaining.items()}
        return original


def independent(rows, first, last, labels=LABELS, anchor=ANCHOR):
    """Build end-indexed forbidden subsets, with variable IDs counted separately."""
    palette = len(labels)
    lookup = {g: i for i, g in enumerate(labels)}
    row_blocks = {}
    blocks = palette
    for key, row in rows.items():
        row_blocks[key] = blocks
        blocks += len(row) + 1
    starts = {raw for row in rows.values() for raw, _ in row}
    gate = {raw: 3 * blocks + i for i, raw in enumerate(sorted(starts), start=1)}
    clauses = [(3 * lookup[anchor] + 1,)]
    for c in (1, 2, 3):
        clauses.append(tuple(range(c, 3 * palette + 1, 3)))
    for i in range(blocks):
        a, b, c = range(3*i+1, 3*i+4)
        clauses.extend(((a, b, c), (-b, -a), (-c, -a), (-c, -b)))
    clauses.extend((v,) for raw, v in gate.items() if raw >= last)
    for key, row in rows.items():
        block = row_blocks[key]
        for end in range(1, len(row) + 1):
            for width in range(1, min(2, end) + 1):
                begin = end - width
                guard = -gate[row[begin][0]]
                for c in (1, 2, 3):
                    occurrences = [3 * lookup[g] + c for _, triplet in row[begin:end] for g in triplet]
                    literals = (*occurrences, -(3 * (block + begin) + c), 3 * (block + end) + c)
                    for subset in combinations(literals, width + 2):
                        clauses.append(tuple(dict.fromkeys((guard, *(-v for v in subset)))))
                    for subset in combinations(literals, len(literals) - width):
                        clauses.append(tuple(dict.fromkeys((guard, *subset))))
    return list(dict.fromkeys(clauses)), 3 * blocks + len(gate)


def compare(base, rebuilt, top):
    assert top == base.top and clause_set(base.clauses) == clause_set(rebuilt)


def model_holds(clauses, assumptions, model):
    positive = set(model)
    assert all(v in positive for v in assumptions)
    assert all(any(v in positive for v in clause) for clause in clauses)


def proof_lines(solver):
    # An empty clause emitted at an earlier assumption set cannot be reused.
    # Replay of a final empty under the current units authorizes the result.
    return [line for line in (solver.get_proof() or []) if line.strip() != "0"] + ["0"]


def timed_solve(solver, assumptions, seconds):
    stop = Event()
    deadline = process_time() + seconds

    def watch():
        while not stop.wait(0.02):
            if process_time() >= deadline:
                solver.interrupt()
                return

    thread = Thread(target=watch, daemon=True)
    thread.start()
    try:
        answer = solver.solve_limited(assumptions=assumptions, expect_interrupt=True)
    finally:
        stop.set()
        thread.join()
        solver.clear_interrupt()
    return answer if process_time() <= deadline + 0.1 else None


def engine(clauses, proof=True):
    return Glucose42(bootstrap_with=clauses, with_proof=proof)
