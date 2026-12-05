"""Exact adaptive-cut trials and two controls of supplied verse sidecars."""

import argparse
from collections import Counter, defaultdict
from itertools import combinations, islice, product
from pathlib import Path
import time

from followups import histogram_dp, json_compatible, seen_prose, split_score, true_support
from metre import ALPHABET, PARSERS, scan, syllabify
import replay
import screen


N = 256
MASKS = (0, 3, 5, 6)
ADAPTIVE = screen.GENERATED / "adaptive_packets.json"
COUNT_BOUND = Counter(map(sum, product((8, 9, 10), repeat=4)))


def adaptive_prose_used():
    used = seen_prose("calibration", "holdout", "strict")
    exact = screen.read_json(screen.RESULTS / "exact_vector.json")
    for row in exact["cases"]:
        if row["selected"] is not None:
            _, line, lo, hi = row["selected"]
            used.setdefault(line, []).append((lo, hi))
    return used


def adaptive_verse(runes, shuffle, prior):
    starts = [(rune, i) for rune in range(26, 51) for i in range(len(runes[rune]) - 3)]
    shuffle.shuffle(starts)
    taken = set(prior)
    for rune, i in starts:
        block = runes[rune][i:i + 4]
        physical = {line for line, _ in block}
        if not (taken & physical):
            taken.update(physical)
            yield rune, block


def main_physical():
    primary = screen.read_json(screen.RESULTS / "holdout.json")
    return {line for row in primary["cases"] for line in row["verse_origin"][1]}


def edge_tables(words, rule):
    detailed = {(i, j): scan(words[i:j], rule)
                for i, j in combinations(range(len(words) + 1), 2)}
    independent = {edge: replay.check_feet(words[edge[0]:edge[1]], rule) for edge in detailed}
    assert detailed == independent
    loss = {edge: len(info["failed"]) for edge, info in detailed.items()}
    oracle = {edge: len(info["failed"]) for edge, info in independent.items()}
    count_only = {edge: int("syllable_count" in info["failed"]) for edge, info in detailed.items()}
    return loss, oracle, count_only


def grade_layouts(words, cuts, primary):
    n = len(words)
    offsets = screen.positions(words)
    original = tuple(offsets.index(cut) for cut in cuts[1:-1])
    masks = {mask: frozenset(cut for i, cut in enumerate(original) if mask & (1 << i))
             for mask in MASKS}
    candidates = [(splits, frozenset(splits)) for splits in combinations(range(1, n), 3)]
    result = {}
    for rule in PARSERS:
        scores, oracle, count_only = edge_tables(words, rule)
        reference = split_score(scores, n, original)
        reference_count_ok = split_score(count_only, n, original) == 0
        observed = {mask: Counter() for mask in MASKS}
        count_candidates = 0
        count_wrong = 0
        zero_examples = {}
        for splits, available in candidates:
            losses = split_score(scores, n, splits)
            count_loss = split_score(count_only, n, splits)
            count_candidates += count_loss == 0
            count_wrong += count_loss == 0 and splits != original
            for mask, fixed in masks.items():
                if fixed <= available:
                    observed[mask][losses] += 1
            if losses == 0 and splits != original and not zero_examples:
                zero_examples = {"offsets": [offsets[cut] for cut in splits]}
        assert count_candidates == histogram_dp(count_only, n, ())[0]
        total_syllables = scan(words, rule)["syllables"]
        assert count_candidates <= COUNT_BOUND[total_syllables]
        for mask, histogram in observed.items():
            assert histogram == histogram_dp(oracle, n, masks[mask])
        result[rule] = {
            "reference_score": reference, "edge_checks": len(scores),
            "histograms": observed, "count_only_registered": reference_count_ok,
            "count_only_candidates": count_candidates, "count_only_wrong": count_wrong,
            "zero_example": zero_examples,
            "registered_boundary_kind": "verse" if primary else "prose",
        }
    return result


