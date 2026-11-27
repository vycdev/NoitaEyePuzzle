"""Exact schedule census for a necessary Separator16 opening filter."""

from fractions import Fraction
from functools import lru_cache
from itertools import combinations

BASE = Fraction(4, 5)


def members(mask):
    while mask:
        bit = mask & -mask
        yield bit.bit_length() - 1
        mask ^= bit


def prefix_classes(glyphs):
    return tuple(tuple(ids.setdefault(tuple(body[:t + 1]), len(ids)) for body in glyphs)
                 for t in range(len(glyphs[0])) for ids in [{}])


class Census:
    """Each state follows one anchor deck until each descendant reaches a space."""

    def __init__(self, glyphs, costs, tick, *, filtered=True):
        self.glyphs = glyphs
        self.k = len(glyphs[0])
        self.bodies = len(glyphs)
        self.max_word = len(costs) - 1
        self.costs = costs
        self.classes = prefix_classes(glyphs)
        self.roots = ((0, 0, (1 << self.bodies) - 1, 0),)
        prefix_nodes = sum(len(set(column)) for column in self.classes)
        self.digit = (prefix_nodes + 8) // 8
        self.width = 8 * self.digit
        self.digit_mask = (1 << self.width) - 1
        self.tick = tick
        self.filtered = filtered
        self.window = tuple(
            tuple(tuple(self.bits(row[t:end]) for end in range(t, self.k + 1))
                  for t in range(self.k))
            for row in glyphs
        )
        # Per-instance caches are released after each census.
        self.glyph_groups = lru_cache(None)(self.glyph_groups)
        self.node_count = lru_cache(None)(self.node_count)
        self.edges = lru_cache(None)(self.edges)
        self.visible_until = lru_cache(None)(self.visible_until)
        self.polynomial = lru_cache(None)(self.polynomial)
        self.multiply = lru_cache(2048)(self.multiply)
        self.coefficients = lru_cache(None)(self.coefficients)

    @staticmethod
    def bits(glyphs):
        bits = 0
        for glyph in glyphs:
            bits |= 1 << glyph
        return bits

    def visible_until(self, start, t, mask):
        end = min(start + self.max_word + 1, self.k)
        bits = 0
        for i in members(mask):
            bits |= self.window[i][t][end - t]
        return bits

    def glyph_groups(self, t, mask):
        groups = {}
        for i in members(mask):
            g = self.glyphs[i][t]
            groups[g] = groups.get(g, 0) | (1 << i)
        return tuple(sorted(groups.items()))

    def node_count(self, t, mask):
        return len({self.classes[t][i] for i in members(mask)})

    def edges(self, state):
        self.tick()
        start, t, mask, used_spaces = state
        age = t - start
        stay_cost, space_cost = self.costs[age]
        if not self.filtered:
            # The baseline follows the glyph prefix tree, with independent choices
            # on distinct prefix nodes, even when their space histories coincide.
            groups = {}
            for i in members(mask):
                group = self.classes[t][i]
                groups[group] = groups.get(group, 0) | (1 << i)
            if len(groups) > 1:
                children = tuple((start, t, group, 0) for group in groups.values())
                return ((0, 0, children),)
            choices = ((0, mask),)
            present = 0
        else:
            choices = self.glyph_groups(t, mask)
            present = sum(1 << glyph for glyph, _ in choices)
        result = []
        for glyph, spaces in ((-1, 0), *choices):
            ordinary = mask ^ spaces
            if (ordinary and stay_cost is None) or (spaces and space_cost is None):
                continue
            bit = (1 << glyph) if spaces and self.filtered else 0
            if bit & used_spaces:
                continue
            score = 0
            if ordinary:
                score += stay_cost * self.node_count(t, ordinary)
            if spaces:
                score += space_cost * self.node_count(t, spaces)
            children = []
            if t + 1 < self.k:
                if ordinary:
                    if self.filtered and any(present & (1 << g)
                                             for g, _ in self.glyph_groups(t + 1, ordinary)):
                        continue
                    active = ((used_spaces | bit) & self.visible_until(start, t + 1, ordinary)
                              if self.filtered else 0)
                    children.append((start, t + 1, ordinary, active))
                if spaces:
                    children.append((t + 1, t + 1, spaces, 0))
            result.append((spaces, score, tuple(children)))
        return tuple(result)

    @staticmethod
    def multiply(left, right):
        return left * right

    def polynomial(self, states):
        # Store the lowest occupied degree separately. Large runs of zero digits
        # would otherwise dominate the cost of exact integer multiplication.
        if not states:
            return 0, 1
        if len(states) > 1:
            total_offset, product = 0, 1
            for state in states:
                offset, value = self.polynomial((state,))
                if not value:
                    return 0, 0
                total_offset += offset
                product = self.multiply(product, value) if product > 1 and value > 1 else product * value
            return total_offset, product
        terms = []
        for _, score, children in self.edges(states[0]):
            offset, value = self.polynomial(children)
            if value:
                terms.append((offset + score, value))
        if not terms:
            return 0, 0
        lowest = min(offset for offset, _ in terms)
        return lowest, sum(value << (self.width * (offset - lowest)) for offset, value in terms)

    def coefficients(self, states):
        offset, value = self.polynomial(states)
        digits = value.to_bytes(((value.bit_length() + self.width - 1) // self.width) * self.digit, 'little')
        return (0,) * offset + tuple(int.from_bytes(digits[i:i + self.digit], 'little')
                                     for i in range(0, len(digits), self.digit))

    def count_at(self, states, score):
        if score < 0:
            return 0
        offset, value = self.polynomial(states)
        if score < offset:
            return 0
        return (value >> (self.width * (score - offset))) & self.digit_mask

    def options(self, children, score):
        if not children:
            if score == 0:
                yield (), 1
        elif len(children) == 1:
            count = self.count_at(children, score)
            if count:
                yield (score,), count
        else:
            head, *tail = children
            tail = tuple(tail)
            for s, count in enumerate(self.coefficients((head,))[:score + 1]):
                tails = self.count_at(tail, score - s) if count else 0
                if tails:
                    for rest, size in self.options(tail, score - s):
                        yield (s, *rest), count * size

    def score(self, masks):
        total = 0
        ages = [0] * self.bodies
        for t, classes in enumerate(self.classes):
            seen = {}
            for i, node in enumerate(classes):
                space = (masks[i] >> t) & 1
                cost = self.costs[ages[i]][space]
                if cost is None or (node in seen and seen[node] != space):
                    return None
                if node not in seen:
                    total += cost
                    seen[node] = space
                ages[i] = 0 if space else ages[i] + 1
        return total

    def contains(self, masks):
        def admitted(state):
            _, t, mask, _ = state
            spaces = sum(1 << i for i in members(mask) if masks[i] & (1 << t))
            return any(selected == spaces and all(admitted(child) for child in children)
                       for selected, _, children in self.edges(state))

        return admitted(self.roots[0])

    def rank(self, masks):
        score = self.score(masks)
        if score is None:
            return None
        earlier = sum(self.coefficients(self.roots)[:score])
        @lru_cache(None)
        def trace(state):
            _, t, mask, _ = state
            spaces = sum(1 << i for i in members(mask) if masks[i] & (1 << t))
            for selected, cost, children in self.edges(state):
                if selected == spaces:
                    sub = [trace(child) for child in children]
                    if any(item is None for item in sub):
                        return None
                    return cost + sum(item[0] for item in sub), selected, cost, sub
            return None

        first = trace(self.roots[0])
        if first is None:
            return None
        assert first[0] == score

        def local_rank(state, item):
            score, chosen, cost, sub = item
            rank = 0
            for selected, other_cost, children in self.edges(state):
                if selected == chosen:
                    break
                rank += self.count_at(children, score - other_cost)
            true_scores = tuple(item[0] for item in sub)
            for scores, size in self.options(children, score - cost):
                if scores == true_scores:
                    break
                rank += size
            within = 0
            for child, subitem in zip(children, sub, strict=True):
                within = within * self.count_at((child,), subitem[0]) + local_rank(child, subitem)
            return rank + within

        return earlier + local_rank(self.roots[0], first) + 1

    def unrank(self, index):
        """Return the one-based index in descending prior, with deterministic ties."""
        if index < 1:
            raise IndexError(index)
        for score, count in enumerate(self.coefficients(self.roots)):
            if index <= count:
                result = [0] * self.bodies
                self._unrank(self.roots[0], score, index - 1, result)
                return score, result
            index -= count
        raise IndexError('Schedule rank exceeds survivor count')

    def _unrank(self, state, score, index, result):
        _, t, _, _ = state
        for spaces, cost, children in self.edges(state):
            count = self.count_at(children, score - cost)
            if index >= count:
                index -= count
                continue
            for scores, size in self.options(children, score - cost):
                if index >= size:
                    index -= size
                    continue
                for i in members(spaces):
                    result[i] |= 1 << t
                ranks = []
                for child, child_score in reversed(tuple(zip(children, scores, strict=True))):
                    index, subrank = divmod(index, self.count_at((child,), child_score))
                    ranks.append((child, child_score, subrank))
                for child, child_score, subrank in reversed(ranks):
                    self._unrank(child, child_score, subrank, result)
                return
        raise AssertionError('Schedule count and unranking disagree')

    def clear(self):
        for cache in (self.glyph_groups, self.node_count, self.edges,
                      self.polynomial, self.coefficients, self.visible_until, self.multiply):
            cache.cache_clear()


def weighted_histogram(counts):
    """Integers over the common denominator 5**last_score."""
    if not counts:
        return [], 1
    last = len(counts) - 1
    p, q = 1, BASE.denominator ** last
    weighted = []
    for count in counts:
        weighted.append(count * p * q)
        p *= BASE.numerator
        q //= BASE.denominator
    return weighted, BASE.denominator ** last


def statistics(census, baseline):
    counts = census.coefficients(census.roots)
    unfiltered = baseline.coefficients(baseline.roots)
    weights, denominator = weighted_histogram(counts)
    background, background_denominator = weighted_histogram(unfiltered)
    mass = sum(weights)
    retained = Fraction(mass * background_denominator, sum(background) * denominator)
    coverage = {}
    for percent in (50, 90):
        n = cumulative = 0
        if not mass:
            coverage[str(percent)] = None
            continue
        for count, weight in zip(counts, weights, strict=True):
            if cumulative * 100 + weight * 100 >= percent * mass:
                # All schedules in the current score bin have exactly equal mass.
                average = weight // count
                remaining = percent * mass - 100 * cumulative
                coverage[str(percent)] = n + (remaining + 100 * average - 1) // (100 * average)
                break
            n += count
            cumulative += weight
    return dict(survivors=sum(counts), unfiltered=sum(unfiltered), prior_mass_kept=float(retained),
                guesses=coverage, memo_states=census.edges.cache_info().currsize)


def forced_equalities(glyphs, masks):
    """Ties from shared-state reads and offsets pinned relative to the space reader."""
    reads = []
    pins = {}
    histories = [0] * len(masks)
    for t in range(len(glyphs[0])):
        for i, body in enumerate(glyphs):
            history, glyph = histories[i], body[t]
            reads.append((i, t, history, glyph))
            if masks[i] & (1 << t):
                pins[history, glyph] = t
                histories[i] |= 1 << t
    groups = {}
    for i, t, history, glyph in reads:
        pinned = pins.get((history, glyph))
        group = (t, history, glyph) if pinned is None else (pinned - t,)
        groups.setdefault(group, []).append((i, t))
    return sorted((a, b) for group in groups.values() for a, b in combinations(group, 2)
                  if a[0] != b[0])
