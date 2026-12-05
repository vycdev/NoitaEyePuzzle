"""Frozen W328 follow-ups for layout ambiguity, strict transfer, and parser exposure."""

import argparse
from collections import Counter
import itertools
from pathlib import Path
import time

from metre import PARSERS, scan, syllabify
import replay
import screen


def block_totals(arms):
    return {rule: {arm: screen.total(rows, rule) for arm, rows in arms.items()}
            for rule in PARSERS}


def graded(totals, threshold):
    return all(
        scores["true"] >= 144
        and max(scores[arm] for arm in screen.ARMS[1:]) <= 16
        and 10 * (scores["true"] - scores["shifted"]) >= 192
        for scores in totals[threshold].values()
    )


def split_score(edges, n, splits):
    return sum(edges[i, j] for i, j in zip((0, *splits), (*splits, n)))


def histogram_dp(edges, n, required):
    """Count scores by growing four lines, forbidding edges across disclosed cuts."""
    previous = {0: Counter({0: 1})}
    for _ in range(4):
        following = {}
        for start, histogram in previous.items():
            stop = min((cut for cut in required if cut > start), default=n)
            for end in range(start + 1, stop + 1):
                target = following.setdefault(end, Counter())
                cost = edges[start, end]
                for score, count in histogram.items():
                    target[cost + score] += count
        previous = following
    return previous.get(n, Counter())


def masks_of(splits):
    return [frozenset(cut for bit, cut in enumerate(splits) if flag & (1 << bit))
            for flag in range(8)]


def enumerate_support(tokens, cuts, thresholds):
    word_edges = screen.positions(tokens)
    original = tuple(word_edges.index(cut) for cut in cuts[1:-1])
    masks = masks_of(original)
    n = len(tokens)
    near = [
        tuple(cut + delta if i == index else cut for i, cut in enumerate(original))
        for index in range(3) for delta in (-1, 1)
        if ((0, *original)[index] < original[index] + delta < (*original, n)[index + 1])
    ]
    edges = list(itertools.combinations(range(n + 1), 2))
    results = {}
    for rule in PARSERS:
        scores = {(i, j): len(scan(tokens[i:j], rule)["failed"]) for i, j in edges}
        oracle = {(i, j): len(replay.check_feet(tokens[i:j], rule)["failed"]) for i, j in edges}
        assert scores == oracle
        origin_score = split_score(scores, n, original)
        histograms = [Counter() for _ in masks]
        rival_example = None
        threshold = thresholds[rule]
        for splits in itertools.combinations(range(1, n), 3):
            total = split_score(scores, n, splits)
            split_set = set(splits)
            for i, required in enumerate(masks):
                if required <= split_set:
                    histograms[i][total] += 1
            if splits != original and total <= threshold:
                item = [total, [word_edges[j] for j in splits]]
                if rival_example is None or item < rival_example:
                    rival_example = item
        rows = []
        for histogram, mask in zip(histograms, masks):
            assert histogram == histogram_dp(oracle, n, mask)
            floor = min(histogram)
            rows.append({
                "menu": sum(histogram.values()),
                "admitted": sum(count for score, count in histogram.items() if score <= threshold),
                "better": sum(count for score, count in histogram.items() if score < origin_score),
                "tied_rivals": histogram[origin_score] - 1,
                "min": floor, "min_ties": histogram[floor],
            })
        results[rule] = {
            "registered_score": origin_score, "disclosures": rows, "near_menu": len(near),
            "near_admitted": sum(split_score(scores, n, alt) <= threshold for alt in near),
            "rival_example": rival_example, "edge_checks": len(edges),
        }
    return results


