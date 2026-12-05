"""Certified binary carries and a single exact complementary lift."""

import gzip
import hashlib
import signal
import tempfile
from collections import Counter
from itertools import combinations, product
from threading import Event, Thread
from time import process_time

from framing import ANCHOR, GEN, LABELS
from pysat.solvers import Glucose42
from rup_replay import check as check_rup
from shadow import exact_signed

tempfile.tempdir = str(GEN)


def projection(tapes, labels=LABELS, anchor=ANCHOR):
    member = {glyph: v for v, glyph in enumerate(labels, 1)}
    clauses = [(member[anchor],)]
    top = len(member)
    states = {}
    for key, tape in tapes.items():
        state = tuple(range(top + 1, top + len(tape) + 2))
        states[key] = state
        top = state[-1]
        for width in (1, 2):
            for start in range(len(tape) - width + 1):
                flags = tuple(member[g] for _, triple in tape[start:start + width] for g in triple)
                clauses.extend(exact_signed((*flags, state[start + width], -state[start]), width + 1))
    return list(dict.fromkeys(clauses)), top, member, states


def canonical(clauses):
    return {frozenset(clause) for clause in clauses}


def independent_cnf(tapes, labels=LABELS, anchor=ANCHOR):
    """Derive forbidden subsets from slot capacities, allocating states afresh."""
    top = len(labels)
    clauses = [(labels.index(anchor) + 1,)]
    for tape in tapes.values():
        left = top + 1
        top += len(tape) + 1
        for tail, (_, triple) in enumerate(tape, 1):
            singles = tuple(labels.index(g) + 1 for g in triple)
            windows = [(singles, left + tail - 1)]
            if tail > 1:
                prev = tuple(labels.index(g) + 1 for g in tape[tail - 2][1])
                windows.append((prev + singles, left + tail - 2))
            for flags, enter in windows:
                slots = (*flags, left + tail, -enter)
                demand = len(flags) // 3 + 1
                # Set too many slots on either side of the equality to falsify it.
                for limit, polarity in ((demand + 1, -1), (len(slots) - demand + 1, 1)):
                    clauses.extend(tuple(dict.fromkeys(polarity * v for v in wrong))
                                   for wrong in combinations(slots, limit))
    return clauses, top


def binary_witness(tapes, model, members, states):
    positive = set(model)
    selected = sorted(g for g, var in members.items() if var in positive)
    if ANCHOR in members and ANCHOR not in selected:
        raise ValueError("the witness omitted the anchor")
    trace = {key: [int(v in positive) for v in states[key]] for key in tapes}
    replay_binary(tapes, set(selected), trace)
    return {"members": selected, "states": trace}


def replay_binary(tapes, members, states):
    for key, tape in tapes.items():
        path = states[key]
        if len(path) != len(tape) + 1 or any(s not in (0, 1) for s in path):
            raise ValueError("invalid binary state tape")
        total = 0
        for i, (_, triple) in enumerate(tape):
            count = sum(g in members for g in triple)
            if count != 1 + path[i] - path[i + 1]:
                raise ValueError(f"literal count mismatch at {key}, raw {tape[i][0]}")
            total += count
            offset = total - (i + 1)
            if offset != path[0] - path[i + 1] or offset not in (path[0] - 1, path[0]):
                raise ValueError("prefix-band mismatch")


def complement(tapes, selected, labels=LABELS):
    """Adapt W334's exact two-bit carry to fixed native framing and membership."""
    split = {g: v for v, g in enumerate((g for g in labels if g not in selected), 1)}
    top = len(split)
    clauses = [tuple(split.values()), tuple(-v for v in split.values())]
    states = {}

    def allocate():
        nonlocal top
        top += 2
        clauses.append((1 - top, -top))
        return (top - 1, top)

    def force(bits, state):
        return tuple(v if state == i else -v for i, v in enumerate(bits, 1))

    for key, tape in tapes.items():
        path = [allocate() for _ in range(len(tape) + 1)]
        states[key] = path
        for i, (_, triple) in enumerate(tape):
            remaining = tuple(g for g in triple if g in split)
            unique = tuple(dict.fromkeys(remaining))
            for values in product((False, True), repeat=len(unique)):
                choice = dict(zip(unique, values, strict=True))
                guard = tuple(-split[g] if choice[g] else split[g] for g in unique)
                n1 = sum(choice[g] for g in remaining)
                counts = (3 - len(remaining), n1, len(remaining) - n1)
                if 3 in counts:
                    clauses.append(guard)
                elif counts == (1, 1, 1):
                    for a, b in zip(path[i], path[i + 1], strict=True):
                        clauses.extend((guard + (-a, b), guard + (a, -b)))
                else:
                    for bits, state in ((path[i], counts.index(2)), (path[i + 1], counts.index(0))):
                        clauses.extend(guard + (v,) for v in force(bits, state))
    return list(dict.fromkeys(clauses)), top, split, states