def verify_adaptive_sources(cases, packets, mapping):
    verses = replay.rune_source()
    possible = replay.prose_matches(replay.prose_source(), range(26, 51),
                                    {row["cuts"]["true"][-1] for row in cases})
    shuffled = [(rune, i) for rune, lines in verses.items() if rune >= 26
                for i in range(len(lines) - 3)]
    replay.rng_for("adaptive|verse").shuffle(shuffled)
    reserved = main_physical()
    used = adaptive_prose_used()
    prose_src = replay.prose_source()
    rng = replay.rng_for("adaptive|prose")
    cursor = iter(zip(cases, packets))
    verified = Counter()
    for rune, i in shuffled:
        lines = verses[rune][i:i + 4]
        physical = [line for line, _ in lines]
        if reserved.intersection(physical):
            continue
        reserved.update(physical)
        case, packet = next(cursor)
        assert [rune, physical] == case["verse_origin"]
        words, wc = true_support(lines)
        pos = replay.coordinates(words)
        true = [pos[i] for i in wc]
        assert true == case["cuts"]["true"]
        options = [opt for opt in possible[true[-1]]
                   if all(opt[3] <= lo or opt[2] >= hi for lo, hi in used.get(opt[1], ()))]
        matched = options[rng.randrange(len(options))]
        assert matched == case["prose_origin"] and len(options) == case["eligible_prose_supports"]
        _, line, lo, hi = matched
        used.setdefault(line, []).append((lo, hi))
        control = prose_src[line][1][lo:hi]
        penalty, middle = min(
            (sum(abs(actual - target) for actual, target in zip(cuts, true[1:-1])), cuts)
            for cuts in combinations(replay.coordinates(control)[1:-1], 3)
        )
        assert [0, *middle, true[-1]] == case["cuts"]["prose"] and penalty == case["prose_cut_error"]
        for source, tokens in (("verse", words), ("prose", control)):
            assert replay.literal_encode(tokens, mapping) == json_compatible(packet[source])
            verified["glyphs"] += len(packet[source]["glyphs"])
        verified["cases"] += 1
        if verified["cases"] == N:
            break
    assert verified["cases"] == len(cases) == len(packets) == N
    return dict(verified)


def summarize_layouts(cases):
    summary = {}
    for source in ("verse", "prose"):
        summary[source] = {}
        for rule in PARSERS:
            cell = [row[source][rule] for row in cases]
            masks = {}
            for mask in MASKS:
                scores = [row["histograms"][mask] for row in cell]
                minimum = [min(histogram) for histogram in scores]
                masks[mask] = {
                    "menu": sum(sum(histogram.values()) for histogram in scores),
                    "unique_minimum": sum(hist[lowest] == 1 for hist, lowest in zip(scores, minimum)),
                    "registered_unique_minimum": sum(hist[lowest] == 1 and lowest == row["reference_score"]
                                                     for hist, lowest, row in zip(scores, minimum, cell)),
                    "thresholds": {
                        threshold: {
                            "registered_pass": sum(row["reference_score"] <= threshold for row in cell),
                            "any_pass": sum(lowest <= threshold for lowest in minimum),
                            "any_wrong_pass": sum(
                                sum(v for k, v in hist.items() if k <= threshold)
                                > (row["reference_score"] <= threshold)
                                for row, hist in zip(cell, scores)
                            ),
                        }
                        for threshold in (0, 2)
                    },
                }
            summary[source][rule] = {
                "masks": masks, "edge_checks": sum(row["edge_checks"] for row in cell),
                "count_only_registered": sum(row["count_only_registered"] for row in cell),
                "count_only_any": sum(row["count_only_candidates"] > 0 for row in cell),
                "count_only_any_wrong": sum(row["count_only_wrong"] > 0 for row in cell),
            }
    qualified = {}
    for mask in MASKS:
        qualified[mask] = all(
            summary["verse"][rule]["masks"][mask]["thresholds"][0]["registered_pass"] >= 192
            and summary["verse"][rule]["masks"][mask]["thresholds"][0]["any_wrong_pass"] <= 21
            and summary["prose"][rule]["masks"][mask]["thresholds"][0]["any_pass"] <= 21
            for rule in PARSERS
        )
    return summary, qualified


