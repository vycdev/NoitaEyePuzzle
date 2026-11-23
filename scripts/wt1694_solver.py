"""Whole-text practice search on the frozen and compact L1249 formulas."""

import ast
from collections import Counter
from dataclasses import dataclass
import ctypes
import math
from pathlib import Path
import sys
from types import SimpleNamespace
from unittest.mock import patch

import numpy as np
from scipy.optimize import linear_sum_assignment

import ck1571_runtime
from ft1578_runtime import ROOT, awake, read, write

# This archived builder's command-line setup is for its own run directory.
with patch.object(ck1571_runtime, "setup"):
    import ck1571_worker as stock

from ds1484_packets import encrypt
from sc1409_replay_sat import FALSE, TRUE

LEVELS = (2, 8, 32, 128, None)
PIN_COUNT = 8
SMOOTH_SECONDS = 120
SMOOTH_ITERATIONS = 480
SMOOTH_SEED = 1283
RANDOM_SEED = 1694001
WORK = ROOT / "generated/wholetext57_1694"
BINARY = WORK / "rank.dylib"
SOURCE = ROOT / "scripts"


def archived_functions(file, names, scope):
    path = SOURCE / file
    tree = ast.parse(path.read_text(), filename=str(path))
    definitions = [node for node in tree.body if isinstance(node, ast.FunctionDef)
                   and node.name in names]
    assert {item.name for item in definitions} == names
    exec(compile(ast.Module(body=definitions, type_ignores=[]), str(path), "exec"), scope)