def exact_witness(tapes, model, selected, split, states):
    positive = set(model)
    chart = {**{g: 0 for g in selected}, **{g: 1 if v in positive else 2 for g, v in split.items()}}
    trace = {}
    for key, path in states.items():
        trace[key] = [sum(i for i, bit in enumerate(bits, 1) if bit in positive) for bits in path]
    replay_exact(tapes, chart, trace)
    return {"chart": chart, "states": trace}


def replay_exact(tapes, chart, trace, anchor=ANCHOR):
    if set(chart.values()) != {0, 1, 2} or chart[anchor] != 0:
        raise ValueError("invalid three-class chart")
    for key, tape in tapes.items():
        path = trace[key]
        if len(path) != len(tape) + 1 or any(s not in (0, 1, 2) for s in path):
            raise ValueError("invalid full state tape")
        for i, (_, triple) in enumerate(tape):
            counts = Counter(chart[g] for g in triple)
            required = [1 + (path[i] == c) - (path[i + 1] == c) for c in range(3)]
            if [counts[c] for c in range(3)] != required:
                raise ValueError(f"one-hot transition mismatch at {key}, raw {tape[i][0]}")


def model_holds(clauses, model):
    signed = set(model)
    if not all(any(v in signed for v in clause) for clause in clauses):
        raise ValueError("solver model violates its clauses")


def proof_under_cpu_limit(clauses, top, path, deadline):
    def expired(_signal, _frame):
        raise TimeoutError("proof CPU budget")

    previous = signal.signal(signal.SIGPROF, expired)
    try:
        signal.setitimer(signal.ITIMER_PROF, max(0.000001, deadline - process_time()))
        return check_rup(clauses, top, path, cap=7200)
    except TimeoutError:
        return {"status": "UNKNOWN", "reason": "proof CPU budget"}
    finally:
        signal.setitimer(signal.ITIMER_PROF, 0)
        signal.signal(signal.SIGPROF, previous)


def decide(clauses, top, deadline, solve_deadline, proof_key, audit, replay_clauses=None):
    """Run one proof-producing query. Only independently checked decisions count."""
    start = process_time()
    formula = "".join(" ".join(map(str, clause)) + " 0\n" for clause in clauses).encode()
    row = {"status": "UNKNOWN", "variables": top, "clauses": len(clauses),
           "formula_sha256": hashlib.sha256(formula).hexdigest()}
    if process_time() >= min(deadline, solve_deadline):
        return {**row, "reason": "construction budget", "cpu_seconds": process_time() - start}, None
    stopped = Event()
    with Glucose42(bootstrap_with=clauses, with_proof=True) as solver:
        def watch():
            while not stopped.wait(0.02):
                if process_time() >= solve_deadline:
                    solver.interrupt()
                    break

        timer = Thread(target=watch, daemon=True)
        timer.start()
        solve_start = process_time()
        try:
            status = solver.solve_limited(expect_interrupt=True)
        finally:
            stopped.set()
            timer.join()
        row.update(stats=solver.accum_stats(), solve_cpu_seconds=process_time() - solve_start)
        witness = None
        if status is None or process_time() >= solve_deadline:
            row["reason"] = "search budget"
        elif status:
            model = solver.get_model()
            model_holds(clauses, model)
            witness = audit(model)
            row["status"] = "SAT"
        else:
            proof = solver.get_proof()
            if not proof:
                # A root contradiction may already be visible without learned clauses.
                proof = ["0"]
                row["direct_root_check"] = True
            payload = gzip.compress(("\n".join(proof) + "\n").encode(), compresslevel=3, mtime=0)
            path = GEN / f"{proof_key}.rup.gz"
            path.write_bytes(payload)
            row["proof"] = {"path": str(path.relative_to(GEN.parent.parent)), "bytes": len(payload),
                            "sha256": hashlib.sha256(payload).hexdigest()}
            if process_time() < deadline:
                base = clauses if replay_clauses is None else replay_clauses
                row["replay"] = proof_under_cpu_limit(base, top, path, deadline)
                row["status"] = row["replay"]["status"]
        row["cpu_seconds"] = process_time() - start
        if process_time() >= deadline:
            row.update(status="UNKNOWN", reason="aggregate budget")
            witness = None
        return row, witness
