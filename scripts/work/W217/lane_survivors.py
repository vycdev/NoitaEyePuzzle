"""Re-encrypt and read only the predeclared literal one-orientation survivors."""

import json
from collections import Counter
from pathlib import Path
from time import perf_counter

from trial import ALPHABET, BULK, LANES, RESULTS, dump, identity, load_inputs, protocol_hash
from walks import ARMS, BROAD, SIGNS, accept_masks, observations, physical_plan, stream_plan, walks


TITLE = "### Follow-up 10 — Read the eight inventory-compatible literal strands"


def intersections(cells, accepts, size):
    results = []
    for lane in (0, 1):
        survivors = (1 << size) - 1
        for cell in cells:
            if cell[0] == lane:
                survivors &= accepts(*cell)[1]
                if not survivors:
                    break
        results.append(survivors)
    return results


def select(cases, panels, chart, envelope):
    chart_rank = {glyph: rank for rank, glyph in enumerate(chart)}
    hits = [{"count": 0, "max_for_one_declaration": 0, "read": []} for _ in cases]
    for arm in ARMS:
        variants = tuple(walks(word) for word in arm.words)
        plans = [physical_plan(panel, arm) for panel in panels]
        assert plans == [stream_plan(panel, arm) for panel in panels]
        packets = [[observations(raw, plan, arm.words, arm.schedule.drop_raw, chart_rank)
                    for raw, plan in zip(packet, plans)] for packet in cases]
        for signs in SIGNS:
            size, accepts = accept_masks(variants, signs)
            for index, (packet, summary) in enumerate(zip(packets, hits)):
                found = []
                counts = Counter()
                for body, cells in enumerate(packet):
                    masks = intersections(cells, accepts, size)
                    if index == 0:
                        expected = envelope[arm.label, signs]["bodies"][panels[body].name]
                        assert [bin(mask).count("1") for mask in masks] == [expected[i]["zeros"] for i in (0, 1)]
                    for lane, mask in enumerate(masks):
                        while mask:
                            bit = mask & -mask
                            declaration = bit.bit_length() - 1
                            counts[declaration, lane] += 1
                            found.append((declaration, body, lane))
                            mask ^= bit
                if found:
                    summary["count"] += len(found)
                    summary["max_for_one_declaration"] = max(summary["max_for_one_declaration"], max(counts.values()))
                needed = len(found) if index == 0 else max(0, 16 - len(summary["read"]))
                for declaration, body, lane in sorted(found)[:needed]:
                    up, down = divmod(declaration, len(variants[1]))
                    words = (variants[0][up], variants[1][down])
                    summary["read"].append((arm, signs, words, body, lane))
    return hits


def decode_and_verify(panels, packet, chart, arm, signs, words):
    chart_rank = {glyph: rank for rank, glyph in enumerate(chart)}
    output = []
    drop = arm.schedule.drop_raw
    own_sign, feed_sign = signs
    for panel, raw in zip(panels, packet):
        steps = stream_plan(panel, arm)
        numeric = tuple(chart_rank[glyph] for glyph in raw[drop:])
        decoded = []
        for current, (lane, tick, driver, prior) in zip(numeric, steps):
            own, feed = words[lane], words[driver]
            past = 0 if prior is None else numeric[prior]
            decoded.append((current - own_sign * own[tick % len(own)]
                            - feed_sign * feed[past % len(feed)]) % 83)
        reencrypted = []
        for p, (lane, tick, driver, prior) in zip(decoded, physical_plan(panel, arm)):
            clock_ring, opposing_ring = words[lane], words[driver]
            simulated_past = 0 if prior is None else reencrypted[prior]
            choices = (clock_ring[tick % len(clock_ring)],
                       opposing_ring[simulated_past % len(opposing_ring)])
            reencrypted.append((p + sum(a * b for a, b in zip(signs, choices))) % 83)
        assert (*raw[:drop], *(chart[c] for c in reencrypted)) == raw
        physical_lanes = tuple(tri.lane for tri in panel.physical[drop:])
        strands = tuple(tuple(rank for rank, actual in zip(decoded, physical_lanes) if actual == lane)
                        for lane in (0, 1))
        output.append(strands)
    return output


def inspect(panel_tuple, packet, chart, found):
    replayed, inspected = {}, []
    for arm, signs, words, body, lane in found:
        key = (arm, signs, words)
        if key not in replayed:
            replayed[key] = decode_and_verify(panel_tuple, packet, chart, *key)
        strand = replayed[key][body][lane]
        assert set(strand) <= BROAD
        inspected.append({"arm": arm.label, "signs": signs,
                          "words": ["".join(ALPHABET[x] for x in word) for word in words],
                          "body": panel_tuple[body].name, "lane": LANES[lane],
                          "text": "".join(ALPHABET[rank] for rank in strand)})
    return inspected, len(replayed) * len(panel_tuple)


def main():
    start = perf_counter()
    panels, chart = load_inputs()
    source = BULK / "typed_nulls.jsonl"
    envelope_path = RESULTS / "lane_envelope.json"
    nulls = [tuple(tuple(raw) for raw in json.loads(line)["raw"])
             for line in source.read_text(encoding="utf-8").splitlines()]
    packets = [tuple(panel.raw for panel in panels), *nulls]
    prior = {(row["arm"], tuple(row["signs"])): row for row in json.loads(envelope_path.read_text())["menu"]}
    hits = select(packets, panels, chart, prior)
    eye, eye_replays = inspect(panels, packets[0], chart, hits[0]["read"])
    sample_index = next((i for i in range(1, len(hits)) if hits[i]["count"]), None)
    sample, sample_replays = (inspect(panels, packets[sample_index], chart, hits[sample_index]["read"])
                              if sample_index is not None else ([], 0))
    out = BULK / "lane_survivor_readout.txt"
    out.write_text("\n".join(f"{part} {row['arm']} {row['body']} {row['lane']} |{row['text']}|"
                             for part, rows in (("Eye", eye), (f"null{sample_index}", sample))
                             for row in rows) + "\n", encoding="utf-8")
    receipt = {"protocol_sha256": protocol_hash(TITLE),
               "files": [identity(p) for p in (Path(__file__), source, envelope_path, out)],
               "menu": sum(row["settings"] for row in prior.values()), "eye": hits[0]["count"],
               "different_eye_strands": len({row["text"] for row in eye}), "replayed_eye_bodies": eye_replays,
               "replayed_null_bodies": sample_replays, "sample_null_packet": sample_index,
               "sample_null_strands": len(sample),
               "eye_metadata": [{k: v for k, v in row.items() if k != "text"} for row in eye],
               "counts": [{k: v for k, v in row.items() if k != "read"} for row in hits]}
    dump(RESULTS / "lane_survivors.json", receipt)
    print(json.dumps({"wall_seconds": perf_counter() - start, "eye": len(eye),
                      "different_eye_strands": receipt["different_eye_strands"],
                      "null_packets_with_hits": sum(bool(row["count"]) for row in hits[1:]),
                      "null_sample_count": len(sample), "eye_replay": eye_replays}))


if __name__ == "__main__":
    main()
