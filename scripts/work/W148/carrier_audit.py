"""Audit the distributed-escape generator and every full-width copy match."""

from collections import Counter, defaultdict
import json
import time

from carrier import ARMS, BASE, CASES, EXPERIMENT, PREDICTIONS, REFERENCE, TRAINING
from common import LABELS, LENGTHS, OUTPUT, SOURCE, case_directory, dump, load, sha
from offset_audit import predecessor_distances
from replay import CONFLICT_GRAPH, RUN, mask_parser, normalized_runes, replay_encoding
from wider import audit_fits


def independent_reference(runes, sealed):
    bank = {}
    stats = {}
    for width in range(25, 35):
        members = defaultdict(set)
        count = 0
        for rune, text in enumerate(runes, start=1):
            earliest = 0
            for stop, letter in enumerate(text, start=1):
                if stop > 1 and letter == text[stop - 2]:
                    earliest = stop - 1
                if stop - earliest >= width:
                    members[predecessor_distances(text[stop - width:stop])].add(rune)
                    count += 1
        prior = sealed[str(width)]
        assert prior["windows"] == count
        assert {predecessor_distances(bytes.fromhex(key)): set(runes)
                for key, runes in prior["patterns"].items()} == members
        bank[width] = members
        stats[width] = {"windows": count, "signatures": len(members)}
    return bank, stats


def replay_background(base, events, removed, pool):
    length = len(base["glyphs"])
    shifts = [len(event["markers"]) + len(event["filler"]) for event in events]
    assert sum(shifts) == removed
    physical = [None] * length
    pool = set(pool)
    for index, event in enumerate(events):
        start = event["gap"] + sum(shifts[:index])
        mid = start + len(event["markers"])
        end = start + shifts[index]
        assert set(event["markers"]) <= pool
        assert not set(event["filler"]) & pool
        assert len(event["markers"]) == len(event["filler"])
        assert 1 <= event["gap"] < length - removed
        assert event["filler"][-1] != base["glyphs"][event["gap"]]
        physical[start:mid], physical[mid:end] = event["markers"], event["filler"]
    map_positions = [i for i, glyph in enumerate(physical) if glyph is None]
    assert len(map_positions) == length - removed
    for pos, glyph in zip(map_positions, base["glyphs"]):
        physical[pos] = glyph
    assert all(a != b for a, b in zip(physical, physical[1:]))
    site = base["span"]
    if site:
        assert events[0]["gap"] < site[0] < site[1] < events[1]["gap"]
        span = [map_positions[site[0]], map_positions[site[1]]]
    else:
        span = None
    return {"glyphs": physical, "span": span, "width": base["width"]}, map_positions


def independent_windows(body, pool, mode):
    glyphs = body["glyphs"]
    dead = mask_parser(glyphs, pool, mode, None)
    if dead is None:
        return {}
    kept = [i for i in range(len(glyphs)) if i not in dead]
    marker_starts = [match.start() for match in RUN.finditer(bytes(glyph in pool for glyph in glyphs))]
    width = body["width"]
    marked = defaultdict(list)
    for start in range(len(kept) - width + 1):
        window = kept[start:start + width]
        if sum(window[0] < mark < window[-1] for mark in marker_starts) == 2:
            marked[predecessor_distances([glyphs[pos] for pos in window])].append(window)
    return marked


def audit_prediction(panel, report, pool, true_positions, mode, members, excluded):
    assert report["pool"] == pool
    candidates = []
    if pool is not None:
        a, b = [independent_windows(body, set(pool), mode) for body in panel]
        candidates = sorted(([x, y], key) for key in a.keys() & b.keys() for x in a[key] for y in b[key])
    assert report["matches"] == [pair for pair, _ in candidates]
    with_reference = []
    rune_excluded = []
    for pair, key in candidates:
        left, right = [[body["glyphs"][pos] for pos in positions]
                       for body, positions in zip(panel, pair)]
        assert CONFLICT_GRAPH(left, right)[0] == ()
        sources = members.get(key, set())
        if sources:
            with_reference.append(pair)
        if sources - {excluded}:
            rune_excluded.append(pair)
    assert report["with_reference"] == with_reference
    assert report["rune_excluded"] == rune_excluded
    return {"true_in_menu": true_positions in report["matches"],
            "matches": len(candidates), "source_free_exact": report["matches"] == [true_positions],
            "ref_matches": len(with_reference), "ref_exact": with_reference == [true_positions],
            "excluded_matches": len(rune_excluded), "excluded_exact": rune_excluded == [true_positions]}


