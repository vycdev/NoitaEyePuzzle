"""Count role-matched, unrelated verse pairs with the primary exclusions."""

import random
from collections import Counter, defaultdict
from dataclasses import dataclass

from model import WINDOWS, fingerprints, tagged
from audit import direct_types
from corpus_census import pair_bits
from copy_probability import ordered_crosses


@dataclass(frozen=True)
class Request:
    mode: int
    left: object
    right: object
    withheld: str

    @property
    def spec(self):
        return self.mode, self.left, self.right


def describe_sources(index, descriptions):
    features = {}
    for text in index.strings:
        keys = fingerprints(tagged(text))
        shapes = tuple(table[key].shape for table, key in zip(descriptions, keys))
        specs = (tuple(map(len, shapes)), shapes)
        features[text] = keys, specs
    return features


def build_requests(truths, features):
    return [
        Request(mode, left, right, text)
        for text in truths for mode, (left, right) in enumerate(features[text][1])
    ]


def include(stat, candidates, weight):
    stat["denominator"] += weight
    stat["nonempty"] += bool(candidates) * weight
    stat["singleton"] += (len(candidates) == 1) * weight


def overlapping_pairs(placements, features, requested, index):
    """Count physically overlapping unequal-source pairs before source withholding."""
    excluded = {request.spec: {} for request in requested}
    for request in requested:
        excluded[request.spec][request.withheld] = Counter()
    totals = defaultdict(Counter)
    entries = [(p, *features[p.text]) for p in placements]

    for i, (first, fkeys, fspecs) in enumerate(entries):
        j = i + 1
        while j < len(entries) and first.overlaps(entries[j][0]):
            second, skeys, sspecs = entries[j]
            j += 1
            if first.text == second.text:
                # Already charged to the same-normalized-string diagonal.
                continue
            for left_text, left_keys, left_specs, right_text, right_keys, right_specs in (
                (first.text, fkeys, fspecs, second.text, skeys, sspecs),
                (second.text, skeys, sspecs, first.text, fkeys, fspecs),
            ):
                for mode in range(2):
                    spec = mode, left_specs[mode][0], right_specs[mode][1]
                    withheld_stats = excluded.get(spec)
                    if withheld_stats is None:
                        continue
                    candidates = index.joint.get((left_keys[0], right_keys[1]), ())
                    include(totals[spec], candidates, 1)
                    for text in (left_text, right_text):
                        if text in withheld_stats:
                            include(withheld_stats[text], candidates, 1)
    return totals, excluded


class MatchedCounts:
    """Use marginal placement multiplicities and subtract two disjoint exclusions."""

    def __init__(self, placements, index, features, requested):
        self.index = index
        self.features = features
        self.mass = Counter(p.text for p in placements)
        self.pools = tuple((defaultdict(Counter), defaultdict(Counter)) for _ in range(2))
        for text, count in self.mass.items():
            _, specs = features[text]
            for mode, pair in enumerate(specs):
                for side, spec in enumerate(pair):
                    self.pools[mode][side][spec][text] = count
        self.overlaps, self.removed = overlapping_pairs(placements, features, requested, index)

    def count(self, request):
        mode, left_spec, right_spec = request.spec
        sides = tuple(pool[spec] for pool, spec in zip(self.pools[mode], (left_spec, right_spec)))
        counts = tuple(
            Counter({text: n for text, n in by_text.items() if text != request.withheld})
            for by_text in sides
        )
        key_counts = Counter(), Counter()
        for side, (texts, by_key) in enumerate(zip(counts, key_counts)):
            for text, count in texts.items():
                by_key[self.features[text][0][side]] += count
        left_total, right_total = map(lambda pool: sum(pool.values()), counts)
        grouped = Counter({"denominator": left_total * right_total, "nonempty": 0, "singleton": 0})
        for (left, right), support in self.index.joint.items():
            weight = key_counts[0][left] * key_counts[1][right]
            grouped["nonempty"] += weight
            grouped["singleton"] += (len(support) == 1) * weight

        common_weights = []
        diagonal = Counter()
        for text in counts[0].keys() & counts[1].keys():
            n = counts[0][text]
            assert n == counts[1][text]
            common_weights.append(n)
            include(diagonal, self.index.joint[self.features[text][0]], n * n)
        overlap = self.overlaps[request.spec] - self.removed[request.spec][request.withheld]

        after_diagonal = grouped["denominator"] - diagonal["denominator"]
        common = sum(common_weights)
        replay = ((left_total - common) * right_total + common * (right_total - common)
                  + round(ordered_crosses(common_weights)))
        assert replay == after_diagonal
        outcome = {k: grouped[k] - diagonal[k] - overlap[k] for k in grouped}
        assert 0 <= outcome["singleton"] <= outcome["nonempty"] <= outcome["denominator"]
        return {**outcome, "excluded_same_source": diagonal["denominator"],
                "excluded_physical_overlap": overlap["denominator"]}


