"""Independently replay synthetic encodings, training rankings and sealed prediction scores."""

from collections import Counter
import hashlib
from itertools import combinations, product
import json
import re
import runpy
import sys
import time
import unicodedata

from common import (
    CASES, COPY_WIDTHS, GENERATED, LABELS, LENGTHS, LETTERS, OUTPUT, ROOT, SOURCE,
    TRAIN_BODIES, case_directory, dump, load, sha,
)


RUN = re.compile(b"\x01+")
ARMS = ("linked", "permuted")
MODES = ("linked", "constant")
CONFLICT_GRAPH = runpy.run_path(str(ROOT / "scripts/work/W074/replay.py"))["graph"]


def normalized_runes():
    runes = []
    for line in SOURCE.read_text(encoding="utf-8").splitlines():
        if line.startswith("*** END OF"):
            break
        if line.startswith("  ") and line.strip().endswith(" runo"):
            runes.append([])
        elif runes:
            runes[-1].extend(letter for letter in unicodedata.normalize("NFC", line.upper())
                             if letter in LETTERS)
    assert len(runes) == 50
    return ["".join(rune) for rune in runes]


def mask_parser(glyphs, pool, mode, span):
    mask = bytes(glyph in pool for glyph in glyphs)
    matches = list(RUN.finditer(mask))
    sizes = [len(match[0]) for match in matches]
    if not sizes:
        return set()
    if max(sizes) > 4:
        return None
    if isinstance(mode, (tuple, list)):
        sizes = [mode[size - 1] for size in sizes]
    elif mode == "constant":
        length_plus, length_mod = divmod(sum(sizes), len(sizes))
        sizes = [length_plus + (i >= len(sizes) - length_mod) for i in range(len(sizes))]

    removed = set()
    for match, size in zip(matches, sizes):
        end = match.end() + size
        if end > len(mask) or b"\x01" in mask[match.end():end]:
            return None
        if span is not None and any(match.start() < edge < end for edge in span):
            return None
        removed.update(range(match.start(), end))
    return removed


def reduced(body, pool, mode):
    if pool is None:
        return None
    removed = mask_parser(body["glyphs"], set(pool), mode, body["span"])
    if removed is None:
        return None
    span = body["span"]
    positions = [pos for pos in range(*span) if pos not in removed] if span else []
    return {"positions": positions, "glyphs": [body["glyphs"][i] for i in positions]}


def pair_arrows(a, b, width):
    if a is None or b is None or len(a["glyphs"]) != width or len(b["glyphs"]) != width:
        return 0
    left, right = a["glyphs"], b["glyphs"]
    conflicts, _ = CONFLICT_GRAPH(left, right)
    if conflicts:
        return 0
    return len(set(zip(left, right)))


def tiny_oracle(glyphs, pool, mode):
    n = len(glyphs)
    starts = [i for i in range(n) if glyphs[i] in pool
              and (i == 0 or glyphs[i - 1] not in pool)]
    ends = [i + 1 for i in range(n) if glyphs[i] in pool
            and (i == n - 1 or glyphs[i + 1] not in pool)]
    widths = tuple(map(lambda x: x[1] - x[0], zip(starts, ends)))
    if not widths:
        return set()
    if max(widths) > 4:
        return None
    allocation = widths
    if mode == "constant":
        allocation = next(candidate for candidate in product(range(1, 5), repeat=len(widths))
                          if sum(candidate) == sum(widths) and max(candidate) - min(candidate) <= 1)
    legal_intervals = {(lo, hi + skip) for lo, hi, skip in zip(starts, ends, allocation)}
    # Exact-cover recursion on positions using singleton keeps and complete deletion blocks.
    def tile(pos):
        if pos == n:
            return set()
        if glyphs[pos] not in pool:
            return tile(pos + 1)
        options = [end for start, end in legal_intervals if start == pos and end <= n
                   and not any(pos < other < end for other in starts)]
        for end in options:
            suffix = tile(end)
            if suffix is not None:
                return set(range(pos, end)) | suffix
        return None
    return tile(0)


