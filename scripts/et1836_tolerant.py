"""Use guarded physical emissions to find up to three synthetic glyph misreads."""
from collections import Counter, defaultdict
from itertools import combinations
from time import process_time

from cg1426_pool import MeteredFormula
from cw1656_worker import timed_solver
from fm1577_common import encrypt
from fs1795_reader import SiteReader, certify
from fs1811_repair import prefix, solve
from fs1813_conflicts import set_phases
from fs1817_reader import rank_units, short_scores
from ft1578_runtime import awake, write
from sc1409_replay_sat import TRUE
from wt1694_solver import solver_for

MAX_MISREADS = 3
DECK_SIZE = 83
TRIGRAM_COUNT = 125


def digits(glyph):
    return glyph // 25, glyph // 5 % 5, glyph % 5


def one_direction(left, right):
    return sum(x != y for x, y in zip(digits(left), digits(right), strict=True)) == 1


def split_terminal(packet):
    """Separate an out-of-deck append without losing a real letter or action."""
    body, removed = [], []
    for m, (crib, glyphs) in enumerate(zip(packet["crib"], packet["ciphertext"], strict=True)):
        length = len(crib)
        if len(glyphs) == length + 1 and DECK_SIZE <= glyphs[-1] < TRIGRAM_COUNT:
            removed.append([m, length, glyphs[-1]])
            glyphs = glyphs[:-1]
        if len(glyphs) != length or any(not 0 <= g < DECK_SIZE for g in glyphs):
            raise ValueError("Invalid deck body or terminal")
        body.append(glyphs)
    return packet | {"ciphertext": body}, removed


def physical_grade(packet, key, masks, menus):
    """Check all observations, then invert the whole corrected text."""
    body, terminal = split_terminal(packet)
    corrected = encrypt(key["plaintext"], key["q"], key["T"], key["sites"])
    changes = []
    for m, (expected, observed) in enumerate(zip(corrected, body["ciphertext"], strict=True)):
        for i, (actual, glyph) in enumerate(zip(expected, observed, strict=True)):
            if actual != glyph:
                assert one_direction(actual, glyph)
                changes.append([m, i])
    assert len(masks) <= MAX_MISREADS
    assert changes == masks
    assert all(site in menu for site, menu in zip(key["sites"], menus, strict=True))
    proof = certify(body | {"ciphertext": corrected}, key)
    return dict(replay=proof, misreads=changes, terminals=terminal)


def observation_conflicts(packet):
    """Find exact contradictions whose supports contain only observed endpoints."""
    sets = defaultdict(list)
    for m, (crib, glyphs) in enumerate(zip(packet["crib"], packet["ciphertext"], strict=True)):
        history = ()
        for t, (letter, glyph) in enumerate(zip(crib, glyphs, strict=True)):
            sets[history].append((m, t, letter, glyph))
            history += (letter,)
    conflicts = []
    for rows in sets.values():
        for (m, i, a, x), (n, j, b, y) in combinations(rows, 2):
            if (a == b) != (x == y):
                conflicts.append(((m, i), (n, j)))
    # Within a supplied letter path the two read sites see the same card, or
    # distinct cards, independently of the incoming permutation. Erasing a
    # glyph never erases an intermediate letter or its move.
    paths = defaultdict(lambda: ([], []))
    for m, (text, glyphs) in enumerate(zip(packet["crib"], packet["ciphertext"], strict=True)):
        for i in range(len(text)):
            for j in range(i + 1, min(i + 10, len(text))):
                paths[tuple(text[i:j + 1])][glyphs[i] == glyphs[j]].append(((m, i), (m, j)))
    for different, equal in paths.values():
        conflicts.extend(tuple(sorted(set(left + right))) for left in different for right in equal)
    return sorted(set(conflicts), key=lambda core: (len(core), core))


def disjoint_cores(cores):
    occupied = set()
    chosen = []
    for core in cores:
        if occupied.isdisjoint(core):
            chosen.append(core)
            occupied.update(core)
    return chosen


class GuardedReader(SiteReader):
    """Build separate observation guards over the inherited deck transport."""

    def __init__(self, formula, packet, menus):
        super().__init__(formula, packet, menus)
        self.erased = {}
        self.actual = {}

    def add_emission(self, source, position, known, glyph):
        f = self.formula
        choices = self.select([known] if known is not None else range(self.a))
        card = [f.fresh() for _ in range(self.label_width)]
        erase = f.fresh()
        self.erased[position] = erase
        self.actual[position] = card
        for i, bit in enumerate(card):
            f.add(erase, bit if glyph & (1 << i) else -bit)
        for x, choice in choices.items():
            for s, site in self.sites[x].items():
                for a, b in zip(card, source.bits(s), strict=True):
                    f.add(-choice, -site, -a, b)
                    f.add(-choice, -site, a, -b)
        return choices

    def build(self):
        for m, (crib, glyphs) in enumerate(zip(self.packet["crib"], self.packet["ciphertext"], strict=True)):
            node = ()
            for i, (known, glyph) in enumerate(zip(crib, glyphs, strict=True)):
                source = self.decks[node]
                choices = self.add_emission(source, (m, i), known, glyph)
                self.paths[m].append(choices)
                edge = node + ((known,) if known is not None else (None, m, i),)
                if i + 1 < len(crib) and edge not in self.decks:
                    self.decks[edge] = self.advance(source, choices)
                node = edge

    def ban_invalid_replays(self, packet):
        """Restrict returned witnesses to a changed one-direction label at each erasure."""
        for (m, i), erase in self.erased.items():
            glyph = packet["ciphertext"][m][i]
            labels = self.select([value for value in range(self.n) if one_direction(value, glyph)])
            bits = self.formula.bits(labels, self.label_width)
            for linked, actual in zip(bits, self.actual[m, i], strict=True):
                self.formula.add(-erase, -linked, actual)
                self.formula.add(-erase, linked, -actual)


