"""Minimum-erasure observations around the frozen W4 transport and width law."""
from collections import defaultdict
from dataclasses import replace
from functools import lru_cache
from itertools import product
from pathlib import Path
from time import process_time
from unittest.mock import patch

from cg1426_pool import MeteredFormula
from cl1466_engine import LayoutCase
from cw1656_worker import timed_solver
from et1836_tolerant import observation_conflicts, one_direction
from fm1577_common import decrypt, encrypt
from ft1578_runtime import ROOT, awake, read, write
from sc1409_replay_sat import FALSE, TRUE
from wt1694_solver import key_phases, solver_for
import wr1784_rule

MAX_ERRORS = 3


@lru_cache(maxsize=None)
def neighbours(n, glyph):
    return tuple(value for value in range(n) if one_direction(value, glyph))


def cuts(packet):
    return [line.index(None) if None in line else len(line) for line in packet["crib"]]


def constraints(packet):
    """A list of conflicts, each of which needs at least one changed endpoint."""
    lengths = cuts(packet)
    supplied = {field: [line[:k] for line, k in zip(packet[field], lengths, strict=True)]
                for field in ("crib", "ciphertext")}
    cores = observation_conflicts(supplied)
    # Against a string of identity rows, the only transport is a fixed rotation.
    n, sites = packet["n"], packet["sites"]
    for m, (text, glyphs) in enumerate(zip(supplied["crib"], supplied["ciphertext"], strict=True)):
        for i in range(len(text)):
            j = i
            while j + 1 < len(text) and text[j] == 0:
                j += 1
                same_slot = sites[text[i]] == (sites[text[j]] + j - i) % n
                if same_slot != (glyphs[i] == glyphs[j]):
                    cores.append(((m, i), (m, j)))
    # Frames cannot change. If both endpoints are frames an empty core proves impossibility.
    return sorted({tuple(pos for pos in core if pos[1]) for core in cores},
                  key=lambda core: (len(core), core))


def hitting_sets(cores, cap):
    """The inclusion-minimal hitting sets through a fixed cardinality."""
    found = set()

    def visit(pending, picked):
        if not pending:
            found.add(picked)
            return
        if len(picked) == cap:
            return
        for pos in pending[0]:
            visit([core for core in pending if pos not in core], picked | {pos})

    visit(cores, frozenset())
    return sorted((row for row in found if not any(other < row for other in found)),
                  key=lambda row: (len(row), sorted(row)))


def eligible(hits, cap):
    # A shorter cover leaves room for an arbitrary additional body erasure.
    if any(len(row) < cap for row in hits):
        return None
    return frozenset().union(*hits)


def allowed(packet, m, i, mask):
    glyph = packet["ciphertext"][m][i]
    return (glyph, *neighbours(packet["n"], glyph)) if i and (mask is None or (m, i) in mask) else (glyph,)


def certify(packet, key):
    """Verify the changed glyphs and trace all moves backward independently."""
    n, a, sites = (packet[field] for field in ("n", "a", "sites"))
    q, rows, text = (key[field] for field in ("q", "T", "plaintext"))
    identity = list(range(n))
    assert sorted(q) == identity and len(rows) == a == len(sites)
    assert len(set(sites)) == a and all(0 <= s < n and (s + 1) % n not in sites for s in sites)
    assert all(wr1784_rule.row_legal(row, x, sites, n) for x, row in enumerate(rows))
    assert all(q[i] == glyph for i, glyph in packet["names"])
    assert all(rows[x] == row for x, row in packet["moves"])
    corrected = encrypt(text, q, rows, sites)
    changes = []
    for m, (crib, observed, body, clean) in enumerate(zip(
            packet["crib"], packet["ciphertext"], text, corrected, strict=True)):
        assert len(crib) == len(observed) == len(body) == len(clean)
        deck = q
        for i, (given, glyph, x, actual) in enumerate(zip(crib, observed, body, clean, strict=True)):
            assert given is None or given == x
            assert deck[sites[x]] == actual
            if glyph != actual:
                assert i and one_direction(glyph, actual)
                changes.append([m, i, glyph, actual])
            deck = [deck[(old + 1) % n] for old in rows[x]]
        for x, glyph in zip(reversed(body), reversed(clean), strict=True):
            previous = [None] * n
            for dest, old in enumerate(rows[x]):
                previous[(old + 1) % n] = deck[dest]
            assert previous[sites[x]] == glyph
            deck = previous
        assert deck == q
    assert decrypt(corrected, q, rows, sites) == text
    assert len(changes) <= MAX_ERRORS
    return dict(ciphertext=corrected, changes=changes, forward=True, reverse=True,
                messages=len(text), letters=sum(map(len, text)))