def adaptive():
    runes = screen.verse_runes()
    paragraphs = [para for para in screen.prose_paragraphs() if para.story >= 26]
    verse_draw = adaptive_verse(runes, screen.rng("adaptive|verse"), main_physical())
    used = adaptive_prose_used()
    randomizer = screen.rng("adaptive|prose")
    mapping = screen.chart()
    cases, packets = [], []
    for rune, block in islice(verse_draw, N):
        verse, wc = true_support(block)
        ends = screen.positions(verse)
        true = [ends[index] for index in wc]
        prose, cuts, origin, penalty, count = screen.sample_prose(paragraphs, true, used, randomizer)
        packets.append({"verse": screen.encode(verse, mapping), "prose": screen.encode(prose, mapping)})
        cases.append({
            "verse_origin": [rune, [line for line, _ in block]], "prose_origin": origin,
            "cuts": {"true": true, "prose": list(cuts)}, "eligible_prose_supports": count,
            "prose_cut_error": penalty, "verse": grade_layouts(verse, true, True),
            "prose": grade_layouts(prose, cuts, False),
        })
    # Separate coefficient computation: shift the polynomial three times after its first factor.
    coeff = [1, 1, 1]
    for _ in range(3):
        coeff = [sum(coeff[j] for j in range(len(coeff)) if 0 <= i - j <= 2)
                 for i in range(len(coeff) + 2)]
    assert coeff == [COUNT_BOUND[n] for n in range(32, 41)]
    verified = verify_adaptive_sources(cases, packets, mapping)
    summary, qualified = summarize_layouts(cases)
    screen.write_json(ADAPTIVE, {"mapping": mapping, "packets": packets})
    return {"summary": summary, "qualified": qualified, "length_composition_bound": coeff,
            "verified": verified, "packet_file": screen.fingerprint(ADAPTIVE), "cases": cases}


def word_lines(words, cuts):
    translated = [screen.positions(words).index(cut) for cut in cuts]
    return [words[a:b] for a, b in zip(translated, translated[1:])]


def signature(tokens, parser):
    count = len(tokens)
    width = sum(len(screen.letters(word)) for word in tokens)
    syllables = tuple(sum(len(parser(word, rule)) for word in tokens) for rule in PARSERS)
    return width, count, *syllables


def matches_forward(prose, verse, signatures):
    index = defaultdict(list)
    word_counts = sorted({key[1] for key in signatures})
    for para in prose:
        for i in range(len(para.words)):
            for count in word_counts:
                j = i + count
                if j >= len(para.ends):
                    break
                width = para.ends[j] - para.ends[i]
                if (width, count) not in signatures.length_and_words:
                    continue
                words = para.words[i:j]
                key = signature(words, syllabify)
                if key in signatures:
                    index["prose", key].append((para.source_line, i, j))
    for line, words in verse.items():
        key = signature(words, syllabify)
        if key in signatures:
            index["verse", key].append((line, 0, len(words)))
    return dict(index)


def matches_backward(prose, verse, signatures):
    result = defaultdict(list)
    widths = sorted({key[0] for key in signatures})
    for line, words in prose.items():
        positions = replay.coordinates(words)
        offsets = {pos: i for i, pos in enumerate(positions)}
        for j in reversed(range(1, len(positions))):
            for width in widths:
                start = positions[j] - width
                if start < 0:
                    break
                i = offsets.get(start)
                if i is None or (width, j - i) not in signatures.length_and_words:
                    continue
                key = signature(words[i:j], replay.phonology)
                if key in signatures:
                    result["prose", key].append((line, i, j))
    for line, words in verse.items():
        key = signature(words, replay.phonology)
        if key in signatures:
            result["verse", key].append((line, 0, len(words)))
    return {key: sorted(options) for key, options in result.items()}


class MatchKeys(set):
    def __init__(self, iterable):
        super().__init__(iterable)
        self.length_and_words = {key[:2] for key in self}


def choose_lines(index, shapes, used, name, case):
    selected, sizes = [], []
    for slot, shape in enumerate(shapes):
        options = [
            (line, lo, hi) for line, lo, hi in index.get((name, shape), ())
            if all(hi <= a or lo >= b for a, b in used.get(line, ()))
            and all(line != prior or hi <= a or lo >= b for prior, a, b in selected)
        ]
        sizes.append(len(options))
        if not options:
            return [], sizes
        selected.append(screen.rng(f"line_matched|{name}|{case}|{slot}").choice(options))
    for line, lo, hi in selected:
        used.setdefault(line, []).append((lo, hi))
    return selected, sizes


