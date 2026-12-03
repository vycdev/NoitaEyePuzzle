"""Independent seeded proposal reconstruction with a global no-double filter."""
from __future__ import annotations

from collections import Counter
import json
import random

import replay
import slots

ALPHABET = tuple(range(83))
CONTINUATIONS = [tuple(x for x in ALPHABET if x != last) for last in ALPHABET]


def choose(seq, rng):
    return seq[rng.randrange(len(seq))]


def block(width, rng):
    word = [rng.randrange(83)]
    while len(word) < width:
        word.append(choose(CONTINUATIONS[word[-1]], rng))
    return word


def proposal(rng):
    opening = [[block(width, rng) for _ in range(4)] for width in (3, 5, 11, 7)]
    suffix = [block(rng.randrange(8, 17), rng) for _ in range(16)]
    output = []
    for length in (98, 102, 117, 101, 136, 123, 118, 119, 113):
        cells = [glyph for bank in opening for glyph in choose(bank, rng)]
        while len(cells) < length:
            admissible = [word for word in suffix if word[0] != cells[-1]]
            if not admissible:
                return None
            cells += choose(admissible, rng)
        output.append(cells[:length])
    return output


def audit(name, arm, seeds, expected_rows):
    header = random.Random(seeds[0])
    generator = random.Random(seeds[1])
    stored = {r["proposal"]: r for r in slots.load_packets(name)[arm]}
    outcomes = Counter()
    strict_first = strict_opening = None
    strict_values = []
    for index, expected in enumerate(expected_rows, 1):
        leading = header.randrange(83)
        bodies = proposal(generator)
        if bodies is None:
            assert expected == [None, False]
            continue
        inventory = len({leading}.union(*bodies))
        opened = len(replay.replay_openings(bodies)) >= 2
        assert [inventory, opened] == expected
        if index in stored:
            assert stored[index]["bodies"] == bodies and stored[index]["head"] == leading
            outcomes["stored_packets_reproduced"] += 1
        if inventory == 83:
            outcomes["support_accepted"] += 1
            if all(leading != body[0] and all(x != y for x, y in zip(body, body[1:]))
                   for body in bodies):
                outcomes["strict_accepted"] += 1
                if len(strict_values) < 256:
                    strict_values.append(opened)
                    if len(strict_values) == 1:
                        strict_first = index
                    if len(strict_values) == 256:
                        strict_opening = sum(strict_values)
                        outcomes["strict_256th_proposal"] = index
    return dict(outcomes, proposals=len(expected_rows),
                first_strict_accept=strict_first,
                joint_first_256=(0 if strict_opening == 0 else None),
                opening_first_256=strict_opening,
                observed_strict_openings=sum(strict_values))


def main():
    primary = json.loads((slots.RESULTS / "primary.json").read_text())
    fresh = json.loads((slots.RESULTS / "followups.json").read_text())
    out = {
        "primary": audit("primary", "slots", (840000, 840001),
                         [[r["inventory"], r["opening"]] for r in primary["proposal_rows"]["slots"]]),
        "fresh": audit("followups", "independent", (840101, 840102), fresh["proposals"]["independent"]),
    }
    slots.save_json(slots.RESULTS / "strict_support.json", out)
    print(json.dumps(out, indent=2))


if __name__ == "__main__":
    main()
