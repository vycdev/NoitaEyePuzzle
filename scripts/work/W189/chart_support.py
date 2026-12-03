"""W189 exact chart support and type-replacement census."""

import argparse
import csv
import hashlib
import io
import json
import sys
from collections import Counter, defaultdict
from functools import lru_cache
from itertools import permutations, product
from math import comb
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(HERE.parent / "W011"))
from recount import CANONICAL, NAMES, REPO_TYPE, geometry_triples, triangles


UNIVERSE = frozenset(range(125))
TARGET = frozenset(range(83))
DIGITS = tuple(product(range(5), repeat=3))
IDENTITY = ((0, 1, 2, 3, 4), (0, 1, 2))
MENUS = ("all", "center_anchored")
CRITERIA = ("at_least_tie", "exact_tie", "strict_win")
DIGIT_WEIGHTS = (25, 5, 1)


def rank(digits):
    high, middle, low = digits
    return 25 * high + 5 * middle + low


def chart_id(chart):
    return "/".join("".join(map(str, permutation)) for permutation in chart)


def chart_catalogue():
    return tuple(product(permutations(range(5)), permutations(range(3))))


def forward_map(chart):
    pupil, order = chart
    return tuple(rank(tuple(pupil[digits[slot]] for slot in order)) for digits in DIGITS)


def acceptance(mapping):
    return frozenset(raw for raw, mapped in enumerate(mapping) if mapped in TARGET)


def as_mask(values):
    return sum(1 << value for value in values)


def popcount(mask):
    # Python 3.9 on PATH does not have int.bit_count.
    return bin(mask).count("1")


def axis_slices():
    slices = []
    for stride in DIGIT_WEIGHTS:
        run = (1 << stride) - 1
        periodic = sum(run << start for start in range(0, 125, 5 * stride))
        slices.append(tuple(periodic << (digit * stride) for digit in range(5)))
    return slices


def slice_acceptance(chart, slices):
    pupil, (leading, middle, trailing) = chart
    inverse = tuple(pupil.index(value) for value in range(5))
    # Union of the three full planes and the first eight cells of the fourth.
    full = sum(slices[leading][inverse[value]] for value in range(3))
    partial = slices[leading][inverse[3]]
    middle_zero = slices[middle][inverse[0]]
    middle_one = slices[middle][inverse[1]]
    trailing_012 = sum(slices[trailing][inverse[value]] for value in range(3))
    return full | (partial & (middle_zero | (middle_one & trailing_012)))


def load_eyes():
    input_paths = ("data/derived/trigrams.csv", "data/derived/messages.json")
    csv_bytes, json_bytes = ((ROOT / path).read_bytes() for path in input_paths)
    observed_csv = list(csv.DictReader(io.StringIO(csv_bytes.decode("utf-8"))))
    expected_csv = []
    messages = json.loads(json_bytes)
    assert messages["orientation_labels"] == ["center", "up", "right", "down", "left"]
    assert set(messages["messages"]) == set(NAMES)
    shaped = {shape: Counter() for shape in CANONICAL}
    events = []
    for name in NAMES:
        message = messages["messages"][name]
        replay = []
        for index, (pair, shape, triple) in enumerate(geometry_triples(message["glyphs"], message["rows"])):
            physical = [triple[slot] for slot in CANONICAL[shape]]
            coordinates = [[g["row"], g["col"]] for g in physical]
            digits = [g["orientation"] for g in physical]
            value = rank(digits)
            item = dict(index=index, row_pair=pair, type=REPO_TYPE[shape], coordinates=coordinates,
                        digits=digits, value=value)
            replay.append(item)
            expected_csv.append(dict(message=name, index=str(index), row_pair=str(pair),
                                     type=item["type"], digits_base5="".join(map(str, digits)), value=str(value)))
            shaped[shape][value] += 1
            events.append((name, shape, item))
        assert replay == triangles(message["rows"]) == message["trigrams"], name
        assert [item["value"] for item in replay] == message["values"], name
    assert expected_csv == observed_csv and len(events) == 1036
    counts = {"pooled": sum(shaped.values(), Counter()), **shaped}
    return counts, events, {path: hashlib.sha256(data).hexdigest()
                            for path, data in zip(input_paths, (csv_bytes, json_bytes))}


