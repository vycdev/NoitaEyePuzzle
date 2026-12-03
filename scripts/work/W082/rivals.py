"""Test expiry outside the training anchors and a switch after either marker."""

from collections import Counter
from time import perf_counter

import replay
import screen


SEEDS = range(822001, 822129)
LAWS = {
    "three": (0, 3), "four": (0, 4), "five": (0, 5), "delay_four": (1, 5),
    "persistent": (0, 40), "none": (0, 0), "either": (0, 4),
}
CONDITIONS = ("independent", "common_swap", "rare_swap", "identical")


def switches(law, interior, boundary):
    first, end = LAWS[law]
    active = set(range(boundary + first, min(40, boundary + end)))
    if law == "either":
        active.update(range(interior + 1, min(boundary, interior + 5)))
    return active


def replay_state(pos, law, interior, boundary):
    if pos < boundary:
        return int(law == "either" and 1 <= pos - interior <= 4)
    offset = pos - boundary + 1
    name = law if law != "either" else "four"
    return int({
        "three": offset <= 3, "four": offset <= 4, "five": offset <= 5,
        "delay_four": 2 <= offset <= 5, "persistent": True, "none": False,
    }[name])


def sanity_geometry():
    layouts = Counter()
    for boundary in screen.BOUNDARIES:
        for interior in range(1, boundary, 2):
            layouts["legal_marker_layouts"] += 1
            layouts["adjacent_markers"] += interior + 1 == boundary
            layouts["four_visible_after_interior"] += interior + 4 < boundary
            for law in LAWS:
                active = switches(law, interior, boundary)
                assert active == {i for i in range(40) if replay_state(i, law, interior, boundary)}
                assert not active.intersection(range(interior))
                if law != "none":
                    assert {boundary + 1, boundary + 2} <= active
                layouts["law_layouts_checked"] += 1
    return layouts


def paired_charts(charts, common, rare):
    def swapped(pair):
        first, second = pair
        change = charts[0].copy()
        change[first], change[second] = change[second], change[first]
        return [charts[0], change]

    return {
        "independent": charts, "common_swap": swapped(common), "rare_swap": swapped(rare),
        "identical": [charts[0], charts[0]],
    }


def build_records(source, recipes, charts, law, counters):
    train, withheld, answers = [], [], []
    for idx, recipe in enumerate(recipes):
        start, boundary, interior = (recipe[k] for k in ("start", "boundary", "interior"))
        text = source[start:start + 40]
        active = switches(law, interior, boundary)
        data = [charts[pos in active][letter] for pos, letter in enumerate(text)]
        data[interior] = screen.MARKER
        data.insert(boundary, screen.MARKER)
        record = screen.expose(text, recipe, data, train=idx >= 6)
        interior_replay, boundary_replay = replay.geometry(record)
        assert (interior, boundary) == (interior_replay, boundary_replay)
        alternate = [
            screen.MARKER if ix in (interior, boundary) else (
                charts[replay_state(ix - (ix > boundary), law, interior, boundary)][text[ix - (ix > boundary)]]
            ) for ix in range(41)
        ]
        assert alternate == data
        if idx < 6:
            withheld.append(record)
            answers.append(data)
        else:
            train.append(record)
        counters["physical_glyphs"] += 41
    return train, withheld, answers


def anchor_fit(records, counters):
    maps = [{}, {}]
    observed_pairs = [set(), set()]
    for record in records:
        data, boundary, interior = screen.parse(record)
        _, r_boundary = replay.geometry(record)
        observations = tuple(zip(record["plain"], data))
        maps[0].update(observations[:interior])
        maps[1].update(observations[boundary + 1:boundary + 3])
        # Alternate route stays on printed indices and does not remove either glyph.
        for physical, glyph in enumerate(record["printed"]):
            if glyph == screen.MARKER:
                if physical < r_boundary:
                    break
            observed_pairs[0].add((record["plain"][physical], glyph))
        for physical in (r_boundary + 2, r_boundary + 3):
            observed_pairs[1].add((record["plain"][physical - 1], record["printed"][physical]))
        counters["anchor_positions"] += interior + 2
    for chart, pairs in zip(maps, observed_pairs):
        assert len(pairs) == len({x for x, _ in pairs}) == len({y for _, y in pairs})
        assert chart == dict(pairs)
    return maps


def forecasts(records, maps, counters):
    results = {law: [] for law in LAWS}
    for row in records:
        _, boundary, interior = screen.parse(row)
        for law in LAWS:
            active = switches(law, interior, boundary)
            prediction = [maps[x in active].get(letter) for x, letter in enumerate(row["plain"])]
            assert prediction == [
                maps[replay_state(x, law, interior, boundary)].get(letter)
                for x, letter in enumerate(row["plain"])
            ]
            results[law].append(prediction)
            counters["prediction_positions"] += len(prediction)
    return results


