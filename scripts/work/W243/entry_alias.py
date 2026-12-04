"""Audit whether the unedited tape can match at another reachable walk entry."""

from itertools import permutations, product

import replay
import screen


def reachable(arm):
    states = {replay.RESET}
    frontier = [replay.RESET]
    while frontier:
        entry = frontier.pop()
        for raw in replay.ALPHABET:
            _, timeline = replay.lookup_timeline(raw, arm, entry)
            state = timeline[-1]
            if state not in states:
                states.add(state)
                frontier.append(state)
    return tuple(sorted(states))


STATES = {arm: reachable(arm) for arm in screen.ARMS}


def predicted_edit(raw, motif, actual, alternative, arm):
    """Return the forced edit site for a one-edit entry alias, if one exists."""
    if len(raw) < 2:
        raise ValueError("alias formulas require at least two pupils")
    q = int(actual[1][0])
    other_q = int(alternative[1][0])
    if arm == "raw_center":
        delta = (other_q - q) % 5
        if (delta, raw[0]) in ((1, "4"), (4, "0")):
            return 0
        return None

    if q != other_q:
        if motif[0] != "0" or "0" in motif[1:-1]:
            return None
        r = (int(actual[0][0]) + 1) % 5
        other_r = (int(alternative[0][0]) + 1) % 5
        if (q + r) % 5 == (other_q + other_r) % 5:
            return 0
    elif motif.find("0") == len(motif) - 2:
        return len(motif) - 1
    return None


def finite_checks():
    summary = {}
    for arm in screen.ARMS[1:]:
        assert len(STATES[arm]) == 5
        cases = aliases = first = last = 0
        for width in range(2, 7):
            for digits in product(replay.ALPHABET, repeat=width):
                raw = "".join(digits)
                traces = {entry: replay.lookup_timeline(raw, arm, entry)[0] for entry in STATES[arm]}
                for actual, alternative in permutations(STATES[arm], 2):
                    motif = traces[alternative]
                    implied = replay.inverse(motif, actual, arm)
                    differences = [i for i in range(width) if implied[i] != raw[i]]
                    prediction = predicted_edit(raw, motif, actual, alternative, arm)
                    expected = differences[0] if len(differences) == 1 else None
                    assert expected == prediction, (arm, raw, motif, actual, alternative)
                    cases += 1
                    if prediction is not None:
                        aliases += 1
                        first += prediction == 0
                        last += prediction == width - 1
        summary[arm] = {"cases": cases, "aliases": aliases, "first": first, "last": last}
    return summary


def partition(tapes, scored, width):
    """Preserve witness ordering while splitting out exact alternative entries."""
    alias_free = {}
    alternatives = {}
    for arm, (witnesses, exact, traces) in scored.items():
        survivors = []
        aliases = []
        entries = [replay.lookup_timeline(tape, arm)[1] for tape in tapes]
        for hit in witnesses:
            raw = tapes[hit.edited_panel][hit.edited_start:hit.edited_start + width]
            actual = entries[hit.edited_panel][hit.edited_start]
            viable = []
            for other in STATES[arm]:
                if other == actual:
                    continue
                same = replay.inverse(hit.steps, other, arm) == raw
                alternate_motif, _ = replay.lookup_timeline(raw, arm, other)
                predicted = (alternate_motif == hit.steps and
                             predicted_edit(raw, alternate_motif, actual, other, arm) == hit.position)
                assert same == predicted
                if same:
                    viable.append(other)
            if viable:
                aliases.append({"repair": hit, "actual": actual, "alternative_entries": viable})
            else:
                survivors.append(hit)
        alias_free[arm] = survivors, exact, traces
        alternatives[arm] = aliases
    return alias_free, alternatives
