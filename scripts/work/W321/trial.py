"""Run the frozen W321 literal trial and log independent physical replay."""

import argparse
import hashlib
import json
import random
import subprocess
import time
from collections import Counter

import controls
import replay
from routing import ALPHABET, CSV_PATH, DIGITS, INDICATOR, JSON_PATH, MENU, NAMES, ROOT, blocks, read_csv, sources, transform

NOTE = ROOT / "notes/work/WORK_W321.md"
RESULTS = ROOT / "results/work/W321"
BULK = ROOT / "generated/work_W321/scratch"


def utc_now():
    return subprocess.check_output(["date", "-u", "+%Y-%m-%dT%H:%M:%SZ"], text=True).strip()


def sha(data):
    return hashlib.sha256(data).hexdigest()


def write_json(path, obj):
    payload = (json.dumps(obj, ensure_ascii=False, indent=2) + "\n").encode("utf-8")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(payload)
    return {"path": str(path.relative_to(ROOT)), "bytes": len(payload), "sha256": sha(payload)}


def load_eye():
    eyes, csv_metadata = read_csv()
    reference = replay.read_json(JSON_PATH)
    assert set(reference) == set(NAMES)
    assert sum(map(len, eyes.values())) == 1036
    assert {value for row in eyes.values() for value in row[1:]} == set(range(83))
    for name in NAMES:
        geometry, physical, values = reference[name]
        assert tuple(values) == eyes[name] and geometry.metadata == csv_metadata[name]
        assert values[1] == INDICATOR and all(a != b for a, b in zip(values[1:], values[2:]))
        assert geometry.lay_out(values) == physical
    return eyes, reference


def prepare(reference):
    plans = {}
    for setting in MENU:
        plans[setting] = {}
        for name in NAMES:
            geometry = reference[name][0]
            row_pairs = [pair for pair, _ in geometry.metadata]
            route = sources(row_pairs, setting)
            scatter = replay.Scatter(geometry, setting.policy == "native", not setting.retain, setting.rule)
            for i, trio in enumerate(geometry.cells):
                for lane, dest in enumerate(trio):
                    assert geometry.cells[route[i][lane]][lane] == scatter.inverse_at[dest]
            width_by_index = {i: len(block) for block in blocks(row_pairs, setting) for i in block}
            plans[setting][name] = (route, scatter, width_by_index)
    return plans


def invalid_witnesses(values, decoded, invalid, route, scatter, widths, first_active):
    geometry = scatter.geometry
    witnesses = []
    for raw in invalid:
        src = []
        digits = []
        for lane, source in enumerate(route[raw]):
            source_coord = geometry.coordinate(geometry.cells[source][lane])
            digit = DIGITS[values[source]][lane]
            assert source_coord == geometry.coordinate(scatter.inverse_at[geometry.cells[raw][lane]])
            digits.append(digit)
            src.append({"lane": lane, "raw_index": source, "row_col": source_coord, "digit": digit})
        assert int("".join(map(str, digits)), base=5) == decoded[raw]
        witnesses.append({"raw_index": raw, "body_index": raw - 1, "active_index": raw - first_active,
                          "row_pair": geometry.metadata[raw][0], "block_width": widths[raw],
                          "triangle": [geometry.coordinate(point) for point in geometry.cells[raw]],
                          "rank": decoded[raw], "sources": src})
    return witnesses


def evaluate(packet, physical, plans, keep_witnesses):
    rows = {}
    legal_texts = {}
    witnesses = {}
    for setting, bodies in plans.items():
        out = {}
        texts = {}
        witnesses[setting.label] = {}
        for name, (route, scatter, widths) in bodies.items():
            values = packet[name]
            decoded = transform(values, route)
            second = scatter.decode(physical[name])
            assert decoded == second, (setting.label, name)
            assert decoded[:setting.start] == list(values[:setting.start])
            active = decoded[setting.start:]
            invalid = [i for i, value in enumerate(decoded) if i >= setting.start and value >= len(ALPHABET)]
            assert invalid == [i + setting.start for i, value in enumerate(second[setting.start:]) if value > 82]
            out[name] = {"analysed": len(active), "invalid": len(invalid), "palette": sum(v < 30 for v in active),
                         "invalid_full": sum(widths[i] == 11 for i in invalid), "support": len(set(active)),
                         "max_rank": max(active), "decoded_sha256": sha(bytes(active))}
            if invalid:
                if keep_witnesses:
                    witnesses[setting.label][name] = invalid_witnesses(
                        values, decoded, invalid, route, scatter, widths, setting.start,
                    )
                continue
            text = "".join(ALPHABET[value] for value in active)
            assert scatter.encode_text(text, values[:setting.start]) == physical[name], (setting.label, name)
            texts[name] = text
        rows[setting.label] = {"bodies": out,
                               "invalid": sum(body["invalid"] for body in out.values()),
                               "palette": sum(body["palette"] for body in out.values()),
                               "legal_bodies": len(texts), "full_packet_legal": len(texts) == len(NAMES)}
        if texts:
            legal_texts[setting.label] = texts
    return rows, legal_texts, witnesses


