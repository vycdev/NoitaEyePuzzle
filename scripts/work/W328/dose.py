"""Measure supplied-line dose and sensitivity to recurrent opening formulas."""

import argparse
from collections import Counter, defaultdict
from itertools import islice
from pathlib import Path
import time

from adaptive import MatchKeys, matches_backward, matches_forward, signature
from followups import json_compatible, true_support
from metre import PARSERS, syllabify
import replay
import screen
from stretch import all_known_prose, arm_decisions, check_whole_arm


ARMS = ("true", "prose", "matched", "shifted")
POLICIES = ("strict", "hard_count")


def dose_verse(runes, used, rng):
    starts = [(rune, i) for rune in range(26, 51) for i in range(len(runes[rune]) - 7)]
    rng.shuffle(starts)
    taken = set(used)
    for rune, i in starts:
        block = runes[rune][i:i + 8]
        lines = {physical for physical, _ in block}
        if taken.isdisjoint(lines):
            taken.update(lines)
            yield rune, block


def used_supports():
    verse = set()
    for stage in ("holdout", "adaptive", "hard_count"):
        for row in screen.read_json(screen.RESULTS / f"{stage}.json")["cases"]:
            verse.update(row["verse_origin"][1])
    prose = all_known_prose(include_archive=True, include_donors=True)
    for row in screen.read_json(screen.RESULTS / "hard_count.json")["cases"]:
        _, physical, lo, hi = row["prose_origin"]
        prose.setdefault(physical, []).append((lo, hi))
    return verse, prose


def fits(old, line, lo, hi):
    return all(hi <= a or b <= lo for a, b in old.get(line, ()))


def sample_eight(paragraphs, targets, used, rng):
    width = targets[-1]
    pool = []
    for para in paragraphs:
        for i, lo in enumerate(para.ends):
            end = para.index.get(lo + width)
            if end is not None and end - i >= 8 and fits(used, para.source_line, i, end):
                pool.append((para, i, end))
    para, start, end = rng.choice(pool)
    used.setdefault(para.source_line, []).append((start, end))
    encoded = para.words[start:end]
    loss, cuts = screen.closest_cuts(screen.positions(encoded), targets[1:-1])
    return encoded, [0, *cuts, width], [para.story, para.source_line, start, end], loss, len(pool)


def alternative_prose_cuts(tokens, centers):
    """Minimize coordinate error independently, stepping between all allowed markers."""
    distance = replay.coordinates(tokens)
    parents = {0: (0, ())}
    for center in centers:
        parents = {
            j: min((loss + abs(distance[j] - center), chain + (distance[j],))
                   for i, (loss, chain) in parents.items() if i < j)
            for j in range(min(parents) + 1, len(distance) - 1)
        }
    return min(parents.values())


def prebuild_matches(paragraphs, raw, draws):
    profiles = MatchKeys(signature(words, syllabify) for _, block in draws for _, words in block)
    forward = matches_forward(paragraphs, {}, profiles)
    assert forward == matches_backward(raw, {}, profiles)
    return forward


def matched_prefix(shapes, mesh, raw, used, case):
    origins, counts = [], []
    for slot, profile in enumerate(shapes):
        pool = [(line, start, end) for line, start, end in mesh.get(("prose", profile), ())
                if fits(used, line, start, end)]
        counts.append(len(pool))
        if not pool:
            break
        role = f"dose|matched|{case}|{slot}"
        hit = screen.rng(role).choice(pool)
        assert hit == pool[replay.rng_for(role).randrange(len(pool))]
        origins.append(hit)
        line, lo, hi = hit
        used.setdefault(line, []).append((lo, hi))
    lines = [raw[line][lo:hi] for line, lo, hi in origins]
    assert [signature(words, replay.phonology) for words in lines] == shapes[:len(lines)]
    return origins, lines, counts


def probe_prefixes(block, control, bound, matched, mapping):
    verse, wc = true_support(block)
    ends = screen.positions(verse)
    prose_offsets = screen.positions(control)
    matched_tokens = [word for line in matched for word in line]
    matched_counts = [0]
    for line in matched:
        matched_counts.append(matched_counts[-1] + len(line))
    matched_offsets = screen.positions(matched_tokens)
    decisions = []
    for dose in range(1, 9):
        true_cuts = [ends[index] for index in wc[:dose + 1]]
        controls = {"true": (verse[:wc[dose]], true_cuts),
                    "prose": (control[:prose_offsets.index(bound[dose])], bound[:dose + 1])}
        if dose > 1:
            shifted = [0, *(ends[i + 1] for i in wc[1:dose]), ends[wc[dose]]]
            controls["shifted"] = (verse[:wc[dose]], shifted)
        if dose <= len(matched):
            interiors = [matched_offsets[i] for i in matched_counts[:dose + 1]]
            assert interiors == true_cuts
            controls["matched"] = (matched_tokens[:matched_counts[dose]], interiors)
        decisions.append({arm: arm_decisions(check_whole_arm(tokens, cuts, mapping))
                          for arm, (tokens, cuts) in controls.items()})
    return decisions


