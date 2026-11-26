"""The eleven frozen ciphertext-only statistic families and joint rank test."""

from collections import Counter
from csv import DictReader
from functools import cache
from math import isclose

from pf1835_runtime import ROOT, read
from pf1835_decks import frame

import numpy as np

from as1834_model import measure as growth_curves
from as1834_estimator import POOLED_DEPTHS, DEPTHS
from cz1759_model import prefix_lengths
from do1782_stats import audit as audit_fork_offsets, counts as fork_offset_counts
from el1774_model import N, measure as original_measure
from gl1799_profile import by_residue, count_profile
from pg1781_stats import mask_frame
from rn1770_audit import domain_oracle, trie_hits

FAMILIES = ("doubles", "flatness", "empty18", "return_profile", "postdiv",
            "fork_offset1", "lag82_84", "cross_offset1", "raw_g234",
            "pooled_growth", "local_distinct")
HORIZONS = (8, 16, 32)
ALPHA = 0.05
REPLAY_INPUTS = {
    "eyelike": "results/eyelike_1774_20261125/STAGE0.json",
    "flatness": "results/easyplant360_1561_20261121/PERCENTILES.csv",
    "domains": "results/resetname_1770_20261125/STAGE3.json",
    "postdiv": "results/postdiv_1272_20261110/EYE.json",
    "return_events": "results/retcopy_1263_20261110/EYE_EVENTS.json",
    "return_anatomy": "results/retcopy_1263_20261110/EYE_ANATOMY.json",
    "profile": "results/gaplayout_1799_20261126/EYE_PROFILE.json",
    "dispersion": "results/gaplayout_1799_20261126/B4.json",
    "joint_rule": "results/jointrule_1807_20261126/STAGE3.json",
    "no_offset_count": "results/divoff_1782_20261125/STAGE3.json",
    "no_growth_count": "results/alphasize_1834_20261126/STAGE3.json",
}
COMPONENTS = (
    ("doubles",), ("flatness",), ("empty domains",),
    ("total", "dispersion", *(f"residue {r}" for r in range(N)),
     *(f"exact gap {g}" for g in range(2, 13))),
    ("five-node H8", "five-node H16", "five-node H32", "five-node full",
     "all-pair H8", "all-pair H16", "all-pair H32", "all-pair full", "H16 without E1/W1"),
    ("masked H6 ±1", "masked H6 same clock"),
    ("lag 82", "lag 84"), ("full postfork ±1",), ("G2", "G3", "G4"),
    tuple(f"clock {d}" for d in POOLED_DEPTHS),
    tuple(f"{moment} at clock {d}" for moment in ("mean", "SD") for d in DEPTHS),
)


@cache
def geometry():
    lengths = tuple(frame()["lengths"])
    pairs = tuple(tuple(pair) for pair in frame()["opening_pairs"])
    heads = np.zeros((len(lengths), max(lengths)), dtype=int)
    forks = {(i, j): depth for i, j, depth in pairs}
    for j, length in enumerate(lengths):
        for clock in range(length):
            heads[j, clock] = next((i for i in range(j) if forks[i, j] > clock), j)
    cross = set()
    for i, j, fork in pairs:
        for delta in (-1, 1):
            for a in range(max(0, -delta), min(lengths[i], lengths[j] - delta)):
                b = a + delta
                if max(a, b) >= fork:
                    cross.add(tuple(sorted(((a, int(heads[i, a])), (b, int(heads[j, b]))))))
    (left_clock, left), (right_clock, right) = np.asarray(sorted(cross)).transpose(1, 2, 0)
    mask = mask_frame(dict(frame(), opening_pairs=[]))[1]
    return lengths, pairs, mask, (left, left_clock, right, right_clock)


def postdiv(masks, pairs):
    """The first pair at each of the five published opening-tree nodes."""
    first = {}
    for k, (_, _, depth) in enumerate(pairs):
        first.setdefault(depth, k)
    chosen = list(first.values())
    assert len(chosen) == 5 and 0 in chosen and pairs[0] == (0, 1, 24)
    return [sum(sum(masks[k][:h]) for k in members)
            for members in (chosen, range(len(pairs))) for h in (*HORIZONS, None)] + [
                sum(sum(masks[k][:16]) for k in chosen if k != 0)
            ]