def add_bound(f, erased, limit):
    """A sequential lower-bound counter detects a fourth active guard."""
    previous = [TRUE] + [-TRUE] * (limit + 1)
    for lit in erased:
        following = [TRUE] + [f.fresh() for _ in range(limit + 1)]
        for k in range(1, limit + 2):
            f.add(-previous[k], following[k])
            f.add(-previous[k - 1], -lit, following[k])
        previous = following
    f.add(-previous[-1])


def attempt(packet, menus, proposal, pinned, active, conflicts, stop, end, bridge):
    moves = dict(packet["moves"])
    choices = menus.copy()
    for group in active:
        kind, letter, value = pinned[group]
        if kind == "move":
            moves[letter] = value
        else:
            choices[letter] = [value]
    scoped = packet | {"moves": sorted(moves.items())}
    with solver_for("stock") as solver, timed_solver(solver, bridge) as (timer, _):
        formula = MeteredFormula(solver)
        pool = GuardedReader(formula, scoped, choices)
        pool.build()
        set_phases(solver, pool, proposal)
        erase = pool.erased
        # Check every exact emission using assumptions so a contradiction names
        # the observations that must collectively permit at least one erasure.
        exact = solve(solver, timer, [-lit for lit in erase.values()],
                      end, min(stop, process_time() + 12))
        core = set(solver.get_core() or ()) if exact is False else set()
        stats = dict(exact=exact, core=[list(pos) for pos, lit in erase.items() if -lit in core])
        if exact is True:
            return exact, pool.model_key(solver.get_model(), full=True), [], stats
        if exact is False and not core:
            return False, None, [], stats
        if exact is None and not conflicts:
            return None, None, [], stats
        if core:
            formula.add(*(-lit for lit in sorted(core)))
        for conflict in conflicts:
            formula.add(*(erase[pos] for pos in conflict))
        pool.ban_invalid_replays(packet)
        add_bound(formula, list(erase.values()), MAX_MISREADS)
        relaxed = solve(solver, timer, [], end, stop)
        if relaxed is not True:
            return relaxed, None, [], stats
        model = solver.get_model()
        selected = set(model)
        return relaxed, pool.model_key(model, full=True), [
            list(pos) for pos, lit in erase.items() if lit in selected], stats


def search(data, output, end, budget, bridge):
    start = process_time()
    stop = start + budget
    original, menus, proposal, rule = (data[field] for field in ("packet", "menus", "proposal", "rule"))
    packet, _ = split_terminal(original)
    supplied = prefix(packet)
    conflicts = observation_conflicts(supplied)
    disjoint = disjoint_cores(conflicts)
    attempts = []

    def save(status, **fields):
        write(output, dict(status=status, cpu_seconds=round(process_time() - start, 6),
                           disjoint_conflicts=disjoint, conflict_count=len(conflicts),
                           attempts=attempts, **fields))

    if len(disjoint) > MAX_MISREADS:
        save("PROVED_KEYLESS")
        return

    counts = Counter(x for body in supplied["crib"] for x in body)
    fixed = set(dict(packet["moves"])) | {0}
    a = packet["a"]
    pinned = {x: ("move", x, proposal["T"][x]) for x in range(a)
              if x not in fixed and counts[x] >= rule["frequent_emissions"]}
    pinned.update({a + x: ("site", x, s) for x, s in data["settled"]})
    order = rank_units(short_scores(supplied, proposal, pinned, rule["max_equal_moves"]))
    # First try frozen proposed holds. Subsequent scopes are the same ranked
    # letter units as the exact reader, followed by one all-open scope.
    scopes = dict.fromkeys([(), *order[:rule["max_candidates"] - 1], tuple(sorted(pinned))])
    for release in scopes:
        if awake() >= end or process_time() >= stop:
            break
        active = set(pinned).difference(release)
        began = process_time()
        slice_end = stop if not active else min(stop, began + max(12, budget / 3))
        row = dict(released=sorted(release), state="RUNNING")
        attempts.append(row)
        save("RUNNING")
        verdict, key, masks, stats = attempt(packet, menus, proposal, pinned, active, conflicts,
                                             slice_end, end, bridge)
        row.update(stats, state=verdict, cpu_seconds=round(process_time() - began, 6))
        if key:
            save("LEGAL_KEY", key=key, proof=physical_grade(original, key, masks, menus))
            return
        if verdict is False and not active:
            save("PROVED_KEYLESS")
            return
    save("AWAKE_LIMIT" if awake() >= end else "SEARCH_CAP")
