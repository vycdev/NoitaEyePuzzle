"""Position-only sets and frozen scoring rules for the Noita fork follow-up."""

from itertools import product
from math import exp, log
from bisect import bisect_right

import numpy as np

from fd1847_setup import LANGS, LAWS
from fd1848_stat import ClusterDesign
from fd1850_setup import ALPHA, SELECTED

BANDS = ((1, 8), (9, 16), (17, 24), (25, 48))
COUNT_CUTS = ((2, 4, 6, 10, 16),) * 3 + ((5, 8, 11, 15, 20),)
PANEL = {law: 20 if law == "C0nd" else 10 for law in LAWS}
NARROW = ("L1249", "W4")
TIE_LAWS = (*NARROW, "C0nd")


def endpoints(edges):
    return {(message, p) for a, b, p, _ in edges for message in (a, b)}


def matched(edges, packet):
    return [(a, b, p, fork) for a, b, p, fork in edges if packet[a][p] == packet[b][p]]


def band_edges(edges, band):
    lo, hi = band
    return [row for row in edges if lo <= row[2] - row[3] <= hi]


def position_sets(geometry, archived):
    frame = geometry["frame"]
    masks = list(map(set, geometry["masks"]))
    lengths = frame["lengths"]
    # The archived body lengths already exclude the single leading frame glyph.
    all_edges = [(a, b, p, fork) for a, b, fork in frame["opening_pairs"]
                 for p in range(fork + 1, min(fork + BANDS[-1][1] + 1, lengths[a], lengths[b]))]
    eligible = [edge for edge in all_edges for a, b, p, _ in (edge,) if p not in masks[a] | masks[b]]
    old_cells = endpoints(archived.edges)
    assert set(band_edges(eligible, (1, 24))) == set(archived.edges)
    late = band_edges(eligible, BANDS[-1])
    untouched = [edge for edge in late if endpoints([edge]).isdisjoint(old_cells)]
    assert len(untouched) >= 150, "Full late interval has under 150, so trimming clocks cannot reach 150."
    return dict(A=untouched, B=[band_edges(eligible, b) for b in BANDS],
                ties=[band_edges(all_edges, b) for b in BANDS],
                old_cells=sorted(old_cells), counts=dict(
                    old_comparisons=len(archived.edges), old_possible_endpoints=len(old_cells),
                    A=len(untouched), A_possible_endpoints=len(endpoints(untouched)),
                    A_overlap_comparisons_removed=len(late) - len(untouched),
                    B=[len(band_edges(eligible, b)) for b in BANDS],
                    ties=[len(band_edges(all_edges, b)) for b in BANDS]))


class LateDesign(ClusterDesign):
    """Use the archived permutations on a new, explicitly listed set of edges."""

    def __init__(self, archived, edges):
        self.n = archived.n
        self.body_start = archived.body_start
        self.edges = edges
        self.nodes = []
        for depth, children, reps, _, _, _, _, perms, rotations in archived.nodes:
            comparisons = [(a, b, p) for a, b, p, d in edges if d == depth]
            if not comparisons:
                continue
            a, b, p = np.array(comparisons).T
            index = {msg: child for child, group in enumerate(children) for msg in group}
            left_children = np.array([index[x] for x in a])
            right_children = np.array([index[x] for x in b])
            assert np.all(left_children != right_children)
            offsets = (self.body_start[a] + p, self.body_start[b] + p)
            self.nodes.append((depth, children, reps, comparisons, left_children, right_children,
                               offsets, perms, rotations))

    def result(self, packet):
        return self.evaluate(packet, (SELECTED,))[SELECTED]


def band_counts(packet, bands):
    return [len(matched(edges, packet)) for edges in bands]


def count_bins(counts):
    return [bisect_right(cuts, count) for cuts, count in zip(COUNT_CUTS, counts, strict=True)]


def distributions(rows):
    hist = {lang: {law: [[1] * (len(cuts) + 1) for cuts in COUNT_CUTS] for law in LAWS}
            for lang in LANGS}
    for row in rows:
        for band, value in zip(hist[row["lang"]][row["law"]], count_bins(row["B_counts"]), strict=True):
            band[value] += 1
    return hist


def likelihood(hist, counts):
    digits = count_bins(counts)
    probabilities = {
        lang: {law: sum(log(band[value] / sum(band))
                        for band, value in zip(bands, digits, strict=True))
               for law, bands in strata.items()}
        for lang, strata in hist.items()}
    probabilities["mix"] = {law: log(sum(exp(probabilities[lang][law]) for lang in LANGS) / len(LANGS))
                            for law in LAWS}
    return probabilities


def width_power(rows):
    confusion = {law: dict.fromkeys((*LAWS, "tie"), 0) for law in LAWS}
    per_language = {lang: {law: dict.fromkeys((*LAWS, "tie"), 0) for law in LAWS} for lang in LANGS}
    for lang, index in product(LANGS, range(PANEL["C0nd"])):
        held = [r for r in rows if (r["lang"], r["index"]) == (lang, index)]
        hist = distributions([r for r in rows if (r["lang"], r["index"]) != (lang, index)])
        for row in held:
            scores = likelihood(hist, row["B_counts"])["mix"]
            best = max(scores.values())
            first = [law for law, value in scores.items() if abs(value - best) <= 1e-12]
            winner = first[0] if len(first) == 1 else "tie"
            confusion[row["law"]][winner] += 1
            per_language[lang][row["law"]][winner] += 1
    hits = {law: confusion[law][law] / sum(confusion[law].values()) for law in LAWS}
    meets = [law for law in LAWS if hits[law] >= .4]
    return dict(confusion=confusion, by_language=per_language, correct_rate=hits,
                families_at_bar=meets, powered=len(meets) >= 2)


def agreement_power(rows):
    flags = {law: {lang: sum(r["A_score"]["tail"] <= ALPHA for r in rows
                            if (r["lang"], r["law"]) == (lang, law))
                   for lang in LANGS} for law in LAWS}
    free = flags["C0nd"]
    control_pass = all(n <= 1 for n in free.values())
    f = max(ALPHA, 1 / PANEL["C0nd"], *(k / PANEL["C0nd"] for k in free.values()))
    arms = []
    for law, lang in product(LAWS[:-1], LANGS):
        hits, n = flags[law][lang], PANEL[law]
        h = hits / n
        arms.append(dict(law=law, lang=lang, flags=hits, decks=n, h=h, f=f, passes=control_pass and h >= .5,
                         flag_ratio=h / f, miss_ratio=(1 - h) / (1 - f)))
    return dict(flags=flags, controls_pass=control_pass, f=f, arms=arms,
                powered=any(row["passes"] for row in arms), eye_read_eligible=False,
                scope_stop="Step 1272 already read agreement at clocks 25–48.")