def tiny_controls():
    from fit import removed_blocks

    checks = Counter()
    for length in range(9):
        for glyphs in product(range(3), repeat=length):
            if any(a == b for a, b in zip(glyphs, glyphs[1:])):
                continue
            for cardinality in (1, 2):
                for pool in combinations(range(3), cardinality):
                    for mode in MODES:
                        expected = tiny_oracle(glyphs, set(pool), mode)
                        actual = removed_blocks(glyphs, set(pool), mode)
                        if actual is not None:
                            actual = {pos for lo, hi in actual for pos in range(lo, hi)}
                        assert actual == expected == mask_parser(glyphs, set(pool), mode, None)
                        checks["full"] += 1
                        checks["legal"] += expected is not None
                        if expected is not None:
                            for edge in range(1, length):
                                boundary = (edge, length)
                                clipped = removed_blocks(glyphs, set(pool), mode, boundary)
                                assert (clipped is None) == (mask_parser(glyphs, set(pool), mode, boundary)
                                                             is None)
                                checks["boundary"] += 1
    return dict(checks)


def replay_encoding(panel, truth, arm, case_info, runes, manifest):
    positions, spans = [], []
    labels = panel["glyphs"]
    pool = set(case_info["pool"])
    chart = truth["chart_order"]
    assert sorted(chart) == sorted(set(LABELS) - pool)
    primary = dict(zip(LETTERS, chart))
    alternatives = dict(zip(LETTERS, chart[len(LETTERS):]))
    thirds = dict(zip(manifest["alias_letters"], chart[2 * len(LETTERS):]))
    length = len(labels)
    alias_picks = truth["alias_picks"]
    offset = truth["carrier_offset"]
    corpus = runes[40 + case_info["body"]]
    carrier = []
    for letter, index in zip(corpus[offset:offset + len(alias_picks)], alias_picks):
        allowed = [primary[letter], alternatives[letter]]
        if letter in thirds:
            allowed.append(thirds[letter])
        assert index < len(allowed)
        carrier.append(allowed[index])
    split = truth["split"]
    bursts = truth["bursts"]
    order = truth[arm]["permutation"]
    assert order == (list(range(len(bursts))) if arm == "linked" else list(reversed(range(len(bursts)))))
    copy_index = truth["copy_index"]
    source = manifest["fragments"][copy_index]["source"] if copy_index is not None else ""
    copied = [primary[letter] for letter in source]
    fillers = [bursts[i]["filler"] for i in order]
    added = [len(burst["control"]) + len(fill) for burst, fill in zip(bursts, fillers)]
    filler_law = manifest.get("filler_law", (1, 2, 3, 4))
    gaps = [burst["gap"] for burst in bursts]
    assert gaps == sorted(set(gaps))
    assert all(1 <= gap < len(source) for gap in gaps)
    assert sum(added) == truth["trimmed_carrier"] <= len(carrier) - split
    assert len(bursts) == (manifest["burst_count"] if source else 0)

    physical = [None] * length
    for i, glyph in enumerate(copied):
        pos = split + i + sum(step for gap, step in zip(gaps, added) if gap <= i)
        physical[pos] = glyph
        positions.append(pos)
    for i, burst in enumerate(bursts):
        start = split + gaps[i] + sum(added[:i])
        markers = burst["control"]
        fill = fillers[i]
        mid = start + len(markers)
        end = mid + len(fill)
        assert 1 <= len(markers) <= 4 and len(burst["filler"]) == filler_law[len(markers) - 1]
        assert set(markers) <= pool and not (set(fill) & pool)
        assert not any(a == b for a, b in zip(markers, markers[1:]))
        assert all(glyph is None for glyph in physical[start:end])
        physical[start:end] = markers + fill
        spans.append([start, mid, end])
    synthetic_copy_end = split + len(source) + sum(added)
    assert panel["span"] == ([split, synthetic_copy_end] if source else None)
    assert panel["width"] == len(source)
    assert all(cell is not None for cell in physical[split:synthetic_copy_end])
    end_carrier = len(carrier) - sum(added)
    untrimmed = carrier[:split] + copied + carrier[split:]
    assert all(a != b for a, b in zip(untrimmed, untrimmed[1:]))
    physical[:split] = carrier[:split]
    physical[synthetic_copy_end:] = carrier[split:end_carrier]
    assert len(physical) == LENGTHS[case_info["body"]] and physical == labels
    assert not any(a == b for a, b in zip(labels, labels[1:]))
    assert positions == truth[arm]["copy_positions"]
    assert spans == truth[arm]["event_spans"]
    if arm == "linked":
        observed = reduced(panel, pool, filler_law)
        assert observed == {"positions": positions, "glyphs": copied}
    return positions, copied, spans


