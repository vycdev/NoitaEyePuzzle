"""Find legal temporary decks for the supplied-space Separator move scout."""

from dataclasses import dataclass
from itertools import combinations

from md2062_model import Native, literal, swap


@dataclass(frozen=True)
class Prelude:
    conflict: tuple[int, ...]
    kind: str | None
    cells: int
    openings: int


def capacity(required, n, space):
    """Maximum nonadjacent bank with every required site held fixed."""
    blocked = {(q + d) % n for q in required for d in (-1, 0, 1)}
    count = len(required)
    previous = -2
    for offset in range(2, n - 1):
        if offset > previous + 1 and (space + offset) % n not in blocked:
            count += 1
            previous = offset
    return count


def prelude(glyphs, deck, space, readers=27, word=20):
    """Walk chronologically until the first impossible premove observation."""
    n = len(deck)
    positions = {card: site for site, card in enumerate(deck)}
    owners = {space: set()}
    finished = set()
    cells = 0

    def bank_possible(required):
        return len(required) <= readers <= capacity(required, n, space)

    for index in range(max(map(len, glyphs))):
        for body, row in enumerate(glyphs):
            if body in finished or index >= len(row):
                continue
            card = row[index]
            slot = positions[card]
            site = (slot - index) % n
            adjacent = {(site - 1) % n, (site + 1) % n} & owners.keys()
            if adjacent:
                sides = set().union(*(owners[q] for q in adjacent))
                return Prelude(tuple(sorted(sides | {slot})), "adjacent", cells, len(finished))
            if site not in owners and not bank_possible({*owners, site}):
                # A minimal over-capacity witness supplies the other swap endpoints.
                witness = set(owners) - {space}
                for q in sorted(witness):
                    if not bank_possible({space, site} | (witness - {q})):
                        witness.remove(q)
                sides = set().union(*(owners[q] for q in witness))
                return Prelude(tuple(sorted(sides | {slot})), "capacity", cells, len(finished))
            if index >= word and site != space:
                # Any earlier card could have hidden the first visit to the space site.
                sides = {positions[glyph] for glyph in row[:index + 1]}
                return Prelude(tuple(sorted(sides)), "overlong", cells, len(finished))
            owners.setdefault(site, set()).add(slot)
            cells += 1
            if site == space:
                finished.add(body)
    return Prelude((), None, cells, len(finished))


def proxy_move(n, space):
    """A fixed small legal move supplies a common whole-body exact S."""
    return swap(list(range(n)), (space + n // 2) % n, (space + n // 2 + 1) % n)


def menus(deck, inspect, score, limit=8, initial=None):
    initial = inspect(deck) if initial is None else initial
    if not initial.conflict:
        return [], [], dict(singles=0, pairs=0)

    def neighbors(current, slots):
        return ((edit, swap(current, *edit)) for edit in combinations(range(len(deck)), 2)
                if edit[0] in slots or edit[1] in slots)

    single = sorted((score(trial), (edit,), trial) for edit, trial in neighbors(deck, initial.conflict))
    pair = {}
    for _, edits, trial in single[:limit]:
        # Expand under the original witness or any newly exposed witness.
        slots = set(initial.conflict) | set(inspect(trial).conflict)
        for edit, updated in neighbors(trial, slots):
            if updated == deck:
                continue
            path = (*edits, edit)
            key = tuple(updated)
            if key not in pair or path < pair[key]:
                pair[key] = path
    ranked_pairs = sorted((score(key), path, list(key)) for key, path in pair.items())
    return single[:limit], ranked_pairs[:limit], dict(singles=len(single), pairs=len(pair))


def temporary_decks(native, packet, initial=None):
    """Rank retries by exact whole-body S under one fixed proxy move."""
    glyphs, deck, space = (packet[k] for k in ("glyphs", "deck", "space"))
    inspect = lambda trial: prelude(glyphs, trial, space)
    reference = proxy_move(len(deck), space)
    initial = inspect(deck) if initial is None else initial
    if not initial.conflict:
        return [(0, (), deck, initial)], dict(initial=initial.__dict__, singles=0, pairs=0, attempts=[])
    single, pair, counts = menus(deck, inspect, lambda trial: native.score(trial, reference), initial=initial)
    admitted = []
    attempts = []
    for score, edits, trial in [*single, *pair]:
        scan = inspect(trial)
        attempts.append(dict(score=score, edits=edits, **scan.__dict__))
        if not scan.conflict:
            admitted.append((score, edits, trial, scan))
    # Search at most three admitted decks. Keep whole-body score as the tie-break.
    admitted.sort(key=lambda row: (-row[3].openings, row[0], len(row[1]), row[1]))
    return admitted[:3], dict(initial=initial.__dict__, proxy=reference, attempts=attempts, **counts)


def toy_checks(dll):
    """Compare both menus with independent literal decks and exhaustive banks."""
    rows = []
    for n, readers, word, space, deck, glyphs in [
        (9, 3, 5, 0, [0, 1, 4, 3, 2, 5, 6, 7, 8], [[1, 4, 3, 5, 2, 6], [0, 3, 4, 7, 0, 8]]),
        (11, 4, 6, 4, [2, 9, 8, 3, 6, 4, 1, 7, 0, 5, 10], [[2, 3, 4, 5, 6], [5, 7, 8, 9, 2]]),
    ]:
        all_pairs = list(combinations(range(n), 2))
        reference = proxy_move(n, space)
        inspect = lambda trial: prelude(glyphs, trial, space, readers, word)
        original = inspect(deck)
        assert original.conflict

        def independent(trial, edit):
            return [trial[edit[1]] if i == edit[0] else trial[edit[0]] if i == edit[1] else v
                    for i, v in enumerate(trial)]

        def value(trial):
            return literal(glyphs, trial, reference, space, readers, word, brute=True)[0]

        def admissible(trial):
            forced = {space}
            for body in glyphs:
                for index, glyph in enumerate(body):
                    p = (trial.index(glyph) - index) % n
                    forced.add(p)
                    if p == space:
                        break
                    if index >= word:
                        return False
            return any(forced.issubset(bank) and all((p + 1) % n not in bank for p in bank)
                       for bank in combinations(range(n), readers))

        single_all = []
        for edit in all_pairs:
            if set(edit).isdisjoint(original.conflict):
                continue
            trial = independent(deck, edit)
            single_all.append((value(trial), (edit,), trial))
        single = sorted(single_all)[:8]
        second = []
        for candidate in {tuple(independent(independent(deck, first), final))
                          for first in all_pairs for final in all_pairs}:
            if list(candidate) == deck:
                continue
            possibilities = []
            for _, edits, first_deck in single:
                allowed = set(original.conflict) | set(inspect(first_deck).conflict)
                for edit in all_pairs:
                    if not allowed.isdisjoint(edit) and independent(first_deck, edit) == list(candidate):
                        possibilities.append((*edits, edit))
            if possibilities:
                second.append((value(candidate), min(possibilities), list(candidate)))
        pair = sorted(second)[:8]
        with Native(dll, glyphs, n, space, readers, word) as native:
            got = menus(deck, inspect, lambda trial: native.score(trial, reference))
        assert got == (single, pair, dict(singles=len(single_all), pairs=len(second)))
        checked = [deck] + [d for _, _, d in single_all + second]
        assert all(admissible(d) == (not inspect(d).conflict) for d in checked)
        rows.append(dict(cards=n, singles=len(single_all), pairs=len(second), best_single=single[0][0],
                         best_pair=pair[0][0], prelude_checks=len(checked),
                         admitted=sum(admissible(d) for _, _, d in single + pair)))
    return rows
