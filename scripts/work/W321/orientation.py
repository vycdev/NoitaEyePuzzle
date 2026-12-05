"""Literal orb routing on separate upward and downward triangle clocks."""

import argparse
import json
import time
from dataclasses import dataclass
from itertools import product

import controls
import replay
from routing import ALPHABET, DIGITS, FRAMINGS, NAMES, ORDER, rank, transform
from trial import BULK, RESULTS, load_eye, sha, utc_now, write_json

CAP_SECONDS = 300


@dataclass(frozen=True)
class Setting:
    policy: str
    retain: bool
    up: str
    down: str

    @property
    def start(self):
        return 1 if self.retain else 2

    @property
    def label(self):
        return '/'.join((self.policy, 'retain' if self.retain else 'external', self.up, self.down))


MENU = tuple(Setting(*frame, *directions) for frame in FRAMINGS
             for directions in product(("forward", "swapped"), repeat=2))


def pull(meta, setting):
    groups = {}
    for i, (row_pair, facing) in enumerate(meta[setting.start:], setting.start):
        key = (row_pair if setting.policy == "native" else 0, facing)
        groups.setdefault(key, []).append(i)
    route = [(i, i, i) for i in range(len(meta))]
    widths = {"up": set(), "down": set()}
    for (_, facing), indices in groups.items():
        for start in range(0, len(indices), 11):
            block = indices[start:start + 11]
            widths[facing].add(len(block))
            ordered = [i for i in ORDER if i < len(block)]
            ordinary = [block[i] for i in ordered]
            inverse = [block[ordered.index(j)] for j in range(len(block))]
            second, third = (ordinary, inverse) if getattr(setting, facing) == "forward" else (inverse, ordinary)
            for i, a, b in zip(block, second, third):
                route[i] = (i, a, b)
    return route, widths


def scatter_moves(geometry, setting):
    moves = {}
    carry = {"up": [], "down": []}

    def scatter(cells, direction):
        sequence = sorted(range(len(cells)), key=replay.PRIORITY.__getitem__)
        for i, column in enumerate(sequence):
            moves[cells[i][0]] = cells[i][0]
            if direction == "forward":
                moves[cells[column][1]] = cells[i][1]
                moves[cells[i][2]] = cells[column][2]
            else:
                moves[cells[i][1]] = cells[column][1]
                moves[cells[column][2]] = cells[i][2]

    previous = None
    for i, (cells, (row_pair, facing)) in enumerate(zip(geometry.cells, geometry.metadata)):
        if i < setting.start:
            moves.update((coordinate, coordinate) for coordinate in cells)
            continue
        if setting.policy == "native" and previous != row_pair:
            for orientation, block in carry.items():
                scatter(block, getattr(setting, orientation))
                block.clear()
        block = carry[facing]
        block.append(cells)
        if len(block) == 11:
            scatter(block, getattr(setting, facing))
            block.clear()
        previous = row_pair
    for orientation, block in carry.items():
        scatter(block, getattr(setting, orientation))
    assert sorted(moves) == sorted(moves.values()) == geometry.positions
    return moves


def to_plain(geometry, moves, raw_physical):
    plain = [None] * len(raw_physical)
    for before, after in moves.items():
        plain[after] = raw_physical[before]
    return geometry.extract(plain)


def from_plain(geometry, moves, decoded):
    plain = geometry.lay_out(decoded)
    original = [None] * len(plain)
    for before, after in moves.items():
        original[before] = plain[after]
    return original


def plan(geometry, setting):
    route, widths = pull(geometry.metadata, setting)
    moves = scatter_moves(geometry, setting)
    for destination, trio in enumerate(geometry.cells):
        for lane, point in enumerate(trio):
            assert moves[geometry.cells[route[destination][lane]][lane]] == point
    return route, moves, widths


def planted():
    results = []
    for setting in MENU:
        geometry = replay.synthetic_geometry((48 + setting.start, 47))
        route, moves, widths = plan(geometry, setting)
        assert all(11 in sizes and min(sizes) < 11 for sizes in widths.values())
        for language, prose in controls.PROSE.items():
            prefix = [50] if setting.retain else [50, 66]
            probe = "AROUNDSTONE" * 2 if setting.retain else ""
            full = probe + prose[:95 - len(probe)]
            plain = prefix + [ALPHABET.index(letter) for letter in full]
            if setting.retain:
                for lane, point in enumerate(geometry.cells[1]):
                    target, = [i for i, trio in enumerate(geometry.cells) if moves[point] in trio]
                    assert 1 <= target <= len(probe)
                    triple = list(DIGITS[plain[target]])
                    triple[lane] = DIGITS[66][lane]
                    plain[target] = rank(triple)
            original = from_plain(geometry, moves, plain)
            ranks = geometry.extract(original)
            assert max(ranks[1:]) <= 82 and ranks[1] == 66
            assert transform(ranks, route) == to_plain(geometry, moves, original) == plain
            assert from_plain(geometry, moves, to_plain(geometry, moves, original)) == original
            results.append({"setting": setting.label, "language": language,
                            "plant_chars": len(full), "widths": {k: sorted(v) for k, v in widths.items()}})
    return results


