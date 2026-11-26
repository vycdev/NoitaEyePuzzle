"""Exact feasibility for one Noita deck rule across all messages."""

from collections import defaultdict
from ctypes import CDLL, POINTER, c_double, c_int, c_ubyte, c_uint64, c_void_p
from functools import cache
from itertools import chain
import subprocess
from threading import Timer
from time import process_time

from jr1807_data import BANK_SIZE, N, ROOT, SHORT, WORK, catalog, pulls

SOURCE = ROOT / "scripts/jr1807_joint.cpp"
BINARY = WORK / "joint.dylib"
STATUSES = ("INFEASIBLE", "FEASIBLE", "CAPPED")


def build():
    subprocess.run(["clang++", "-std=c++20", "-O3", "-Wall", "-Wextra", "-Werror",
                    "-dynamiclib", str(SOURCE), "-o", str(BINARY)], check=True, timeout=55)


@cache
def library():
    lib = CDLL(str(BINARY))
    lib.jr_rule.argtypes = [c_int, POINTER(c_ubyte)]
    lib.jr_rule.restype = c_void_p
    lib.jr_free.argtypes = [c_void_p]
    lib.jr_free.restype = None
    lib.jr_check.argtypes = [
        c_void_p, c_int, c_int, POINTER(c_int), POINTER(c_ubyte), c_int, c_double,
        POINTER(c_int), POINTER(c_uint64), POINTER(c_int), POINTER(c_int),
    ]
    lib.jr_check.restype = c_int
    return lib


def body_name(i, count):
    return SHORT[i] if count == 9 else str(i + 1)


def position(i, t, count):
    return dict(message=body_name(i, count), position=t + 1)


def grade_core(kind, left, t, right, u, fork, count):
    if kind == 3:
        return dict(kind="full joint search exhausted")
    if kind == 4:
        return dict(kind="shared-bank and reset fork slices",
                    first_message=body_name(left, count), second_message=body_name(right, count),
                    start_position=fork + 1, first_end=t + 1, second_end=u + 1)
    return dict(kind="consecutive glyph return" if kind == 1 else "shared-reset glyph path",
                first=position(left, t, count), last=position(right, u, count),
                first_common_pre_read_position=fork + 1 if kind == 2 else None)


@cache
def legacy_index(rule):
    _, raw = catalog()[1][rule]
    return {int(l): {int(code, 16) for code in codes} for l, codes in raw.items()}


def legacy_core(cipher, rule):
    patterns = legacy_index(rule)
    if not patterns:
        return None
    largest = max(patterns)
    smallest = min(patterns)
    for i, body in enumerate(cipher):
        for t in range(len(body) - smallest + 1):
            name = {}
            code = 0
            for l, glyph in enumerate(body[t:t + largest], 1):
                code = 16 * code + name.setdefault(glyph, len(name))
                if l in patterns and code in patterns[l]:
                    return dict(kind="step 1804 forbidden subwindow", first=position(i, t, len(cipher)),
                                last=position(i, t + l - 1, len(cipher)))
    return None


class NativeRule:
    def __init__(self, rule, n):
        lib = library()
        self.n = n
        self.handle = lib.jr_rule(n, (c_ubyte * (n * n))(*chain.from_iterable(pulls(rule, n))))
        if not self.handle:
            raise ValueError(f"Invalid cyclic rule {rule}, n={n}")

    def __del__(self):
        if getattr(self, "handle", None):
            library().jr_free(self.handle)

    def check(self, cipher, common, k, budget, witness):
        size = sum(map(len, cipher))
        scopes = 1 if common else len(cipher)
        reads = (c_int * size)() if witness else None
        resets = (c_int * (self.n * scopes))() if witness else None
        core = (c_int * 6)()
        stats = (c_uint64 * 3)()
        status = library().jr_check(
            self.handle, k, len(cipher), (c_int * len(cipher))(*map(len, cipher)),
            (c_ubyte * size)(*chain.from_iterable(cipher)), int(common), budget,
            core, stats, reads, resets,
        )
        if status not in range(3):
            raise RuntimeError(f"Native solver failed with status {status}")
        detail = dict(nodes=stats[0], reached=stats[1], joint_reads=stats[2])
        if status == 0 and core[0]:
            detail["core"] = grade_core(*core, len(cipher))
        if status == 1 and witness:
            offset = 0
            sites = []
            for body in cipher:
                sites.append(reads[offset:offset + len(body)])
                offset += len(body)
            decks = [resets[p:p + self.n] for p in range(0, len(resets), self.n)]
            detail["sites"] = sites
            detail["resets"] = decks * len(cipher) if common else decks
        return STATUSES[status], detail


@cache
def native(rule, n):
    return NativeRule(rule, n)


def advance_groups(cipher, common, n):
    groups = [defaultdict(dict) for _ in range(1 if common else len(cipher))]
    for i, body in enumerate(cipher):
        values = groups[0 if common else i]
        for t, glyph in enumerate(body):
            seen = values[glyph]
            p = t % n
            for q in ((p - 1) % n, (p + 1) % n):
                if q in seen:
                    a, u = seen[q]
                    return groups, dict(kind="pure-advance adjacent reader sites",
                                        first=position(a, u, len(cipher)),
                                        last=position(i, t, len(cipher)),
                                        clock_difference_mod_n=(t - u) % n)
            seen.setdefault(p, (i, t))
    return groups, None


