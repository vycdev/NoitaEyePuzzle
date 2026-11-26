"""Repeated-substring index and bounded exact window joins for Noita passages."""

from collections import defaultdict
from dataclasses import dataclass
from functools import lru_cache
from heapq import heappop, heappush
from itertools import product

import numpy as np

import ps1877_kernel as native
from ts1875_sources import ALPHABET
from ts1875_tree import trim


CODES = str.maketrans({**{c: i for i, c in enumerate(ALPHABET)}, "\0": 31})
JOIN_STEPS = 240
TRIM_STEPS = 110
WITNESSES = 4
PAIR_PROJECTION_MAX = 90000


def digits(code):
    while code:
        bit = code & -code
        yield bit.bit_length() - 1
        code ^= bit


def common(a, b):
    if not len(a) or not len(b):
        return a[:0]
    if len(a) > len(b):
        a, b = b, a
    if len(b) > 12 * len(a):
        locations = np.minimum(b.searchsorted(a), len(b) - 1)
        return a[b[locations] == a]
    return native.intersect(a, b)


@dataclass
class View:
    keys: np.ndarray
    ids: np.ndarray


class RepeatIndex:
    def __init__(self, source):
        self.source = source
        self.start = source.starts
        self.remain = source.remaining
        n = len(source.text)
        self.code = np.frombuffer(source.text.translate(CODES).encode("ascii"),
                                  dtype=np.uint8)
        padded = np.pad(self.code, (0, 36))
        self.words = np.zeros(n + 36, dtype=np.uint64)
        for k in range(12):
            self.words[:n] <<= 5
            self.words[:n] |= padded[k:k + n]
        self.ordinal = np.full(n, -1, dtype=np.int32)
        self.ordinal[self.start] = np.arange(len(self.start), dtype=np.int32)
        self.repeats = {}
        self.view = lru_cache(maxsize=38)(self._view)
        self.relation = lru_cache(maxsize=38)(self._relation)

    def signature(self, width, position):
        """Pack up to twelve symbols exactly; use a hash for longer seeds."""
        if width <= 12:
            return self.words[position] >> (5 * (12 - width))
        head = self.words[position]
        second = self.words[position + 12]
        if width <= 24:
            second = second >> (5 * (24 - width))
            return head ^ (second * np.uint64(0x9E3779B185EBCA87))
        third = self.words[position + 24] >> (5 * (36 - width))
        return (head ^ (second * np.uint64(0x9E3779B185EBCA87))
                ^ (third * np.uint64(0xC2B2AE3D27D4EB4F)))

    def repeated_positions(self, width):
        if width not in self.repeats:
            n = len(self.source.text) - width + 1
            if n < 2:
                self.repeats[width] = View(np.empty(0, np.uint64), np.empty(0, np.int32))
                return self.repeats[width]
            base = max((k for k in (7, 12, 18, 25) if k < width), default=0)
            if base:
                ordered = self.repeated_positions(base).ids
                # Start from coordinate order so postings with equal keys
                # remain ordered by source position after the stable sort.
                positions = np.sort(ordered[ordered < n])
            else:
                positions = np.arange(n, dtype=np.int32)
            if len(positions) < 2:
                self.repeats[width] = View(np.empty(0, np.uint64), np.empty(0, np.int32))
                return self.repeats[width]
            signatures = self.signature(width, positions)
            order = np.argsort(signatures, kind="stable")
            keys = signatures[order]
            adjacent = keys[1:] == keys[:-1]
            duplicate = np.r_[False, adjacent] | np.r_[adjacent, False]
            self.repeats[width] = View(keys[duplicate], positions[order[duplicate]])
        return self.repeats[width]

    def _view(self, offset, length, width):
        repeated = self.repeated_positions(width)
        return View(*native.view(repeated.keys, repeated.ids, self.ordinal, self.remain,
                                 offset, length))

    def _relation(self, p, left_length, q, right_length, width):
        left = self.view(p, left_length, width)
        right = self.view(q, right_length, width)
        return Relation(self, p, q, width, (left, right))

    def legal(self, length):
        return np.flatnonzero(self.remain >= length).astype(np.int32)

    def complete(self, binding, lengths, forks, ties):
        """Pick witnesses for free slots using the scored fork and tie coordinates."""
        result = list(binding)
        priority = [[(b if a == m else a, d) for a, b, d in forks if m in (a, b)]
                    for m in range(len(lengths))]
        soft = [[(b if a == m else a, position) for a, b, position in ties if m in (a, b)]
                for m in range(len(lengths))]
        missing = sorted((i for i, start in enumerate(result) if start is None),
                         key=lambda m: -max((d for j, d in priority[m] if result[j] is not None),
                                            default=-1))
        for m in missing + missing:
            allowed = self.legal(lengths[m])
            if not len(allowed):
                continue
            points = self.start[allowed]
            grades = np.zeros(len(allowed), dtype=np.int16)
            for other, depth in priority[m]:
                if result[other] is None:
                    continue
                point = int(self.start[result[other]])
                equal = self.code[points + depth] != self.code[point + depth]
                for offset in range(0, depth, 12):
                    width = min(12, depth - offset)
                    equal &= self.signature(width, points + offset) == self.signature(width, point + offset)
                grades += 32 * equal
            for other, offset in soft[m]:
                if result[other] is not None:
                    grades += self.code[points + offset] == self.code[self.start[result[other]] + offset]
            result[m] = int(allowed[grades.argmax()])
        return tuple(result)


