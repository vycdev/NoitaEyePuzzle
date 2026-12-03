"""Try the proper-subgraph orbit that retains the full four-edge column."""

from itertools import islice, permutations
import json
import random

from screen import (DOMAIN_SIZES, RESULTS, eye_maps, graph, native, planted, read_coverage,
                    usage, utc, verify_witness, write_json)


def planted_packet():
    seed = 132301
    edges = tuple(edge for edge in graph(4) if edge != (0, 6))
    maps, witness = planted(83, 4, 5, edges, DOMAIN_SIZES[:15], seed)
    rng = random.Random(seed ^ 5963)
    records = list(zip(maps, witness["pairs"]))
    for length in (27, 25, 23):
        x = rng.sample(range(83), length)
        y = rng.sample(range(83), length)
        records.append((tuple(sorted(zip(x, y))), (-1, -1)))
    rng.shuffle(records)
    packets, pairs = map(list, zip(*records))
    witness["pairs"] = pairs
    full = {}
    for i, (a, b) in enumerate(pairs):
        if a == 4:
            full[b] = 2 * i + 1
        elif b == 4:
            full[a] = 2 * i
    anchor = [full[0], full[1], *sorted((full[2], full[3]))]
    verified = verify_witness(83, 4, 5, edges, packets, witness)
    return packets, anchor, verified


def verify_orbit_prefix(name, result, count):
    rows = read_coverage(name)
    labels = [tuple(row["anchor"]) for row in rows]
    ordered = (
        values for values in permutations(range(2 * count), 4)
        if values[2] < values[3] and len({choice // 2 for choice in values}) == 4
    )
    assert labels == list(islice(ordered, len(labels)))
    assert len(labels) == result["completed"]
    if result["status"] == "EXHAUSTED":
        assert next(ordered, None) is None
    return len(labels)


def main():
    started = usage()
    plant, anchor, known = planted_packet()
    control = native("separator", "proper_control", 83, 4, plant, 15, anchor, proper=True)
    blind = native("separator", "proper_blind", 83, 4, plant, 15, proper=True)
    assert control["status"] == "SAT" and blind["status"] in {"SAT", "UNKNOWN"}
    checked = verify_orbit_prefix("proper_blind", blind, len(plant))
    base = json.loads((RESULTS / "eye.json").read_text())
    projection = json.loads((RESULTS / "projection.json").read_text())
    drop = json.loads((RESULTS / "drop_square.json").read_text())
    maps, inputs = eye_maps()
    assert base["inputs"] == inputs
    remaining = min(140, 165 - (usage() - started))
    assert remaining > 1
    eye = native("separator", "proper_eye", 83, 4, maps, remaining, proper=True)
    checked_eye = verify_orbit_prefix("proper_eye", eye, len(maps))
    measured = usage() - started
    assert measured < 180
    assert (base["aggregate_cpu_s"] + projection["measured_cpu_s"] +
            drop["measured_cpu_s"] + measured < 2400)
    result = {"finished_utc": utc(), "measured_cpu_s": measured, "eye": eye,
              "checked_eye_orbits": checked_eye, "seed": 132301, "plant": known,
              "control": control, "blind": blind, "checked_blind_orbits": checked}
    write_json("proper", result)
    print(json.dumps({key: value for key, value in eye.items() if key != "charts"}))


if __name__ == "__main__":
    main()