def groups(values, chart, canonical):
    return tuple(tuple(sorted(x for x in values if (x in chart) - (x in canonical) == delta))
                 for delta in (-1, 0, 1))


@lru_cache(maxsize=None)
def profile_choices(profile, size):
    """All class allocations for a subset and the corresponding subset counts."""
    negatives, zeros, positives = profile
    possibilities = []
    for n_neg in range(min(negatives, size) + 1):
        for n_pos in range(max(0, size - n_neg - zeros), min(positives, size - n_neg) + 1):
            n_zero = size - n_neg - n_pos
            counts = (n_neg, n_zero, n_pos)
            ways = comb(negatives, n_neg) * comb(zeros, n_zero) * comb(positives, n_pos)
            possibilities.append((n_pos - n_neg, counts, ways))
    return possibilities


def allocations(groups_of_types, size):
    totals = Counter()
    first = {}
    for delta, counts, ways in profile_choices(tuple(map(len, groups_of_types)), size):
        witness = tuple(sorted(x for group, count in zip(groups_of_types, counts) for x in group[:count]))
        totals[delta] += ways
        first[delta] = min(first.get(delta, witness), witness)
    return totals, first


def criterion_met(criterion, difference):
    if criterion == "exact_tie":
        return difference == 0
    return difference >= (criterion == "strict_win")


def distances(observed, chart, canonical, universe=UNIVERSE):
    base_diff = len(observed & chart) - len(observed & canonical)
    in_groups = groups(observed, chart, canonical)
    out_groups = groups(universe - observed, chart, canonical)
    minima = dict.fromkeys(CRITERIA)
    for size in range(min(len(observed), len(universe - observed)) + 1):
        deleted, first_del = allocations(in_groups, size)
        inserted, first_ins = allocations(out_groups, size)
        waiting = {criterion: [0, None] for criterion in CRITERIA if minima[criterion] is None}
        for d_del, n_del in deleted.items():
            for d_ins, n_ins in inserted.items():
                change = base_diff - d_del + d_ins
                witness = (first_del[d_del], first_ins[d_ins])
                for criterion, result in waiting.items():
                    if criterion_met(criterion, change):
                        result[0] += n_del * n_ins
                        result[1] = min(result[1] or witness, witness)
        for criterion, (count, witness) in waiting.items():
            if count:
                minima[criterion] = dict(size=size, inventory_count=count, remove=witness[0], add=witness[1])
        if all(result is not None for result in minima.values()):
            break
    return minima


def check_small_distances():
    from itertools import combinations

    universe = frozenset(range(5))
    supports = [frozenset(pair) for pair in combinations(universe, 2)]
    checks = 0
    for canonical, chart, observed in product(supports, repeat=3):
        predicted = distances(observed, chart, canonical, universe)
        expected = dict.fromkeys(CRITERIA)
        for size in range(3):
            literal = product(combinations(sorted(observed), size), combinations(sorted(universe - observed), size))
            passing = {criterion: [] for criterion in CRITERIA}
            for remove, add in literal:
                changed = (observed - set(remove)) | set(add)
                diff = len(changed & chart) - len(changed & canonical)
                for criterion in CRITERIA:
                    if criterion_met(criterion, diff):
                        passing[criterion].append((remove, add))
            for criterion, witnesses in passing.items():
                if witnesses and expected[criterion] is None:
                    rem, add = min(witnesses)
                    expected[criterion] = dict(size=size, inventory_count=len(witnesses), remove=rem, add=add)
        assert predicted == expected, (observed, chart, canonical)
        checks += 1
    return checks


def menu_members(charts):
    return {"all": list(charts), "center_anchored": [chart for chart in charts if chart[0][0] == 0]}