def training_replay(panel, mode, stored):
    counts = Counter(glyph for body in panel for glyph in body["glyphs"])
    menu = [glyph for glyph, count in sorted(counts.items(), key=lambda row: (row[1], row[0]))[:16]]
    assert menu == stored["menu"]
    digest = hashlib.sha256()
    histogram = Counter()
    best = (0, 0)
    tops = []
    for pool in combinations(sorted(menu), 3):
        reductions = [reduced(body, pool, mode) for body in panel]
        legal = None not in reductions
        arrows = [pair_arrows(reductions[i], reductions[i + 1], panel[i]["width"])
                  for i in (0, 2, 4)] if legal else []
        score = (len([arrow for arrow in arrows if arrow]), sum(arrows))
        digest.update((",".join(map(str, (*pool, int(legal), *score))) + "\n").encode())
        histogram[legal] += 1
        if score > best:
            best, tops = score, [list(pool)]
        elif score == best and score[0]:
            tops.append(list(pool))
    assert sum(histogram.values()) == stored["rows"]
    assert histogram[True] == stored["legal"]
    assert list(best) == stored["best"]
    assert len(tops) == stored["ties"]
    assert (tops[0] if len(tops) == 1 else None) == stored["winner"]
    assert digest.hexdigest() == stored["score_sha256"]
    return counts


def audit_prediction(panel, truths, pool, mode, report):
    expected = [reduced(body, pool, mode) for body in panel]
    arrows = pair_arrows(expected[0], expected[1], panel[0]["width"])
    assert report == {"pool": pool, "reductions": expected, "arrows": arrows}
    exact = [observed == {"positions": truth[0], "glyphs": truth[1]}
             for observed, truth in zip(expected, truths)]
    return {"exact": sum(exact), "anonymous": bool(arrows)}


def menu_outcome(fit, pool):
    if not set(pool) <= set(fit["menu"]):
        return "outside_menu"
    if not fit["best"][0]:
        return "no_support"
    if fit["ties"] > 1:
        return "tie"
    if fit["winner"] != pool:
        return "wrong"
    return "right"


def summarize(rows, menu_stats):
    summary = {}
    for arm in ARMS:
        mode_rows = [row[arm] for row in rows]
        for mode in MODES:
            subset = [row[mode] for row in mode_rows]
            dispositions = Counter(row["outcome"] for row in subset)
            summary[f"{arm}:{mode}"] = {
                "coverage": sum(row["coverage"] for row in subset),
                "disposition": dict(dispositions),
                "selected": sum(row["selected"] for row in subset),
                "right_pool": sum(row["outcome"] == "right" for row in subset),
                "anonymous": sum(row["anonymous"] for row in subset),
                "exact_both": sum(row["exact"] == 2 for row in subset),
                "qualify": sum(row["qualify"] for row in subset),
            }
    wins = [i for i, row in enumerate(rows)
            if row["linked"]["linked"]["qualify"]
            and max(row["linked"]["constant"]["exact"], row["linked"]["constant_linked_pool"]["exact"]) < 2]
    summary["linked_wins"] = wins
    summary["anonymous_decoy_positives"] = summary["permuted:linked"]["anonymous"]
    summary["qualifies_w148"] = (summary["linked:linked"]["qualify"] >= 18
                                 and summary["permuted:linked"]["qualify"] <= 2
                                 and len(wins) >= 12)
    summary.update(menu_stats)
    return summary