class Relation:
    """Represent all start pairs by two sorted postings lists and a literal check."""

    def __init__(self, index, p, q, width, sides):
        self.index, self.offsets, self.width, self.sides = index, (p, q), width, sides
        self.supports = [None, None]
        self.pair_upper = None

    def support(self, side):
        if self.supports[side] is not None:
            return self.supports[side]
        own, other = self.sides[side], self.sides[1 - side]
        result, count = native.support(own, other, self.index.start,
                                       self.offsets[side], self.offsets[1-side])
        if side == 0:
            self.pair_upper = count
        self.supports[side] = result
        return result

    def neighbors(self, side, ordinal, eligible):
        start = int(self.index.start[ordinal]) + self.offsets[side]
        if len(eligible) <= 12:
            text = self.index.source.text
            needle = text[start:start+self.width]
            return np.asarray([
                value for value in eligible
                if (p := int(self.index.start[value]) + self.offsets[1-side]) != start
                and text[p:p+self.width] == needle
            ], dtype=np.int32)
        with np.errstate(over="ignore"):
            key = self.index.signature(self.width, start)
        other = self.sides[1 - side]
        lo = other.keys.searchsorted(key, side="left")
        hi = other.keys.searchsorted(key, side="right")
        ids = common(eligible, other.ids[lo:hi])
        points = self.index.start[ids] + self.offsets[1 - side]
        keep = points != start
        # This also certifies every accepted pair in the presence of a hash collision.
        for offset in range(0, self.width, 12):
            width = min(12, self.width - offset)
            keep &= (self.index.signature(width, points + offset)
                     == self.index.signature(width, start + offset))
        return ids[keep]


class JoinLimit(Exception):
    pass


class Budget:
    def __init__(self, limit):
        self.limit = limit
        self.steps = 0

    def tick(self, cost=1):
        self.steps += cost
        if self.steps > self.limit:
            raise JoinLimit


