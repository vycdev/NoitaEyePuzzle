"""Exact support ceilings with shared-label and anchored Hall certificates."""

from dataclasses import dataclass
from itertools import combinations
import time

from physical import hex_digest, require


@dataclass(frozen=True, order=True)
class Allocation:
    p: int
    q: int
    empty: int
    single: int
    double: int

    @property
    def profile(self):
        return (self.empty, self.single, self.double)


def menu(cap, shorts, p, q):
    allocations = []
    for empty in range(shorts + 1):
        for single in range(shorts - empty + 1):
            double = shorts - empty - single
            budget = cap - single - 2 * double
            for left in range(max(0, budget - q), min(p, budget) + 1):
                allocations.append(Allocation(left, budget - left, empty, single, double))
    return sorted(allocations)


def members(mask):
    while mask:
        bit = mask & -mask
        yield bit.bit_length() - 1
        mask ^= bit


def matching(domains, size):
    """Return a full origin matching or a Hall-deficient subset of origins."""
    owner = [-1] * size
    for start in sorted(range(len(domains)), key=lambda row: (domains[row].bit_count(), row)):
        seen_labels = 0
        seen_rows = set()

        def place(row):
            nonlocal seen_labels
            seen_rows.add(row)
            for label in members(domains[row]):
                bit = 1 << label
                if bit & seen_labels:
                    continue
                seen_labels |= bit
                if owner[label] == -1 or place(owner[label]):
                    owner[label] = row
                    return True
            return False

        if not place(start):
            return None, tuple(sorted(seen_rows))
    result = [-1] * len(domains)
    for label, row in enumerate(owner):
        if row >= 0:
            result[row] = label
    return result, None


def hall(domains, subset):
    require(len(set(subset)) == len(subset) and all(0 <= row < len(domains) for row in subset),
            "Malformed Hall row set")
    neighborhood = set().union(*(domains[row] for row in subset))
    require(len(neighborhood) < len(subset), "Replayed Hall set has no deficit")
    return len(neighborhood)


def fit_matching(domains, literal, label_count):
    assignments, deficiency = matching(domains, label_count)
    if deficiency is not None:
        return None, (deficiency, hall(literal, deficiency))
    require(len(set(assignments)) == len(assignments)
            and all(label in row for label, row in zip(assignments, literal, strict=True)),
            "Matching has an illegal assignment")
    return assignments, None


def rotate(bits, step, period):
    return ((bits << step) | (bits >> (period - step))) & ((1 << period) - 1)