def fixed_witness(packet, rows, mask, cap, stop):
    """Profile reset names by minimum-cost matching, then search the nine suffixes."""
    import numpy as np
    from scipy.optimize import linear_sum_assignment
    import sys

    if sys.getrecursionlimit() < 2048:
        sys.setrecursionlimit(2048)

    n, sites = packet["n"], packet["sites"]
    cost = np.zeros((n, n), dtype=np.int32)
    invalid = 100000
    for slot, glyph in packet["names"]:
        cost[slot, :] += invalid
        cost[slot, glyph] -= invalid
    for m, (crib, k) in enumerate(zip(packet["crib"], cuts(packet), strict=True)):
        deck = list(range(n))
        for i, letter in enumerate(crib[:k]):
            glyph = packet["ciphertext"][m][i]
            slot = deck[sites[letter]]
            cost[slot, :] += invalid
            cost[slot, list(allowed(packet, m, i, mask))] -= invalid - 1
            cost[slot, glyph] -= 1
            deck = [deck[(old + 1) % n] for old in rows[letter]]
    _, reset = linear_sum_assignment(cost)
    if cost[np.arange(n), reset].sum() > cap:
        return None
    q = reset.tolist()
    transports = [[(old + 1) % n for old in row] for row in rows]
    choices = [None] * len(packet["crib"])

    def next_message(m, left):
        if m == len(choices):
            return True
        observed, crib = packet["ciphertext"][m], packet["crib"][m]
        allowed_glyphs = [set(allowed(packet, m, i, mask)) for i in range(len(crib))]
        path = []

        def visit(i, deck, left):
            if process_time() >= stop:
                return False
            if i == len(crib):
                choices[m] = list(path)
                return next_message(m + 1, left)
            selected = ([crib[i]] if crib[i] is not None else
                        sorted(range(len(sites)), key=lambda x: deck[sites[x]] != observed[i]))
            for x in selected:
                glyph = deck[sites[x]]
                delta = int(glyph != observed[i])
                if delta <= left and glyph in allowed_glyphs[i]:
                    path.append(x)
                    if visit(i + 1, [deck[old] for old in transports[x]], left - delta):
                        return True
                    path.pop()
            return False

        return visit(0, q, left)

    for k in range(int(cost[np.arange(n), reset].sum()), cap + 1):
        if next_message(0, k):
            return dict(q=q, T=rows, plaintext=choices)
    return None


def case_from(packet):
    return LayoutCase(**(packet | {field: dict(packet[field]) for field in ("names", "moves")}))


def root_request(case, path, cap, packet, mask):
    """Use the frozen native prefix trie with per-observation glyph masks."""
    from lw1780_layout import native_request
    native_request(4, case, path, cap)
    lines = path.read_text().splitlines()
    actual = {}
    pairs = set()
    for m, (crib, k) in enumerate(zip(packet["crib"], cuts(packet), strict=True)):
        history = ()
        for i, x in enumerate(crib[:k]):
            values = set(allowed(packet, m, i, mask))
            loc = (history, case.readers[x])
            actual.setdefault(loc, values.copy()).intersection_update(values)
            if i and values.isdisjoint(allowed(packet, m, i - 1, mask)):
                pairs.add((crib[i - 1], x))
            history += (x,)
    header = case.a + 3
    _, edges, count = map(int, lines[header].split())
    histories = [()]
    for line in lines[header + 1:header + edges + 1]:
        parent, child, letter = map(int, line.split())
        assert child == len(histories)
        histories.append(histories[parent] + (letter,))
    offset = header + edges + 1
    for index in range(offset, offset + count):
        state, slot, _ = map(int, lines[index].split())
        mask_value = sum(1 << g for g in actual[histories[state], slot])
        lines[index] = f"{state} {slot} {mask_value & ((1 << 64) - 1)} {mask_value >> 64}"
    lines[header:header] = [str(len(pairs)), *(f"{x} {y}" for x, y in sorted(pairs))]
    path.write_text("\n".join(lines) + "\n")


