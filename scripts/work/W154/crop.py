"""Check whether conservatively inferred Trifid copy cores support a second-window gain."""

import argparse
import json
import random
import signal
from collections import Counter
from functools import lru_cache
from itertools import combinations, product
from pathlib import Path
from time import perf_counter

import aliases
import register as run
from phase import CUBE, TRACTS, encode, literal_replay, phase_protocol, physical_wires, shifted_weave
from scripts.work.W154.replay import describe, replay_scores, within


TITLE = "### Follow-up 5 — Test the inferred core and a geometry-only second-window choice"
MODES = ("narrow", "core", "crop")
ARMS = ("two", "position_shuffle", "renamed")
STRATA = ("fixed", "varied")
PUBLIC = run.WORK / "crop_public.json"
PRIVATE = run.WORK / "crop_truth.json"
SELECTION = run.WORK / "crop_selection.json"


def no_adjacent_equal(rows):
    return all(a != b for row in rows for a, b in zip(row, row[1:]))


def draw_sources(seed, tracts, absent):
    rng = random.Random(seed)
    bank = rng.sample(CUBE, 27)
    original = [[rng.choice(bank) for _ in range(26)] for _ in range(3)]
    order = random.Random(seed + 400000).sample(bank, len(bank))
    cycle = dict(zip(order, order[1:] + order[:1]))
    a, _, width = tracts[absent - 1]
    copied = original[0][a:a + width]
    shuffled = copied.copy()
    random.Random(seed + 700000).shuffle(shuffled)
    if shuffled == copied:
        different = next(((i, j) for i, j in combinations(range(width), 2)
                          if copied[i] != copied[j]), None)
        if different is None:
            return []
        i, j = different
        shuffled[i], shuffled[j] = shuffled[j], shuffled[i]
    sources = []
    for arm in ARMS:
        source = [row.copy() for row in original]
        for n, (left, right, length) in enumerate(tracts, 1):
            anchor = original[0][left:left + length]
            insertion = anchor
            if n == absent and arm == "position_shuffle":
                insertion = shuffled
            if n == absent and arm == "renamed":
                insertion = [cycle[cell] for cell in anchor]
            source[n][right:right + length] = insertion
        sources.append((arm, source))
    return sources


def generate():
    received = []
    counts = {}
    for st, setting in product(range(len(STRATA)), range(len(run.SETTINGS))):
        stratum = STRATA[st]
        periods = run.SETTINGS[setting]
        begin = 2026120317000 + 3000 * st + 1000 * setting
        accepted = 0
        statuses = Counter()
        for attempt in range(768):
            seed = begin + attempt
            rng = random.Random(seed + 500000)
            tracts = TRACTS if stratum == "fixed" else tuple(rng.choice(aliases.LAYOUTS) for _ in range(2))
            absent = 2 - accepted % 2
            arms = draw_sources(seed, tracts, absent)
            statuses["attempted"] += 1
            if not arms:
                statuses["unshufflable"] += 1
                continue
            encoded = [(arm, source, *encode(source, periods, (0, 0, 0), seed)) for arm, source in arms]
            if any(not no_adjacent_equal(rows) for _, _, rows, _ in encoded):
                statuses["adjacent_equal"] += 1
                continue
            accepted += 1
            for arm, source, rows, chart in encoded:
                received.append((rows, {"arm": arm, "seed": seed, "stratum": stratum, "setting": setting,
                                        "absent": None if arm == "two" else absent, "tracts": tracts,
                                        "source": source, "chart": chart}))
            if accepted == 32:
                break
        counts[f"{stratum}/{setting}"] = {"accepted": accepted, **statuses}
    random.Random(2026120317699).shuffle(received)
    run.write(PUBLIC, {"counts": counts, "packets": [{"id": n, "rows": rows}
                                                    for n, (rows, _) in enumerate(received)]})
    run.write(PRIVATE, [{"id": n, **truth} for n, (_, truth) in enumerate(received)])
    return {"draw_counts": counts, "packets": len(received)}


def consensus(options):
    if not options:
        return None, (), None
    peak = max((distinct, matches) for distinct, matches, _, _ in options)
    strongest = [(window, setting) for distinct, matches, window, setting in options
                 if (distinct, matches) == peak]
    translations = {b - a for (a, b, _), _ in strongest}
    periods = tuple(sorted({setting for _, setting in strongest}))
    if len(translations) != 1:
        return None, periods, None
    shift, = translations
    left = max(a for (a, _, _), _ in strongest)
    end = min(a + n for (a, _, n), _ in strongest)
    width = max(0, end - left)
    return (left, left + shift, width) if width >= 12 else None, periods, width


