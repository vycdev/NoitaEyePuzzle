"""Evaluate the fixed grille menu on prefix-matched, bigram-exact trails."""

import json
import random
from time import perf_counter

import trial
from lag4_isomorph_precision import EulerSampler


SEED = 20261203283
COUNT = 39


def pair_inventory(body):
    counts = [0] * (125 * 125)
    for left, right in zip(body, body[1:]):
        counts[125 * left + right] += 1
    return tuple(counts)


def draw_controls(original):
    rng = random.Random(SEED)
    prefix_size = trial.PREFIX - 1
    samplers = [EulerSampler(body[prefix_size:]) for body in original]
    inventories = tuple(map(pair_inventory, original))
    packets, records = [], []
    for _ in range(COUNT):
        seeds = []
        for _ in range(100):
            seed = rng.getrandbits(64)
            seeds.append(seed)
            child = random.Random(seed)
            packet = tuple(body[:prefix_size] + tuple(sampler.draw(child))
                           for body, sampler in zip(original, samplers))
            trial.verify_null(original, packet)
            assert tuple(body[-1] for body in packet) == tuple(body[-1] for body in original)
            assert tuple(map(pair_inventory, packet)) == inventories
            if packet == original or packet in packets:
                continue
            packets.append(packet)
            records.append({"draw_seeds": seeds, "changed_cells": trial.changed_cells(original, packet)})
            break
        else:
            raise RuntimeError("Euler packet rejection cap reached")
    return packets, records


def check_sampler():
    prefix = tuple(range(10, 33))
    assert len(prefix) == trial.PREFIX - 1
    tail = (0, 1, 0, 2, 0, 3)
    expected = {tail, (0, 2, 0, 1, 0, 3)}
    original = prefix + tail
    sampler = EulerSampler(tail)
    rng = random.Random(SEED)
    seen = set()
    for _ in range(64):
        draw = tuple(sampler.draw(rng))
        padded = prefix + draw
        assert padded[:trial.PREFIX] == original[:trial.PREFIX]
        assert pair_inventory(padded) == pair_inventory(original)
        seen.add(draw)
    assert seen == expected
    return [list(route) for route in sorted(seen)]


def main():
    start_utc, start = trial.now(), perf_counter()
    tiny = check_sampler()
    panels = trial.load_panels()
    original = tuple(body for _, body, _, _, _ in panels)
    chart = tuple(sorted({glyph for body in original for glyph in body}))
    packets, records = draw_controls(original)
    outputs = [trial.packet_outputs(panels, packet, chart) for packet in packets]
    scores, winners, selected = trial.summarize_controls(outputs)
    bulk = trial.dump(trial.BULK / "euler_outputs.json", {
        "names": trial.NAMES, "settings": [setting.label for setting in trial.MENU],
        "selected": selected, "all": outputs,
    })
    mobility = {
        name: {
            "distinct_bodies": len({packet[index] for packet in packets}),
            "unchanged_draws": sum(packet[index] == original[index] for packet in packets),
            "movable_positions_observed": sum(
                any(packet[index][position] != glyph for packet in packets)
                for position, glyph in enumerate(original[index])
            ),
        } for index, name in enumerate(trial.NAMES)
    }
    note = trial.NOTE.read_text(encoding="utf-8")
    protocol = note.split("### Follow-up 1 — Preserve the directed bigrams as well as the opening\n", 1)[1]
    protocol = protocol.split("\n### ", 1)[0].split("\n#### ", 1)[0]
    receipt = {
        "start_utc": start_utc, "end_utc": trial.now(), "seconds": round(perf_counter() - start, 6),
        "protocol_sha256": trial.digest(protocol.encode("utf-8")),
        "code": [trial.pin(path) for path in (
            trial.HERE / "euler_controls.py", trial.HERE / "trial.py", trial.HERE / "replay.py",
            trial.ROOT / "scripts/lag4_isomorph_precision.py",
        )],
        "inputs": [trial.pin(trial.SOURCE), trial.pin(trial.CSV)],
        "seed": SEED, "small_trails": tiny, "draws": records, "body_mobility": mobility,
        "settings": [setting.label for setting in trial.MENU],
        "scores": scores, "winning_null_1_based": [index + 1 for index in winners],
        "ranks_replayed": COUNT * len(trial.MENU) * sum(1 + len(body) for body in original), "bulk": bulk,
    }
    trial.dump(trial.RESULT / "euler.json", receipt)
    print(json.dumps({key: receipt[key] for key in ("start_utc", "end_utc", "seconds", "ranks_replayed", "bulk")}))


if __name__ == "__main__":
    main()