def enumerate_layouts():
    data = screen.read_json(screen.GENERATED / "holdout_packets.json")
    thresholds = screen.read_json(screen.RESULTS / "holdout.json")["thresholds"]
    cases = []
    for packet in data["packets"]:
        cases.append({
            source: enumerate_support(screen.restore(packet[source], data["mapping"]),
                                      packet["cuts"][cut], thresholds)
            for source, cut in (("verse", "true"), ("prose", "prose"))
        })
    summary = {}
    for source in ("verse", "prose"):
        summary[source] = {}
        for rule in PARSERS:
            supports = [case[source][rule] for case in cases]
            cap = thresholds[rule]
            masks = []
            for i in range(8):
                rows = [support["disclosures"][i] for support in supports]
                masks.append({
                    "menu": sum(row["menu"] for row in rows),
                    "admitted_layouts": sum(row["admitted"] for row in rows),
                    "any_admitted": sum(row["admitted"] > 0 for row in rows),
                    "any_wrong_admitted": sum(row["admitted"] > (support["registered_score"] <= cap)
                                              for row, support in zip(rows, supports)),
                    "registered_unique_min": sum(row["min_ties"] == 1
                                                 and row["min"] == support["registered_score"]
                                                 for row, support in zip(rows, supports)),
                    "registered_tied_min": sum(row["min_ties"] > 1
                                               and row["min"] == support["registered_score"]
                                               for row, support in zip(rows, supports)),
                    "better_rival": sum(row["better"] > 0 for row in rows),
                })
            summary[source][rule] = {
                "masks": masks, "near_menu": sum(row["near_menu"] for row in supports),
                "near_admitted": sum(row["near_admitted"] for row in supports),
                "blocks_with_near_rival": sum(row["near_admitted"] > 0 for row in supports),
                "edge_checks": sum(row["edge_checks"] for row in supports),
            }
    return {"summary": summary, "cases": cases}


def seen_prose(*stages):
    used = {}
    for stage in stages:
        cases = screen.read_json(screen.RESULTS / f"{stage}.json")["cases"]
        for case in cases:
            _, line, lo, hi = case["prose_origin"]
            used.setdefault(line, []).append((lo, hi))
    return used


def unused_middle(runes):
    return {rune: runes[rune][4 if rune <= 24 else 0:] for rune in range(17, 26)}


def true_support(block):
    words = []
    word_cuts = [0]
    for _, line in block:
        words.extend(line)
        word_cuts.append(len(words))
    return words, word_cuts


def strict_replay(packets, detailed, mapping):
    verses = unused_middle(replay.rune_source())
    control_stories = range(26, 51)
    source = replay.replay_verse_draw(verses, range(17, 26), "strict")
    possible = replay.prose_matches(replay.prose_source(), control_stories,
                                    {case["cuts"]["true"][-1] for case in detailed})
    raw_prose = replay.prose_source()
    used = seen_prose("calibration", "holdout")
    randomizer = replay.rng_for("strict|prose")
    checked = Counter()
    for (rune, block), case, packet in zip(source, detailed, packets):
        verse, wc = true_support(block)
        ends = replay.coordinates(verse)
        true = [ends[index] for index in wc]
        width = true[-1]
        assert case["verse_origin"] == [rune, [line for line, _ in block]]
        options = [opt for opt in possible[width]
                   if all(opt[3] <= lo or opt[2] >= hi for lo, hi in used.get(opt[1], ()))]
        origin = options[randomizer.randrange(len(options))]
        assert origin == case["prose_origin"] and len(options) == case["eligible_prose_supports"]
        _, line, start, stop = origin
        used.setdefault(line, []).append((start, stop))
        prose = raw_prose[line][1][start:stop]
        error, positions = min(
            (sum(abs(actual - target) for actual, target in zip(cuts, true[1:-1])), cuts)
            for cuts in itertools.combinations(replay.coordinates(prose)[1:-1], 3)
        )
        cuts = {
            "true": true, "prose": [0, *positions, width],
            "shifted": [0, *(ends[i + 1] for i in wc[1:-1]), width],
            "eight": [*range(0, width, 8), width],
        }
        assert cuts == case["cuts"] and error == case["prose_cut_error"]
        for name, tokens in (("verse", verse), ("prose", prose)):
            assert replay.literal_encode(tokens, mapping) == packet[name]
            checked["reencoded_glyphs"] += len(packet[name]["glyphs"])
        verified = {arm: replay.physical_scan(prose if arm == "prose" else verse, ends)
                    for arm, ends in cuts.items()}
        assert verified == packet["scans"] and block_totals(verified) == case["totals"]
        checked["line_frames"] += sum(map(len, verified.values()))
        checked["blocks"] += 1
    assert checked["blocks"] == 192
    return dict(checked)