def build_native(assets):
    import subprocess
    from w83_1758_build import replace_once

    original = (assets / "sound-root.cpp").read_text()
    source = replace_once(original, "int g,p,y;in>>g>>p>>y;ok=assign(a+g,p,y)&&ok;",
                          "int g,p;uint64_t lo,hi;in>>g>>p>>lo>>hi;"
                          "ok=reduce(ix(a+g,p),Mask((static_cast<unsigned __int128>(hi)<<64)|lo))&&ok;")
    path = assets / "ew1864_root.cpp"
    library = assets / "ew1864_root.dylib"
    path.write_text(source)
    subprocess.run(["clang++", "-O3", "-std=c++17", "-Wno-deprecated-declarations",
                    "-dynamiclib", "-I", str(ROOT / "scripts"), str(path), "-o", str(library)],
                   check=True, timeout=90)
    return library


def masked_root(packet, output, library, mask, cap):
    import ch1704_native

    with patch.multiple(ch1704_native, NATIVE_LIBRARY=library,
                        prefix_packet=lambda case, path, limit: root_request(case, path, limit, packet, mask)):
        native = ch1704_native.NativeRoot(output)
        return native.propagate(case_from(packet), [], (), cap=cap)


def symbolic_paths(packet):
    """Share known letter paths, giving hidden occurrences independent nodes."""
    tokens = []
    for m, body in enumerate(packet["crib"]):
        hidden = False
        row = []
        for i, x in enumerate(body):
            hidden = hidden or x is None
            row.append((m, i) if hidden else (x,))
        tokens.append(row)
    return tokens


class GuardedEmissions:
    """Bind each raw sighting to its actual read while retaining W4 transport."""

    def __init__(self, formula, case, root, packet, mask):
        self.packet, self.mask = packet, mask
        self.sightings = defaultdict(list)
        self.erased = {}
        for m, row in enumerate(case.ciphertext):
            history = ()
            for i, token in enumerate(row):
                history += (token,)
                self.sightings[history].append((m, i))
        super().__init__(formula, case, root, 0)

    def emit(self, edge):
        if edge in self.letters:
            return self.letters[edge]
        f = self.formula
        deck = self.decks[edge[:-1]]
        if edge in self.known:
            choices = {self.known[edge]: TRUE}
        else:
            choices = {x: f.fresh() for x in range(self.a)}
            f.exactly_one(list(choices.values()))
        for m, i in self.sightings[edge]:
            values = allowed(self.packet, m, i, self.mask)
            if len(values) == 1:
                for x, guard in choices.items():
                    deck.observe(self.readers[x], values[0], guard)
                continue
            glyphs = {g: f.fresh() for g in values}
            f.exactly_one(list(glyphs.values()))
            self.erased[m, i] = -glyphs[values[0]]
            for x, selected in choices.items():
                for g, value in glyphs.items():
                    both = f.fresh()
                    f.add(-both, selected)
                    f.add(-both, value)
                    f.add(both, -selected, -value)
                    deck.observe(self.readers[x], g, both)
        self.letters[edge] = choices
        return choices

    def full_key(self, values):
        key, _ = self.candidate(values)
        key["plaintext"] = [[next(x for x, lit in self.letters[edge].items() if lit in values)
                             for edge in path[1:]] for path in self.paths]
        return key

    def block(self, key, block_key=True):
        terms = [self.names.forward[i].get(g, FALSE) for i, g in enumerate(key["q"])]
        terms.extend(self.moves[x].inverse[i].get((old + 1) % self.n, FALSE)
                     for x, row in enumerate(key["T"]) for i, old in enumerate(row))
        if block_key:
            self.formula.add(*(-x for x in set(terms)))
        else:
            terms.extend(self.letters[edge].get(x, FALSE) for path, body in zip(self.paths, key["plaintext"], strict=True)
                         for edge, x in zip(path[1:], body, strict=True))
            self.formula.add(*(-x for x in set(terms)))