def matched_controls():
    adaptive_result = screen.read_json(screen.RESULTS / "adaptive.json")
    packets = screen.read_json(ADAPTIVE)
    mapping = packets["mapping"]
    measurements = [
        [signature(words, syllabify) for words in word_lines(
            screen.restore(packet["verse"], mapping), row["cuts"]["true"]
        )]
        for packet, row in zip(packets["packets"], adaptive_result["cases"])
    ]
    profiles = MatchKeys(profile for shapes in measurements for profile in shapes)
    paragraphs = [para for para in screen.prose_paragraphs() if para.story >= 26]
    adaptive_used = adaptive_prose_used()
    for row in adaptive_result["cases"]:
        _, line, lo, hi = row["prose_origin"]
        adaptive_used.setdefault(line, []).append((lo, hi))
    calibration_verse = {
        line
        for row in screen.read_json(screen.RESULTS / "calibration.json")["cases"]
        for line in row["verse_origin"][1]
    }
    donor_verse = {line: words for rune, rows in screen.verse_runes().items() if rune <= 16
                  for line, words in rows if line not in calibration_verse}
    original_prose = {line: words for line, (story, words) in replay.prose_source().items()
                      if story >= 26}
    original_verse = {line: words for rune, rows in replay.rune_source().items() if rune <= 16
                      for line, words in rows if line not in calibration_verse}
    index = matches_forward(paragraphs, donor_verse, profiles)
    assert index == matches_backward(original_prose, original_verse, profiles)
    controls = {"verse": original_verse, "prose": original_prose}
    reserved = {"verse": {}, "prose": adaptive_used}
    cases = []
    verified = Counter()
    for case, (shapes, row) in enumerate(zip(measurements, adaptive_result["cases"])):
        cuts = row["cuts"]["true"]
        donors = {}
        for name, corpus in controls.items():
            origins, sizes = choose_lines(index, shapes, reserved[name], name, case)
            if not origins:
                donors[name] = {"origins": [], "sizes": sizes}
                continue
            lines = [corpus[line][lo:hi] for line, lo, hi in origins]
            assert [signature(words, replay.phonology) for words in lines] == shapes
            tokens = [word for words in lines for word in words]
            obs = screen.encode(tokens, mapping)
            assert json_compatible(obs) == replay.literal_encode(tokens, mapping)
            scored = screen.score_layout(obs, cuts, mapping)
            assert scored == replay.physical_scan(tokens, cuts)
            donors[name] = {"origins": origins, "sizes": sizes,
                            "scores": {rule: screen.total(scored, rule) for rule in PARSERS}}
            verified["reencoded_glyphs"] += len(obs["glyphs"])
            verified["line_frames"] += len(scored)
        cases.append({"target_shape": shapes, "donors": donors, "verse_origin": row["verse_origin"]})
    summary = {}
    for name in controls:
        matched = [row["donors"][name] for row in cases if row["donors"][name]["origins"]]
        summary[name] = {
            "covered": len(matched),
            "passes": {rule: {threshold: sum(row["scores"][rule] <= threshold for row in matched)
                              for threshold in (0, 2)} for rule in PARSERS},
        }
    qualified = summary["prose"]["covered"] >= 224 and all(
        summary["prose"]["passes"][rule][0] <= 21 for rule in PARSERS
    )
    return {"summary": summary, "qualified": qualified, "unique_profiles": len(profiles),
            "legal_donor_entries_before_disjointness": sum(map(len, index.values())),
            "verified": dict(verified), "cases": cases}


def proposed_sides(left, right):
    if not set(left + right) <= set(ALPHABET):
        return
    if len(left) > 1:
        yield -1, left[:-1], left[-1] + right
    if len(right) > 1:
        yield 1, left + right[0], right[1:]