def strict_transfer():
    verse = unused_middle(screen.verse_runes())
    paragraphs = [p for p in screen.prose_paragraphs() if p.story >= 26]
    used = seen_prose("calibration", "holdout")
    rng = screen.rng("strict|prose")
    mapping = screen.chart()
    packets = []
    cases = []
    candidate_blocks = screen.sample_verse(verse, range(17, 26), "strict")
    for rune, block in itertools.islice(candidate_blocks, 192):
        verse_words, wc = true_support(block)
        ends = screen.positions(verse_words)
        true = [ends[i] for i in wc]
        width = true[-1]
        prose_words, prose, origin, error, count = screen.sample_prose(paragraphs, true, used, rng)
        cuts = {
            "true": true, "prose": list(prose),
            "shifted": [0, *(ends[i + 1] for i in wc[1:-1]), width],
            "eight": [*range(0, width, 8), width],
        }
        encoded = {"verse": screen.encode(verse_words, mapping),
                   "prose": screen.encode(prose_words, mapping)}
        rows = {arm: screen.score_layout(encoded["prose" if arm == "prose" else "verse"],
                                         starts, mapping)
                for arm, starts in cuts.items()}
        packets.append({**encoded, "scans": rows})
        cases.append({
            "verse_origin": [rune, [physical for physical, _ in block]], "prose_origin": origin,
            "eligible_prose_supports": count, "prose_cut_error": error, "cuts": cuts,
            "totals": block_totals(rows),
        })
    assert len(cases) == 192
    verified = strict_replay(
        json_compatible(packets), cases, mapping
    )
    passes = {
        threshold: {rule: {arm: sum(case["totals"][rule][arm] <= threshold for case in cases)
                           for arm in screen.ARMS} for rule in PARSERS}
        for threshold in (0, 2)
    }
    sensitive_counts = Counter()
    for packet in packets:
        for arm, rows in packet["scans"].items():
            sensitive_counts[arm] += sum(bool(row["sensitive"]) for row in rows)
    file = screen.GENERATED / "strict_packets.json"
    screen.write_json(file, {"mapping": mapping, "packets": packets})
    return {
        "passes": passes, "qualified": {threshold: graded(passes, threshold) for threshold in (0, 2)},
        "sensitive_lines": dict(sensitive_counts), "verified": verified,
        "packet_file": screen.fingerprint(file), "cases": cases,
    }


def json_compatible(value):
    """Normalize tuples in generated packets for direct comparison to physical replay."""
    if isinstance(value, dict):
        return {key: json_compatible(item) for key, item in value.items()}
    if isinstance(value, (tuple, list)):
        return [json_compatible(item) for item in value]
    return value


def vector_supports(paragraphs, cuts, used):
    for para in paragraphs:
        for lo, offset in enumerate(para.ends):
            hi = para.index.get(offset + cuts[-1])
            if hi is None or any(hi > a and lo < b for a, b in used.get(para.source_line, ())):
                continue
            if all(offset + cut in para.index for cut in cuts[1:-1]):
                yield [para.story, para.source_line, lo, hi]


def vector_reverse(paragraphs, cuts, used):
    options = []
    width = cuts[-1]
    for line, (story, tokens) in paragraphs.items():
        idx = {pos: i for i, pos in enumerate(replay.coordinates(tokens))}
        for stop in reversed(idx):
            proposed = [idx.get(stop - (width - step)) for step in cuts]
            if None in proposed:
                continue
            lo, *_, hi = proposed
            if all(hi <= a or lo >= b for a, b in used.get(line, ())):
                options.append([story, line, lo, hi])
    return sorted(options)


