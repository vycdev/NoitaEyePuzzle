"""Explain failed L1249 hidden reads using only selected move cells."""

from collections import Counter
from dataclasses import dataclass
from itertools import combinations
from math import prod
from statistics import median

from sc1409_replay_sat import TRUE


@dataclass(frozen=True)
class Failure:
    message: int
    position: int
    glyph: int
    slot: int
    cells: tuple  # (letter, prior physical slot, next physical slot)

    def literals(self, pool):
        return tuple(pool.moves[letter].forward[old][new] for letter, old, new in self.cells)


class Replay:
    """Prove hidden reads by following one glyph from a certified emission."""

    def __init__(self, packet):
        self.n = packet["n"]
        self.readers = packet["sites"]
        self.letter_at = {site: letter for letter, site in enumerate(self.readers)}
        assert len(self.letter_at) == packet["a"]
        self.cipher = packet["ciphertext"]
        self.prefixes = [tuple(x for x in line if x is not None) for line in packet["crib"]]
        observations = [[] for _ in range(self.n)]
        for m, prefix in enumerate(self.prefixes):
            assert tuple(packet["crib"][m][:len(prefix)]) == prefix
            for t, x in enumerate(prefix):
                observations[self.cipher[m][t]].append((m, t, x))

        common = {}
        for m, left in enumerate(self.prefixes):
            for other, right in enumerate(self.prefixes):
                common[m, other] = next(
                    (i for i, (x, y) in enumerate(zip(left, right)) if x != y),
                    min(len(left), len(right)),
                )
        self.anchors = []
        for m, line in enumerate(self.cipher):
            last = {}
            cut = len(self.prefixes[m])
            anchors = []
            for t, glyph in enumerate(line):
                if t >= cut:
                    assert observations[glyph], "A hidden glyph must also occur in the supplied prefixes"
                    if glyph in last:
                        # A local anchor can be a previously proved hidden read.
                        back = ()
                        start = last[glyph]
                        x_anchor = None
                        cost = t - start
                    else:
                        cost = float("inf")
                    for other, before, x in observations[glyph]:
                        shared = min(before, common[m, other])
                        steps = before - shared + t - shared
                        if steps < cost:
                            cost = steps
                            back = self.prefixes[other][shared:before]
                            start = shared
                            x_anchor = x
                    anchors.append((x_anchor, back, start))
                last[glyph] = t
            self.anchors.append(anchors)

    def decode(self, rows, pushes):
        """Condition on the known prefixes, then trace through the first failure."""
        bodies = []
        for m, (prefix, anchors) in enumerate(zip(self.prefixes, self.anchors, strict=True)):
            body = list(prefix)
            cells = set()
            for t, (x_anchor, back, start) in enumerate(anchors, len(prefix)):
                if x_anchor is None:
                    slot = self.readers[body[start]]
                else:
                    slot = self.readers[x_anchor]
                    for x in reversed(back):
                        old = (rows[x][slot] + 1) % self.n
                        cells.add((x, old, slot))
                        slot = old
                for i in range(start, t):
                    x = body[i]
                    new = pushes[x][slot]
                    cells.add((x, slot, new))
                    slot = new

                # The deck is a permutation. The observed glyph is in exactly
                # this slot, so one lookup covers every candidate reader.
                x = self.letter_at.get(slot)
                if x is None:
                    return None, Failure(m, t, self.cipher[m][t], slot, tuple(sorted(cells)))
                body.append(x)
            bodies.append(body)
        return bodies, None


def unused_row_completions(case, root):
    """Count each row's legal alternatives when the supplied walk never applies it."""
    used = {x for prefix in case.crib for x in prefix[:-1]} | set(case.moves)
    n = case.n
    readers = set(case.readers)
    identity = range(n)
    output = {}
    for x in sorted(set(range(case.a)) - used):
        masks = root["root_domains"][x*n:(x+1)*n]
        required = frozenset(i for i, mask in enumerate(masks) if not mask & (1 << ((i+1) % n)))
        reader = case.readers[x]
        if (reader - 1) % n in readers:
            required = required | {(reader - 1) % n}

        def allowed(changes):
            if not required.issubset(target for target, _ in changes):
                return False
            for target, source in changes:
                old = (source + 1) % n
                if not masks[target] & (1 << old) or (old == reader and target in readers):
                    return False
            return True

        count = int(allowed(()))
        for a, b, c in combinations(identity, 3):
            count += allowed(((a, b), (b, c), (c, a)))
            count += allowed(((a, c), (c, b), (b, a)))
        for a, b, c, d in combinations(identity, 4):
            count += allowed(((a, b), (b, a), (c, d), (d, c)))
            count += allowed(((a, c), (c, a), (b, d), (d, b)))
            count += allowed(((a, d), (d, a), (b, c), (c, b)))
        assert count
        output[x] = count
    return output


class Profile:
    """Count certified new exclusions with independently variable unused rows."""

    def __init__(self, pool, unused):
        self.full_cells = pool.n * (pool.a + 1)
        self.full_width = sum(len(row) > 1 for p in [pool.names, *pool.moves] for row in p.forward)
        self.free = dict(unused)
        self.unused = dict(unused)
        self.widths = Counter()
        self.removals = Counter()
        self.failures = Counter()

    def record(self, failure, literals):
        variable_cells = tuple(cell for cell, lit in zip(failure.cells, literals, strict=True)
                               if lit != TRUE)
        for x, _, _ in variable_cells:
            self.free.pop(x, None)
        # The seed key satisfies the prefix and all earlier clauses. Varying
        # any untouched unused row preserves both and also triggers this clause.
        lower_bound = prod(self.free.values())
        self.widths[len(variable_cells)] += 1
        self.removals[lower_bound] += 1
        self.failures[f"{failure.message + 1}:{failure.position + 1}"] += 1
        return dict(message=failure.message + 1, position=failure.position + 1, glyph=failure.glyph,
                    slot=failure.slot, move_cells=variable_cells, keys_removed_lower_bound=lower_bound)

    def summary(self):
        count = self.widths.total()
        return dict(clauses=count, full_key_cells=self.full_cells, full_key_clause_literals=self.full_width,
                    explanation_mean=sum(k*v for k, v in self.widths.items()) / count if count else None,
                    explanation_median=median(list(self.widths.elements())) if count else None,
                    explanation_min=min(self.widths) if count else None,
                    explanation_max=max(self.widths) if count else None,
                    width_histogram=dict(self.widths), failure_locations=dict(self.failures),
                    unused_row_completions=self.unused, still_untouched_rows=self.free,
                    removal_lower_bound_histogram=dict(self.removals),
                    certified_removed=sum(k*v for k, v in self.removals.items()))