def recover_draw(draws, used_verse):
    archive = replay.rune_source()
    ordinal = [(rune, i) for rune, rlines in archive.items() if rune >= 26
               for i in range(len(rlines) - 7)]
    replay.rng_for("dose|verse").shuffle(ordinal)
    prior = set(used_verse)
    restored = []
    for rune, i in ordinal:
        block = archive[rune][i:i + 8]
        ids = {physical for physical, _ in block}
        if not ids.intersection(prior):
            prior.update(ids)
            restored.append((rune, block))
            if len(restored) == len(draws):
                break
    assert json_compatible(draws) == json_compatible(restored)


def dose():
    runes = screen.verse_runes()
    reserved_verse, reserved_prose = used_supports()
    draws = list(islice(dose_verse(runes, reserved_verse, screen.rng("dose|verse")), 128))
    assert len(draws) == 128
    recover_draw(draws, reserved_verse)
    paragraphs = list(screen.prose_paragraphs())
    contiguous_paragraphs = [para for para in paragraphs if para.story <= 25]
    matched_paragraphs = [para for para in paragraphs if para.story >= 26]
    raw = replay.prose_source()
    raw_matched = {line: words for line, (story, words) in raw.items() if story >= 26}
    catalog = prebuild_matches(matched_paragraphs, raw_matched, draws)
    lengths = {screen.positions(true_support(block)[0])[-1] for _, block in draws}
    independent_menu = replay.prose_matches(raw, range(1, 26), lengths)
    audit_rng = replay.rng_for("dose|prose")
    rng = screen.rng("dose|prose")
    mapping = screen.chart()
    cases, packets = [], []
    for case, (rune, block) in enumerate(draws):
        verse, wc = true_support(block)
        ends = replay.coordinates(verse)
        target = [ends[i] for i in wc]
        pool = [row for row in independent_menu[target[-1]]
                if row[3] - row[2] >= 8 and fits(reserved_prose, row[1], row[2], row[3])]
        expected = pool[audit_rng.randrange(len(pool))]
        control, bound, origin, penalty, count = sample_eight(contiguous_paragraphs, target, reserved_prose, rng)
        assert origin == expected and count == len(pool)
        _, line, lo, hi = origin
        assert list(control) == raw[line][1][lo:hi]
        assert (penalty, tuple(bound[1:-1])) == alternative_prose_cuts(control, target[1:-1])
        shapes = [signature(words, syllabify) for _, words in block]
        donors, matched, menu = matched_prefix(
            shapes, catalog, raw_matched, reserved_prose, case
        )
        result = probe_prefixes(block, control, bound, matched, mapping)
        cases.append({
            "verse_origin": [rune, [physical for physical, _ in block]], "prose_origin": origin,
            "cuts": {"true": target, "prose": bound}, "prose_cut_error": penalty,
            "prose_menu": count, "matched_donors": donors, "matched_menu": menu,
            "decisions": result,
        })
        packets.append({
            "verse": screen.encode(verse, mapping), "prose": screen.encode(control, mapping),
            "matched": [screen.encode(line_words, mapping) for line_words in matched],
        })
    summary = {}
    decision = {}
    for d in range(1, 9):
        outcomes = [row["decisions"][d - 1] for row in cases]
        coverage = {arm: sum(arm in row for row in outcomes) for arm in ARMS}
        summary[d] = {
            "coverage": coverage,
            "passes": {rule: {policy: {
                arm: sum(row.get(arm, {}).get(rule, {}).get(policy, False) for row in outcomes)
                for arm in ARMS if coverage[arm]
            } for policy in POLICIES} for rule in PARSERS},
        }
        decision[d] = {}
        for policy in POLICIES:
            decision[d][policy] = coverage["matched"] >= 112 and all(
                summary[d]["passes"][rule][policy]["true"] >= 96
                and all(n <= 10 for arm, n in summary[d]["passes"][rule][policy].items()
                        if arm != "true")
                for rule in PARSERS
            )
    earliest = {policy: next((d for d in decision if decision[d][policy]), None) for policy in POLICIES}
    file = screen.GENERATED / "dose_packets.json"
    screen.write_json(file, {"mapping": mapping, "packets": packets})
    return {"summary": summary, "qualified": decision, "earliest": earliest,
            "packet_file": screen.fingerprint(file), "cases": cases}