class Capacity:
    def __init__(self, demands, p, q):
        self.labels = tuple(sorted(demands))
        self.demands = [demands[label] for label in self.labels]
        self.lengths = (p, q)
        self.shorts = (len(self.labels) - p - q) // 2
        self.size = len(self.labels)
        self.parity = [{tick % 2 for tick in ticks} for ticks in self.demands]
        self.residues = {period: [{tick % period for tick in ticks} for ticks in self.demands]
                         for period in (p, q)}
        self.bits = {period: [sum(1 << r for r in residues) for residues in self.residues[period]]
                     for period in (p, q)}
        self.ranking = {period: sorted(range(self.size), key=lambda label: (
            -self.bits[period][label].bit_count(), label)) for period in (p, q)}
        self.rotations = {period: [[rotate(bits, origin, period) for bits in self.bits[period]]
                                   for origin in range(period)] for period in (p, q)}
        self.anchors = {}
        self.anchor_rows = {}

    def short_domains(self, allocation):
        # A width-one cycle is rotated so its sole read site is at origin zero.
        empty = {label for label, ticks in enumerate(self.parity) if not ticks}
        even = {label for label, ticks in enumerate(self.parity) if ticks <= {0}}
        odd = {label for label, ticks in enumerate(self.parity) if ticks <= {1}}
        unrestricted = set(range(self.size))
        return ([(2 * allocation.empty, empty), (allocation.single, even),
                 (allocation.single, odd), (2 * allocation.double, unrestricted)])

    def simultaneous(self, allocation, pools=None):
        """Check Hall over every union of whole groups with identical domains."""
        p, q = self.lengths
        allowed = {period: {label for label, residues in enumerate(self.residues[period])
                            if len(residues) <= ceiling}
                   for period, ceiling in ((p, allocation.p), (q, allocation.q))}
        long_pools = (allowed[p], allowed[q]) if pools is None else pools
        groups = [*self.short_domains(allocation), (p, long_pools[0]), (q, long_pools[1])]
        groups = [(slots, group) for slots, group in groups if slots]
        for count in range(1, len(groups) + 1):
            for indices in combinations(range(len(groups)), count):
                slots = sum(groups[i][0] for i in indices)
                union = set().union(*(groups[i][1] for i in indices))
                if len(union) < slots:
                    # Check the proof through the left-slot matching, which uses bit vectors.
                    masks = [sum(1 << label for label in group)
                             for group_slots, group in groups for _ in range(group_slots)]
                    selection, _ = matching(masks, self.size)
                    require(selection is None, "Independent simultaneous capacity matched")
                    return {"groups": indices, "origins": slots, "labels": len(union)}
        return None

    def anchored(self, period, cap):
        key = period, cap
        if key in self.anchors:
            return self.anchors[key]
        residues, bits = self.residues[period], self.bits[period]
        order = self.ranking[period]
        passed, rows = [], []
        pool = set()
        for rank, anchor in enumerate(order[:self.size - period + 1]):
            minimum = bits[anchor].bit_count()
            if minimum > cap:
                require(len(residues[anchor]) > cap, "Anchor width check failed")
                rows.append([rank, "width", minimum])
                continue
            later = order[rank + 1:]
            domains, literal = [], []
            for origin in range(1, period):
                rotations = self.rotations[period][origin]
                domains.append(sum(1 << label for label in later
                                   if (bits[anchor] | rotations[label]).bit_count() <= cap))
                literal.append({label for label in later if len(residues[anchor] | {
                    (origin + r) % period for r in residues[label]}) <= cap})
            require(all(set(members(mask)) == row for mask, row in zip(domains, literal, strict=True)),
                    "Independent anchor origin lists disagree")
            selection, proof = fit_matching(domains, literal, self.size)
            if selection is None:
                deficiency, count = proof
                rows.append([rank, "hall", deficiency, count])
            else:
                passed.append(rank)
                pool.add(anchor)
                pool.update(set().union(*literal))
                rows.append([rank, "pass"])
        self.anchors[key] = (passed, pool)
        self.anchor_rows[key] = rows
        return passed, pool

    def screen(self, allocations):
        open_cases = []
        decisions = []
        p, q = self.lengths
        for item in allocations:
            proof = self.simultaneous(item)
            if proof is not None:
                decisions.append((item, "capacity", proof))
                continue
            left, left_pool = self.anchored(p, item.p)
            right, right_pool = self.anchored(q, item.q)
            if not left or not right:
                decisions.append((item, "anchors", {"left": len(left), "right": len(right)}))
                continue
            proof = self.simultaneous(item, (left_pool, right_pool))
            if proof is not None:
                decisions.append((item, "anchor_pool_capacity", proof))
            else:
                open_cases.append(item)
        return open_cases, decisions

    def short_slots(self, item):
        empty, even, odd, any_label = [group for _, group in self.short_domains(item)]
        return [empty, empty] * item.empty + [even, odd] * item.single + [any_label] * (2 * item.double)

    def long_slots(self, period, entry):
        bank, rank = entry
        anchor, *later = self.ranking[period][rank:]
        support = {coord for coord in range(period) if bank & (1 << coord)}
        residues = self.residues[period]
        require(residues[anchor] <= support, "Catalog candidate omits anchor demands")
        inverse = set(range(period)) - support
        literal = [{anchor}]
        marked = [1 << anchor]
        for origin in range(1, period):
            omitted = {(coord - origin) % period for coord in inverse}
            literal.append({label for label in later if not residues[label] & omitted})
            marked.append(sum(1 << label for label in later
                              if not (self.rotations[period][origin][label] & ~bank)))
        return marked, literal


class SupportBank:
    def __init__(self, native, main, independent, cap, viable):
        self.native = native
        self.primary = main
        self.independent = independent
        self.cap = cap
        self.tag = f"p{main.period}_cap{cap}"
        self.rows = [native.Anchor(main.menu(rank, cap), rank, main.anchor_label(rank))
                     for rank in viable]
        self.skipped = main.anchors - len(viable)
        self.supports = []
        self.index = 0
        self.attempts = 0

    @property
    def complete(self):
        return self.index == len(self.rows)

    def turn(self, library, seconds):
        deadline = time.process_time() + seconds
        self.attempts += 1
        while not self.complete:
            time_left = deadline - time.process_time()
            if time_left < 0.08:
                break
            row = self.rows[self.index]
            old = row.covered
            self.supports.extend(self.native.census_chunk(
                library, self.primary, self.independent, self.cap, row, self.tag, time_left * 0.95
            ))
            if row.covered == row.menu:
                self.index += 1
            if old == row.covered:
                break

    def report(self):
        return {
            "period": self.primary.period, "ceiling": self.cap,
            "anchors": len(self.rows), "omitted_anchors": self.skipped, "complete": self.complete,
            "stored": len(self.supports), "covered": sum(row.covered for row in self.rows),
            "menu": sum(row.menu for row in self.rows), "records": sum(row.proofs for row in self.rows),
            "interval_sha256": hex_digest([row.replay for row in self.rows]),
        }

    def recipe(self):
        return {row.rank: row.replay for row in self.rows}


