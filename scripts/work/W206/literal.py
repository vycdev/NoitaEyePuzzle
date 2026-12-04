"""Conditional literal recurrence test on fresh adjacency-matched synthetic fibers."""
from __future__ import annotations

import argparse
from base64 import b64decode, b64encode
from collections import Counter, defaultdict
import gzip
from itertools import accumulate
import json
import random
import re
from time import perf_counter

import clock_control as clock
import replay
import screen
from transitions import draw_from_fibers, prepare_fibers

WIDTHS = (3, 4, 5)
DRAWS = 200
SIZE = 32


def stream(language, role):
    return random.Random(f"W206:literal:{language}:{role}")


def opportunities(layouts, widths=WIDTHS):
    addresses = []
    for layout in layouts:
        free = set(layout.free)
        addresses.append([tuple(i for i in layout.free if all(i + j in free for j in range(1, width)))
                          for width in widths])
    return addresses


def repeat_counts(packet, positions, widths=WIDTHS):
    summed = [0] * len(widths)
    for row, address_lists in zip(packet, positions):
        for j, (width, addresses) in enumerate(zip(widths, address_lists)):
            groups = defaultdict(list)
            for i in addresses:
                word = row[i:i + width]
                starts = groups[word]
                for earlier in starts:
                    if i - earlier < width:
                        break
                    summed[j] += 1
                starts.append(i)
    return summed


def score(packet, positions):
    return {"raw": repeat_counts(packet, positions),
            "inverse": repeat_counts(clock.inverse(packet), positions)}


def pack(rows):
    return b64encode(b"".join(rows)).decode("ascii")


def unpack(stream):
    raw = b64decode(stream, validate=True)
    offsets = (0, *accumulate(screen.LENGTHS))
    assert len(raw) == offsets[-1]
    return [raw[a:b] for a, b in zip(offsets, offsets[1:])]


def grade(plant, draws):
    report = {}
    for representation in ("raw", "inverse"):
        plant_score = sum(plant[representation])
        pseudo_score = sum(draws[0][representation])
        bank = [sum(row[representation]) for row in draws[1:]]
        plant_tail = 1 + sum(x >= plant_score for x in bank)
        pseudo_tail = 1 + sum(x >= pseudo_score for x in bank)
        report[representation] = {
            "plant_count": plant[representation], "pseudo_parent_count": draws[0][representation],
            "ref_total_range": [min(bank), max(bank)], "authentic_tail": plant_tail,
            "pseudo_parent_tail": pseudo_tail, "denominator": DRAWS,
            "authentic_hit": plant_tail <= 5, "pseudo_parent_hit": pseudo_tail <= 5,
        }
    return report


def run_language(language, layouts, addresses):
    runes, source = screen.read_runes(language)
    specs = clock.fresh_windows(language, runes, "hold", range(25, 50), skip=720,
                                count=SIZE, seed_fn=stream)
    packets = []
    for packet_id, spec in enumerate(specs):
        record = clock.parent_record(language, packet_id + 100, spec, runes, layouts, seed_fn=stream)
        if record["status"] != "ok":
            packets.append(record)
            continue
        parent = tuple(bytes(body) for body in record.pop("edited"))
        record["parent"] = pack(parent)
        fibers, _ = prepare_fibers(parent, layouts)
        rng = stream(language, f"packet:{packet_id}:fiber")
        samples = []
        values = []
        attempts = 0
        for _ in range(DRAWS):
            drawn, count = draw_from_fibers(parent, fibers, rng)
            attempts += count
            if drawn is None:
                record["status"] = "fiber_cap"
                break
            samples.append(pack(drawn))
            values.append(score(drawn, addresses))
        record.update(draw_attempts=attempts, saved_draws=len(samples), samples=samples, counts=values)
        if record["status"] == "ok":
            record["scores"] = grade(score(parent, addresses), values)
        packets.append(record)
    valid = [packet for packet in packets if packet["status"] == "ok"]
    counts = {}
    for rep in ("raw", "inverse"):
        hits = sum(record["scores"][rep]["authentic_hit"] for record in valid)
        controls = sum(record["scores"][rep]["pseudo_parent_hit"] for record in valid)
        counts[rep] = {"authentic": hits, "pseudo_parent": controls, "total": len(valid),
                       "pass": len(valid) == SIZE and hits >= 24 and controls <= 2}
    compact = {"source": source, "counts": counts, "rows": [
        {k: v for k, v in record.items() if k not in ("parent", "rank_images", "edits", "samples", "counts")}
        for record in packets
    ]}
    return packets, compact


def main():
    start = screen.utc()
    tick = perf_counter()
    layouts = screen.make_layout(screen.read_canonical())
    addresses = opportunities(layouts)
    bulk, compact = {}, {"started_utc": start, "editions": {}}
    for language in screen.ALPHABETS:
        bulk[language], compact["editions"][language] = run_language(language, layouts, addresses)
    compact["bulk"] = screen.seal_packets("literal", bulk)
    compact["runtime_seconds"] = perf_counter() - tick
    compact["ended_utc"] = screen.utc()
    screen.save_json(screen.RESULT / "literal.json", compact)
    print(json.dumps({lang: values["counts"] for lang, values in compact["editions"].items()}, indent=2))


