"""Fresh source-rank-matched and ciphertext-matched controls for W206."""
from __future__ import annotations

from collections import Counter
import gzip
from fractions import Fraction
import json
import random
from statistics import median
from time import perf_counter

import replay
import screen

ARMS = ("edited", "before", "after")
REPRESENTATIONS = ("raw", "inverse")
HALF = 24


def stream(language, role):
    return random.Random(f"W206:clock:{language}:{role}")


def fresh_windows(language, runes, role, rune_ids, skip=216, count=HALF, seed_fn=stream):
    """Reuse the original shuffle order and allocate a fresh disjoint tile block."""
    tiles = [(index, start) for index in rune_ids for start in range(0, len(runes[index]) - screen.TILE + 1, screen.TILE)]
    screen.stream(language, role).shuffle(tiles)
    tiles = tiles[skip:skip + 9 * count]
    assert len(tiles) == 9 * count
    offsets = seed_fn(language, role)
    specs = []
    for packet_id in range(count):
        selection = []
        for body, length in enumerate(screen.LENGTHS):
            index, tile = tiles[9 * packet_id + body]
            selection.append((index, tile + offsets.randrange(screen.TILE - length + 1), length))
        specs.append(selection)
    return specs


def inverse(packet):
    return tuple(bytes((glyph - i) % 83 for i, glyph in enumerate(body)) for body in packet)


def before_control(parent, layouts, rng, cap=screen.CAP):
    """Independent uniform fixed-rank shuffles conditional on no doubles and support."""
    rank_rows = inverse(parent)
    ranks = [[row[i] for i in layout.free] for row, layout in zip(rank_rows, layouts)]
    partner = list(parent)
    calls = [0] * len(parent)
    unresolved = set(range(len(parent)))
    rejected_support = 0
    for round_number in range(1, cap + 1):
        for j in sorted(unresolved):
            positions, values = layouts[j].free, ranks[j]
            rng.shuffle(values)
            calls[j] += 1
            candidate = bytearray(parent[j])
            for i, value in zip(positions, values):
                candidate[i] = (value + i) % 83
            if screen.no_doubles(candidate):
                partner[j] = bytes(candidate)
                unresolved.remove(j)
        if unresolved:
            continue
        if set().union(*partner) == screen.GLYPH_SET:
            return tuple(partner), round_number, calls, rejected_support
        rejected_support += 1
        unresolved.update(range(len(parent)))
    return None, cap, calls, rejected_support


def parent_record(language, packet_id, specs, runes, layouts, seed_fn=stream):
    rng = seed_fn(language, f"packet:{packet_id}:rank")
    sources = [runes[r][start:start + size] for r, start, size in specs]
    record = {"id": packet_id, "specs": specs}
    for proposal in range(1, screen.CAP + 1):
        trials = [screen.plant_body(source, layout, len(screen.ALPHABETS[language]), rng)
                  for source, layout in zip(sources, layouts)]
        parent, images, edits = zip(*trials)
        if screen.legal(parent):
            return {**record, "status": "ok", "edited": [list(body) for body in parent],
                    "rank_images": images, "edits": edits, "parent_proposals": proposal}
    return {**record, "status": "parent_cap", "parent_proposals": screen.CAP}


def case(language, packet_id, specs, runes, layouts):
    record = parent_record(language, packet_id, specs, runes, layouts)
    if record["status"] != "ok":
        return record
    parent = tuple(bytes(body) for body in record["edited"])
    after, after_rounds, after_calls = screen.uniform_control(
        parent, layouts, stream(language, f"packet:{packet_id}:after")
    )
    before, before_rounds, before_calls, rejected_support = before_control(
        parent, layouts, stream(language, f"packet:{packet_id}:before")
    )
    record.update(after_rounds=after_rounds, before_rounds=before_rounds, after_draws=after_calls,
                  before_draws=before_calls, before_support_rejects=rejected_support)
    if after is None or before is None:
        record["status"] = "control_cap"
        return record
    record.update(before=[list(body) for body in before], after=[list(body) for body in after])
    record["features"] = {}
    record["rank_supports"] = {}
    for arm, packet in zip(ARMS, (parent, before, after)):
        revealed = inverse(packet)
        record["features"][arm] = {"raw": screen.feature_vector(packet, layouts),
                                   "inverse": screen.feature_vector(revealed, layouts)}
        record["rank_supports"][arm] = [len({row[i] for i in layout.free})
                                       for row, layout in zip(revealed, layouts)]
    return record


def compare(records, null, representation, half=HALF, minimum=18):
    """Same frozen median/MAD distance as the primary, using exact fractions."""
    if len(records) != 2 * half or any(row["status"] != "ok" for row in records):
        return {"pass": False, "reason": "acceptance cap"}
    arms = ("edited", null)
    fit = {arm: [row["features"][arm][representation] for row in records[:half]] for arm in arms}
    centers = {arm: [median(col) for col in zip(*matrix)] for arm, matrix in fit.items()}
    columns = zip(*(fit["edited"] + fit[null]))
    scales = [max(1, median(abs(x - median(col)) for x in col)) for col in columns]
    report = {"centers": centers, "scales": scales, "splits": {}}
    for split, batch in (("train", records[:half]), ("hold", records[half:])):
        report["splits"][split] = {}
        for arm, competitor in (arms, arms[::-1]):
            vectors = [row["features"][arm][representation] for row in batch]
            distances = [[sum(Fraction(abs(x - y)) / Fraction(s) for x, y, s in zip(v, centers[target], scales))
                          for target in (arm, competitor)] for v in vectors]
            report["splits"][split][arm] = {
                "correct": sum(a < b for a, b in distances),
                "ties": sum(a == b for a, b in distances),
                "total": len(vectors),
                "range": screen.range_by_column(vectors),
                "own_distance_range": [float(min(row[0] for row in distances)),
                                       float(max(row[0] for row in distances))],
            }
    report["pass"] = all(x["correct"] >= minimum for x in report["splits"]["hold"].values())
    return report