class BankPair:
    def __init__(self):
        self.cursor = 0
        self.rejects = [0, 0]

    def turn(self, capacity, item, left, right, seconds):
        deadline = time.process_time() + seconds
        p, q = capacity.lengths
        short = capacity.short_slots(item)
        short_bits = [sum(1 << label for label in row) for row in short]
        while self.cursor < len(left.supports) * len(right.supports):
            if time.process_time() >= deadline:
                break
            i, j = divmod(self.cursor, len(right.supports))
            a, b = left.supports[i], right.supports[j]
            self.cursor += 1
            if capacity.ranking[p][a[1]] == capacity.ranking[q][b[1]]:
                self.rejects[0] += 1
                continue
            masks_p, literal_p = capacity.long_slots(p, a)
            masks_q, literal_q = capacity.long_slots(q, b)
            assignment, _ = fit_matching(short_bits + masks_p + masks_q,
                                         short + literal_p + literal_q, capacity.size)
            if assignment is not None:
                labels = [capacity.labels[label] for label in assignment]
                pivot = 2 * capacity.shorts
                return ([labels[k:k + 2] for k in range(0, pivot, 2)]
                        + [labels[pivot:pivot + p], labels[pivot + p:]])
            self.rejects[1] += 1
        return None


def exact(primary, secondary, allocations, capacity, scratch, deadline):
    """Re-use W315's native anchored interval producer and independent auditor."""
    import native

    native.BULK = scratch
    library = native.Native()
    p, q = capacity.lengths
    models = {period: (native.Model(primary, period), native.Model(secondary, period))
              for period in (p, q)}
    banks, joins, decisions = {}, {}, []

    def catalog(period, cap):
        key = period, cap
        if key not in banks:
            viable, _ = capacity.anchored(period, cap)
            banks[key] = SupportBank(native, *models[period], cap, viable)
        return banks[key]

    active = list(allocations)
    witness = None
    while active and time.process_time() + 0.1 < deadline and witness is None:
        waiting = []
        for item in active:
            seconds = min(6, deadline - time.process_time() - 0.05)
            if seconds < 0.1:
                waiting.append(item)
                continue
            left, right = catalog(p, item.p), catalog(q, item.q)
            empty = [bank.complete and not bank.supports for bank in (left, right)]
            if any(empty):
                decisions.append((item, "empty_catalog", empty))
                continue
            incomplete = [bank for bank in (left, right) if not bank.complete]
            if incomplete:
                bank = min(incomplete, key=lambda x: (x.attempts, x.primary.period))
                bank.turn(library, seconds)
                waiting.append(item)
                continue
            if item.double == capacity.shorts:
                if item not in joins:
                    joins[item] = native.Join()
                join = joins[item]
                long_cycles = join.advance(library, left, right, seconds)
                if long_cycles is not None:
                    unused = sorted(set(primary) - set(long_cycles))
                    witness = ([unused[k:k + 2] for k in range(0, len(unused), 2)]
                               + [long_cycles[:p], long_cycles[p:]])
                checked, counts = join.counts[0], join.counts
            else:
                if item not in joins:
                    joins[item] = BankPair()
                join = joins[item]
                witness = join.turn(capacity, item, left, right, seconds)
                checked, counts = join.cursor, join.rejects
            if witness is not None:
                decisions.append((item, "witness", counts))
            elif checked == len(left.supports) * len(right.supports):
                decisions.append((item, "disjoint", counts))
            else:
                waiting.append(item)
            if witness is not None:
                waiting.extend(active[active.index(item) + 1:])
                break
        active = waiting
    return active, decisions, witness, [bank.report() for bank in banks.values()], {
        bank.tag: bank.recipe() for bank in banks.values()
    }