def score_summary(scores, members, accepted):
    representatives = {}
    for chart in members:
        representatives.setdefault(accepted[chart], chart)
    ordered = sorted((scores[chart] for chart in representatives.values()), reverse=True)
    return dict(best=ordered[0], margin=ordered[0] - ordered[1],
                best_charts=[chart_id(chart) for chart in members if scores[chart] == ordered[0]],
                best_classes=ordered.count(ordered[0]), classes=len(ordered))


def score(observed, accepted, masks):
    observed_mask = as_mask(observed)
    scores = {chart: len(observed & support) for chart, support in accepted.items()}
    assert scores == {chart: popcount(observed_mask & mask) for chart, mask in masks.items()}
    return scores


def verify_controls(accepted, masks, menus):
    planted = ((0, 2, 3, 4, 1), (2, 0, 1))
    inverse_pupil = (0, 4, 1, 2, 3)
    recoded = frozenset(rank((inverse_pupil[b], inverse_pupil[c], inverse_pupil[a]))
                       for a, b, c in DIGITS[:83])
    free_changed = (TARGET - {78}) | {83}
    anchor_changed = (TARGET - {80}) | {85}
    free_rival = ((1, 0, 2, 3, 4), (0, 1, 2))
    anchor_rival = ((0, 2, 1, 3, 4), (0, 1, 2))
    result = {}
    for name, support in (("full_identity", TARGET), ("full_recoded", recoded),
                          ("one_free_tie", free_changed), ("one_anchored_still_behind", anchor_changed)):
        assert len(support) == 83
        scores = score(support, accepted, masks)
        result[name] = {menu: score_summary(scores, members, accepted) for menu, members in menus.items()}
        result[name]["identity_score"] = scores[IDENTITY]
        if name == "full_identity":
            assert result[name]["all"]["best_charts"] == [chart_id(IDENTITY)] and scores[IDENTITY] == 83
        elif name == "full_recoded":
            assert result[name]["all"]["best_charts"] == [chart_id(planted)] and scores[planted] == 83
        elif name == "one_free_tie":
            assert scores[free_rival] == scores[IDENTITY] == 82
            assert result[name]["all"]["best"] == 82
            result[name]["designated_rival"] = [chart_id(free_rival), scores[free_rival]]
        else:
            assert scores[anchor_rival] == 81 and scores[IDENTITY] == 82
            assert result[name]["center_anchored"]["best_charts"] == [chart_id(IDENTITY)]
            result[name]["designated_rival"] = [chart_id(anchor_rival), scores[anchor_rival]]
    return result


def one_type_replay(observed, scores, accepted, masks):
    rivals = [(chart, support, masks[chart]) for chart, support in accepted.items()
              if support != accepted[IDENTITY]]
    base_mask = as_mask(observed)
    found = defaultdict(list)
    for remove, add in product(sorted(observed), sorted(UNIVERSE - observed)):
        changed_mask = (base_mask & ~(1 << remove)) | (1 << add)
        canonical_score = popcount(changed_mask & masks[IDENTITY])
        for chart, support, mask in rivals:
            rebuilt_score = popcount(changed_mask & mask)
            assert rebuilt_score == scores[chart] - (remove in support) + (add in support)
            if rebuilt_score >= canonical_score:
                found[chart].append((remove, add, canonical_score, rebuilt_score))
    return dict(found)


def alias_groups(items):
    grouped = defaultdict(list)
    for chart, support in items:
        grouped[support].append(chart_id(chart))
    return [aliases for aliases in grouped.values() if len(aliases) > 1]