def evaluate(experiment):
    t0 = time.monotonic()
    destination = GENERATED / experiment
    trained = load(destination / "learned.json")
    predicted = load(destination / "predicted.json")
    assert predicted["training_seal_sha256"] == sha(destination / "learned.json")
    manifest = load(destination / "manifest.json")
    assert sha(SOURCE) == manifest["source_sha256"]
    for path, digest in manifest["files_sha256"].items():
        assert sha(destination / path) == digest
    runes = normalized_runes()
    for width, fragment in zip(COPY_WIDTHS, manifest["fragments"]):
        offset = fragment["offset"]
        assert (runes[fragment["rune"] - 1][offset:offset + width] == fragment["source"]
                and all(a != b for a, b in zip(fragment["source"], fragment["source"][1:])))
    rows = []
    menu_stats = Counter()
    for case in range(CASES):
        row = {}
        starts = {}
        truth = load(case_directory(experiment, "truth", case) / "key.json")
        pool = truth["pool"]
        for arm in ARMS:
            training = load(case_directory(experiment, "training", case) / f"{arm}.json")
            withheld = load(case_directory(experiment, "withheld", case) / f"{arm}.json")
            sheet = training + withheld
            replays = [replay_encoding(body, key, arm, {"body": i, "pool": pool}, runes, manifest)
                       for i, (body, key) in enumerate(zip(sheet, truth["bodies"]))]
            starts[arm] = [Counter(body["glyphs"]) for body in sheet]
            evaluations = {}
            case_fits = trained["cases"][case][arm]
            for mode in MODES:
                fit = case_fits[mode]
                counts = training_replay(training, mode, fit)
                trial = predicted["cases"][case][arm][mode]
                evaluation = audit_prediction(withheld, replays[-2:], fit["winner"], mode, trial)
                evaluation.update({"outcome": menu_outcome(fit, pool),
                                   "coverage": set(pool) <= set(fit["menu"]),
                                   "selected": fit["winner"] is not None,
                                   "qualify": fit["winner"] == pool and evaluation["anonymous"]
                                   and evaluation["exact"] == 2})
                evaluations[mode] = evaluation
            evaluations["constant_linked_pool"] = audit_prediction(
                withheld, replays[-2:], case_fits["linked"]["winner"], "constant",
                predicted["cases"][case][arm]["constant_linked_pool"],
            )
            oracle = {}
            for mode in MODES:
                reductions = [reduced(body, pool, mode) for body in withheld]
                exact = sum(observed == {"positions": key[0], "glyphs": key[1]}
                            for observed, key in zip(reductions, replays[-2:]))
                oracle[mode] = {"exact": exact,
                                "anonymous": bool(pair_arrows(*reductions, withheld[0]["width"]))}
            evaluations["supplied_pool"] = oracle
            row[arm] = evaluations
            rank = sorted(counts, key=lambda glyph: (counts[glyph], glyph))
            row["pool"] = pool
            row["pool_counts"] = [counts[glyph] for glyph in pool]
            row["pool_ranks"] = [rank.index(glyph) + 1 if glyph in counts else None for glyph in pool]
        assert starts["linked"] == starts["permuted"]
        unequal = [len(body["bursts"][0]["control"]) != len(body["bursts"][1]["control"])
                   for body in truth["bodies"] if body["bursts"]]
        menu_stats["unequal_length_swaps"] += sum(unequal)
        menu_stats["held_out_unequal_swaps"] += sum(unequal[-2:])
        menu_stats["held_out_packets_with_unequal_swap"] += any(unequal[-2:])
        menu_stats["pool_missing_from_observed_training"] += None in row["pool_ranks"]
        rows.append(row)
    summary = summarize(rows, dict(menu_stats))
    receipt = {"summary": summary, "rows": rows, "manifest_sha256": sha(destination / "manifest.json"),
               "fragments": manifest["fragments"], "source_sha256": manifest["source_sha256"],
               "training_sha256": sha(destination / "learned.json"),
               "predicted_sha256": sha(destination / "predicted.json"),
               "independent_fit_rows": CASES * len(ARMS) * len(MODES) * 560,
               "independent_encoding_cells": CASES * len(ARMS) * sum(LENGTHS),
               "seconds": time.monotonic() - t0}
    dump(OUTPUT / f"{experiment}.json", receipt)
    print(json.dumps({**summary, "seconds": receipt["seconds"]}, sort_keys=True))


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("usage: replay.py tiny|experiment")
    if sys.argv[1] == "tiny":
        before = time.monotonic()
        result = tiny_controls()
        result["seconds"] = time.monotonic() - before
        dump(OUTPUT / "tiny.json", result)
        print(json.dumps(result, sort_keys=True))
    else:
        evaluate(sys.argv[1])
