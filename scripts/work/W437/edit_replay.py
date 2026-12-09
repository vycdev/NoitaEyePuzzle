"""Independent W437 edit certificate by template enumeration and rank masks."""

from __future__ import annotations

import hashlib
import json
from collections import Counter
from itertools import combinations, combinations_with_replacement, product
from time import perf_counter

from scripts.work.W437.replay import OUT, annotated, canonical, independent_carrier, independent_verse, load_json


def signature(value):
    return hashlib.sha256(canonical(value)).hexdigest()


def edited_patterns(text, edits, tagged):
    n = len(text)
    for insertion_count in range(edits + 1):
        altered_count = edits - insertion_count
        for changed in combinations(range(n), altered_count):
            for substitutions in product((False, True), repeat=altered_count):
                substitute = dict(zip(changed, substitutions))
                for gaps in combinations_with_replacement(range(n + 1), insertion_count):
                    emitted = []
                    gap = 0
                    for index, char in enumerate(text):
                        while gap < len(gaps) and gaps[gap] == index:
                            emitted.append(None)
                            gap += 1
                        if index not in substitute:
                            emitted.append(char)
                        elif substitute[index]:
                            emitted.append(None)
                    emitted.extend([None] * (len(gaps) - gap))
                    if not tagged:
                        yield tuple(emitted)
                        continue
                    parts = []
                    previous = ""
                    for char in emitted:
                        if char is None:
                            parts.append((None,))
                        elif previous is None:
                            parts.append(((char, 0), (char, 1)))
                        else:
                            parts.append(((char, int(char == previous)),))
                        previous = char
                    yield from product(*parts)


class RankMasks:
    """One bit per authorized start, grouped by length and pairwise rank equality."""

    def __init__(self, targets, width, *, fixed_end):
        self.widths = [0] * (width + 1)
        self.equal = [[0] * later for later in range(width)]
        self.count = len(targets)
        for index, ranks in enumerate(targets):
            bit = 1 << index
            width_range = (len(ranks),) if fixed_end else range(min(len(ranks), width) + 1)
            for k in width_range:
                if k <= width:
                    self.widths[k] |= bit
            occurrences = {}
            for j, rank in enumerate(ranks[:width]):
                earlier = occurrences.setdefault(rank, [])
                for i in earlier:
                    self.equal[j][i] |= bit
                earlier.append(j)

    def accept(self, template, alive):
        current = self.widths[len(template)] & alive
        if not current:
            return 0
        first = {}
        for index, token in enumerate(template):
            if token is None:
                continue
            representative = first.setdefault(token, index)
            if representative != index:
                current &= self.equal[index][representative]
                if not current:
                    return 0
        for i, j in combinations(first.values(), 2):
            current &= ~self.equal[j][i]
            if not current:
                return 0
        return current


def minima(text, targets, cap, tagged, *, fixed_end=False):
    carrier = RankMasks(targets, len(text) + cap, fixed_end=fixed_end)
    remaining = (1 << carrier.count) - 1
    found = [cap + 1] * carrier.count
    template_count = 0
    for budget in range(cap + 1):
        budget_hits = 0
        for template in edited_patterns(text, budget, tagged):
            template_count += 1
            budget_hits |= carrier.accept(template, remaining & ~budget_hits)
        remaining &= ~budget_hits
        while budget_hits:
            bit = budget_hits & -budget_hits
            found[bit.bit_length() - 1] = budget
            budget_hits ^= bit
    return found, template_count


def tiny_replay(receipt):
    words = ["".join(seq) for k in range(5) for seq in product(("A", "B"), repeat=k)]
    tapes = [seq for k in range(5) for seq in product((0, 1, 2), repeat=k)]
    outcomes = []
    for tagged, text in product((False, True), words):
        result, _ = minima(text, tapes, 2, tagged, fixed_end=True)
        outcomes.extend(result)
    assert len(outcomes) == receipt["tiny_cases"] and signature(outcomes) == receipt["tiny_sha256"]
    return len(outcomes)


def control_replay(controls, lines):
    for packet in controls:
        line = lines[packet["line_id"]]
        chars = list(line)
        for index, changed in reversed(list(zip(packet["positions"], packet["changed_letters"]))):
            assert 0 < index < len(line) - 1 and changed != line[index]
            if packet["action"] == "insert":
                chars.insert(index, changed)
            elif packet["action"] == "delete":
                del chars[index]
            else:
                chars[index] = changed
        altered = "".join(chars)
        assert altered == packet["realized"] and len(packet["positions"]) == packet["edits"]
        tagged = packet["mode"] == "repeat"
        actual = annotated(altered, tagged)
        chart = {tuple(token): rank for token, rank in packet["chart"]}
        inverse = {rank: token for token, rank in chart.items()}
        assert len(chart) == len(inverse) and all(0 <= rank < 83 for rank in inverse)
        assert tuple(inverse[rank] for rank in packet["wire"]) == actual
        assert [chart[token] for token in actual] == packet["wire"]
        found, _ = minima(line, [packet["wire"]], packet["edits"], tagged, fixed_end=True)
        assert found == [packet["minimum"]] and found[0] <= packet["edits"]
    return len(controls)


def main():
    began = perf_counter()
    primary = load_json(OUT / "EDIT_BOUND.json")
    _, words = independent_verse()
    lines = tuple("".join(line) for line in words)
    bodies, _, _ = independent_carrier()
    cases = tiny_replay(primary)
    controls = control_replay(primary["controls"], lines)
    eye_counts = {}
    total_templates = 0
    for mode, line_id in product(("literal", "repeat"), range(3)):
        text = lines[line_id]
        cap = primary["cap"]
        coordinates = []
        tapes = []
        for panel, body in bodies.items():
            for start in range(len(body) - max(0, len(text) - cap) + 1):
                coordinates.append((panel, start))
                tapes.append(body[start:start + len(text) + cap])
        found, templates = minima(text, tapes, cap, mode == "repeat")
        digest = signature([(*coord, needed) for coord, needed in zip(coordinates, found)])
        key = f"{mode}:{line_id}"
        assert digest == primary["eye"][key]["trace_sha256"]
        assert len(coordinates) == primary["eye"][key]["starts"]
        eye_counts[key] = {"starts": len(coordinates), "buckets": Counter(found), "templates": templates}
        total_templates += templates
    outcome = {"tiny_cases": cases, "control_roundtrips": controls, "eye": eye_counts,
               "templates": total_templates, "wall_seconds": perf_counter() - began}
    (OUT / "EDIT_REPLAY.json").write_bytes(canonical(outcome) + b"\n")
    print(json.dumps(outcome))


if __name__ == "__main__":
    main()