def subwindows(span):
    a, b, width = span
    return tuple((a + k, b + k, 12) for k in range(width - 11))


def symbolic_rows(cores, setting):
    periods = run.SETTINGS[setting]
    source = [[tuple((row, i, axis) for axis in range(3)) for i in range(26)] for row in range(3)]
    for n, (a, b, width) in enumerate(cores, 1):
        source[n][b:b + width] = source[0][a:a + width]
    names = {}
    rows = []
    for row, period in zip(source, periods):
        woven = shifted_weave(row, period, 0)
        reference = [tuple(row[i][a] for i, a in slots) for slots in physical_wires(period, 0)]
        assert list(woven) == reference
        rows.append(tuple(names.setdefault(word, len(names)) for word in woven))
    return rows


@lru_cache(maxsize=None)
def place_crop(cores, guess):
    labels = symbolic_rows(cores, guess)
    rankings = []
    for pair in product(*map(subwindows, cores)):
        scores = run.score_windows(labels, pair)
        stages, _ = replay_scores(labels, pair, [(None,) * 3] * 83,
                                  expected=json.loads(json.dumps(scores)))
        status = describe(stages)
        assert guess in status["union"]
        added = set(status["row1"]) - set(status["union"])
        strict = added & set(status["row2"])
        rankings.append((-len(added), -len(strict), pair))
    best = min(rankings)
    return best[2], [-best[0], -best[1]], len(rankings)


def select():
    index = aliases.alias_index()
    index_replay = aliases.replay_alias_index(index)
    data = run.read(PUBLIC)
    records = []
    for packet in data["packets"]:
        sealed = aliases.seal_packet(packet["rows"], index)
        bounds = [consensus(candidates) for candidates in sealed["options"]]
        cores, periods, widths = map(list, zip(*bounds))
        shared_tuples = set(periods[0]) & set(periods[1])
        guessed = next(iter(shared_tuples)) if len(shared_tuples) == 1 else None
        crops = [None, None]
        added = [0, 0]
        menus = 0
        if all(cores) and guessed is not None:
            crops, added, menus = place_crop(tuple(cores), guessed)
        narrow = [choice[2] if choice else None for choice in sealed["narrow"]]
        records.append({"id": packet["id"], "narrow": narrow, "core": cores, "crop": crops,
                        "core_widths": widths, "periods_guess": guessed, "symbolic_added": added,
                        "crop_menu_size": menus,
                        "options": sealed["options"], "wide": sealed["wide"],
                        "narrow_options": sealed["narrow"]})
    run.write(SELECTION, {"public_sha256": run.digest(PUBLIC), "protocol_sha256": phase_protocol(TITLE),
                          "index_replay": index_replay, "packets": records})
    return {"hypotheses": len(records) * sum(map(len, index)),
            "symbolic_crop_pairs": sum(item["crop_menu_size"] for item in records)}


def thresholds(arms, method, complete):
    p = arms["two"]
    conservative = all(not count["true_excluded_on_genuine"] for count in arms.values())
    standalone = (method in ("narrow", "core") and complete and conservative
                  and p["true_dual_unique_period"] >= 88
                  and all(arms[arm]["both_selected"] <= 4 for arm in ARMS[1:]))
    gain = (complete and conservative and p["true_dual_added"] >= 48
            and all(arms[arm]["informative_false_dual"] <= 8 for arm in ARMS[1:]))
    return {"standalone": standalone, "incremental": gain}