def query(packet, root, mask, count, cores, stop, end, timer_path, guess=None, exclude=None):
    """One complete SAT scope. Return SAT, UNSAT, or unknown at the CPU cap."""
    from pysat.card import CardEnc, EncType
    import sp1710_search

    if not root["root_consistent"]:
        return False, None
    case = replace(case_from(packet), ciphertext=symbolic_paths(packet))
    with wr1784_rule.exact(), solver_for("stock") as solver, timed_solver(solver, timer_path) as timer:
        base, _, _, _, _ = sp1710_search.compact_layout("adaptive", case, root)

        class Pool(GuardedEmissions, base):
            pass

        formula = MeteredFormula(solver)
        pool = Pool(formula, case, root, packet, mask)
        pool.prepare("A")
        for core in cores:
            formula.add(*(pool.erased.get(pos, FALSE) for pos in core))
        if count < len(pool.erased):
            bound = CardEnc.atmost(list(pool.erased.values()), bound=count, top_id=formula.variables,
                                   encoding=EncType.seqcounter)
            formula.variables = max(formula.variables, bound.nv)
            for clause in bound.clauses:
                formula.raw(clause)
        if exclude:
            pool.block(exclude)
        if guess:
            solver.set_phases(key_phases(pool, guess))
        deadline, triggered = timer
        while process_time() < stop and awake() < end:
            deadline(end)
            solver.conf_budget(800)
            solver.dec_budget(max(20000, formula.variables))
            result = solver.solve_limited()
            if triggered():
                break
            if result is False:
                return False, None
            if result is True:
                key = pool.full_key(set(solver.get_model()) | {TRUE})
                proof = certify(packet, key)
                assert len(proof["changes"]) <= count
                return True, key
    return None, None


def open_root(packet):
    """Fallback domain vector when the masked native prepass times out."""
    n, a = packet["n"], packet["a"]
    full = (1 << n) - 1
    names = dict(packet["names"])
    moves = dict(packet["moves"])
    for body, observed in zip(packet["crib"], packet["ciphertext"], strict=True):
        if body and body[0] is not None:
            slot = packet["sites"][body[0]]
            if names.setdefault(slot, observed[0]) != observed[0]:
                return dict(status="UNSAT", root_complete=True, root_consistent=False, root_domains=[])
    if len(set(names.values())) != len(names):
        return dict(status="UNSAT", root_complete=True, root_consistent=False, root_domains=[])
    domains = [1 << ((moves[x][i] + 1) % n) if x in moves else full
               for x in range(a) for i in range(n)]
    domains.extend(1 << names[i] if i in names else full for i in range(n))
    states = {tuple(line[:i]) for line, k in zip(packet["crib"], cuts(packet), strict=True)
              for i in range(1, k)}
    domains.extend([full] * n * len(states))
    return dict(status="ROOT_COMPLETE", root_complete=True, root_consistent=True, root_domains=domains)


def narrowed_tables(packet, root, guesses):
    """Try the frozen finite-row repair when guarded root masks force edits."""
    from wr1784_repair import fits, masks_for, options

    n = packet["n"]
    forced = {}
    for x in range(packet["a"]):
        domains = masks_for(root, x, n)
        seen = list(dict.fromkeys(tuple(guess["T"][x]) for guess in guesses))
        compatible = [row for row in seen if fits(row, domains, n)]
        if not any(not mask & (1 << ((i + 1) % n)) for i, mask in enumerate(domains)):
            if compatible:
                forced[x] = compatible
            continue
        if (possible := options(domains, n)) is not None:
            compatible.extend(tuple(row) for row in possible if tuple(row) not in compatible)
        forced[x] = compatible
    for guess in guesses:
        rows = guess["T"]
        wrong = [x for x, row in enumerate(rows) if not fits(row, masks_for(root, x, n), n)]
        if not 1 <= len(wrong) <= 3 or any(not forced.get(x) for x in wrong):
            continue
        for values in product(*(forced[x][:8] for x in wrong)):
            selected = rows.copy()
            for x, row in zip(wrong, values, strict=True):
                selected[x] = list(row)
            yield selected


