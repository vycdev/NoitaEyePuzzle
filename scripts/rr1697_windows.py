"""Exact bounded replay of short supplied-letter windows.

Every window can be embedded in any full solution. Offset-zero windows share
the reset deck. Interior windows begin on separate arbitrary permutations.
Only the release check introduces another variable row's ranked choices.
"""
from collections import Counter
from functools import cache
from itertools import combinations

from pysat.solvers import Cadical300

from cg1426_pool import MeteredFormula
from dc1483_lean import CompactTransport
from ds1484_packets import encrypt, legal_row
from ft1578_runtime import awake
from sc1409_replay_sat import FALSE, TRUE, Permutation, key_variables
from sc1409_sat import Deck, SEED

LEVELS = (2, 8, 32, 128, None)
WIDTH = 16
WINDOWS = 8
BEFORE = 5
PROBE_BATCH = 96
SOUND_ROW_SECONDS = 37
RELEASE_ROW_SECONDS = 21
SOUND_CONFLICTS = 24
SOUND_DECISIONS = 1500
RELEASE_CONFLICTS = 320
RELEASE_DECISIONS = 12000


def prefixes(case):
    return [body.index(None) if None in body else len(body) for body in case.crib]


def choose_windows(case, focus):
    votes = Counter()
    for message, stop in enumerate(prefixes(case)):
        text, glyphs = case.crib[message], case.ciphertext[message]
        for time in range(stop - 1):
            if text[time] != focus:
                continue
            begin = min(max(0, time - BEFORE), max(0, stop - WIDTH))
            end = min(stop, begin + WIDTH)
            # A repeated glyph spanning the sighting constrains the path.
            repeated = sum(glyphs[left] == glyphs[right] for left in range(begin, time + 1)
                           for right in range(time + 1, end))
            votes[(message, begin, end)] += 1 + 2 * repeated
    # Prefer an opening window when available, then diversify by body and
    # limit overlap so near-identical windows do not consume the budget.
    candidates = sorted(votes)
    selected = []
    while candidates and len(selected) < WINDOWS:
        def priority(window):
            message, lo, hi = window
            overlap = max((max(0, min(hi, b) - max(lo, a))
                           for m, a, b in selected if m == message), default=0)
            same_body = sum(m == message for m, _, _ in selected)
            return (4 * (lo == 0 and not any(a == 0 for _, a, _ in selected))
                    + 2 * votes[window] - overlap - 3 * same_body)
        best = max(candidates, key=priority)
        selected.append(best)
        candidates.remove(best)
    return sorted(selected)


def move_masks(case, active):
    n = case.n
    every = (1 << n) - 1
    moves = []
    for x in range(case.a):
        if x in case.moves or x not in active:
            row = case.moves.get(x, list(range(n)))
            moves += [1 << ((old + 1) % n) for old in row]
        else:
            moves += [every ^ ((1 << case.readers[x]) if site in case.readers else 0)
                      for site in range(n)]
    names = [1 << case.names[site] if site in case.names else every for site in range(n)]
    return moves + names


