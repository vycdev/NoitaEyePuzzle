"""Transfer a common modular rotation between disjoint groups of bodies."""

from collections import Counter
from fractions import Fraction
from math import lcm


def half_pairs(packet, half, labels):
    histograms = [Counter() for _ in range(2 * half)]
    for body in packet:
        for position, label in enumerate(body):
            if label is not None:
                histograms[position % (2 * half)][label] += 1
    result = {}
    for phase in range(half):
        left, right = histograms[phase], histograms[phase + half]
        exposure = sum(left.values()) * sum(right.values())
        if exposure:
            counts = [0] * labels
            for first, a in left.items():
                for second, b in right.items():
                    counts[(second - first) % labels] += a * b
            result[phase] = counts, exposure
    return result


def transfer_score(packet, half=17, labels=83, split=6, phase_budget=4):
    train = half_pairs(packet[:split], half, labels)
    held = half_pairs(packet[split:], half, labels)
    eligible = train.keys() & held.keys()
    if not eligible:
        return None, None, ()

    # One denominator lets the training menu use exact integer comparisons.
    denominator = lcm(*(train[phase][1] for phase in eligible))
    training_gains = {}
    for phase in eligible:
        counts, exposure = train[phase]
        training_gains[phase] = [(n - counts[0]) * (denominator // exposure) for n in counts]

    best_gain, best_rotation, selected = -1, None, ()
    for offset in range(1, labels):
        gains = sorted(
            (-values[offset], phase)
            for phase, values in training_gains.items() if values[offset] > 0
        )[:phase_budget]
        total = -sum(negative for negative, _ in gains)
        if total > best_gain:
            best_gain, best_rotation = total, offset
            selected = tuple(phase for _, phase in gains)

    score = Fraction()
    for phase in selected:
        counts, exposure = held[phase]
        score += Fraction(counts[best_rotation] - counts[0], exposure)
    return score / phase_budget, best_rotation, selected