def run():
    started = screen.utc()
    tick = perf_counter()
    layouts = screen.make_layout(screen.read_canonical())
    compact = {"started_utc": started, "features": screen.FEATURE_NAMES, "editions": {}}
    packets = {}
    for language in screen.ALPHABETS:
        runes, source = screen.read_runes(language)
        first = fresh_windows(language, runes, "train", range(25))
        second = fresh_windows(language, runes, "hold", range(25, 50))
        rows = [case(language, j, spec, runes, layouts) for j, spec in enumerate(first + second)]
        comparisons = {
            f"{control}_{representation}": compare(rows, control, representation)
            for control in ("before", "after") for representation in REPRESENTATIONS
        }
        packets[language] = rows
        compact["editions"][language] = {"source": source, "scores": comparisons,
                                         "rows": [{key: value for key, value in row.items()
                                                   if key not in (*ARMS, "rank_images", "edits")} for row in rows]}
    compact["bulk"] = screen.seal_packets("clock", packets)
    compact["runtime_seconds"] = perf_counter() - tick
    compact["ended_utc"] = screen.utc()
    screen.save_json(screen.RESULT / "clock.json", compact)
    print(json.dumps({language: {name: {arm: row["correct"] for arm, row in result["splits"]["hold"].items()}
                                  if "splits" in result else result
                                  for name, result in data["scores"].items()}
                      for language, data in compact["editions"].items()}, indent=2))


def replay_clock():
    started = screen.utc()
    tick = perf_counter()
    compact = json.loads((screen.RESULT / "clock.json").read_text())
    spec = compact["bulk"]
    encoded = (screen.ROOT / spec["path"]).read_bytes()
    assert replay.checksum(encoded) == {key: spec[key] for key in ("bytes", "sha256")}
    packets = json.loads(gzip.decompress(encoded))
    primary = json.loads((screen.RESULT / "calibration.json").read_text())
    canonical, masks, _ = replay.load_frame()
    summary = {"started_utc": started, "editions": {}}
    for language, rows in packets.items():
        runes = replay.book_runes(language, compact["editions"][language]["source"])
        used_tiles = {(rune, start // 136) for row in primary["editions"][language]["records"]
                      for rune, start, _ in row["specs"]}
        for row in rows:
            for rune, start, _ in row["specs"]:
                tile = (rune, start // 136)
                assert tile not in used_tiles
                used_tiles.add(tile)
        feature_checks, source_matches, raw_matches = 0, 0, 0
        changed_before_raw_histograms, changed_after_rank_histograms = 0, 0
        for row, saved in zip(rows, compact["editions"][language]["rows"]):
            if row["status"] != "ok":
                assert row["status"] == saved["status"]
                continue
            assert row["features"] == saved["features"]
            matched, _ = replay.paired_audit({**row, "template": row["after"]}, canonical, masks, language, runes)
            raw_matches += matched
            before = row["before"]
            assert {g for body in before for g in body} == set(range(83))
            assert not any(a == b for body in before for a, b in zip(body, body[1:]))
            for original, flags, parent, candidate, post in zip(canonical, masks, row["edited"], before, row["after"]):
                assert all(candidate[i] == original[i] for i, blocked in enumerate(flags) if blocked)
                ranks = lambda body: Counter((c - i) % 83 for i, c in enumerate(body) if not flags[i])
                assert ranks(parent) == ranks(candidate)
                changed_before_raw_histograms += Counter(parent) != Counter(candidate)
                changed_after_rank_histograms += ranks(parent) != ranks(post)
                source_matches += 1
            for arm in ARMS:
                raw_values = row[arm]
                inverse_values = [[(value + 83 - i) % 83 for i, value in enumerate(body)] for body in raw_values]
                for rep, values in zip(REPRESENTATIONS, (raw_values, inverse_values)):
                    f, _ = replay.direct_features(values, masks)
                    assert f == row["features"][arm][rep]
                    feature_checks += 1
        summary["editions"][language] = {
            "independent_feature_vectors": feature_checks, "matched_raw_histograms": raw_matches,
            "matched_rank_histograms": source_matches, "changed_cipher_histograms_before": changed_before_raw_histograms,
            "changed_rank_histograms_after": changed_after_rank_histograms,
        }
    summary["status"] = "pass"
    summary["runtime_seconds"] = perf_counter() - tick
    summary["ended_utc"] = screen.utc()
    screen.save_json(screen.RESULT / "clock_replay.json", summary)
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("phase", choices=("run", "replay"))
    options = parser.parse_args()
    if options.phase == "run":
        run()
    else:
        replay_clock()
