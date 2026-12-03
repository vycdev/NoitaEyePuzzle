"""Count and sample no-double controls with unchanged clock support tables."""

import argparse
from itertools import product
import json
from math import prod
from pathlib import Path
import random
import time

from controls import PERIOD, no_doubles
from literal import physical_bodies, supports
from run import CPU_LIMIT, NOTE, OUT, digest, earlier_cpu, read, utc


class SwapPatterns:
    def __init__(self, body, period, prefix):
        assert len(body) < 2 * period and no_doubles(body)
        self.body = body
        self.period = period
        self.positions = tuple(range(prefix, len(body) - period))
        self.counts = []
        self.maxima = []
        last = len(self.positions) - 1
        for i in reversed(range(len(self.positions))):
            position = self.positions[i]
            row = [0, 0]
            best = [-1, -1]
            for state in (0, 1):
                top, bottom = self.glyphs(i, state)
                if state and top == bottom:
                    continue
                if i == 0 and (
                    (position > 0 and top == body[position - 1])
                    or bottom == body[position + period - 1]
                ):
                    continue
                if i == last:
                    if top != body[position + 1]:
                        row[state], best[state] = 1, state
                else:
                    counts, maxima = self.counts[-1], self.maxima[-1]
                    options = [n for n in (0, 1) if counts[n] and self.adjacent(i, state, n)]
                    row[state] = sum(counts[option] for option in options)
                    if options:
                        best[state] = state + max(maxima[option] for option in options)
            self.counts.append(row)
            self.maxima.append(best)
        self.counts.reverse()
        self.maxima.reverse()
        self.count = sum(self.counts[0]) if self.counts else 1
        self.maximum = max(self.maxima[0]) if self.maxima else 0
        assert self.count > 0

    def glyphs(self, i, state):
        position = self.positions[i]
        left, right = self.body[position], self.body[position + self.period]
        return (right, left) if state else (left, right)

    def adjacent(self, i, state, following):
        top, bottom = self.glyphs(i, state)
        next_top, next_bottom = self.glyphs(i + 1, following)
        return top != next_top and bottom != next_bottom

    def pattern(self, rng=None):
        states = []
        for i, counts in enumerate(self.counts):
            choices = [s for s in (0, 1) if counts[s]
                       and (i == 0 or self.adjacent(i - 1, states[-1], s))]
            if rng is None:
                state = max(choices, key=lambda s: (self.maxima[i][s], -s))
            else:
                draw = rng.randrange(sum(counts[s] for s in choices))
                state = choices[0] if draw < counts[choices[0]] else choices[1]
            states.append(state)
        return tuple(states)

    def apply(self, states):
        changed = list(self.body)
        for i, active in zip(self.positions, states):
            if active:
                other = i + self.period
                changed[i], changed[other] = changed[other], changed[i]
        return tuple(changed)


def tiny():
    rng = random.Random("W136|residue-tiny")
    tested = 0
    for _ in range(144):
        period = rng.randrange(2, 11)
        length = rng.randrange(period, min(2 * period - 1, period + 8) + 1)
        prefix = rng.randrange(min(4, length) + 1)
        body = [rng.randrange(4)]
        for _ in range(1, length):
            body.append(rng.choice([glyph for glyph in range(4) if glyph != body[-1]]))
        body = tuple(body)
        solver = SwapPatterns(body, period, prefix)
        eligible = [t for t in range(prefix, length - period) if body[t] != body[t + period]]
        legal = []
        for slots in product((False, True), repeat=len(eligible)):
            swapped = dict(zip(eligible, slots))
            changed = tuple(
                body[i + period] if swapped.get(i) else
                body[i - period] if swapped.get(i - period) else body[i]
                for i in range(length)
            )
            if no_doubles(changed):
                legal.append(sum(slots))
            tested += 1
        assert (solver.count, solver.maximum) == (len(legal), max(legal))
        assert sum(solver.pattern()) == solver.maximum
        assert no_doubles(solver.apply(solver.pattern(rng)))
    return {"cases": 144, "literal_patterns": tested}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--synthetic-only", action="store_true")
    args = parser.parse_args()
    begin = time.process_time()
    start_utc = utc()
    wall = time.perf_counter()
    checks = tiny()
    if args.synthetic_only:
        print(checks)
        return
    previous_cpu = earlier_cpu()
    for stage in ("beam", "activation"):
        if (OUT / f"{stage}.json").exists():
            previous_cpu += read(stage)["cpu_seconds"]
    packet = physical_bodies()
    solvers = [SwapPatterns(body, PERIOD, 24) for body in packet]
    original = tuple(body for body in packet)
    maximum = tuple(solver.apply(solver.pattern()) for solver in solvers)
    rng = random.Random("W136|residue-null")
    samples = []
    seen = {original, maximum}
    for attempt in range(1, 2049):
        candidate = tuple(solver.apply(solver.pattern(rng)) for solver in solvers)
        if candidate not in seen:
            samples.append(candidate)
            seen.add(candidate)
            if len(samples) == 8:
                break

    def inventory(body):
        return [supports((body,), PERIOD, (origin,)) for origin in range(PERIOD)]

    expected_supports = [inventory(body) for body in packet]

    def replay(control):
        for one, two, expected in zip(packet, control, expected_supports):
            assert one[:24] == two[:24] and sorted(one) == sorted(two)
            assert no_doubles(two) and inventory(two) == expected
        return {
            "changed_by_body": [sum(a != b for a, b in zip(one, two))
                                for one, two in zip(packet, control)],
            "packet_sha256": digest(b"".join(map(bytes, control))),
        }

    maximum_detail = replay(maximum)
    assert maximum_detail["changed_by_body"] == [2 * solver.maximum for solver in solvers]
    qualified = [replay(control) for control in samples]
    protocol = NOTE.read_text().split("### Follow-up C")[1].split("\n##", 1)[0].strip()
    cpu = time.process_time() - begin
    assert cpu < 10 and previous_cpu + cpu < CPU_LIMIT
    data = {
        "qualification": checks,
        "legal_patterns_by_body": [solver.count for solver in solvers],
        "legal_patterns_total_including_parent": prod(solver.count for solver in solvers),
        "maximum": maximum_detail, "samples": qualified, "draw_attempts": attempt,
        "rotations_replayed": (len(qualified) + 1) * len(packet) * PERIOD,
        "cpu_seconds": cpu, "previous_cpu_seconds": previous_cpu,
        "protocol_sha256": digest(protocol.encode()), "script_sha256": digest(Path(__file__).read_bytes()),
        "start_utc": start_utc, "end_utc": utc(), "wall_seconds": time.perf_counter() - wall,
    }
    path = OUT / "residue_null.json"
    assert not path.exists()
    path.write_text(json.dumps(data, separators=(",", ":"), sort_keys=True) + "\n")
    print("residue null", data["start_utc"], data["end_utc"], round(cpu, 3), flush=True)


if __name__ == "__main__":
    main()