def profile_components(equal, possible, equal_by_gap):
    total = equal.sum()
    expected = possible * (total / possible.sum())
    spread = ((equal - expected) ** 2 / expected).sum() if total else 0.0
    return [total, spread, *equal.tolist(), *equal_by_gap[2:13].tolist()]


def short_returns(counts):
    return [int(counts[g]) for g in (2, 3, 4)]


def measure(cipher, verify=False):
    lengths, pairs, copy_mask, cross = geometry()
    assert tuple(map(len, cipher)) == lengths and tuple(prefix_lengths(cipher)) == pairs
    stats, nodes = original_measure(cipher, check_domains=verify)
    assert nodes == 69
    profile = count_profile(cipher, N)
    array = np.full((len(lengths), max(lengths)), -1, dtype=np.int16)
    for index, row in enumerate(cipher):
        array[index, :len(row)] = row
    a, ac, b, bc = cross
    cross_count = int(np.count_nonzero(array[a, ac] == array[b, bc]))
    masks = [[int(x == y) for x, y in zip(cipher[i][fork:], cipher[j][fork:])]
             for i, j, fork in pairs]
    post = postdiv(masks, pairs)
    offset = fork_offset_counts(cipher, pairs, copy_mask, horizons=(6,), offsets=(-1, 0, 1))
    assert offset[6, -1][1] + offset[6, 1][1] == 494
    raw = Counter({g: sum(int(np.count_nonzero(array[i, :length-g] == array[i, g:length]))
                          for i, length in enumerate(lengths)) for g in (2, 3, 4)})
    grow = growth_curves(cipher)
    local = np.asarray([[curve[d-1] for d in DEPTHS] for curve in grow["local"]])
    gap_near_cycle = profile["equal_by_gap"][[82, 84]].tolist()
    if verify:
        audit_fork_offsets(cipher, pairs, copy_mask, offset)
        node_pairs = set()
        for i, j, fork in pairs:
            for a in range(len(cipher[i])):
                for b in (a - 1, a + 1):
                    if 0 <= b < len(cipher[j]) and max(a, b) >= fork:
                        endpoints = (tuple(cipher[i][:a+1]), tuple(cipher[j][:b+1]))
                        node_pairs.add(tuple(sorted(endpoints, key=len)))
        assert len(node_pairs) == len(cross[0])
        assert sum(left[-1] == right[-1] for left, right in node_pairs) == cross_count
        assert stats["empty_domains"] == sum(not d for d in domain_oracle(trie_hits(cipher, 18), 18, "strict"))
        independent = Counter()
        for row, cut in zip(cipher, profile["cuts"], strict=True):
            for b, glyph in enumerate(row):
                if b >= cut:
                    independent.update(b - a for a in range(b) if row[a] == glyph)
        assert [independent[g] for g in range(max(lengths))] == profile["equal_by_gap"].tolist()
    return [[stats["doubles"]], [stats["flatness"]], [stats["empty_domains"]],
            profile_components(profile["equal"], profile["possible"], profile["equal_by_gap"]),
            post, [offset[6, -1][0] + offset[6, 1][0], offset[6, 0][0]],
            gap_near_cycle, [cross_count], short_returns(raw),
            [grow["pooled"][d-1] for d in POOLED_DEPTHS],
            [*local.mean(axis=0), *local.std(axis=0)]]