class WindowBank(CompactTransport):
    def __init__(self, case, windows, allowed_rows=None):
        self.case, self.n = case, case.n
        self.solver = Cadical300()
        self.solver.configure({"seed": SEED})
        self.formula = MeteredFormula(self.solver)
        self.factors = {}
        self.active = {x for m, lo, hi in windows for x in case.crib[m][lo:hi - 1]}
        try:
            masks = move_masks(case, self.active)
            if allowed_rows is not None:
                # Use only the explicitly required other-row cuts. A union
                # of arcs alone could admit chimeras, so bind a whole row below.
                for x, choices in allowed_rows.items():
                    for site in range(self.n):
                        mask = sum({1 << ((row[site] + 1) % self.n) for row in choices})
                        masks[x * self.n + site] &= mask
            reset, self.moves = key_variables(self.formula, case, masks)
            if allowed_rows is not None:
                for x, choices in allowed_rows.items():
                    self.require_some(x, choices, TRUE)
            self.transport_windows(windows, reset)
        except BaseException:
            self.solver.delete()
            raise

    def __enter__(self):
        return self

    def __exit__(self, *_):
        self.solver.delete()

    def transport_windows(self, windows, reset):
        case, n = self.case, self.n
        reset_deck = Deck(self.formula, n, reset)
        starts = {}
        for message, lo, hi in windows:
            if lo == 0:
                deck = reset_deck
            else:
                window = message, lo
                if window not in starts:
                    perm = Permutation(self.formula, [(1 << n) - 1] * n)
                    starts[window] = Deck(self.formula, n, perm)
                deck = starts[window]
            for t in range(lo, hi):
                x, glyph = case.crib[message][t], case.ciphertext[message][t]
                deck.observe(case.readers[x], glyph, TRUE)
                if t == hi - 1:
                    break
                move = self.moves[x]
                if x in case.moves:
                    deck = deck.permuted([(site + 1) % n for site in case.moves[x]])
                else:
                    target = Deck(self.formula, n)
                    self.transfer(self.rotated(deck), self.deck_bits(target), self.factor(move))
                    deck = target

    def literal(self, x, arc):
        site, unadvanced = arc
        return self.moves[x].inverse[site].get((unadvanced + 1) % self.n, FALSE)

    def assumptions(self, x, row):
        # Three changed arcs fix a directed triangle and four fix two swaps.
        # With no changed arcs we must require identity at every site.
        changed = [(site, old) for site, old in enumerate(row) if site != old]
        selected = changed or list(enumerate(row))
        return [(arc, self.literal(x, arc)) for arc in selected]

    def require_some(self, x, choices, gate):
        selected = []
        for row in choices:
            literals = [lit for _, lit in self.assumptions(x, row)]
            if FALSE in literals:
                continue
            choice = self.formula.fresh()
            for lit in literals:
                self.formula.add(-choice, lit)
            selected.append(choice)
        self.formula.add(-gate, *selected)

    def bounded(self, assumptions, conflicts, decisions):
        self.solver.conf_budget(conflicts)
        self.solver.dec_budget(decisions)
        return self.solver.solve_limited(assumptions=list(assumptions))


def direct_patterns(case, windows, focus):
    """Prove one-arc constraints by exact transport through fixed neighbours."""
    n = case.n
    forbidden = set()
    for m, lo, hi in windows:
        text, glyphs = case.crib[m], case.ciphertext[m]
        for left, right in combinations(range(lo, hi), 2):
            path = text[left:right]
            if path.count(focus) != 1 or any(x != focus and x not in case.moves for x in path):
                continue
            at = path.index(focus)
            origin = case.readers[text[left]]
            for x in path[:at]:
                origin = case.moves[x].index((origin - 1) % n)
            end = case.readers[text[right]]
            for x in reversed(path[at + 1:]):
                end = (case.moves[x][end] + 1) % n
            before = (origin - 1) % n
            values = (v for v in range(n) if v != before) if glyphs[left] == glyphs[right] else (before,)
            forbidden.update(((end, value),) for value in values)
    return forbidden


def contains_pattern(row, patterns):
    return any(all(row[site] == image for site, image in pattern) for pattern in patterns)


def sound_check(bank, focus, arcs):
    by_lit = {lit: arc for arc, lit in arcs if lit != TRUE}
    if FALSE in by_lit:
        return "UNSAT", (by_lit[FALSE],)
    answer = bank.bounded(by_lit, SOUND_CONFLICTS, SOUND_DECISIONS)
    if answer is False:
        core = bank.solver.get_core() or []
        assert all(lit in by_lit for lit in core)
        return "UNSAT", tuple(sorted(by_lit[lit] for lit in core))
    return ("SAT" if answer is True else "UNKNOWN"), None


