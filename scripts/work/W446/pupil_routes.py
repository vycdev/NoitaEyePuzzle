"""Apply the fixed Magick routes to pupils before regrouping canonical triples."""

import itertools
import json
from time import perf_counter

import rank_conventions
import trial
from work.W417.replay import base5_digits


TAPES = ("triangle", "native")
DIGITS = tuple(itertools.product(range(5), repeat=3))


def main_inverse(panel, tape, setting):
    serial = tuple(itertools.chain.from_iterable(panel.physical.sites[trial.FRAME_LEN:]))
    path = list(range(len(serial)))
    if tape == "native":
        path.sort(key=serial.__getitem__)
    pulls = [None] * len(serial)
    for first in range(0, len(path), 30):
        block = path[first:first + 30]
        for wire_slot, source in zip(block, trial.block_map(len(block), setting)):
            pulls[block[source]] = wire_slot
    assert sorted(pulls) == list(range(len(serial)))
    return tuple(pulls)


def replay_forward_map(panel, tape, setting):
    serial = tuple(tuple(site) for trigram in panel.message["trigrams"][trial.FRAME_LEN:]
                   for site in trigram["coordinates"])
    ordered = serial if tape == "triangle" else sorted(serial)
    source_at = {}
    for first in range(0, len(ordered), 30):
        block = ordered[first:first + 30]
        order = trial.replay.block_map(len(block), setting.layout, setting.rows, setting.columns)
        source_at.update((destination, block[source]) for destination, source in zip(block, order))
    index = {loc: i for i, loc in enumerate(serial)}
    return tuple(index[source_at[loc]] for loc in serial)


def trips(values):
    return bytes(digit for value in values for digit in DIGITS[value])


def pack(digits):
    assert len(digits) % 3 == 0
    return tuple(a * 25 + b * 5 + c for a, b, c in zip(digits[0::3], digits[1::3], digits[2::3]))


def unroute(values, inverse):
    raw = trips(values[trial.FRAME_LEN:])
    return pack(bytes(raw[i] for i in inverse))


def route(values, forward, frame):
    # Compute the digits and group them independently of the decoding arithmetic.
    raw = tuple(digit for value in values for digit in base5_digits(value))
    emitted = [raw[i] for i in forward]
    return tuple(frame) + tuple(int("".join(map(str, emitted[i:i + 3])), 5) for i in range(0, len(emitted), 3))


def make_maps(panels, menu):
    maps = {}
    for tape in TAPES:
        for setting in menu:
            items = []
            for panel in panels:
                inverse = main_inverse(panel, tape, setting)
                forward = replay_forward_map(panel, tape, setting)
                assert tuple(forward[i] for i in inverse) == tuple(range(len(forward)))
                items.append((inverse, forward))
            maps[tape, setting.name] = tuple(items)
    return maps


def audit_numeric(decoded, forward, expected, target, panel):
    replayed = route(decoded, forward, expected[:trial.FRAME_LEN])
    assert replayed == expected
    assert trial.replay.physical_replay(replayed, panel.physical) == target


def test_plants(panels, maps, chart, heldout):
    seeds = []
    n = 0
    for packet, language in enumerate(("EN", "EN", "FI", "FI")):
        offsets = [2500 + 181 * (9 * packet + panel) for panel in range(len(panels))]
        seeds.append({"edition": language, "offsets": offsets})
        source = heldout[language]
        plaintext = [tuple(chart[i] for i in source[start:start + length])
                     for start, length in zip(offsets, trial.LENGTHS)]
        for mapping in maps.values():
            for row, panel, (inverse, forward) in zip(plaintext, panels, mapping):
                frame = panel.values[:trial.FRAME_LEN]
                wire = route(row, forward, frame)
                assert unroute(wire, inverse) == row
                target = trial.replay.target_rows(wire, panel.message)
                audit_numeric(row, forward, wire, target, panel)
                n += 1
    assert 124 not in chart
    poison = (124,) + tuple(chart[0] for _ in range(trial.LENGTHS[0] - 1))
    for mapping in maps.values():
        inv, fwd = mapping[0]
        panel = panels[0]
        wire = route(poison, fwd, panel.values[:trial.FRAME_LEN])
        assert unroute(wire, inv) == poison and sum(v not in chart for v in poison) == 1
        audit_numeric(poison, fwd, wire, trial.replay.target_rows(wire, panel.message), panel)
    return {"bilingual_panel_roundtrips": n, "offsets": seeds, "illegal_probes": len(maps)}