class Component:
    def __init__(self, indexed, lengths, specs):
        self.variables = tuple(sorted({m for a, _, b, _, _ in specs for m in (a, b)}))
        self.specs = specs
        self.relations = [indexed.relation(p, lengths[a], q, lengths[b], width)
                          for a, p, b, q, width in specs]
        self.live = sum(1 << i for i, rel in enumerate(self.relations) if len(rel.support(0)))

    def projected(self, a, b, selected, domains, work=None):
        index = self.relations[selected[0]].index
        sides = []
        before = len(domains[a]) + len(domains[b])
        if work is not None:
            work.tick(1 + len(selected) * before // 4000)
        for side, m in enumerate((a, b)):
            starts = index.start[domains[m]]
            keys = np.zeros(len(starts), dtype=np.uint64)
            for i in selected:
                relation = self.relations[i]
                sig = index.signature(relation.width, starts + relation.offsets[side])
                keys = (keys * np.uint64(0x9E3779B185EBCA87)) ^ sig
            sides.append(keys)
        for m, keep in zip((a, b), native.project(*sides), strict=True):
            domains[m] = domains[m][keep]
        return len(domains[a])

    def pair_conflicts(self):
        grouped = defaultdict(list)
        for i in digits(self.live):
            a, _, b, _, _ = self.specs[i]
            grouped[a, b].append(i)
        conflicts = []
        for (a, b), group in grouped.items():
            for x, i in enumerate(group):
                for j in group[x+1:]:
                    domains = {m: common(self.relations[i].support(side),
                                         self.relations[j].support(side))
                               for side, m in enumerate((a, b))}
                    sizes = [len(d) for d in domains.values()]
                    if (not min(sizes) or (sum(sizes) <= PAIR_PROJECTION_MAX
                                           and not self.projected(a, b, (i, j), domains))):
                        conflicts.append((1 << i) | (1 << j))
        return conflicts

    def domains(self, mask, work=None):
        by_message, by_pair = defaultdict(list), defaultdict(list)
        for i in digits(mask):
            a, _, b, _, _ = self.specs[i]
            by_message[a].append((i, 0))
            by_message[b].append((i, 1))
            by_pair[a, b].append(i)
        domains, edges = {}, defaultdict(list)
        for m, links in by_message.items():
            postings = sorted((len(postings), i, postings) for i, side in links
                              for postings in [self.relations[i].support(side)])
            current = postings[0][2]
            cause = 1 << postings[0][1]
            for _, i, other in postings[1:]:
                if work is not None:
                    work.tick((len(current) + len(other)) // 12000)
                current = common(current, other)
                cause |= 1 << i
                if not len(current):
                    return {}, {}, cause
            domains[m] = current

        # Project each pair's whole selected signature at once. A missing
        # signature is a safe conflict even if distinct-occurrence checks
        # or a hash collision could add more conflicts.
        for (a, b), selected in sorted(by_pair.items(), key=lambda pair: -len(pair[1])):
            if len(selected) == 1 and len(by_message[a]) == len(by_message[b]) == 1:
                continue
            if not self.projected(a, b, selected, domains, work):
                # Earlier projections may have narrowed either endpoint.
                return {}, {}, mask
        for i in digits(mask):
            a, _, b, _, _ = self.specs[i]
            edges[a].append((b, self.relations[i], 0))
            edges[b].append((a, self.relations[i], 1))
        return domains, edges, 0

    def join(self, domains, edges, budget):
        """Yield bindings from a natural join of the chosen window relations."""
        def visit(binding, remaining):
            if not remaining:
                yield tuple(sorted(binding.items()))
                return
            # Minimum remaining values, then most still-constrained neighbors.
            m = min(remaining, key=lambda v: (len(remaining[v]), -len(edges[v]), v))
            rest = {v: domain for v, domain in remaining.items() if v != m}
            by_neighbor = defaultdict(list)
            for v, relation, side in edges[m]:
                if v in rest:
                    by_neighbor[v].append((relation, side))
            for value in remaining[m]:
                budget.tick(1 + sum(len(rest[v]) for v in by_neighbor) // 4000)
                reduced = rest.copy()
                for v, links in by_neighbor.items():
                    for relation, side in links:
                        reduced[v] = relation.neighbors(side, value, reduced[v])
                        if not len(reduced[v]):
                            break
                    if not len(reduced[v]):
                        break
                else:
                    binding[m] = int(value)
                    yield from visit(binding, reduced)
                    del binding[m]
        yield from visit({}, domains)

    def maximize(self, samples, limit):
        """Try highest-coverage subsets first and branch only on conflicts."""
        queue = [(-self.live.bit_count(), self.live)]
        seen = {self.live}
        lower, upper, first_cap, bindings = 0, 0, 0, []
        checked = 0
        budget = Budget(limit)
        independent_conflicts = self.pair_conflicts() if limit >= TRIM_STEPS else []
        while queue:
            negative_size, mask = heappop(queue)
            size = -negative_size
            if size < lower or (bindings and len(bindings) >= samples):
                break
            conflict = next((bad for bad in independent_conflicts if mask & bad == bad), 0)
            checked += 1
            try:
                if not conflict:
                    budget.tick()
                    domains, edges, conflict = self.domains(mask, budget)
                if not conflict:
                    for result in self.join(domains, edges, budget):
                        if not bindings:
                            lower = size
                        if result not in bindings:
                            bindings.append(result)
                        if len(bindings) >= samples:
                            break
                    if lower == size and bindings:
                        continue
                    conflict = mask
            except JoinLimit:
                first_cap = size
                break
            for i in digits(conflict):
                reduced = mask ^ (1 << i)
                if reduced not in seen:
                    seen.add(reduced)
                    heappush(queue, (1 - size, reduced))
        upper = max(lower, first_cap)
        if first_cap > lower and limit >= TRIM_STEPS:
            # A capped high-score proof can still return verified partial
            # sets. Greedily add compatible windows with a separate allowance.
            partial = 0
            ordered = sorted(digits(self.live), key=lambda i: (self.relations[i].pair_upper, i))
            for i in ordered:
                option = partial | (1 << i)
                if any(option & bad == bad for bad in independent_conflicts):
                    continue
                try:
                    fallback = Budget(80)
                    domains, edges, conflict = self.domains(option, fallback)
                    if conflict:
                        continue
                    result = next(self.join(domains, edges, fallback), None)
                except JoinLimit:
                    continue
                if result is not None:
                    partial = option
                    if partial.bit_count() > lower:
                        lower = partial.bit_count()
                        bindings = [result]
        return dict(lower=lower, upper=upper, steps=budget.steps, subsets=checked,
                    join_capped=budget.steps > limit, witness_limit_hit=len(bindings) >= samples,
                    bindings=bindings or [()])


def split_components(windows):
    pending = list(windows)
    while pending:
        group = [pending.pop(0)]
        reached = {group[0][0], group[0][2]}
        again = True
        while again:
            again = False
            leftover = []
            for window in pending:
                a, _, b, _, _ = window
                if a in reached or b in reached:
                    group.append(window)
                    reached.update((a, b))
                    again = True
                else:
                    leftover.append(window)
            pending = leftover
        yield group


def score(index, binding, lengths, windows, forks, ties):
    rows = [None if start is None else index.source.passage(start, size)
            for start, size in zip(binding, lengths, strict=True)]

    def hits(specs):
        return [i for i, (a, p, b, q, w) in enumerate(specs)
                if rows[a] is not None and rows[b] is not None
                and int(index.start[binding[a]]) + p != int(index.start[binding[b]]) + q
                and rows[a][p:p+w] == rows[b][q:q+w]]

    correct = [i for i, (a, b, d) in enumerate(forks)
               if rows[a] is not None and rows[b] is not None
               and rows[a][:d] == rows[b][:d] and rows[a][d] != rows[b][d]]
    soft = [i for i, (a, b, p) in enumerate(ties)
            if rows[a] is not None and rows[b] is not None and rows[a][p] == rows[b][p]]
    return dict(full=hits(windows), trimmed=hits(trim(windows)), forks=correct, ties=soft)


def best_key(result):
    return tuple(len(result[field]) for field in ("full", "trimmed", "forks", "ties"))


def opening_support(index, lengths, specs, forks, ties):
    """Bound joint fits by the windows that can satisfy their own fork and ties."""
    depths = {(a, b): d for a, b, d in forks}
    tie_offsets = defaultdict(list)
    for a, b, p in ties:
        tie_offsets[a, b].append(p)
    output = []
    for a, p, b, q, width in specs:
        relation = index.relation(p, lengths[a], q, lengths[b], width)
        d = depths[a, b]
        positions = tie_offsets[a, b]
        groups = []
        for side, offset in enumerate((p, q)):
            ids = relation.support(side)
            starts = index.start[ids]
            keys = index.signature(width, starts + offset)
            for s in range(0, d, 12):
                keys = keys * np.uint64(0x9E3779B185EBCA87) ^ index.signature(min(12, d-s), starts+s)
            for t in positions:
                keys = keys * np.uint64(0x9E3779B185EBCA87) ^ index.code[starts+t]
            order = keys.argsort(kind="stable")
            groups.append((keys[order], starts[order]))
        left, right = groups
        shared = np.intersect1d(left[0], right[0])
        source = index.source.text
        trials = 0
        witness = None
        cap = 4096
        for key in shared:
            intervals = [group[0].searchsorted(key, side=side)
                         for group in groups for side in ("left", "right")]
            lo, hi, low, high = intervals
            for x in left[1][lo:hi]:
                for y in right[1][low:high]:
                    trials += 1
                    if (x+p != y+q and source[x+d] != source[y+d]
                            and source[x:x+d] == source[y:y+d]
                            and source[x+p:x+p+width] == source[y+q:y+q+width]
                            and all(source[x+t] == source[y+t] for t in positions)):
                        witness = [int(index.ordinal[x]), int(index.ordinal[y])]
                        break
                    if trials >= cap:
                        break
                if witness or trials >= cap:
                    break
            if witness or trials >= cap:
                break
        output.append(dict(witness=witness, capped=witness is None and trials >= cap,
                           tested=trials))
    return dict(possible=sum(w["witness"] is not None or w["capped"] for w in output),
                window_support=output)


def maximize(index, lengths, windows, samples=1, limit=JOIN_STEPS):
    entries = [Component(index, lengths, group).maximize(samples, limit)
               for group in split_components(windows)]
    return dict(lower=sum(entry["lower"] for entry in entries),
                upper=sum(entry["upper"] for entry in entries), components=entries,
                join_capped=any(entry["join_capped"] for entry in entries))


def compare(index, lengths, windows, forks=(), ties=(), details=False):
    complete = index.remain.max(initial=0) >= max(lengths)
    samples = WITNESSES if details else 1
    full = maximize(index, lengths, windows, samples, JOIN_STEPS)
    trimmed = maximize(index, lengths, trim(windows), samples, TRIM_STEPS)
    output = dict(complete_source=bool(complete), full=[full["lower"], full["upper"]],
                  trimmed=[trimmed["lower"], trimmed["upper"]],
                  capped=[name for name, result in (("full", full), ("trimmed", trimmed))
                          if result["join_capped"]])
    if not details:
        return output
    window_rows = []
    for full_spec, trimmed_spec in zip(windows, trim(windows), strict=True):
        paired = []
        for a, p, b, q, width in (full_spec, trimmed_spec):
            relation = index.relation(p, lengths[a], q, lengths[b], width)
            relation.support(0)
            paired.append(relation.pair_upper)
        window_rows.append(paired)
    output["pair_count_upper_by_window"] = window_rows
    output["components"] = {name: [dict((key, value) for key, value in c.items() if key != "bindings")
                                   for c in result["components"]]
                            for name, result in (("full", full), ("trimmed", trimmed))}
    for primary, result in (("full", full), ("trimmed", trimmed)):
        best = None
        checked = set()
        items = [row["bindings"] for row in result["components"]]
        for groups in product(*items):
            assignments = dict(pair for group in groups for pair in group)
            incomplete = tuple(assignments.get(m) for m in range(len(lengths)))
            if incomplete in checked:
                continue
            checked.add(incomplete)
            binding = index.complete(incomplete, lengths, forks, ties)
            scored = score(index, binding, lengths, windows, forks, ties)
            assert len(scored[primary]) >= result["lower"]
            assert len(scored[primary]) <= result["upper"]
            ranking = (len(scored[primary]), *best_key(scored))
            if best is None or ranking > best[0]:
                best = ranking, binding, scored, incomplete
        _, binding, scored, incomplete = best
        output[f"best_{primary}"] = dict(scores=dict(zip(("full", "trimmed", "forks", "ties"),
                                                         best_key(scored), strict=True)),
                                         hits=scored,
                                         starts=[None if i is None else index.source.ref(i) for i in binding],
                                         ordinals=binding,
                                         window_bound=[m for m, i in enumerate(incomplete) if i is not None],
                                         completion_samples=len(checked))
    return output