def evaluate_inventory(observed, mappings, accepted, masks):
    scores = score(observed, accepted, masks)
    canonical = accepted[IDENTITY]
    one_swaps = one_type_replay(observed, scores, accepted, masks)
    records = {}
    for chart, support in accepted.items():
        if support == canonical:
            continue
        loss = scores[IDENTITY] - scores[chart]
        minima = distances(observed, support, canonical)
        deltas = [int(x in support) - int(x in canonical) for x in range(125)]
        removals = sorted(deltas[x] for x in observed)
        additions = sorted((deltas[x] for x in UNIVERSE - observed), reverse=True)
        extreme = [-loss]
        for removal, addition in zip(removals, additions):
            extreme.append(extreme[-1] + addition - removal)
        for criterion, threshold in (("at_least_tie", 0), ("strict_win", 1)):
            expected = next((k for k, diff in enumerate(extreme) if diff >= threshold), None)
            assert expected == (minima[criterion] and minima[criterion]["size"])
        if observed == TARGET:
            assert loss > 0
            assert minima["exact_tie"]["size"] == (loss + 1) // 2
            assert minima["strict_win"]["size"] == loss // 2 + 1
        for criterion, result in minima.items():
            if result is None:
                continue
            remove, add, size = result["remove"], result["add"], result["size"]
            changed = (observed - set(remove)) | set(add)
            assert len(observed - changed) == len(changed - observed) == size
            tally = tuple(len(TARGET & {mappings[setting][value] for value in changed})
                          for setting in (IDENTITY, chart))
            assert tally == tuple(popcount(as_mask(changed) & masks[setting]) for setting in (IDENTITY, chart))
            assert criterion_met(criterion, tally[1] - tally[0])
            result["scores_identity_rival"] = tally
        one_rows = one_swaps.get(chart, [])
        if loss > 0:
            for criterion, result in minima.items():
                count = sum(criterion_met(criterion, rival - identity) for _, _, identity, rival in one_rows)
                assert count == (result["inventory_count"] if result and result["size"] == 1 else 0)
        records[chart_id(chart)] = dict(center_anchored=chart[0][0] == 0, score=scores[chart], loss=loss,
                                       minima=minima, every_one_type_tie_or_win=one_rows)
    return scores, records


def summarize_inventory(scores, records, accepted, menus):
    summaries = {}
    for menu, members in menus.items():
        rivals = {chart_id(chart): records[chart_id(chart)] for chart in members
                  if accepted[chart] != accepted[IDENTITY]}
        losses = Counter(row["loss"] for row in rivals.values())
        minima = {}
        for metric in CRITERIA:
            histogram = Counter(row["minima"][metric]["size"] for row in rivals.values() if row["minima"][metric])
            smallest = min(histogram)
            minima[metric] = dict(histogram=dict(sorted(histogram.items())), minimum=smallest,
                                  witnesses=[chart for chart, row in rivals.items()
                                             if row["minima"][metric]["size"] == smallest])
        summaries[menu] = dict(**score_summary(scores, members, accepted), charts=len(members),
                               min_loss=min(losses), loss_histogram=dict(sorted(losses.items())),
                               min_loss_witnesses=[chart for chart, row in rivals.items() if row["loss"] == min(losses)],
                               edits=minima, one_type_witness_count=sum(len(row["every_one_type_tie_or_win"])
                                                                      for row in rivals.values()),
                               prediction_violators=[chart for chart, row in rivals.items()
                                                      if row["loss"] < 3 or row["every_one_type_tie_or_win"]])
    return summaries


def null_calibration(observed, observed_summaries, accepted, masks, menus):
    from random import Random

    seed, samples = 1892157, 199
    random = Random(seed)
    strata = [[i for i, triple in enumerate(DIGITS) if triple.count(0) == zeros] for zeros in range(4)]
    strata_counts = [sum(x in observed for x in population) for population in strata]
    rows = {menu: [] for menu in menus}
    for _ in range(samples):
        null = frozenset(x for population, n in zip(strata, strata_counts) for x in random.sample(population, n))
        assert len(null) == len(observed)
        assert [sum(x in null for x in population) for population in strata] == strata_counts
        scores = score(null, accepted, masks)
        for menu, members in menus.items():
            summary = score_summary(scores, members, accepted)
            rows[menu].append({name: summary[name] for name in ("best", "margin", "best_classes")})
    results = {}
    for menu, repetitions in rows.items():
        ranks = {metric: 1 + sum(row[metric] >= observed_summaries[menu][metric] for row in repetitions)
                 for metric in ("best", "margin")}
        results[menu] = dict(rows=repetitions, inclusive_rank_numerators=ranks, rank_denominator=samples + 1)
    return dict(seed=seed, strata_sizes=list(map(len, strata)), strata_counts=strata_counts, menus=results)