def audit():
    t0 = time.monotonic()
    manifest = load(BASE / "manifest.json")
    assert manifest["source_sha256"] == sha(SOURCE)
    for path, digest in manifest["files_sha256"].items():
        assert sha(BASE / path) == digest
    fits, prediction, reference = load(TRAINING), load(PREDICTIONS), load(REFERENCE)
    assert prediction["training_sha256"] == sha(TRAINING)
    assert prediction["reference_sha256"] == sha(REFERENCE)
    runes = normalized_runes()
    index, index_stats = independent_reference(runes, reference)
    checks, results, templates = Counter(), [], set()
    for case in range(CASES):
        raw = load(case_directory(EXPERIMENT, "truth", case) / "key.json")
        true_pool = raw["pool"]
        fragment = raw["fragments"][-1]
        width, rune = len(fragment["source"]), fragment["rune"]
        assert width == 25 + case % 10 and rune == 3 + case % 24
        assert fragment["source"] not in templates
        templates.add(fragment["source"])
        for item in raw["fragments"]:
            start = item["offset"]
            text = item["source"]
            assert runes[item["rune"] - 1][start:start + len(text)] == text
            assert all(a != b for a, b in zip(text, text[1:]))
        signatures = Counter()
        row = {"width": width, "source_rune": rune, "pool": true_pool}
        for arm in ARMS:
            training, held = [load(case_directory(EXPERIMENT, split, case) / f"{arm}.json")
                              for split in ("training", "withheld")]
            expected_positions = []
            case_manifest = {**manifest, "fragments": raw["fragments"]}
            histograms = []
            for i, (body, latent) in enumerate(zip(training + held, raw["bodies"])):
                proof = replay_encoding(latent["base"][arm], latent["key"], arm,
                                        {"pool": true_pool, "body": i}, runes, case_manifest)
                observed, mapping = replay_background(latent["base"][arm], latent["background"],
                                                       latent["trimmed"], true_pool)
                assert observed["glyphs"] == body["glyphs"] and observed["width"] == body["width"]
                if i < 7:
                    assert observed["span"] == body["span"]
                else:
                    assert "span" not in body
                    expected_positions.append([mapping[pos] for pos in proof[0]])
                histograms.append(Counter(observed["glyphs"]))
                checks["replayed_cells"] += LENGTHS[i]
                checks["background_bursts"] += len(latent["background"])
                if latent["key"]["copy_index"] is not None:
                    left_clean = latent["key"]["split"]
                    right_clean = len(latent["key"]["alias_picks"]) - left_clean
                    right_clean -= latent["trimmed"] + latent["key"]["trimmed_carrier"]
                    assert min(left_clean, right_clean) >= 12
            signatures[arm] = histograms
            selected = fits[case][arm]
            checks["triple_eq_checks"] += audit_fits(training, selected)
            pool = selected["fits"]["copies"]["winner"]
            row[arm] = {"right_pool": pool == true_pool, "ties": len(selected["fits"]["copies"]["top"]),
                        "shortlist": selected["shortlist"]}
            for mode in ("linked", "constant"):
                row[arm][mode] = audit_prediction(held, prediction["cases"][case][arm][mode], pool,
                                                expected_positions, mode, index[width], rune)
        assert signatures["linked"] == signatures["permuted"]
        results.append(row)
    summary = {}
    for arm in ARMS:
        summary[arm] = {"right_pool": sum(row[arm]["right_pool"] for row in results)}
        for mode in ("linked", "constant"):
            entries = [row[arm][mode] for row in results]
            summary[arm][mode] = {field: sum(row[field] for row in entries)
                                  for field in ("true_in_menu", "source_free_exact", "ref_exact", "excluded_exact")}
            summary[arm][mode].update({
                "unique_reference": sum(row["ref_matches"] == 1 for row in entries),
                "unique_source_free": sum(row["matches"] == 1 for row in entries),
                "multiple_source_free": sum(row["matches"] > 1 for row in entries),
                "unique_excluded": sum(row["excluded_matches"] == 1 for row in entries),
            })
    enough = sum(row["linked"]["right_pool"] and row["linked"]["linked"]["true_in_menu"] for row in results)
    exact = sum(row["linked"]["right_pool"] and row["linked"]["linked"]["ref_exact"] for row in results)
    wins = [i for i, row in enumerate(results) if row["linked"]["right_pool"]
            and row["linked"]["linked"]["ref_exact"] and not row["linked"]["constant"]["ref_exact"]]
    summary["exact_pool_and_true_pair_in_menu"] = enough
    summary["exact_pool_and_ref"] = exact
    summary["wins_equal_removal"] = wins
    summary["qualified"] = (enough >= 72 and exact >= 72
                            and summary["permuted"]["linked"]["unique_reference"] <= 8 and len(wins) >= 48)
    receipt = {"summary": summary, "checks": checks, "rows": results, "index": index_stats,
               "training_sha256": sha(TRAINING), "prediction_sha256": sha(PREDICTIONS),
               "reference_sha256": sha(REFERENCE), "manifest_sha256": sha(BASE / "manifest.json"),
               "seconds": time.monotonic() - t0}
    dump(OUTPUT / "carrier.json", receipt)
    print(json.dumps({**summary, "seconds": receipt["seconds"]}, sort_keys=True))


if __name__ == "__main__":
    audit()
