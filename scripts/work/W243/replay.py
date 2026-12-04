"""Independent lookup, inverse-join and integer-coordinate checks for W243."""

from collections import defaultdict
from itertools import combinations

from screen import Repair

ALPHABET = "01234"
TRANSLATION = {
    order: str.maketrans(ALPHABET, order)
    for shift in range(5)
    for order in (ALPHABET[shift:] + ALPHABET[:shift],)
}
RESET = (ALPHABET, ALPHABET)


def rotate(order):
    return order[1:] + order[0]


def update_lookup(order, labeling, raw, step, arm):
    if arm == "pinned" and step == "0":
        order = rotate(order)
        return order, labeling.translate(TRANSLATION[order])
    if arm == "raw_center" and raw == "0":
        return order, rotate(labeling)
    return order, labeling


def lookup_timeline(tape, arm, entry=RESET):
    order, labeling = entry
    states = [(order, labeling)]
    steps = []
    for raw in tape:
        step = labeling[ALPHABET.index(raw)]
        steps.append(step)
        order, labeling = update_lookup(order, labeling, raw, step, arm)
        states.append((order, labeling))
    return "".join(steps), states


def inverse(steps, entry, arm):
    order, labeling = entry
    pupils = []
    for step in steps:
        raw = ALPHABET[labeling.index(step)]
        pupils.append(raw)
        order, labeling = update_lookup(order, labeling, raw, step, arm)
    return "".join(pupils)


def literal_rewrite(tape, arm):
    """Rewrite the remaining pupil string directly when a trigger fires."""
    order = ALPHABET
    working = tape
    emitted = []
    for index, raw in enumerate(tape):
        step = working[index]
        emitted.append(step)
        trigger = step == "0" if arm == "pinned" else arm == "raw_center" and raw == "0"
        if trigger:
            if arm == "pinned":
                order = rotate(order)
                mapping = TRANSLATION[order]
            else:
                mapping = TRANSLATION["12340"]
            working = working[:index + 1] + working[index + 1:].translate(mapping)
    return "".join(emitted)


def coordinates(steps):
    points = [0j]
    point = 0j
    moves = {"0": 0j, "1": 1j, "2": 1, "3": -1j, "4": -1}
    for step in steps:
        point += moves[step]
        points.append(point)
    return points


def coordinate_pair(value):
    return [int(value.real), int(value.imag)]


def verify_repair(tapes, width, arm, hit):
    source = tapes[hit.edited_panel]
    target = tapes[hit.target_panel]
    index = hit.edited_start + hit.position
    replacement = str(hit.replacement)
    assert source[index] != replacement
    edited = source[:index] + replacement + source[index + 1:]
    original_trace = literal_rewrite(source, arm)
    edited_trace = literal_rewrite(edited, arm)
    target_trace = literal_rewrite(target, arm)
    assert edited_trace[:index] == original_trace[:index]
    left = slice(hit.edited_start, hit.edited_start + width)
    right = slice(hit.target_start, hit.target_start + width)
    assert edited_trace[left] == target_trace[right] == hit.steps
    assert original_trace[left] != hit.steps
    left_points = coordinates(edited_trace)[hit.edited_start:hit.edited_start + width + 1]
    right_points = coordinates(target_trace)[hit.target_start:hit.target_start + width + 1]
    translations = {x - y for x, y in zip(left_points, right_points)}
    assert len(translations) == 1
    assert left_points[0] != left_points[-1]
    return {
        "original_raw": source[left],
        "repaired_raw": edited[left],
        "target_raw": target[right],
        "original_steps": original_trace[left],
        "repaired_steps": hit.steps,
        "edit_raw_offset": index,
        "edited_start_xy": coordinate_pair(left_points[0]),
        "target_start_xy": coordinate_pair(right_points[0]),
        "translation_edited_minus_target": coordinate_pair(translations.pop()),
        "displacement": coordinate_pair(left_points[-1] - left_points[0]),
        "changed_emitted_steps": sum(a != b for a, b in zip(original_trace[left], hit.steps)),
        "changed_steps_after_edit": sum(a != b for a, b in
                                       zip(original_trace[index + 1:left.stop],
                                           edited_trace[index + 1:left.stop])),
    }


def scan(tapes, starts, width, arm):
    """Decode each target contour at each entry, then find raw Hamming-one neighbors."""
    split = width // 2
    entries = defaultdict(lambda: (defaultdict(list), defaultdict(list)))
    targets = defaultdict(list)
    traces = []
    for panel, (tape, positions) in enumerate(zip(tapes, starts)):
        trace, states = lookup_timeline(tape, arm)
        traces.append(trace)
        for start in positions:
            raw = tape[start:start + width]
            steps = trace[start:start + width]
            window = (panel, start, raw, steps)
            first, second = entries[states[start]]
            first[raw[:split]].append(window)
            second[raw[split:]].append(window)
            if steps.count("1") != steps.count("3") or steps.count("2") != steps.count("4"):
                targets[steps].append((panel, start))

    exact = sorted((lp, ls, rp, rs, steps)
                   for steps, hits in targets.items()
                   for (lp, ls), (rp, rs) in combinations(hits, 2)
                   if lp != rp)
    repairs = []
    for steps, hits in targets.items():
        for entry, (first, second) in entries.items():
            implied = inverse(steps, entry, arm)
            # One change leaves one of the two halves intact.
            candidates = (
                (first.get(implied[:split], ()), range(split, width)),
                (second.get(implied[split:], ()), range(split)),
            )
            for windows, indices in candidates:
                for panel, start, raw, original in windows:
                    if original == steps:
                        continue
                    differences = [i for i in indices if raw[i] != implied[i]]
                    if len(differences) == 1:
                        index = differences[0]
                        for target_panel, target_start in hits:
                            if target_panel != panel:
                                repairs.append(Repair(panel, start, target_panel, target_start,
                                                      index, int(implied[index]), steps))
    return sorted(repairs), exact, traces