def grade(records, forecasts_by_law, answers, truth, true_maps, table, counters):
    joint = {law: Counter() for law in LAWS}
    boundary_only = {law: Counter() for law in LAWS}
    for example, (record, printed) in enumerate(zip(records, answers)):
        data, boundary, interior = screen.parse({"plain": record["plain"], "printed": printed})
        after = list(range(boundary, boundary + 6))
        inside = list(range(interior + 1, min(interior + 5, boundary)))
        observed = data[boundary:boundary + 6] + [data[x] for x in inside]
        _, r_b = replay.geometry(record)
        independent_actual = printed[r_b + 1:r_b + 7] + [printed[x] for x in inside]
        assert independent_actual == observed
        true_switches = switches(truth, interior, boundary)
        for law, rows in forecasts_by_law.items():
            positions = after + inside
            pred = [rows[example][x] for x in positions]
            pair = list(zip(pred, observed))
            for counts, comparisons in ((boundary_only[law], pair[:6]), (joint[law], pair)):
                covered = [x == y for x, y in comparisons if x is not None]
                counts["covered_errors"] += covered.count(False)
                counts["exact_examples"] += len(covered) == len(comparisons) and all(covered)
            r_errors = sum(
                value is not None and value != printed[pos + (pos >= r_b)]
                for pos, value in zip(positions, pred)
            )
            r_complete = all(value == seen for value, seen in zip(pred, independent_actual))
            assert r_errors == sum(value is not None and value != seen for value, seen in pair)
            assert r_complete == (None not in pred and pred == observed)

            disputed = true_switches.symmetric_difference(switches(law, interior, boundary))
            discriminating = set()
            for pos in positions:
                letter = record["plain"][pos]
                same_charts_prediction = true_maps[replay_state(pos, law, interior, boundary)][letter]
                assert (pos in disputed and true_maps[0][letter] != true_maps[1][letter]) == (
                    same_charts_prediction != data[pos]
                )
                if same_charts_prediction != data[pos]:
                    discriminating.add(pos)
            table[law]["same_chart_disagreements"] += len(discriminating)
            table[law]["same_chart_joint_tie_examples"] += not discriminating
            counters["scored_positions"] += len(positions)
    for label, results in (("joint", joint), ("post_boundary", boundary_only)):
        survivors = {law for law, counts in results.items() if not counts["covered_errors"]}
        for law, counts in results.items():
            success = law in survivors and counts["exact_examples"] >= 4
            table[law][label + "_complete_packets"] += success
            table[law][label + "_unique_packets"] += success and survivors == {law}
            table[law][label + "_covered_errors"] += counts["covered_errors"]
            table[law][label + "_exact_examples"] += counts["exact_examples"]


def run():
    started = perf_counter()
    source = screen.verse()
    frequencies = Counter(source)
    common = sorted(frequencies, key=lambda x: (-frequencies[x], x))[:2]
    rare = sorted(frequencies, key=lambda x: (frequencies[x], x))[:2]
    table = {condition: {law: {candidate: Counter() for candidate in LAWS} for law in LAWS} for condition in CONDITIONS}
    counters = sanity_geometry()
    for seed in SEEDS:
        charts, recipes = screen.draw(source, seed, 30)
        for condition, chart_pair in paired_charts(charts, common, rare).items():
            for law in LAWS:
                train, withheld, answers = build_records(source, recipes, chart_pair, law, counters)
                maps = anchor_fit(train, counters)
                forecast = forecasts(withheld, maps, counters)
                grade(withheld, forecast, answers, law, chart_pair, table[condition][law], counters)
    outcomes = {
        condition: {law: m["four"]["joint_unique_packets"] for law, m in arms.items()}
        for condition, arms in table.items()
    }
    assert all(
        row["joint_unique_packets"] == 0 for arm in table["identical"].values() for row in arm.values()
    )
    fixed = outcomes["independent"]
    qualified = fixed["four"] >= 96 and all(fixed[law] <= 16 for law in LAWS if law != "four")
    screen.write(screen.RESULTS / "rivals.json", {
        "qualified": qualified, "four_unique_packets": outcomes, "matrix": table, "work_replayed": counters,
        "swaps": {"common": {x: frequencies[x] for x in common}, "rare": {x: frequencies[x] for x in rare}},
        "seeds": [SEEDS.start, SEEDS.stop - 1], "laws": LAWS,
        "runtime_seconds": round(perf_counter() - started, 6), "recipe": "python3 -B scripts/work/W082/rivals.py",
    })
    print({"four_unique": outcomes, "qualified": qualified, "audited": dict(counters)})


if __name__ == "__main__":
    run()