def adapt(case):
    assert case.readers == [case.n * x // case.a for x in range(case.a)]
    text, cipher = [], []
    for known, body in zip(case.crib, case.ciphertext, strict=True):
        cut = known.index(None) if None in known else len(known)
        assert cut and all(x is None for x in known[cut:]) and len(known) == len(body)
        text.append(known[:cut])
        cipher.append(body[:cut])
    return dict(n=case.n, a=case.a, crib=text, ciphertext=cipher, fixed_actions=case.moves)


def smooth(case, destination):
    p = adapt(case)
    scope = dict(np=np, math=math, time=SimpleNamespace(monotonic=awake),
                 linear_sum_assignment=linear_sum_assignment)
    archived_functions("rx1254_soft.py", {"sinkhorn", "evidence"}, scope)
    archived_functions("nh1266_soft.py",
                       {"hard", "anchors", "bootstrap", "joint_step", "joint_relax"}, scope)
    # Apply the exact floor readers to the archived initializer and its mask too.
    # Its old 83-card shortcut used 3*x, unlike the long-job inputs.
    path = SOURCE / "rx1254_soft.py"
    node = next(node for node in ast.parse(path.read_text()).body
                if isinstance(node, ast.FunctionDef) and node.name == "initialise")
    text = ast.unparse(node)
    old = "list(range(0, 81, 3)) if (n, a) == (83, 27) else [n * i // a for i in range(a)]"
    assert text.count(old) == 1
    scope["model_banks"] = lambda n, a: case.readers
    exec(text.replace(old, "model_banks(n, a)"), scope)
    moves, names, meta = scope["joint_relax"](p, SMOOTH_SECONDS, SMOOTH_SEED, SMOOTH_ITERATIONS)
    assert meta["iterations"] and np.isfinite(moves).all() and np.isfinite(names).all()
    q = np.argsort(scope["hard"](names))
    np.savez(destination, moves=moves, q=q)
    return {k: meta[k] for k in ("seconds", "iterations", "best_surrogate_loss",
                                "all_observations_per_pass", "anchor_conflicts")}


class NativeRanking:
    def __init__(self):
        self.rank = ctypes.CDLL(str(BINARY)).wt1694_rank
        ints = np.ctypeslib.ndpointer(np.intc, flags="C_CONTIGUOUS")
        doubles = np.ctypeslib.ndpointer(np.float64, flags="C_CONTIGUOUS")
        self.rank.argtypes = [ctypes.c_int, ctypes.c_int, ints, ctypes.c_int, doubles,
                              ctypes.c_int, ctypes.c_int, ctypes.c_uint64, ints, ints,
                              ctypes.POINTER(ctypes.c_int)]
        self.rank.restype = ctypes.c_int

    def rows(self, case, moves, *, mode=0, target=None, progress=lambda: None):
        n, limit = case.n, LEVELS[-2]
        readers = np.asarray(case.readers, dtype=np.intc)
        ranked, counts = [], []
        for letter, probs in enumerate(moves):
            progress()
            buffer = np.empty((limit, n), dtype=np.intc)
            reference = np.asarray(target[letter] if target is not None else [], dtype=np.intc)
            count = ctypes.c_int()
            length = self.rank(n, letter, readers, case.a, np.ascontiguousarray(probs),
                               limit, mode, RANDOM_SEED + letter, reference, buffer,
                               ctypes.byref(count))
            assert length >= 1 and count.value >= length
            ranked.append(length if mode == 2 else buffer[:length].tolist())
            counts.append(count.value)
        return ranked, counts


@dataclass
class Cuts:
    levels: dict
    pins: dict
    admitted: dict

    @classmethod
    def build(cls, pool, rankings, pinned):
        levels, pins, admitted = {}, {}, {}
        formula = pool.formula
        with formula.section("ranked_row_cuts"):
            for letter, ranking in enumerate(rankings):
                if letter in pool.case.moves:
                    continue
                move = pool.moves[letter]
                entries = []
                for row in ranking[:LEVELS[-2]]:
                    arcs = [move.inverse[site].get((old + 1) % pool.n, FALSE)
                            for site, old in enumerate(row)]
                    choice = FALSE
                    if FALSE not in arcs:
                        choice = formula.fresh()
                        for arc in arcs:
                            formula.add(-choice, arc)
                    entries.append((choice, arcs))
                admitted[letter] = [choice != FALSE for choice, _ in entries]
                levels[letter] = {}
                for m in LEVELS[:-1]:
                    gate = levels[letter][m] = formula.fresh()
                    formula.add(-gate, *(choice for choice, _ in entries[:m]))
                    options = [arcs for choice, arcs in entries[:m] if choice != FALSE]
                    for column in zip(*options, strict=True):
                        formula.add(-gate, *sorted(set(column)))
                if letter in pinned:
                    gate = pins[letter] = formula.fresh()
                    formula.add(-gate, entries[0][0])
        return cls(levels, pins, admitted)

    def assumptions(self, cutoffs, pins):
        active = {self.levels[letter][m]: ("cut", letter)
                  for letter, m in cutoffs.items() if m is not None}
        active.update({self.pins[letter]: ("pin", letter) for letter in sorted(pins)})
        return active


def relax_core(core, active, cutoffs, pins):
    assert set(core) <= active.keys()
    widened, freed, dropped = [], [], []
    for kind, letter in sorted(active[lit] for lit in core):
        if kind == "cut":
            m = cutoffs[letter]
            cutoffs[letter] = LEVELS[LEVELS.index(m) + 1]
            widened.append(letter)
            if cutoffs[letter] is None:
                freed.append(letter)
        else:
            pins.remove(letter)
            dropped.append(letter)
    return dict(rows_widened=widened, rows_freed=freed, pins_dropped=dropped)


def pinned_rows(case):
    frequency = Counter(x for body in case.crib for x in body if x is not None)
    return sorted(frequency.keys() - case.moves.keys(), key=lambda x: (-frequency[x], x))[:PIN_COUNT]


def solver_for(variant):
    solver = (stock.CheckedCadical if variant == "compact" else stock.Cadical300)()
    solver.configure({"seed": stock.SEED})
    return solver


def key_phases(pool, guess):
    preferred = [lit for lit in stock.assumptions(pool, guess) if abs(lit) != TRUE]
    replaced = {abs(lit) for lit in preferred}
    return [lit for lit in pool.formula.phases if abs(lit) not in replaced] + preferred


def search(case, root, variant, soft, arm, deadline, output, parent):
    import os

    started = awake()
    state = dict(status="RANKING", arm=arm, rounds=[], certificate=None)

    def publish(status, solver=None, active=None):
        assert os.getppid() == parent
        state.update(status=status, awake_seconds=awake() - started,
                     snapshot_awake=awake(), peak_rss_bytes=stock.peak_rss(), active_round=active)
        if solver is not None:
            state["sat"] = solver.accum_stats()
        write(output, state)

    publish("RANKING")
    with np.load(soft, allow_pickle=False) as data:
        q = data["q"].tolist()
        ranking, menu_counts = NativeRanking().rows(case, data["moves"], mode=int(arm == "random"))
    guess = dict(q=q, T=[row[0] for row in ranking])
    p = adapt(case)
    encoded = encrypt(p["crib"], q, guess["T"], case.readers)
    hits = sum(x == y for r, s in zip(encoded, p["ciphertext"], strict=True)
               for x, y in zip(r, s, strict=True))
    pinned = pinned_rows(case)
    state.update(menu_counts=menu_counts, ranked_prefix_hits=hits, initial_pins=pinned,
                 supplied=sum(map(len, p["crib"])), ranking_seconds=awake() - started)
    publish("BUILDING")
    with solver_for(variant) as solver:
        before = awake()
        pool = stock.build(solver, case, root, variant)
        state.update(base_cnf=pool.formula.counts(), build_seconds=awake() - before)
        if pool.names is None:
            return publish("UNSAT", solver)
        gates = Cuts.build(pool, ranking, pinned)
        solver.set_phases(key_phases(pool, guess))
        state.update(restricted_cnf=pool.formula.counts(),
                     admitted_by_level={str(x): [sum(arcs[:m]) for m in LEVELS[:-1]]
                                        for x, arcs in gates.admitted.items()})
        cutoffs = dict.fromkeys(gates.levels, LEVELS[0])
        pins = set(pinned)
        while awake() < deadline - .45:
            active = gates.assumptions(cutoffs, pins)
            round_start = awake()
            conflicts_before = solver.accum_stats()["conflicts"]
            current = dict(number=len(state["rounds"]) + 1, m_before=cutoffs.copy(),
                           pins_before=sorted(pins), calls=0)

            def measure():
                current.update(seconds=awake() - round_start, peak_rss_bytes=stock.peak_rss(),
                               conflicts=solver.accum_stats()["conflicts"] - conflicts_before)

            publish("SEARCHING", solver, current)
            last = awake()
            while awake() < deadline - .45:
                assert os.getppid() == parent
                solver.conf_budget(240)
                solver.dec_budget(max(12000, 2 * pool.formula.variables))
                result = solver.solve_limited(assumptions=list(active))
                current["calls"] += 1
                if result is None:
                    if awake() - last >= 5:
                        measure()
                        publish("SEARCHING", solver, current)
                        last = awake()
                    continue
                if result:
                    key, _ = stock.extract(pool, solver, "eager")
                    assert all(m is None or key["T"][x] in ranking[x][:m] for x, m in cutoffs.items())
                    assert all(key["T"][x] == ranking[x][0] for x in pins)
                    assert len(stock.replay(case.packet(), key)) == sum(map(len, case.ciphertext))
                    current["status"] = "SAT"
                    state["certificate"] = key
                    measure()
                    state["rounds"].append(current)
                    return publish("CERTIFIED", solver)
                core = list(solver.get_core() or [])
                current.update(status="UNSAT", **relax_core(core, active, cutoffs, pins))
                measure()
                state["rounds"].append(current)
                state.update(m_after=cutoffs.copy(), pins_after=sorted(pins))
                if not core:
                    return publish("UNSAT", solver)
                publish("SEARCHING", solver)
                break
            else:
                current["status"] = "TIME_CAP"
                measure()
                state["rounds"].append(current)
                return publish("TIME_CAP", solver)
        return publish("TIME_CAP", solver)


def limit_search_reads(allowed):
    allowed = {Path(path).resolve() for path in allowed}
    lane_prefix = ROOT.name + "-"
    def guard(event, args):
        if event == "open" and isinstance(args[0], (str, bytes, Path)):
            path = Path(args[0].decode() if isinstance(args[0], bytes) else args[0]).resolve()
            protected = (path.is_relative_to(ROOT / "generated")
                         or path.is_relative_to(ROOT / "results")
                         or path.is_relative_to(ROOT / "scratch")
                         or path.is_relative_to(ROOT / "raw")
                         or any(part.startswith(lane_prefix) for part in path.relative_to("/").parts))
            if protected and path not in allowed:
                raise PermissionError(f"Unexported practice input: {path}")
    sys.addaudithook(guard)