def verify_archive():
    """Replay compact equality and histogram receipts without loading the Eye bodies."""
    archived = read(REPLAY_INPUTS["eyelike"])
    basic = archived["eye"]
    assert basic == dict(doubles=0, flatness=0.9981541438144013, empty_domains=9)
    with (ROOT / REPLAY_INPUTS["flatness"]).open(newline="") as stream:
        assert {float(row["eye_value"]) for row in DictReader(stream)
                if row["feature"] == "glyph_flatness"} == {basic["flatness"]}
    domain = read(REPLAY_INPUTS["domains"])["counts"]
    assert domain["empty"] == basic["empty_domains"] and domain["window"] == 18
    pairs = geometry()[1]
    historical = read(REPLAY_INPUTS["postdiv"])
    for (left, right, depth), record in zip(pairs, historical["pairs"], strict=True):
        assert record["L"] == depth and (record["i"], record["j"]) == (left, right)
    post = postdiv([record["curve"] for record in historical["pairs"]], pairs)
    assert post == [6, 12, 23, 28, 13, 29, 64, 98, 4]
    events = read(REPLAY_INPUTS["return_events"])["events"]
    raw = short_returns(Counter(event["gap"] for event in events))
    assert raw == read(REPLAY_INPUTS["return_anatomy"])["counts"]["raw"] == [5, 9, 26]
    profile = read(REPLAY_INPUTS["profile"])
    equal, possible = (np.asarray(profile[key]) for key in ("equal_by_gap", "possible_by_gap"))
    e, p = by_residue(equal, N), by_residue(possible, N)
    assert e.tolist() == profile["equal"] and p.tolist() == profile["possible"]
    features = profile_components(e, p, equal)
    assert (features[0], p.sum(), *equal[[2, 3, 4]]) == (678, 57686, 5, 9, 24)
    assert isclose(features[1], 115.49128021160391, abs_tol=1e-12)
    dispersion_receipt = read(REPLAY_INPUTS["dispersion"])
    assert all(isclose(features[1], row["dispersion"]["eye"], abs_tol=1e-12)
               for row in dispersion_receipt["cells"])
    assert read(REPLAY_INPUTS["no_offset_count"])["primary"] is None
    assert read(REPLAY_INPUTS["no_growth_count"])["raw_eye_reads"] == 0
    roots = read(REPLAY_INPUTS["joint_rule"])["rows"]
    lag = roots["advance/A"]["core"]
    cross = roots["advance/B"]["core"]
    assert lag["clock_difference_mod_n"] == 82 and equal[82] >= 1
    assert cross["clock_difference_mod_n"] in (1, 82)
    return dict(basic=basic, adjacent_opportunities=archived["adjacent_pairs"], postdiv=post,
                raw_g234=raw, dedup_g234=equal[[2, 3, 4]].tolist(), return_total=int(e.sum()),
                return_opportunities=int(p.sum()), return_dispersion=float(features[1]),
                return_residues=e.tolist(), lags_82_84=equal[[82, 84]].tolist(),
                historical_cross_offset_lower_bound=1,
                unavailable=["masked fork offsets", "complete cross-offset count",
                             "pooled growth", "local distinct curves"])


class Reference:
    """Max of absolute component z scores with independent rank calibration."""

    def __init__(self, training, calibration):
        self.centers, self.scales, self.columns = [], [], []
        for k, name in enumerate(FAMILIES):
            fit = np.asarray([row[k] for row in training], dtype=float)
            self.columns.append(np.asarray([row[k] for row in calibration], dtype=float))
            self.centers.append(fit.mean(axis=0))
            floor = 1e-9 if name == "flatness" else (
                0.1 if name in ("return_profile", "local_distinct") else 1.0)
            # Count coordinates use a unit floor even within a vector.
            minimum = ([1.0, 0.1] + [1.0] * (fit.shape[1] - 2)
                       if name == "return_profile" else floor)
            self.scales.append(np.maximum(fit.std(axis=0), minimum))
        self.cal_scores = np.column_stack([
            np.max(np.abs((column - center) / scale), axis=1)
            for column, center, scale in zip(self.columns, self.centers, self.scales, strict=True)
        ])
        self.max_t = self.cal_scores.max(axis=1)

    @staticmethod
    def midrank(column, value):
        return float(100 * (np.count_nonzero(column < value)
                            + 0.5 * np.count_nonzero(column == value)) / len(column))

    def corrected(self, score):
        return (1 + int(np.count_nonzero(self.max_t >= score))) / (1 + len(self.max_t))

    def compare(self, features, detail=False):
        families = {}
        largest = 0.0
        for k, (name, values) in enumerate(zip(FAMILIES, features, strict=True)):
            z = (values - self.centers[k]) / self.scales[k]
            index = int(np.argmax(np.abs(z)))
            t = float(abs(z[index]))
            largest = max(largest, t)
            p = self.corrected(t)
            entry = dict(p_corrected=p, flag=p <= ALPHA)
            if detail:
                columns = self.columns[k]
                entry.update(departure_pct=self.midrank(self.cal_scores[:, k], t),
                             largest_component=COMPONENTS[k][index],
                             direction="high" if z[index] > 0 else "low" if z[index] < 0 else "equal",
                             value=float(values[index]), median=float(np.median(columns[:, index])),
                             percentiles={key: self.midrank(col, obs) for key, col, obs in
                                          zip(COMPONENTS[k], columns.T, values, strict=True)})
            families[name] = entry
        return dict(p_joint=self.corrected(largest), flagged=self.corrected(largest) <= ALPHA,
                    families=families)
