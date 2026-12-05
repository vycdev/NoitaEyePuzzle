"""Independent CSV incidence, certificate sums and literal position replay."""

from collections import Counter, defaultdict
from functools import lru_cache

from model import ARCHIVE, NAME, TARGET, independent_eye, smallest_supports

OLD_PROOFS = (
    (f"{NAME}_column_repair", "states"),
    (f"{NAME}_repair_witness", "new_proofs"),
    ("constructive_cover", "new_proofs"),
    ("constructive_cover_expanded", "new_proofs"),
)
OLD_WITNESSES = (f"{NAME}_repair_witness", "constructive_retention", "constructive_incremental")


class Independent:
    def __init__(self, rows, columns, anchors):
        self.rows = rows
        self.columns = columns
        self.anchors = set(anchors)
        self.eligible = set(columns) - self.anchors
        self.cells = tuple((p, t) for p, row in enumerate(rows) for t in range(1, len(row) + 1))
        self.index = {cell: i for i, cell in enumerate(self.cells)}
        self.alphabet = set().union(*rows)
        assert all(set(cells) <= self.index.keys() for cells in columns.values())

    def labels(self, kept):
        """Flood the original bipartite graph, without using the solver's DSU."""
        membership = defaultdict(list)
        for column in kept:
            for cell in self.columns[column]:
                membership[cell].append(column)
        visited, labels = set(), {}
        for cell in self.cells:
            if cell in labels:
                continue
            label = self.index[cell]
            labels[cell] = label
            pending = [cell]
            while pending:
                point = pending.pop()
                for column in membership[point]:
                    if column in visited:
                        continue
                    visited.add(column)
                    for other in self.columns[column]:
                        if other not in labels:
                            labels[other] = label
                            pending.append(other)
        return labels

    def proof(self, entry):
        support = frozenset(entry["support"])
        assert support <= self.eligible
        kept = self.anchors | support
        labels = self.labels(kept)
        proof = entry["proof"]
        terms = proof["terms"]
        buckets = defaultdict(dict)
        for p, t, weight in terms:
            assert (p, t) in labels and t not in buckets[p] and weight
            buckets[p][t] = weight
        coefficients = Counter()
        for p, weights in buckets.items():
            carry = 0
            for t in range(max(weights), 0, -1):
                weight = weights.get(t, 0)
                if weight:
                    coefficients["glyph", p, self.rows[p][t - 1]] += weight
                carry += weight
                if carry:
                    coefficients["action", labels[p, t]] -= carry
            coefficients["start", p] -= carry
        first, second = map(tuple, proof["cards"])
        assert first != second and first[0] == second[0]
        expected = {("glyph", *first): 1, ("glyph", *second): -1}
        modulus = entry.get("modulus")
        if modulus:
            expected = {key: value % modulus for key, value in expected.items()}
            coefficients = {key: value % modulus for key, value in coefficients.items()}
        assert {key: value for key, value in coefficients.items() if value} == expected
        return len(terms)

    def witness(self, selected):
        removed = selected["deletions"]
        kept = self.anchors | (self.eligible - set(removed))
        assert len(set(removed)) == len(removed) and set(removed) <= self.eligible
        witness = selected["witness"]
        orbit = witness["orbit_size"]
        size = len(self.alphabet)
        assert max(map(lambda row: len(set(row)), self.rows)) <= orbit <= size
        labels = self.labels(kept)
        shifts = dict(witness["action_scalars"])
        assert len(shifts) == len(witness["action_scalars"])
        assert shifts.keys() == set(labels.values())
        assert all(0 <= shift < orbit for shift in shifts.values())
        decks = witness["reset_decks"]
        assert len(decks) == len(self.rows)
        assert all(len(deck) == size and set(deck) == self.alphabet for deck in decks)
        tables = {delta: tuple((slot + delta) % orbit if slot < orbit else slot
                               for slot in range(size))
                  for delta in set(shifts.values())}
        assert all(len(set(table)) == size for table in tables.values())
        commuting_pairs = 0
        for a in tables:
            for b in tables:
                if a >= b:
                    continue
                assert all(tables[a][tables[b][i]] == tables[b][tables[a][i]] for i in range(size))
                commuting_pairs += 1
        hits = 0
        for p, (row, reset) in enumerate(zip(self.rows, decks)):
            # Route one moves the cards; route two only follows the inverse
            # position of the named card through the observed move prefix.
            deck = tuple(reset)
            positions = {glyph: slot for slot, glyph in enumerate(reset)}
            word = []
            for t, glyph in enumerate(row, 1):
                delta = shifts[labels[p, t]]
                deck = tuple(deck[slot] for slot in tables[delta])
                assert deck[0] == glyph
                word.append(delta)
                slot = positions[glyph]
                assert slot < orbit
                for move in word:
                    slot -= move
                    if slot < 0:
                        slot += orbit
                assert slot == 0
                hits += 1
        direct_pairs = set()
        incidence = 0
        for column in kept:
            cells = self.columns[column]
            assert len({shifts[labels[cell]] for cell in cells}) == 1
            for i, left in enumerate(cells):
                for right in cells[i + 1:]:
                    direct_pairs.add(tuple(sorted((left, right))))
                    incidence += 1
        assert selected.get("replayed_links", len(direct_pairs)) == len(direct_pairs)
        return {"observations": hits, "decks": len(decks), "commuting_pairs": commuting_pairs,
                "columns": len(kept), "links": len(direct_pairs), "pair_incidences": incidence,
                "action_classes": len(shifts)}


def historical(load):
    sources = [load(ARCHIVE / f"{name}.json") for name, _ in OLD_PROOFS]
    all_entries = [entry for data, (_, key) in zip(sources, OLD_PROOFS)
                   for entry in data[key] if "proof" in entry]
    supports = smallest_supports(all_entries)
    return [{"support": sorted(support), "proof": proof} for support, proof in supports.items()], len(all_entries)


def lower_audit(entries, bound, stop=None):
    """Fixed-cardinality include/exclude audit, independent of candidate selection."""
    masks = tuple(sorted({sum(1 << col for col in entry["support"]) for entry in entries}))
    nodes = 0

    @lru_cache(maxsize=300_000)
    def possible(remaining, slots):
        nonlocal nodes
        nodes += 1
        if stop is not None and nodes % 256 == 1:
            stop()
        if not remaining:
            return True
        if remaining[0] == 0 or slots <= 0:
            return False
        disjoint, union = 0, 0
        counts = Counter()
        for mask in sorted(remaining, key=lambda mask: bin(mask).count("1")):
            if mask & union == 0:
                union |= mask
                disjoint += 1
                if disjoint > slots:
                    return False
            while mask:
                bit = mask & -mask
                counts[bit] += 1
                mask ^= bit
        bit = min(counts, key=lambda member: (-counts[member], member))
        return (possible(tuple(mask for mask in remaining if not mask & bit), slots - 1)
                or possible(tuple(sorted({mask & ~bit for mask in remaining})), slots))

    result = possible(masks, bound)
    return result, nodes


def archive_eye():
    rows, keys, columns, anchors = independent_eye()
    assert len(anchors) == 146 and len(columns) - len(anchors) == 225
    assert all(TARGET not in column for column in columns.values())
    return Independent(rows, columns, anchors), keys