def evaluate(packet, physical, geometries, plans, keep_witness):
    rows = {}
    legal_packets = {}
    for setting, by_name in plans.items():
        entries = {}
        texts = {}
        pooled = set()
        for name, (route, moves, _) in by_name.items():
            geometry = geometries[name]
            decoded = transform(packet[name], route)
            assert decoded == to_plain(geometry, moves, physical[name])
            active = decoded[setting.start:]
            pooled.update(active)
            invalid = [i for i in range(setting.start, len(decoded)) if decoded[i] > 82]
            entries[name] = {"invalid": len(invalid), "palette": sum(v < 30 for v in active),
                             "decoded_sha256": sha(bytes(active))}
            if invalid:
                if keep_witness:
                    witness = invalid[0]
                    pts = [geometry.coordinate(geometry.cells[src][lane]) for lane, src in enumerate(route[witness])]
                    entries[name]["first_invalid"] = {"raw_index": witness, "rank": decoded[witness],
                                                       "source_indices": route[witness], "physical_sources": pts}
            else:
                text = "".join(ALPHABET[value] for value in active)
                recovered = list(packet[name][:setting.start]) + [replay.LETTERS.index(letter) for letter in text]
                assert from_plain(geometry, moves, recovered) == physical[name]
                texts[name] = text
        label = setting.label
        rows[label] = {"bodies": entries, "support": len(pooled), "legal_bodies": len(texts),
                       "palette": sum(item["palette"] for item in entries.values()),
                       "invalid": sum(item["invalid"] for item in entries.values())}
        if len(texts) == len(NAMES):
            legal_packets[label] = texts
    return rows, legal_packets


def run(controls_only):
    started = utc_now()
    begin = time.perf_counter()
    plants = planted()
    if controls_only:
        print(f"{len(plants)} supplied orientation plants passed")
        return
    eyes, reference = load_eye()
    geoms = {name: ref[0] for name, ref in reference.items()}
    physicals = {name: ref[1] for name, ref in reference.items()}
    receipt = {"start_utc": started, "plants": plants, "nulls": []}
    plans = {setting: {name: plan(geometry, setting) for name, geometry in geoms.items()} for setting in MENU}
    eye_rows, eye_texts = evaluate(eyes, physicals, geoms, plans, True)
    receipt["eyes"] = eye_rows
    groups = controls.lane_groups(geoms)
    selections = {}
    prior = json.loads((RESULTS / "trial.json").read_text(encoding="utf-8"))
    for item in prior["nulls"]:
        if time.perf_counter() - begin > CAP_SECONDS:
            receipt["cap"] = "300-second elapsed bound"
            break
        family, seed, rep = item["family"], item["seed"], item["replicate"]
        if family == "lane":
            packet, _ = controls.lane_packet(eyes, groups, seed)
        else:
            packet, _ = controls.glyph_packet(eyes, seed)
        assert sha(bytes(value for name in NAMES for value in packet[name])) == item["sha256"]
        physical, _ = controls.verify_packet(eyes, packet, geoms, physicals, family)
        rows, legal = evaluate(packet, physical, geoms, plans, False)
        for label, texts in legal.items():
            if label not in selections or rows[label]["palette"] > selections[label]["palette"]:
                selections[label] = {"family": family, "replicate": rep, "palette": rows[label]["palette"],
                                     "texts": texts}
        receipt["nulls"].append({"family": family, "replicate": rep,
                                 "counts": {s: [r["invalid"], r["support"], r["legal_bodies"]]
                                            for s, r in rows.items()}})
    if eye_texts or selections:
        receipt["reading"] = write_json(BULK / "orientation_reading.json", {"eyes": eye_texts, "nulls": selections})
    receipt["legal_full_eye_packets"] = len(eye_texts)
    receipt["legal_selected_nulls"] = len(selections)
    receipt["end_utc"] = utc_now()
    receipt["wall_seconds"] = time.perf_counter() - begin
    write_json(RESULTS / "orientation.json", receipt)
    print(receipt["start_utc"], receipt["end_utc"], receipt["wall_seconds"])
    print("Legal Eye packets", len(eye_texts), "selected legal nulls", len(selections))
    for label, result in eye_rows.items():
        print(label, result["invalid"], result["support"], result["legal_bodies"])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--controls-only", action="store_true")
    run(parser.parse_args().controls_only)