def evaluate():
    data, truth, sealed = map(run.read, (PUBLIC, PRIVATE, SELECTION))
    assert sealed["public_sha256"] == run.digest(PUBLIC)
    assert sealed["protocol_sha256"] == phase_protocol(TITLE)
    index = aliases.alias_index()
    assert aliases.replay_alias_index(index) == sealed["index_replay"]
    scorecards = {stratum: {mode: {arm: Counter() for arm in ARMS} for mode in MODES}
                  for stratum in STRATA}
    paths = []
    reports = []
    for case, correct, frozen in zip(data["packets"], truth, sealed["packets"]):
        assert case["id"] == correct["id"] == frozen["id"]
        rows = case["rows"]
        assert no_adjacent_equal(rows)
        proposed = {"options": frozen["options"], "wide": frozen["wide"], "narrow": frozen["narrow_options"]}
        aliases.verify_options(rows, proposed, index)
        st, arm, setting = (correct[k] for k in ("stratum", "arm", "setting"))
        chart = list(map(tuple, correct["chart"]))
        source = [list(map(tuple, row)) for row in correct["source"]]
        literal_replay(rows, chart, source, [physical_wires(period, 0) for period in run.SETTINGS[setting]])
        for n, (a, b, width) in enumerate(correct["tracts"], 1):
            left = source[0][a:a + width]
            right = source[n][b:b + width]
            if correct["absent"] != n:
                assert left == right
            elif arm == "position_shuffle":
                assert Counter(left) == Counter(right) and left != right
            else:
                assert all(x != y for x, y in zip(left, right))
                by_cell = dict(zip(left, right))
                assert len(set(by_cell.values())) == len(by_cell) and [by_cell[x] for x in left] == right
        cores = [consensus(choices) for choices in proposed["options"]]
        assert frozen["core"] == [list(core) if core else None for core, _, _ in cores]
        assert frozen["core_widths"] == [width for _, _, width in cores]
        if frozen["crop_menu_size"]:
            windows, stats, size = place_crop(tuple(core for core, _, _ in cores), frozen["periods_guess"])
            assert list(map(list, windows)) == frozen["crop"] and stats == frozen["symbolic_added"]
            assert size == frozen["crop_menu_size"]
        record = {"id": case["id"], "seed": correct["seed"], "stratum": st, "arm": arm,
                  "setting": setting, "core_widths": frozen["core_widths"],
                  "inferred_setting": frozen["periods_guess"], "symbolic_crop_pairs": frozen["crop_menu_size"]}
        for mode in MODES:
            windows = frozen[mode]
            configured = run.score_windows(rows, windows)
            checks, certificates = replay_scores(rows, windows, chart, expected=json.loads(json.dumps(configured)))
            statuses = describe(checks)
            real = [n != correct["absent"] and within(span, planted)
                    for n, (span, planted) in enumerate(zip(windows, correct["tracts"]), 1)]
            new = (set(statuses["row1"]) - set(statuses["union"])) - {setting}
            strict = new & set(statuses["row2"])
            survived = statuses["union"]
            tally = scorecards[st][mode][arm]
            tally["packets"] += 1
            tally["both_selected"] += all(windows)
            tally["both_correct"] += all(real)
            tally["correct_legs"] += sum(real)
            tally["true_survived"] += setting in survived
            tally["unique_true"] += survived == [setting]
            tally["unique_wrong"] += len(survived) == 1 and survived != [setting]
            tally["all_rejected"] += not survived
            tally["informative_false_dual"] += arm != "two" and all(windows) and 0 < len(survived) < 3
            tally["true_dual_unique_period"] += all(real) and survived == [setting]
            tally["true_dual_added"] += all(real) and setting in survived and bool(new)
            tally["true_dual_strict_added"] += all(real) and setting in survived and bool(strict)
            for n, is_real in enumerate(real):
                if is_real:
                    assert checks[setting]["mismatches"][n] == 0
                    tally["true_excluded_on_genuine"] += checks[setting]["reject"][n]
            if all(real):
                tally["true_excluded_on_genuine"] += checks[setting]["reject"][2]
            paths.extend({"id": case["id"], "mode": mode, **cert} for cert in certificates)
            record[mode] = {"windows": windows, "real": real, "survivors": statuses,
                            "new_rivals": sorted(new), "strict_union_only": sorted(strict)}
        reports.append(record)
    assert len(reports) == len(data["packets"]) == len(truth) == len(sealed["packets"])
    qualified = {}
    for st, modes in scorecards.items():
        complete = all(k["accepted"] == 32 for cell, k in data["counts"].items() if cell.startswith(st + "/"))
        qualified[st] = {mode: thresholds(arms, mode, complete) for mode, arms in modes.items()}
    bulk = {"summary": scorecards, "qualification": qualified, "draw_counts": data["counts"],
            "closure_stages": len(reports) * len(MODES) * len(run.SETTINGS) * 3,
            "positions_reencoded": len(reports) * 78, "paths": len(paths), "protocol_sha256": phase_protocol(TITLE),
            "pins": {path.name: run.digest(path) for path in (PUBLIC, PRIVATE, SELECTION, Path(__file__))}}
    run.write(run.ROOT / "results/work/W154/crop_packets.json", reports)
    run.write(run.ROOT / "results/work/W154/crop_paths.json", paths)
    return bulk


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("generate", "select", "evaluate"))
    args = parser.parse_args()
    signal.alarm(300)
    started = perf_counter()
    tasks = {"generate": generate, "select": select, "evaluate": evaluate}
    result = tasks[args.stage]()
    report = {**result, "seconds": perf_counter() - started}
    if args.stage == "evaluate":
        run.write(run.ROOT / "results/work/W154/crop.json", report)
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