def display(eye, top):
    lines = ["EYE OUTPUTS — ALL FULLY LEGAL BODIES (including incomplete packets)"]
    for setting, texts in eye.items():
        lines.append(f"\n{setting}")
        lines.extend(f"{name} |{texts[name]}|" for name in NAMES if name in texts)
    lines.append("\nSELECTED NULL OUTPUTS — HIGHEST PALETTE SHARE AMONG FULLY LEGAL PACKETS")
    for setting, result in top.items():
        lines.append(f"\n{setting}: {result['family']} {result['replicate']}")
        texts = result["texts"]
        lines.extend(f"{name} |{texts[name]}|" for name in NAMES)
    return "\n".join(lines) + "\n"


def run():
    begin_utc = utc_now()
    begin = time.perf_counter()
    protocol = NOTE.read_text(encoding="utf-8").split("## Test as fixed before running\n", 1)[1]
    protocol = protocol.split("## What was run\n", 1)[0].strip()
    protocol = protocol.split("\n### Follow-up", 1)[0].strip()
    plant_results = controls.plants()
    eyes, reference = load_eye()
    geometries = {name: ref[0] for name, ref in reference.items()}
    physicals = {name: ref[1] for name, ref in reference.items()}
    plans = prepare(reference)
    eye_results, eye_texts, witnesses = evaluate(eyes, physicals, plans, True)
    eye_witnesses = write_json(RESULTS / "eye_witnesses.json", witnesses)
    groups = controls.lane_groups(geometries)
    group_sizes = Counter(len(indices) for _, _, indices in groups)
    seen_packets = {bytes(value for name in NAMES for value in eyes[name])}
    rng = random.Random(controls.MASTER_SEED)
    selections = {}
    nulls = []
    for family, generator in (("lane", controls.lane_packet), ("glyph", controls.glyph_packet)):
        for replicate in range(1, controls.NULL_COUNT + 1):
            seed = rng.getrandbits(64)
            if family == "lane":
                packet, generation = generator(eyes, groups, seed)
            else:
                packet, generation = generator(eyes, seed)
            packed = bytes(value for name in NAMES for value in packet[name])
            assert packed not in seen_packets
            seen_packets.add(packed)
            null_physical, matched = controls.verify_packet(eyes, packet, geometries, physicals, family)
            settings, texts, _ = evaluate(packet, null_physical, plans, False)
            nulls.append({"family": family, "replicate": replicate, "seed": seed, "sha256": sha(packed),
                          **generation, **matched, "settings": settings})
            for setting, item in settings.items():
                previous = selections.get(setting)
                if item["full_packet_legal"] and (previous is None or item["palette"] > previous["palette"]):
                    selections[setting] = {"family": family, "replicate": replicate,
                                           "palette": item["palette"], "texts": texts[setting]}
    selection_meta = {setting: {k: v for k, v in sel.items() if k != "texts"}
                      for setting, sel in selections.items()}
    display_path = BULK / "readable_candidates.txt"
    display_path.parent.mkdir(parents=True, exist_ok=True)
    output = display(eye_texts, selections).encode("utf-8")
    display_path.write_bytes(output)
    manifest = write_json(BULK / "null_details.json", nulls)
    # Keep compact packet numbers and hash-linked full per-body records.
    compact = [{**{k: v for k, v in packet.items() if k != "settings"},
                "settings": {setting: [item["invalid"], item["legal_bodies"], item["palette"]]
                             for setting, item in packet["settings"].items()}} for packet in nulls]
    receipt = {"start_utc": begin_utc, "end_utc": utc_now(), "wall_seconds": time.perf_counter() - begin,
               "protocol_sha256": sha(protocol.encode("utf-8")),
               "input_sha256": {str(path.relative_to(ROOT)): sha(path.read_bytes()) for path in (CSV_PATH, JSON_PATH)},
               "setting_order": [setting.label for setting in MENU],
               "body_order": NAMES, "raw_lengths": {name: len(row) for name, row in eyes.items()},
               "plants": plant_results, "lane_group_sizes": dict(sorted(group_sizes.items())),
               "eye": eye_results, "eye_witness_file": eye_witnesses,
               "nulls_compact_setting_columns": ["invalid", "legal_bodies", "palette"], "nulls": compact,
               "null_selections": selection_meta, "bulk_null_details": manifest,
               "bulk_reading": {"path": str(display_path.relative_to(ROOT)), "bytes": len(output),
                                "sha256": sha(output)}}
    write_json(RESULTS / "trial.json", receipt)
    print(f"{begin_utc} to {receipt['end_utc']}, {receipt['wall_seconds']:.3f}s")
    for setting, result in eye_results.items():
        print(setting, result["invalid"], result["legal_bodies"], result["palette"], selection_meta.get(setting))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--plants-only", action="store_true", help="run synthetic checks without opening Eye data")
    if parser.parse_args().plants_only:
        planted = controls.plants()
        print(f"{len(planted)} packets, {sum(row['panels'] for row in planted)} panels passed")
    else:
        run()


if __name__ == "__main__":
    main()