def actual_subsample(placements, features, request, rng):
    candidates = [
        [i for i, p in enumerate(placements)
         if features[p.text][1][request.mode][side] == spec]
        for side, spec in enumerate((request.left, request.right))
    ]
    sites = set()
    for pool in candidates:
        selected = rng.sample(pool, min(32, len(pool)))
        sites.update(selected)
        for i in selected[:8]:
            sites.update(range(max(0, i - 3), min(i + 4, len(placements))))
    return [placements[i] for i in sorted(sites)]


def audit_matched(placements, index, features, requests, seed):
    """Check all arithmetic on small actual pools with direct Cartesian enumeration."""
    rng = random.Random(seed)
    alternate = Counter()
    packed = {}
    for text in index.strings:
        types = direct_types(text)
        packed[text] = tuple(pair_bits(types[span]) for span in WINDOWS)
        alternate[packed[text]] += 1
    audits = []
    for request in requests[:12]:
        tiny = actual_subsample(placements, features, request, rng)
        outcome = MatchedCounts(tiny, index, features, [request]).count(request)
        direct = Counter()
        sides = [
            [p for p in tiny if p.text != request.withheld
             and features[p.text][1][request.mode][side] == spec]
            for side, spec in enumerate((request.left, request.right))
        ]
        for a in sides[0]:
            for b in sides[1]:
                if a.text == b.text:
                    direct["excluded_same_source"] += 1
                elif a.overlaps(b):
                    direct["excluded_physical_overlap"] += 1
                else:
                    direct["denominator"] += 1
                    hits = alternate[packed[a.text][0], packed[b.text][1]]
                    direct["nonempty"] += hits > 0
                    direct["singleton"] += hits == 1
        assert all(value == direct[key] for key, value in outcome.items())
        audits.append(dict(direct))
    return audits


def audit_finite_matched():
    """Hand-built tiny menus exercise overlap, normalized repeats and valid matches."""
    from model import Index, Placement
    from exact_tags import describe

    sources = (
        "ABCDEFGHIJKLMNOPQRSTUVWXYZABCCDE",
        "ABCDEFGHIJKLMNOPQRSTUVWXYZABCCDF",
        "ABCDEFGHIJKLMNOPQRSTUVWXYZABCCDG",
        "BCDEFGHIJKLMNOPQRSTUVWXYZABCDFFE",
        "CDEFGHIJKLMNOPQRSTUVWXYZABCDEFHH",
    )
    assert all(len(s) == 32 for s in sources)
    rows = [Placement(1, i + 1, 0, offset, sources[source])
            for i, (offset, source) in enumerate(
                ((0, 0), (12, 1), (20, 2), (25, 1), (58, 0), (64, 3), (83, 4), (120, 2))
            )]
    index = Index(rows)
    descriptions = tuple({key: describe(key) for key in side} for side in index.by_side)
    data = describe_sources(index, descriptions)
    requests = build_requests(sources, data)
    checks = audit_matched(rows, index, data, requests, 992199)
    assert any(row["excluded_physical_overlap"] for row in checks)
    assert any(row["excluded_same_source"] for row in checks)
    assert any(row["nonempty"] for row in checks)
    return len(checks)