def eligible_word_edges(lines, dictionary, mapping):
    for line_no, words in enumerate(lines):
        for i in range(len(words) - 1):
            for delta, left, right in proposed_sides(words[i], words[i + 1]):
                if not all(syllabify(word, rule) for word in (left, right) for rule in PARSERS):
                    continue
                altered = [*words[:i], left, right, *words[i + 2:]]
                original = screen.encode(words, mapping)
                obs = screen.encode(altered, mapping)
                assert obs["glyphs"] == original["glyphs"]
                assert json_compatible(obs) == replay.literal_encode(altered, mapping)
                grade = {}
                for rule in PARSERS:
                    expected = replay.check_feet(altered, rule)
                    assert scan(altered, rule) == expected
                    grade[rule] = len(expected["failed"]) - len(scan(words, rule)["failed"])
                yield {
                    "line": line_no, "word_index": i, "delta": delta,
                    "attested": left in dictionary and right in dictionary,
                    "loss_deltas": grade, "pair": [left, right],
                }


def boundary_noise():
    adaptive_result = screen.read_json(screen.RESULTS / "adaptive.json")
    packets = screen.read_json(ADAPTIVE)
    mapping = packets["mapping"]
    dictionary = {word for rune, lines in screen.verse_runes().items() if rune <= 16
                  for _, words in lines for word in words}
    dictionary.update(word for para in screen.prose_paragraphs() if para.story <= 25
                      for word in para.words)
    cases = []
    counts = {cohort: {threshold: {rule: Counter() for rule in PARSERS}
                       for threshold in (0, 2)} for cohort in ("all", "attested")}
    eligible_union = eligible_original_pass_union = any_fail_union = 0
    for row, packet in zip(adaptive_result["cases"], packets["packets"]):
        lines = word_lines(screen.restore(packet["verse"], mapping), row["cuts"]["true"])
        edits = list(eligible_word_edges(lines, dictionary, mapping))
        original = {rule: row["verse"][rule]["reference_score"] for rule in PARSERS}
        attested = [edit for edit in edits if edit["attested"]]
        if attested:
            eligible_union += 1
            originally_passed = [rule for rule in PARSERS if original[rule] == 0]
            eligible_original_pass_union += bool(originally_passed)
            any_fail_union += any(edit["loss_deltas"][rule] > 0
                                  for edit in attested for rule in originally_passed)
        for cohort, candidates in (("all", edits), ("attested", attested)):
            if not candidates:
                continue
            for threshold in (0, 2):
                for rule in PARSERS:
                    record = counts[cohort][threshold][rule]
                    pre = original[rule] <= threshold
                    post = [original[rule] + edit["loss_deltas"][rule] <= threshold
                            for edit in candidates]
                    record["frames"] += 1
                    record["menu"] += len(post)
                    record["passing_proposals"] += sum(post)
                    record["original_passes"] += pre
                    record["has_passing_proposal"] += any(post)
                    record["has_failing_proposal"] += not all(post)
                    record["retained_accept"] += pre and any(post)
                    record["lost_accept"] += pre and not all(post)
                    record["gained_accept"] += not pre and any(post)
        cases.append({"verse_origin": row["verse_origin"], "original": original,
                      "n_proposals": len(edits), "attested_proposals": attested})
    material = eligible_union >= 64 and 10 * any_fail_union >= eligible_original_pass_union
    return {"summary": counts, "dictionary_tokens": len(dictionary), "material": material,
            "attested_eligible": eligible_union, "attested_original_pass": eligible_original_pass_union,
            "attested_any_loss": any_fail_union, "cases": cases}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    tasks = {"adaptive": adaptive, "matched_lines": matched_controls, "word_noise": boundary_noise}
    parser.add_argument("task", choices=tasks)
    args = parser.parse_args()
    clock = time.monotonic()
    value = tasks[args.task]()
    value["complete_utc"] = screen.utc()
    value["wall_s"] = round(time.monotonic() - clock, 6)
    value["code"] = screen.fingerprint(Path(__file__))
    screen.write_json(screen.RESULTS / f"{args.task}.json", value)
    print({key: value for key, value in value.items() if key not in ("cases", "summary")})


if __name__ == "__main__":
    main()
