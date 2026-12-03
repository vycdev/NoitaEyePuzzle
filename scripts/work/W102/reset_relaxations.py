"""Certify reset relaxations without selecting or decoding alternative Eye states."""

from itertools import product
from time import perf_counter

import dial
import mechanical
from run import FRAMED, NOTE, load_eye, menu, null_packets, pin, publish, utc, verify_coordinate


def forbidden_witnesses(steps, direction, width):
    """Use outer position after the common first glyph as origin."""
    forbidden = {}
    for cell, elapsed in enumerate(steps):
        start = (width - direction * elapsed) % (width + 1)
        forbidden.setdefault(start, cell)
    return forbidden


def intersect_directions(clockwise, counterclockwise, shift, modulus):
    return {start: (cw_cell, counterclockwise[(start + shift) % modulus])
            for start, cw_cell in clockwise.items() if (start + shift) % modulus in counterclockwise}


def tiny_check():
    packets = states = legal_states = invalid_states = no_phase = 0
    for width in range(2, 5):
        ring = list(range(width - 1, -1, -1))
        for first in ring:
            streams = [(first, *tail) for tail in product(ring, repeat=2)]
            masks = {row: [forbidden_witnesses(dial.cumulative_steps(row, ring, direction),
                                              direction, width)
                           for direction in (1, -1)] for row in streams}
            for rows in product(streams, repeat=2):
                packets += 1
                covered = {shift: set().union(*(intersect_directions(*masks[row], shift, width + 1)
                                                for row in rows)) for shift in (1, 2)}
                no_phase += all(len(cover) == width + 1 for cover in covered.values())
                for outer, inner in product(range(width + 1), range(width)):
                    clockwise_first = mechanical.decode([first], ring, 1, outer, inner)[0]
                    counter_first = mechanical.decode([first], ring, -1, outer, inner)[0]
                    shift = 2 if ring[inner] == first else 1
                    assert (counter_first - clockwise_first) % (width + 1) == shift
                    expected = clockwise_first not in covered[shift]
                    observed = all(any(width not in mechanical.decode(row, ring, direction, outer, inner)
                                       for direction in (1, -1)) for row in rows)
                    assert expected == observed
                    states += 1
                    legal_states += observed
                    invalid_states += not observed
    assert no_phase and legal_states and invalid_states
    return {"same_first_packets": packets, "physical_reset_states": states,
            "legal_states": legal_states, "invalid_states": invalid_states,
            "packets_with_no_legal_reset": no_phase}


def literal_witness(panels, raw, panel_index, cell):
    raw_index = cell + 1
    glyph = raw[panel_index][raw_index]
    return {"panel": FRAMED[panel_index], "raw_index": raw_index, "glyph": glyph,
            "coordinates": verify_coordinate(panels, panel_index, raw_index, glyph)}


def audit(packet, chart, raw=None, panels=None):
    assert len({body[0] for body in packet}) == 1
    results = {}
    for setting, ring, direction in menu():
        if direction == -1:
            continue
        width = len(ring)
        modulus = width + 1
        glyph_ring = [chart[rank] for rank in ring]
        both = []
        for body in packet:
            glyphs = [chart[rank] for rank in body]
            pair = []
            for d in (1, -1):
                steps = dial.cumulative_steps(body, ring, d)
                physical = mechanical.cumulative_steps(glyphs, glyph_ring, d)
                assert steps == physical
                pair.append(forbidden_witnesses(physical, d, width))
            both.append(pair)

        separated = {}
        for side, parity in (("E", 0), ("W", 1)):
            separated[side] = {}
            for orientation, index in (("cw", 0), ("ccw", 1)):
                cover = {}
                for panel_index in range(parity, len(packet), 2):
                    for phase, cell in both[panel_index][index].items():
                        cover.setdefault(phase, (panel_index, cell))
                report = {"forbidden_phases": len(cover)}
                if panels is not None:
                    report["witnesses"] = {phase: literal_witness(panels, raw, *witness)
                                           for phase, witness in sorted(cover.items())}
                separated[side][orientation] = report

        mixed = {}
        for shift in (1, 2):
            cover = {}
            for panel_index, (clockwise, counterclockwise) in enumerate(both):
                bans = intersect_directions(clockwise, counterclockwise, shift, modulus)
                for phase, (cw_cell, ccw_cell) in bans.items():
                    cover.setdefault(phase, (panel_index, cw_cell, ccw_cell))
            report = {"forbidden_phases": len(cover)}
            if panels is not None:
                report["witnesses"] = {
                    phase: [literal_witness(panels, raw, panel_index, cell) for cell in (cw_cell, ccw_cell)]
                    for phase, (panel_index, cw_cell, ccw_cell) in sorted(cover.items())
                }
            mixed[shift] = report
        results[setting.split("/")[0]] = {"east_west_resets": separated, "mixed_directions": mixed}
    return results


def main():
    start, begun = perf_counter(), utc()
    section = NOTE.read_text(encoding="utf-8").split("### Follow-up 2", 1)[1].split("### Follow-up 3", 1)[0]
    test = tiny_check()
    bodies, chart, raw, panels, inputs = load_eye()
    result = {"protocol": pin(section.encode("utf-8")), "code": pin(open(__file__, "rb").read()),
              "input_pins": inputs, "tiny_controls": test,
              "eye": audit(bodies, chart, raw, panels),
              "nulls": {name: audit(packet, chart) for name, packet in null_packets(bodies).items()}}
    result.update(begun_utc=begun, finished_utc=utc(), elapsed_seconds=perf_counter() - start)
    publish("reset-relaxations", result)


if __name__ == "__main__":
    main()