def main(controls_only):
    charts = chart_catalogue()
    menus = menu_members(charts)
    assert tuple(map(len, menus.values())) == (720, 144)
    mappings = {chart: forward_map(chart) for chart in charts}
    assert all(len(set(mapping)) == 125 for mapping in mappings.values())
    accepted = {chart: acceptance(mapping) for chart, mapping in mappings.items()}
    slices = axis_slices()
    masks = {chart: slice_acceptance(chart, slices) for chart in charts}
    assert all(len(accepted[chart]) == 83 and as_mask(accepted[chart]) == masks[chart] for chart in charts)
    controls = verify_controls(accepted, masks, menus)
    toy_checks = check_small_distances()
    print(json.dumps(dict(controls=controls, toy_checks=toy_checks)), flush=True)
    if controls_only:
        return

    counts, events, hashes = load_eyes()
    supports = {name: frozenset(counter) for name, counter in counts.items()}
    summary = dict(inputs_sha256=hashes, trigrams=len(events), glyphs=3 * len(events),
                   acceptance_aliases=alias_groups(accepted.items()), controls=controls, toy_checks=toy_checks,
                   supports={}, menus={}, orientation_intersections={})
    records_by_support = {}
    for name, observed in supports.items():
        summary["supports"][name] = dict(occurrences=sum(counts[name].values()), values=sorted(observed),
                                         output_aliases=alias_groups((chart, frozenset(mapping[x] for x in observed))
                                                                     for chart, mapping in mappings.items()))
        if observed not in records_by_support:
            records_by_support[observed] = evaluate_inventory(observed, mappings, accepted, masks)
        scores, records = records_by_support[observed]
        summary["menus"][name] = summarize_inventory(scores, records, accepted, menus)

    for menu in MENUS:
        down = summary["menus"]["down-tip"][menu]
        up = summary["menus"]["up-tip"][menu]
        both = {metric: sorted(set(down[metric]) & set(up[metric])) for metric in ("best_charts", "min_loss_witnesses")}
        for metric in CRITERIA:
            both[metric] = sorted(set(down["edits"][metric]["witnesses"]) & set(up["edits"][metric]["witnesses"]))
        down_records, up_records = (records_by_support[supports[shape]][1] for shape in ("down-tip", "up-tip"))
        common_swaps = {}
        for chart in down_records.keys() & up_records.keys():
            if menu == "center_anchored" and not down_records[chart]["center_anchored"]:
                continue
            swaps = set(down_records[chart]["every_one_type_tie_or_win"]) & set(up_records[chart]["every_one_type_tie_or_win"])
            if swaps:
                common_swaps[chart] = sorted(swaps)
        both["one_type_witnesses"] = dict(sorted(common_swaps.items()))
        summary["orientation_intersections"][menu] = both

    summary["null"] = null_calibration(supports["pooled"], summary["menus"]["pooled"], accepted, masks, menus)
    output = ROOT / "results/work/W189"
    output.mkdir(parents=True, exist_ok=True)
    (output / "summary.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    for index, (observed, (_, records)) in enumerate(records_by_support.items()):
        labels = [name for name, support in supports.items() if support == observed]
        payload = dict(datasets=labels, type_values=sorted(observed), charts=records)
        (output / f"chart_distances_{index}.json").write_text(json.dumps(payload, separators=(",", ":")) + "\n",
                                                             encoding="utf-8")
    print(json.dumps(dict(supports={name: len(support) for name, support in supports.items()},
                          distinct_inventories=len(records_by_support),
                          menus=summary["menus"]["pooled"], intersection=summary["orientation_intersections"])))


if __name__ == "__main__":
    assert __debug__
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--controls-only", action="store_true")
    main(parser.parse_args().controls_only)