def scores_for_sample(phase, row):
    outcomes = {}
    for rule in PARSERS:
        if phase in ("holdout", "strict"):
            outcomes[rule] = {"strict": row["totals"][rule]["true"] == 0}
        elif phase == "adaptive":
            outcomes[rule] = {"strict": row["verse"][rule]["reference_score"] == 0}
        elif phase == "hard_count":
            outcomes[rule] = {policy: row["fixed_arms"]["true"][rule][policy] for policy in POLICIES}
        else:
            outcomes[rule] = {policy: row["decisions"][3]["true"][rule][policy] for policy in POLICIES}
    return outcomes


def formula_data(runes):
    positions = {}
    heads = defaultdict(set)
    for rune, lines in runes.items():
        for number, tokens in lines:
            positions[number] = tuple(tokens)
            if rune <= 16 and len(tokens) >= 2:
                heads[tuple(tokens[:2])].add(rune)
    return positions, {head for head, locations in heads.items() if len(locations) >= 2}


def aggregate_formula(sample):
    return {
        "cases": len(sample),
        "policies": {rule: {mode: {
            "eligible": sum(mode in row["passed"][rule] for row in sample),
            "passed": sum(row["passed"][rule].get(mode, False) for row in sample),
        } for mode in POLICIES} for rule in PARSERS},
    }


def formula():
    positions, enrolment = formula_data(screen.verse_runes())
    assert (positions, enrolment) == formula_data(replay.rune_source())
    records = []
    sampled_lines = Counter()
    seen_physical = set()
    for phase in ("holdout", "strict", "adaptive", "hard_count", "dose"):
        result = screen.read_json(screen.RESULTS / f"{phase}.json")
        for row in result["cases"]:
            rune, locations = row["verse_origin"]
            locations = locations[:4]
            assert seen_physical.isdisjoint(locations)
            seen_physical.update(locations)
            lines = [positions[loc] for loc in locations]
            repeated = {line[:2] for line in lines if line[:2] in enrolment}
            sampled_lines.update(lines)
            records.append({
                "phase": phase, "rune": rune, "coordinates": locations,
                "enrolled_heads": sorted(repeated), "lines": lines,
                "passed": scores_for_sample(phase, row),
            })
    late = sorted((record for record in records if record["rune"] >= 26),
                  key=lambda row: row["coordinates"][0])
    representatives = {}
    owner = {}
    # Union by earliest physical first-line coordinate to preserve the representative rule.
    def find(i):
        while representatives[i] != i:
            i = representatives[i]
        return i
    for i, row in enumerate(late):
        representatives[i] = i
        for line in row["lines"]:
            previous = owner.setdefault(line, i)
            a, b = find(i), find(previous)
            representatives[max(a, b)] = min(a, b)
    retained = [row for i, row in enumerate(late) if find(i) == i]
    by_head = {name: aggregate_formula([row for row in records if bool(row["enrolled_heads"]) == needed])
               for name, needed in (("formula", True), ("other", False))}
    collapsed = aggregate_formula(retained)
    qualified = all(
        by_head["other"]["policies"][rule]["strict"]["eligible"] >= 64
        and 4 * by_head["other"]["policies"][rule]["strict"]["passed"]
        >= 3 * by_head["other"]["policies"][rule]["strict"]["eligible"]
        and 4 * collapsed["policies"][rule]["strict"]["passed"] >= 3 * collapsed["cases"]
        for rule in PARSERS
    )
    return {
        "cohorts": by_head, "collapsed": collapsed, "late_cases": len(late),
        "enrolled_heads": len(enrolment),
        "sample_used_heads": len({tuple(head) for row in records for head in row["enrolled_heads"]}),
        "repeated_exact_lines": sum(count > 1 for count in sampled_lines.values()),
        "repeated_line_occurrences": sum(count for count in sampled_lines.values() if count > 1),
        "qualified": qualified, "retained_origins": [row["coordinates"][0] for row in retained],
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    methods = {"dose": dose, "formula": formula}
    parser.add_argument("task", choices=methods)
    args = parser.parse_args()
    clock = time.monotonic()
    value = methods[args.task]()
    value["complete_utc"] = screen.utc()
    value["wall_s"] = round(time.monotonic() - clock, 6)
    value["code"] = screen.fingerprint(Path(__file__))
    screen.write_json(screen.RESULTS / f"{args.task}.json", value)
    print({key: value for key, value in value.items()
           if key not in ("cases", "retained_origins")})


if __name__ == "__main__":
    main()
