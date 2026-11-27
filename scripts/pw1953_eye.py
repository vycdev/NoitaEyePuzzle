"""The frozen Noita Eye statistic and geometry-constrained control arms."""
from collections import Counter
from dataclasses import asdict
from fractions import Fraction
from itertools import combinations
from random import Random
from unittest.mock import patch

from cz1759_model import prefix_lengths, signature_hits
from pe1952_detector import MAX_OFFSET, detect
from pw1953_practice import CARDS, G, LAWS, OUT, checkpoint, tick
from pw1953_test import COUNTS, band, test


def wrong_offsets(cipher, windows):
    """Try each common nonzero shift of the right flanks within the frozen offset limit."""
    anchors = set(windows)
    counts = {}
    for shift in range(-2 * MAX_OFFSET, 2 * MAX_OFFSET + 1):
        if not shift:
            continue
        # An attempted shifted flank must itself satisfy all original detector guards.
        shifted = {(i, s, j, t + shift, w) for i, s, j, t, w in windows
                   if abs(t + shift - s) <= MAX_OFFSET}
        admitted = sorted(shifted & anchors)
        with patch("pe1952_detector.signature_hits", lambda _: admitted):
            _, links = detect(cipher)
        counts[str(shift)] = dict(attempted_anchors=len(shifted), admitted_anchors=len(admitted),
                                  links=len(links), short_links=sum(link.gap <= G for link in links))
    return counts


def protected_blocks(cipher, windows):
    intervals = [[] for _ in cipher]
    for i, s, j, t, span in windows:
        intervals[i].append((s, s + span))
        intervals[j].append((t, t + span))
    blocks = []
    for spans in intervals:
        merged = []
        for s, t in sorted(spans):
            if merged and s < merged[-1][1]:
                merged[-1] = (merged[-1][0], max(t, merged[-1][1]))
            else:
                merged.append((s, t))
        blocks.append(merged)
    return blocks


def shuffled(cipher, cuts, blocks, rng):
    """Shuffle post-fork glyphs and preserve equalities within every anchored window."""
    output = []
    for text, cut, spans in zip(cipher, cuts, blocks, strict=True):
        row = text.copy()
        protected = set(range(cut))
        for s, t in spans:
            fixed = set(text[s:min(t, cut)])
            moving = [g for g in range(CARDS) if g not in fixed]
            image = moving.copy()
            rng.shuffle(image)
            transfer = dict(zip(moving, image, strict=True))
            row[s:t] = [transfer.get(g, g) for g in text[s:t]]
            protected.update(range(s, t))
        outside = [k for k in range(cut, len(text)) if k not in protected]
        other = [text[k] for k in outside]
        rng.shuffle(other)
        for k, g in zip(outside, other, strict=True):
            row[k] = g
        output.append(row)
    return output


def keeper_nulls(cipher, windows, random_seed, target=100, cap=10000):
    cuts = [0] * len(cipher)
    openings = prefix_lengths(cipher)
    for i, j, depth in openings:
        cuts[i] = max(cuts[i], depth + 1)
        cuts[j] = max(cuts[j], depth + 1)
    blocks = protected_blocks(cipher, windows)
    rng = Random(random_seed)
    receipt = []
    for attempt in range(1, cap + 1):
        tick()
        panel = shuffled(cipher, cuts, blocks, rng)
        assert prefix_lengths(panel) == openings
        detected = signature_hits(panel)
        if detected != windows:
            continue
        with patch("pe1952_detector.signature_hits", lambda _: detected):
            _, links = detect(panel)
        eligible = [link for link in links if link.gap <= G]
        receipt.append(dict(attempt=attempt, links=len(links), short_links=len(eligible),
                            shared=sum(len(x.shared) for x in eligible),
                            survivors=sum(len(x.survivors) for x in eligible)))
        if len(receipt) == target:
            break
    return dict(attempts=attempt, exact_geometry_panels=len(receipt),
                panels=receipt, links=sum(r["links"] for r in receipt),
                short_links=sum(r["short_links"] for r in receipt))


def score(cipher, calibration, pilot, null_seed):
    windows = signature_hits(cipher)
    assert len(windows) == 18
    with patch("pe1952_detector.signature_hits", lambda _: windows):
        detector_windows, links = detect(cipher)
    eligible = [link for link in links if link.gap <= G]
    s, m = sum(len(x.survivors) for x in eligible), sum(len(x.shared) for x in eligible)
    n = len(eligible)
    result = dict(windows=windows, detector_windows=detector_windows,
                  all_links=[dict(asdict(link), gap=link.gap,
                                                   short=link.gap <= G) for link in links],
                  n=n, survivors=s, shared=m, band=band(m),
                  value=str(Fraction(s, m)) if m else None, label="EXPLORATORY",
                  eye_input_reads=1)
    if n not in COUNTS or not m:
        return dict(**result, status="OUTSIDE_PREDICTIVE_DOMAIN")
    value = Fraction(s, m)
    cell = {law: calibration[law][str(n)][str(band(m))] for law in LAWS}
    decisions = {law: test(value, point) for law, point in cell.items()}
    powered = {b for _, b in pilot["powered_pairs"]}
    masses = {law: point.get("mass", {}).get(str(value), 0) if point["interval"] is not None
              else None for law, point in cell.items()}
    ratios = {}
    for a, b in combinations(LAWS, 2):
        x, y = masses[a], masses[b]
        if x is None or y is None or not (x or y):
            ratio = None
        else:
            ratio = x / y if y else "infinite_empirical"
        ratios[f"{a}/{b}"] = ratio
    offsets = wrong_offsets(cipher, detector_windows)
    keepers = keeper_nulls(cipher, windows, null_seed)
    return dict(**result, status="MEASURED", predictive={law: cell[law]["interval"] for law in LAWS},
                interval_excluded=[law for law in LAWS if decisions[law] is True],
                powered_excluded=[law for law in LAWS if law in powered and decisions[law] is True],
                unpowered=[law for law in LAWS if law not in powered],
                practice_cell_matched=n == 7 and 20 <= m <= 30,
                empirical_value_masses=masses, likelihood_ratios=ratios,
                wrong_offset_counts=offsets, kept_window_shuffle=keepers)


def read_once(test_tables, pilot, seed):
    from se1944_run import eye_bytes
    from se1944_runtime import EYE_PATH

    assert not (OUT / "EYE_ACCESS.json").exists()
    checkpoint("EYE_ACCESS", status="ONE_FROZEN_READ", path=str(EYE_PATH.relative_to(OUT.parents[1])))
    return score(eye_bytes(EYE_PATH.read_bytes()), test_tables, pilot, seed)