def sound_row(case, focus, probabilities, ranker, deadline):
    started = awake()
    windows = choose_windows(case, focus)
    original, legal = ranker.row(case, focus, probabilities, [], 128)
    patterns = direct_patterns(case, windows, focus)
    direct_count = len(patterns)
    _, remaining_after_direct = ranker.row(case, focus, probabilities, sorted(patterns), 1)
    tested, counts = set(), Counter()
    if windows and remaining_after_direct:
        with WindowBank(case, windows) as bank:
            current, _ = ranker.row(case, focus, probabilities, sorted(patterns), PROBE_BATCH)
            # Test popular changed arcs before specific candidates, to get
            # reusable certificates whenever many choices share one bad arc.
            arcs = Counter((site, image) for row in current for site, image in enumerate(row)
                           if site != image)
            for arc, frequency in arcs.most_common(24):
                if awake() >= deadline or frequency < 3 or (arc,) in patterns:
                    continue
                status, proof = sound_check(bank, focus, [(arc, bank.literal(focus, arc))])
                counts["arc_" + status] += 1
                if proof is not None:
                    patterns.add(proof)
            for _ in range(2):
                if awake() >= deadline or () in patterns:
                    break
                current, _ = ranker.row(case, focus, probabilities, sorted(patterns), 2 * PROBE_BATCH)
                candidates = [row for row in current if tuple(row) not in tested][:PROBE_BATCH]
                for row in candidates:
                    if awake() >= deadline or () in patterns:
                        break
                    if contains_pattern(row, patterns):
                        continue
                    tested.add(tuple(row))
                    status, proof = sound_check(bank, focus, bank.assumptions(focus, row))
                    counts[status] += 1
                    if proof is not None:
                        patterns.add(proof)
    ranking, survivors = ranker.row(case, focus, probabilities, sorted(patterns), 128)
    return dict(windows=windows, legal=legal, survivors=survivors, refuted=legal - survivors,
                direct_refuted=legal - remaining_after_direct, direct_patterns=direct_count,
                checks=dict(counts), patterns=sorted(patterns), ranking=ranking,
                old_first=original[0], awake_seconds=awake() - started)


def release_row(case, focus, windows, rankings, deadline):
    if not windows:
        return dict(level=2, checks=[], reason="NO_SIGHTINGS")
    others = {x for m, lo, hi in windows for x in case.crib[m][lo:hi - 1]}
    others -= {focus, *case.moves}
    cuts = {x: rankings[x][:2] for x in sorted(others)}
    checks = []
    started = awake()
    with WindowBank(case, windows, cuts) as bank:
        for limit, next_limit in zip(LEVELS, LEVELS[1:]):
            if awake() >= deadline:
                return dict(level=limit, checks=checks, reason="TIME_BUDGET",
                            awake_seconds=awake() - started)
            gate = bank.formula.fresh()
            bank.require_some(focus, rankings[focus][:limit], gate)
            result = bank.bounded([gate], RELEASE_CONFLICTS, RELEASE_DECISIONS)
            checks.append(dict(level=limit, status={False: "UNSAT", True: "SAT", None: "UNKNOWN"}[result]))
            if result is not False:
                return dict(level=limit, checks=checks, reason=checks[-1]["status"],
                            awake_seconds=awake() - started)
            if next_limit is None:
                return dict(level=None, checks=checks, reason="CUTS_EXHAUSTED",
                            awake_seconds=awake() - started)
    raise AssertionError("Incomplete level schedule")


def prefix_replay(case, q, rows):
    text = [body[:stop] for body, stop in zip(case.crib, prefixes(case), strict=True)]
    predicted = encrypt(text, q, rows, case.readers)
    hits, first, per_body = 0, 0, []
    for reference, actual in zip(case.ciphertext, predicted, strict=True):
        matches = [a == b for a, b in zip(reference[:len(actual)], actual, strict=True)]
        lead = next((i for i, good in enumerate(matches) if not good), len(matches))
        hits += sum(matches)
        first += lead
        per_body.append(dict(supplied=len(actual), matches=sum(matches), leading=lead))
    return dict(matches=hits, sum_leading=first, supplied=sum(map(len, text)), per_body=per_body)