def evaluate(packet, panels, maps, ranks, tables, independent, keep_values=False):
    result = {}
    target = [trial.replay.target_rows(row, panel.message) for row, panel in zip(packet, panels)]
    for (tape, setting), mapping in maps.items():
        outputs = []
        for row, panel, rows, (inverse, forward) in zip(packet, panels, target, mapping):
            decoded = unroute(row, inverse)
            audit_numeric(decoded, forward, row, rows, panel)
            outputs.append(decoded)
        outside = [sum(x not in ranks for x in row) for row in outputs]
        palette = set(itertools.chain.from_iterable(outputs))
        offer = {"outside_by_panel": outside, "distinct_by_panel": [len(set(row)) for row in outputs],
                 "distinct_packet_values": len(palette)}
        if keep_values:
            offer["legal_bodies"] = {label: trial.text_for(ranks[x] for x in row)
                                     for label, row, invalid in zip(trial.LABELS, outputs, outside) if invalid == 0}
            offer["first_chart_failures"] = [next(((i, value) for i, value in enumerate(row)
                                                  if value not in ranks), None) for row in outputs]
            offer["packet_values"] = sorted(palette)
            offer["all_values"] = outputs
        if not any(outside):
            decoded_ranks = [bytes(ranks[x] for x in row) for row in outputs]
            by_language = trial.score(decoded_ranks, tables, independent)
            offer["scores"] = by_language
            offer["score"] = max(by_language.values())
            offer["texts"] = list(map(trial.text_for, decoded_ranks))
        result[f"{tape}/{setting}"] = offer
    return result


def main():
    started, start = trial.utc(), perf_counter()
    protocol = trial.followup_protocol(3)
    tables, independent, heldout, pins = trial.models()
    panels, chart = trial.load_eyes()
    ranks = {glyph: rank for rank, glyph in enumerate(chart)}
    menu = rank_conventions.expanded_menu()
    maps = make_maps(panels, menu)
    tests = test_plants(panels, maps, chart, heldout)
    primary = json.loads((trial.RESULTS / "primary.json").read_text())
    rank = json.loads((trial.RESULTS / "rank_conventions.json").read_text())
    eyes = tuple(panel.values for panel in panels)
    eye_summaries = evaluate(eyes, panels, maps, ranks, tables, independent, keep_values=True)
    bulk = trial.BULK / "pupil_eyes.json"
    trial.write_json(bulk, {name: offer.pop("all_values") for name, offer in eye_summaries.items()})
    control_summaries, selected = {}, {}
    for arm, draw, packet, receipt in rank_conventions.controls(eyes, primary["draws"]):
        assert receipt["wire_sha256"] == rank["draws"][arm][draw - 1]["wire_sha256"]
        offers = evaluate(packet, panels, maps, ranks, tables, independent)
        stats = {"draw": draw, "wire_sha256": receipt["wire_sha256"],
                 "distinct_values": [offer["distinct_packet_values"] for offer in offers.values()],
                 "outside": [sum(offer["outside_by_panel"]) for offer in offers.values()]}
        eligible = {name: offer for name, offer in offers.items() if "score" in offer}
        stats["legal_declarations"] = list(eligible)
        if eligible:
            winner = max(eligible, key=lambda name: eligible[name]["score"])
            record = {"draw": draw, "declaration": winner, **eligible[winner]}
            stats["best_score"] = record["score"]
            if arm not in selected or record["score"] > selected[arm]["score"]:
                selected[arm] = record
        control_summaries.setdefault(arm, []).append(stats)
    for arm, winner in selected.items():
        ranked = sorted((-row["best_score"], row["draw"]) for row in control_summaries[arm] if "best_score" in row)
        assert ranked[0] == (-winner["score"], winner["draw"])
    count = 1 + sum(map(len, control_summaries.values()))
    trial.write_json(trial.RESULTS / "pupil_routes.json", {"start_utc": started, "end_utc": trial.utc(),
                     "wall_seconds": perf_counter() - start, "protocol_section_sha256": trial.digest(protocol.encode()),
                     "code": [trial.pin(trial.HERE / filename) for filename in
                              ("pupil_routes.py", "rank_conventions.py", "trial.py", "coordinate_replay.py")],
                     "models": pins, "menu": list(eye_summaries), "tests": tests, "eye": eye_summaries,
                     "control_summaries": control_summaries, "selected": selected, "bulk_eyes": trial.pin(bulk),
                     "panel_replays": count * len(panels) * len(maps),
                     "pupil_replays": 3 * count * len(maps) * sum(len(panel.values) for panel in panels)})


if __name__ == "__main__":
    main()