def exact_vector():
    primary = screen.read_json(screen.RESULTS / "holdout.json")
    used = seen_prose("calibration", "holdout", "strict")
    paragraphs = [para for para in screen.prose_paragraphs() if para.story >= 26]
    physical = {line: (story, words) for line, (story, words) in replay.prose_source().items()
                if story >= 26}
    rng = screen.rng("exact_vector|prose")
    mapping = screen.chart()
    cases = []
    candidate_passes = {rule: Counter() for rule in PARSERS}
    checked = Counter()
    for target in primary["cases"]:
        cuts = target["true_cuts"]
        menu = list(vector_supports(paragraphs, cuts, used))
        assert menu == vector_reverse(physical, cuts, used)
        row = {"size": len(menu), "selected": None, "verse_origin": target["verse_origin"]}
        if menu:
            selected = rng.choice(menu)
            row["selected"] = selected
            for origin in menu:
                _, line, lo, hi = origin
                words = physical[line][1][lo:hi]
                coded = screen.encode(words, mapping)
                assert json_compatible(coded) == replay.literal_encode(words, mapping)
                scores = screen.score_layout(coded, cuts, mapping)
                assert scores == replay.physical_scan(words, cuts)
                totals = {rule: screen.total(scores, rule) for rule in PARSERS}
                checked["candidate_line_frames"] += len(scores)
                checked["candidate_glyphs"] += len(coded["glyphs"])
                for rule, loss in totals.items():
                    for threshold in (0, 2):
                        candidate_passes[rule][threshold] += loss <= threshold
                if origin == selected:
                    row["totals"] = totals
            _, line, lo, hi = selected
            used.setdefault(line, []).append((lo, hi))
        cases.append(row)
    covered = sum(row["selected"] is not None for row in cases)
    passes = {rule: {threshold: sum(row.get("totals", {}).get(rule, 999) <= threshold
                                     for row in cases) for threshold in (0, 2)} for rule in PARSERS}
    return {"covered": covered, "passes": passes, "menu_entries": sum(row["size"] for row in cases),
            "candidate_passes": candidate_passes, "replay": dict(checked),
            "qualified": covered >= 40 and all(passes[rule][2] <= 4 for rule in PARSERS),
            "cases": cases}


def parser_census():
    verse = unused_middle(screen.verse_runes())
    observed = unused_middle(replay.rune_source())
    assert json_compatible(verse) == json_compatible(observed)
    instances = []
    counts = Counter()
    for rune, lines in verse.items():
        for physical, words in lines:
            counts["lines"] += 1
            old = scan(words, "older")
            new = scan(words, "open")
            assert old == replay.check_feet(words, "older") and new == replay.check_feet(words, "open")
            changes = []
            for index, word in enumerate(words):
                counts["words"] += 1
                parsings = []
                for rule in PARSERS:
                    parsed = [(syllable.text, syllable.long) for syllable in syllabify(word, rule)]
                    assert parsed == replay.phonology(word, rule)
                    parsings.append([text for text, _ in parsed])
                if parsings[0] != parsings[1]:
                    changes.append([index, word, *parsings])
            loss_changed = len(old["failed"]) != len(new["failed"])
            if changes:
                instances.append({"rune": rune, "physical": physical, "words": words,
                                  "changes": changes, "older": old, "open": new})
                counts["word_changes"] += len(changes)
                counts["lines_exposed"] += 1
                counts["failure_count_changes"] += loss_changed
                counts["failure_flag_changes"] += old["failed"] != new["failed"]
            else:
                assert old == new
    strict = screen.read_json(screen.RESULTS / "strict.json")
    swings = {threshold: {arm: strict["passes"][threshold]["open"][arm]
                          - strict["passes"][threshold]["older"][arm] for arm in screen.ARMS}
              for threshold in ("0", "2")}
    material = (20 * counts["failure_count_changes"] >= counts["lines"]
                or any(20 * abs(delta) >= 192 for cells in swings.values() for delta in cells.values()))
    return {"counts": counts, "fresh_block_pass_deltas": swings, "material": material,
            "instances": instances}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    tasks = {"enumeration": enumerate_layouts, "strict": strict_transfer,
             "exact_vector": exact_vector, "census": parser_census}
    parser.add_argument("task", choices=tasks)
    args = parser.parse_args()
    clock = time.monotonic()
    value = tasks[args.task]()
    value["complete_utc"] = screen.utc()
    value["wall_s"] = round(time.monotonic() - clock, 6)
    value["code"] = screen.fingerprint(Path(__file__))
    screen.write_json(screen.RESULTS / f"{args.task}.json", value)
    print({key: value for key, value in value.items() if key not in ("cases", "instances")})


if __name__ == "__main__":
    main()