def pure_advance(cipher, n, k, common, budget, witness, stop, groups=None):
    # Each glyph has one initial coordinate per reset scope; its observations
    # force the corresponding cyclic translations of the clock phases into B.
    # Distinct glyph coordinates are injective within exactly that scope.
    from pysat.card import CardEnc, EncType
    from pysat.solvers import Glucose4

    if groups is None:
        groups, core = advance_groups(cipher, common, n)
        if core:
            return "INFEASIBLE", dict(core=core)
    if any(len(phases) > k for values in groups for phases in values.values()):
        return "INFEASIBLE", dict(core=dict(kind="one glyph requires more than the bank capacity"))
    if process_time() >= stop:
        return "CAPPED", {}
    anchor_scope = 0
    anchor_glyph = max(groups[anchor_scope], key=lambda g: len(groups[anchor_scope][g]))
    bank_bits = list(range(1, n + 1))
    cap = CardEnc.atmost(bank_bits, bound=k, encoding=EncType.seqcounter)
    fill = CardEnc.atleast(bank_bits, bound=k, top_id=cap.nv, encoding=EncType.seqcounter)
    allocated = fill.nv
    clauses = list(cap.clauses) + list(fill.clauses)
    clauses.extend([-bank_bits[i], -bank_bits[(i + 1) % n]] for i in range(n))
    placements = []
    for s, values in enumerate(groups):
        occupied = [[] for _ in range(n)]
        candidates = {}
        for glyph, phases in sorted(values.items(), key=lambda p: (-len(p[1]), p[0])):
            starts = (0,) if s == anchor_scope and glyph == anchor_glyph else range(n)
            ids = {}
            for r in starts:
                allocated += 1
                ids[r] = allocated
                occupied[r].append(allocated)
                clauses.extend([-allocated, bank_bits[(r - t) % n]] for t in phases)
            # At least one placement is enough. Any chosen placement can be
            # read back because all occupied coordinates are disjoint by glyph.
            clauses.append(list(ids.values()))
            candidates[glyph] = ids
            if process_time() >= stop:
                return "CAPPED", {}
        for literals in occupied:
            encoding = CardEnc.atmost(literals, bound=1, top_id=allocated, encoding=EncType.seqcounter)
            clauses.extend(encoding.clauses)
            allocated = max(allocated, encoding.nv)
        placements.append(candidates)

    with Glucose4() as solver:
        # Chunk construction to check CPU time even on the largest A formula.
        for i in range(0, len(clauses), 4096):
            solver.append_formula(clauses[i:i + 4096])
            if process_time() >= stop:
                return "CAPPED", {}
        # The timer also limits the longest foreign-library call. Conflict
        # slices preserve clauses between calls on this same instance.
        value = None
        calls = 0
        while value is None:
            remaining = stop - process_time()
            if remaining <= 0:
                break
            solver.conf_budget(500)
            timer = Timer(min(budget, remaining), solver.interrupt)
            timer.start()
            try:
                value = solver.solve_limited(expect_interrupt=True)
            finally:
                timer.cancel()
                timer.join()
            calls += 1
            solver.clear_interrupt()
        detail = dict(variables=allocated, clauses=len(clauses), sat_calls=calls)
        if value is None or process_time() >= stop:
            return "CAPPED", detail
        if not value:
            detail["core"] = dict(kind="full joint pure-advance formula")
            return "INFEASIBLE", detail
        if witness:
            true = {i for i in solver.get_model() if i > 0}
            selected = [{g: next(p for p, var in ids.items() if var in true)
                         for g, ids in candidates.items()} for candidates in placements]
            sites = [[(selected[0 if common else i][g] - t) % n for t, g in enumerate(body)]
                     for i, body in enumerate(cipher)]
            resets = []
            for ids in selected:
                start = [None] * n
                for g, p in ids.items():
                    start[p] = g
                unassigned = iter(sorted(set(range(n)) - ids.keys()))
                resets.append([next(unassigned) if g is None else g for g in start])
            detail["sites"] = sites
            detail["resets"] = resets * len(cipher) if common else resets
        return "FEASIBLE", detail


def check(cipher, rule, tier, seconds, *, n=N, k=BANK_SIZE, witness=False, use_legacy=True,
          use_advance=True):
    if tier not in ("A", "B") or seconds <= 0:
        raise ValueError((tier, seconds))
    if not cipher or any(not b or min(b) < 0 or max(b) >= n for b in cipher):
        raise ValueError("Each message must consist of legal deck glyphs")
    start = process_time()
    if n == N and use_legacy and rule != "advance":
        core = legacy_core(cipher, rule)
        if core and process_time() - start < seconds:
            return "INFEASIBLE", dict(core=core, cpu_seconds=process_time() - start)
    remaining = seconds - (process_time() - start)
    if remaining <= 0:
        return "CAPPED", dict(cpu_seconds=process_time() - start)
    if rule == "advance" and use_advance:
        common = tier == "B"
        groups, core = advance_groups(cipher, common, n)
        if core:
            status, detail = "INFEASIBLE", dict(core=core)
        else:
            if not common and n == N:
                # A single shared reset is also a legal Tier A witness.
                # Its smaller coding is a useful first try. Its failure
                # has no bearing on the independent-reset model.
                short = min(0.35, remaining * 0.70)
                proof, result = pure_advance(cipher, n, k, True, short, witness, process_time() + short)
                if proof == "FEASIBLE":
                    result["method"] = "shared-reset witness within Tier A"
                    result["cpu_seconds"] = process_time() - start
                    if result["cpu_seconds"] < seconds:
                        return proof, result
            status, detail = pure_advance(cipher, n, k, common, remaining, witness,
                                          start + seconds, groups)
    else:
        status, detail = native(rule, n).check(cipher, tier == "B", k, remaining, witness)
    used = process_time() - start
    if used >= seconds:
        return "CAPPED", dict(cpu_seconds=used)
    detail["cpu_seconds"] = used
    return status, detail