def direct_repeat_counts(packet, masks, widths=WIDTHS):
    totals = [0] * len(widths)
    for wire, mask in zip(packet, masks):
        free = "".join("0" if blocked else "1" for blocked in mask)
        for k, width in enumerate(widths):
            segment = "1" * width
            a = free.find(segment)
            while a >= 0:
                word = wire[a:a + width]
                b = wire.find(word, a + width)
                while b >= 0:
                    if free.startswith(segment, b):
                        totals[k] += 1
                    b = wire.find(word, b + 1)
                a = free.find(segment, a + 1)
    return totals


def direct_ranks(packet):
    return [bytes((83 + c - i) % 83 for i, c in enumerate(row)) for row in packet]


def graph_keys(wire, spans):
    return [(wire[a], wire[b - 1], Counter(zip(wire[a:b - 1], wire[a + 1:b]))) for a, b in spans]


def audit():
    start = screen.utc()
    tick = perf_counter()
    report = json.loads((screen.RESULT / "literal.json").read_text())
    blob = report["bulk"]
    encoded = (screen.ROOT / blob["path"]).read_bytes()
    assert replay.checksum(encoded) == {key: blob[key] for key in ("bytes", "sha256")}
    pairs = json.loads(gzip.decompress(encoded))
    canonical, masks, _ = replay.load_frame()
    earlier = [json.loads((screen.RESULT / f"{name}.json").read_text())
               for name in ("calibration", "clock", "transitions")]
    spans = []
    for flags in masks:
        validity = "".join("?" if fixed else "-" for fixed in flags)
        spans.append([(m.start(), m.end()) for m in re.finditer("-+", validity)])
    audit_report = {"started_utc": start, "editions": {}}
    for language, records in pairs.items():
        seen = set()
        for prior, key in zip(earlier, ("records", "rows", "rows")):
            for row in prior["editions"][language][key]:
                seen.update((rune, start // 136) for rune, start, _ in row["specs"])
        counts = {rep: {"authentic": 0, "pseudo_parent": 0}
                  for rep in ("raw", "inverse")}
        parent_count = control_count = fiber_checks = 0
        runes = replay.book_runes(language, report["editions"][language]["source"])
        for row, saved in zip(records, report["editions"][language]["rows"]):
            assert row["status"] == saved["status"]
            for rune, pos, _ in row["specs"]:
                tile = rune, pos // 136
                assert rune >= 25 and tile not in seen
                seen.add(tile)
            if row["status"] != "ok":
                continue
            parent = unpack(row["parent"])
            parent_ranks = direct_ranks(parent)
            replay.paired_audit({**row, "edited": parent, "template": parent}, canonical, masks,
                                language, runes)
            graph = [graph_keys(body, intervals) for body, intervals in zip(parent_ranks, spans)]
            parent_count += 1
            authentic = {"raw": direct_repeat_counts(parent, masks),
                         "inverse": direct_repeat_counts(parent_ranks, masks)}
            checked = []
            for serial, (sample, expected) in enumerate(zip(row["samples"], row["counts"])):
                current = unpack(sample)
                assert {g for phrase in current for g in phrase} == set(range(83))
                assert all(a != b for phrase in current for a, b in zip(phrase, phrase[1:]))
                for p, original, flags in zip(current, parent, masks):
                    assert all(p[i] == original[i] for i, fixed in enumerate(flags) if fixed)
                unclocked = direct_ranks(current)
                assert [graph_keys(body, intervals) for body, intervals in zip(unclocked, spans)] == graph
                fiber_checks += sum(map(len, spans))
                actual = {"raw": direct_repeat_counts(current, masks),
                          "inverse": direct_repeat_counts(unclocked, masks)}
                assert actual == expected, (language, row["id"], serial)
                checked.append(actual)
                control_count += 1
            assert len(checked) == 200
            for rep, expected in saved["scores"].items():
                assert authentic[rep] == expected["plant_count"]
                assert checked[0][rep] == expected["pseudo_parent_count"]
                for label, candidate in (("authentic", authentic), ("pseudo_parent", checked[0])):
                    values = sorted(sum(ref[rep]) for ref in checked[1:] + [candidate])
                    rank = len(values) - values.index(sum(candidate[rep]))
                    assert rank == expected[f"{label}_tail"]
                    assert (rank / 200 <= .025) == expected[f"{label}_hit"]
                    counts[rep][label] += int(rank / 200 <= .025)
        for rep in counts:
            for kind, n in counts[rep].items():
                assert n == report["editions"][language]["counts"][rep][kind]
        audit_report["editions"][language] = {
            "parents": parent_count, "matched_control_packets": control_count,
            "verified_source_run_fibers": fiber_checks, "independent_hit_counts": counts,
        }
    audit_report["status"] = "pass"
    audit_report["runtime_seconds"] = perf_counter() - tick
    audit_report["ended_utc"] = screen.utc()
    screen.save_json(screen.RESULT / "literal_replay.json", audit_report)
    print(json.dumps(audit_report, indent=2))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("phase", choices=("run", "replay"))
    options = parser.parse_args()
    if options.phase == "run":
        main()
    else:
        audit()