def search(packet, proposals, target, assets, budget, end):
    """Check lower bounds in order and keep one same-budget alternative when found."""
    started = process_time()
    stop = started + budget
    library = assets / "ew1864_root.dylib"
    timer = assets / "deadline.dylib"
    cores = constraints(packet)
    masks = {k: eligible(hits, k) for k in range(MAX_ERRORS + 1)
             if (hits := hitting_sets(cores, k))}
    history = []
    best = None
    proof = None
    count = None
    minimum = False
    alternative = None
    alternative_status = "NOT_RUN"
    rejected = []
    guesses = [dict(q=row["q"], T=row["T"]) for row in proposals]
    roots = {}

    def save(status):
        write(target, dict(status=status, key=best, proof=proof, erasures=count, minimum_proved=minimum,
                           alternative=alternative, alternative_status=alternative_status,
                           lower_bound=next((k for k in range(MAX_ERRORS + 1) if k not in rejected),
                                            MAX_ERRORS + 1),
                           observation_lower_bound=min(masks, default=MAX_ERRORS + 1),
                           conflicts=len(cores), events=history, cpu_seconds=round(process_time()-started, 6)))

    def root_for(k):
        if k not in roots:
            root = masked_root(packet, target.with_suffix(f".root{k}"), library, masks[k], 12)
            roots[k] = root if root is not None else open_root(packet)
        return roots[k]

    # Root masks use only arcs and glyph choices valid under the erasure bound.
    def run_query(k, end_cpu, *, block=None):
        before = process_time()
        root = root_for(k)
        row = dict(bound=k, root_consistent=root["root_consistent"], blocks_first=block is not None)
        history.append(row)
        save("LEGAL_KEY" if minimum else "SEARCHING")
        result, key = query(packet, root, masks[k], k, cores, end_cpu, end, timer,
                            guess=guesses[0] if guesses else None, exclude=block)
        row.update(verdict=result, cpu_seconds=round(process_time()-before, 6))
        return result, key

    for k in range(min(masks, default=MAX_ERRORS+1)):
        rejected.append(k)
    if not masks:
        return save("PROVED_KEYLESS")

    # 1791 first profiles a reset behind proposed rows. Try the selected start
    # first, then other distinct proposed tables in their frozen score order.
    started_fast = process_time()
    tried = set()
    for guess in guesses:
        signature = tuple(map(tuple, guess["T"]))
        if signature in tried or process_time() > min(stop, started_fast + 32):
            continue
        tried.add(signature)
        key = fixed_witness(packet, guess["T"], masks[MAX_ERRORS], MAX_ERRORS,
                            min(stop, started_fast + 32, process_time() + 4))
        if key:
            grade = certify(packet, key)
            if best is None or len(grade["changes"]) < count:
                best, proof, count = key, grade, len(grade["changes"])
            elif grade["changes"] and key != best and len(grade["changes"]) == count:
                alternative = key
                alternative_status = "FOUND"
            if count == min(masks):
                break
    history.append(dict(phase="fixed-row replay", tables=len(tried),
                        cpu_seconds=round(process_time()-started_fast, 6)))
    if best is None and guesses and stop - process_time() > 30:
        started_fast = process_time()
        for k in sorted(masks):
            root = root_for(k)
            if root["root_consistent"]:
                break
            rejected.append(k)
        else:
            return save("PROVED_KEYLESS")
        trials = 0
        for rows in narrowed_tables(packet, root, guesses):
            if trials >= 192 or process_time() > min(stop, started_fast + 32):
                break
            signature = tuple(map(tuple, rows))
            if signature in tried:
                continue
            tried.add(signature)
            trials += 1
            key = fixed_witness(packet, rows, masks[k], k, min(stop, started_fast + 32, process_time() + 1))
            if key:
                best, proof = key, certify(packet, key)
                count = len(proof["changes"])
                break
        history.append(dict(phase="guarded finite-row repair", bound=k, tables=trials,
                            cpu_seconds=round(process_time()-started_fast, 6)))
    save("SEARCHING")

    # A proved smaller UNSAT scope is preserved even if a subsequent scope caps.
    for k in sorted(masks):
        if k in rejected:
            continue
        if best is not None and k >= count or process_time() >= stop or awake() >= end:
            break
        left = stop - process_time()
        pending = (count if best is not None else MAX_ERRORS + 1) - k
        slice_end = stop if pending == 1 else process_time() + left / pending
        result, key = run_query(k, slice_end)
        if result is False:
            rejected.append(k)
        if key:
            best, proof = key, certify(packet, key)
            count = len(proof["changes"])
            break
        save("SEARCHING")
    if best is not None:
        minimum = all(k in rejected for k in range(count))
        save("LEGAL_KEY" if minimum else "KEY_MINIMUM_UNRESOLVED")
        if minimum and not alternative and stop - process_time() > 15 and awake() < end:
            result, key = run_query(count, min(stop, process_time() + 45), block=best)
            alternative = key
            alternative_status = "FOUND" if key else "UNIQUE" if result is False else "UNKNOWN"
        return save("LEGAL_KEY" if minimum else "KEY_MINIMUM_UNRESOLVED")
    return save("PROVED_KEYLESS" if len(set(rejected)) == MAX_ERRORS + 1 else "SEARCH_CAP")
