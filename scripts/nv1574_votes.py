"""Vote on synthetic reset slots and pass votes as retractable SAT assumptions."""
from collections import defaultdict

from ck1571_transport import CheckedCadical
from sc1409_replay_sat import FALSE, TRUE

MAX_CORE_ROUNDS = 4


def first_emission_votes(n, ciphertext, crib, readers):
    """Use only the first physical emission of each glyph in each message."""
    evidence = defaultdict(list)
    for message, (body, known) in enumerate(zip(ciphertext, crib, strict=True)):
        seen = set()
        for t, (glyph, letter) in enumerate(zip(body, known, strict=True)):
            if glyph in seen:
                continue
            seen.add(glyph)
            if letter is not None:
                evidence[glyph].append((message, t, (readers[letter] + t) % n))

    candidates = defaultdict(list)
    for glyph, rows in sorted(evidence.items()):
        slots = {row[2] for row in rows}
        if len(rows) >= 2 and len(slots) == 1:
            candidates[slots.pop()].append(glyph)
    votes = {glyphs[0]: slot for slot, glyphs in sorted(candidates.items()) if len(glyphs) == 1}
    clashes = {slot: glyphs for slot, glyphs in sorted(candidates.items()) if len(glyphs) > 1}
    return votes, dict(first_emissions=dict(sorted(evidence.items())), slot_clashes=clashes)


class VotedCadical(CheckedCadical):
    """Keep the exact formula and postpone reporting UNSAT until votes are gone."""

    def __init__(self, votes, *, max_rounds=MAX_CORE_ROUNDS):
        super().__init__()
        self.votes = votes
        self.max_rounds = max_rounds
        self.active = defaultdict(list)
        self.fixed_true = []
        self.core_rounds = []
        self.assumed_calls = 0
        self.unassumed_calls = 0
        self.assumed_models = 0

    def attach(self, encoding):
        super().attach(encoding)
        if encoding.names is None:
            return
        for glyph, slot in self.votes.items():
            lit = encoding.names.forward[slot].get(glyph, FALSE)
            if lit == TRUE:
                self.fixed_true.append((glyph, slot))
            else:
                self.active[lit].append((glyph, slot))

    def solve_limited(self):
        assumed = list(self.active)
        if not assumed:
            self.unassumed_calls += 1
            return super().solve_limited()
        self.assumed_calls += 1
        result = super().solve_limited(assumptions=assumed)
        if result is True:
            self.assumed_models += 1
        if result is not False:
            return result

        core = self.get_core() or []
        assert set(core) <= set(assumed)
        dropped = [vote for lit in core for vote in self.active.pop(lit)]
        fallback = []
        if not core or len(self.core_rounds) + 1 == self.max_rounds:
            fallback = [vote for votes in self.active.values() for vote in votes]
            self.active.clear()
        self.core_rounds.append(dict(core=core, dropped=dropped, fallback=fallback,
                                     remaining=sum(map(len, self.active.values()))))
        return None

    def vote_receipt(self):
        return dict(votes=self.votes, fixed_true=self.fixed_true, core_rounds=self.core_rounds,
                    active_by_literal=dict(self.active), assumed_calls=self.assumed_calls,
                    unassumed_calls=self.unassumed_calls, assumed_models=self.assumed_models)
