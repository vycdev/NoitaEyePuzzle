"""Fresh test of two independently observed reset-top glyphs."""

from collections import Counter, defaultdict
from itertools import combinations

from reset_screen import (
    BOOKS, RECEIPT, RESULTS, WORK, Budget, actions_from, consensus, digest, dump, load,
    physical_replay, plant_cases, read_book, replay_model, rng_for, solve_entry, summarized_settings, word,
)
from calibration import CALIBRATION, record
from robustness import ANCHORED, ROBUSTNESS, audit_models, replace_right, w153

from exact import displacement_forms

PUBLIC = WORK / "probe_public.json"
ANSWERS = WORK / "probe_evaluator.json"
FORECASTS = WORK / "probe_forecasts.json"
SEAL = WORK / "probe_seal.json"
REPORT = RESULTS / "probes.json"
MODES = ("known_probes", "wrong_probes", "offset_and_probes", "jitter_band")


def draw_fresh(edition, main_cases):
    runes = read_book(edition)
    old = [(item["rune"], item["index"]) for name, row in main_cases.items() if name.startswith(edition)
           for item in row["sources"]]
    unused = [(rune, start) for rune, letters in runes.items() for start in range(len(letters) - 31)
              if all(rune != r or abs(start - s) >= 32 for r, s in old)]
    random = rng_for("probe", edition, "source")
    picked = []
    for _ in range(32):
        rune, start = random.choice(unused)
        excerpt = runes[rune][start:start + 32]
        picked.append((rune, start))
        unused = [(r, s) for r, s in unused if r != rune or abs(s - start) >= 32]
        yield {"rune": rune, "index": start, "line": excerpt[0][1], "last_line": excerpt[-1][1],
               "actions": [action for action, _ in excerpt]}
    assert all(r1 != r2 or abs(s1 - s2) >= 32 for (r1, s1), (r2, s2) in combinations(old + picked, 2))


def generate(main_cases):
    entries = []
    answers = {}
    for edition in BOOKS:
        sources = list(draw_fresh(edition, main_cases))
        for i in range(16):
            pair = sources[2 * i:2 * i + 2]
            packets, truth = plant_cases(83, ("probe", edition, i), [source["actions"] for source in pair], pair)
            by_position = {position: glyph for glyph, position in enumerate(truth["chart"])}
            left_reset, right_reset = truth["resets"]
            probes = [by_position[left_reset], by_position[right_reset]]
            neighbor = by_position[(right_reset + 1) % 83]
            assert neighbor != probes[1]
            jitter = rng_for("probe", edition, i, "jitter").choice((-1, 1))
            for entry in packets:
                entry["probes"] = probes
                entry["wrong_probes"] = [probes[0], neighbor]
                entry["jitter_center"] = (entry["relative_reset"] + jitter) % 83
            answers[f"{edition}{i:02}"] = truth
            entries.extend(packets)
    assert len({entry["case"] for entry in entries}) == 96
    dump(PUBLIC, sorted(entries, key=lambda entry: entry["case"]))
    dump(ANSWERS, answers)


def chart_coordinates(entry, actions, model, physical=False):
    q = entry["q"]
    selectors = model["key"][:4]
    resets = [-selectors[actions[0][0]] % q, model["key"][-1]]
    traces = []
    for sequence, reset in zip(actions, resets):
        if physical:
            trace = physical_replay(q, entry["slopes"], selectors, list(range(q)), sequence, reset)
        else:
            trace = [(reset + sum(x * r for x, r in zip(form, selectors))) % q
                     for form in displacement_forms(sequence, entry["slopes"], q)]
        traces.append(trace)
    return resets, traces


def algebra_probe(entry, actions, model, probes):
    resets, traces = chart_coordinates(entry, actions, model)
    required = list(zip(probes, resets))
    for segment, coordinates in zip(entry["windows"], traces):
        required.extend(zip(segment["seen"], coordinates))
    if len(set(required)) != len({name for name, _ in required}):
        return None
    if len(set(required)) != len({coord for _, coord in required}):
        return None
    by_position = {coord: name for name, coord in required}
    return [by_position.get(coord) for coord in traces[1][len(entry["windows"][1]["seen"]):]]


def physical_probe(entry, actions, model, probes):
    q = entry["q"]
    resets, traces = chart_coordinates(entry, actions, model, physical=True)
    by_name = {}
    by_position = {}
    for segment, trace in zip(entry["windows"], traces):
        for name, coord in zip(segment["seen"], trace):
            assert by_name.get(name, coord) == coord and by_position.get(coord, name) == name
            by_name[name] = coord
            by_position[coord] = name
    for name, coord in zip(probes, resets):
        if by_name.get(name, coord) != coord or by_position.get(coord, name) != name:
            return None
        by_name[name] = coord
        by_position[coord] = name
    remaining_names = sorted(set(range(q)) - by_name.keys())
    remaining_coords = sorted(set(range(q)) - by_position.keys())
    by_name.update(zip(remaining_names, remaining_coords))
    chart = [by_name[glyph] for glyph in range(q)]
    for seq, reset, probe, segment in zip(actions, resets, probes, entry["windows"]):
        deck = sorted(range(q), key=lambda glyph: (chart[glyph] - reset) % q)
        assert deck[0] == probe
        decrypted = physical_replay(q, entry["slopes"], model["key"][:4], chart, seq, reset)
        assert decrypted[:len(segment["seen"])] == segment["seen"]
    return [by_position.get(coord) for coord in traces[1][len(entry["windows"][1]["seen"]):]]


def collect_extra(entry, fits, inspect, visits=None):
    rows = {name: defaultdict(list) for name in MODES}
    q = entry["q"]
    left_actions = entry["windows"][0]["actions"]
    for candidate, models in sorted(fits.items()):
        actions = (left_actions, actions_from(candidate))
        for model in models:
            known = inspect(entry, actions, model, entry["probes"])
            wrong = inspect(entry, actions, model, entry["wrong_probes"])
            if known is not None:
                rows["known_probes"][candidate].append(known)
                if model["delta"] == entry["relative_reset"]:
                    rows["offset_and_probes"][candidate].append(known)
            if wrong is not None:
                rows["wrong_probes"][candidate].append(wrong)
            if (model["delta"] - entry["jitter_center"]) % q in (0, 1, q - 1):
                rows["jitter_band"][candidate].append(model["forecast"])
            if visits is not None:
                visits.update({"comparisons": 2, "physically_replayed": (known is not None) + (wrong is not None)})
    return {name: {"words": sorted(data), "models": sum(map(len, data.values())),
                   "forecast": consensus([r for forecasts in data.values() for r in forecasts], 6)}
            for name, data in rows.items()}


def grade(public, rows, seal):
    assert seal == {"inputs": digest(PUBLIC), "forecasts": digest(FORECASTS)}
    answers = load(ANSWERS)
    counts = defaultdict(Counter)
    details = {}
    for name, truth in answers.items():
        expected = word(truth["actions"][1])
        left_reset, right_reset = truth["resets"]
        charts = {position: glyph for glyph, position in enumerate(truth["chart"])}
        for arm, packet in truth["packets"].items():
            entry = public[packet["id"]]
            assert entry["probes"] == [charts[left_reset], charts[right_reset]]
            assert entry["wrong_probes"] == [charts[left_reset], charts[(right_reset + 1) % 83]]
            assert (entry["jitter_center"] - entry["relative_reset"]) % 83 in (1, 82)
            withheld = truth["emissions"][1][26:]
            result = rows[packet["id"]]
            settings = {
                **result["settings"], **result["extra"],
                **{f"short_{key}": val for key, val in result["short"]["settings"].items()},
            }
            per_packet = {}
            for setting, data in settings.items():
                early = data["forecast"][:6] if setting.startswith("short_") else []
                final = data["forecast"][-6:]
                baseline = "short_unknown" if setting.startswith("short_") else "unknown"
                values = {
                    **record(data["words"], expected),
                    "early_forecast_named": sum(glyph is not None for glyph in early),
                    "early_forecast_correct": sum(a == b for a, b in zip(early, truth["emissions"][1][20:26])),
                    "forecast_named": sum(glyph is not None for glyph in final),
                    "forecast_correct": sum(a == b for a, b in zip(final, withheld)),
                    "gained_vs_unknown": data["words"] == [expected] and settings[baseline]["words"] != [expected],
                }
                for scope in (name[:2], "all"):
                    counts[(scope, arm, setting)].update(values)
                per_packet[setting] = {**values, "words": data["words"]}
            details[f"{name}/{arm}"] = per_packet
    known = counts[("all", "two", "known_probes")]
    clean = counts[("all", "clean", "known_probes")]
    wrong = counts[("all", "two", "wrong_probes")]
    checks = {
        "all_truths_retained": known["true_survives"] == clean["true_survives"] == 32,
        "no_wrong_unique_true_probes": known["wrong_unique"] == clean["wrong_unique"] == 0,
        "at_least_24_true_unique": known["correct_unique"] >= 24,
        "at_least_four_gained": known["correct_unique"] - counts[("all", "two", "unknown")]["correct_unique"] >= 4,
        "at_most_two_wrong_unique_bad_probes": wrong["wrong_unique"] <= 2,
    }
    short_true = counts[("all", "two", "short_true")]
    short_clean = counts[("all", "clean", "short_true")]
    short_unknown = counts[("all", "two", "short_unknown")]
    short_plus_one = counts[("all", "two", "short_plus_one")]
    long_unknown = counts[("all", "two", "unknown")]
    short_checks = {
        "all_truths_retained": short_true["true_survives"] == short_clean["true_survives"] == 32,
        "no_wrong_unique_true_offset": short_true["wrong_unique"] == short_clean["wrong_unique"] == 0,
        "at_least_24_true_unique": short_true["correct_unique"] >= 24,
        "gain_at_least_8": short_true["correct_unique"] - short_unknown["correct_unique"] >= 8,
        "matches_26_without_offset": short_true["correct_unique"] >= long_unknown["correct_unique"],
        "at_most_two_wrong_unique_plus_one": short_plus_one["wrong_unique"] <= 2,
    }
    return {
        "totals": {"/".join(key): dict(counter) for key, counter in counts.items()},
        "checks": checks, "short_checks": short_checks, "answers_sha256": digest(ANSWERS), "cases": details,
    }


def replay_cuts(entries, rows, budget):
    w153.ENGINE = ANCHORED
    counts = Counter()
    checked_entries = [(entry, 2) for entry in entries]
    forward = w153.run_engine(checked_entries, budget.remaining() - 3, anchor=True)
    for entry, found in zip(entries, forward):
        certified = audit_models(entry, found)
        for cutoff in (20, 26):
            replayed = {}
            for candidate, models in certified.items():
                keys = [model["key"] for model in models if model["deepest"] >= cutoff]
                if keys:
                    shortened = replace_right(entry, cutoff, candidate)
                    replayed[word(candidate)] = [
                        replay_model(shortened, word(candidate), key) for key in sorted(keys)
                    ]
            saved = rows[entry["case"]]
            if cutoff == 20:
                saved = saved["short"]
            original = replace_right(entry, cutoff, entry["windows"][1]["actions"])
            assert replayed == saved["fits"] and summarized_settings(original, replayed) == saved["settings"]
            counts[f"right_{cutoff}_words"] += len(replayed)
            counts[f"right_{cutoff}_models"] += sum(map(len, replayed.values()))
    assert next(forward, None) is None
    return dict(counts)


def run():
    main = load(RECEIPT)
    previous = [main, load(CALIBRATION), load(ROBUSTNESS)]
    budget = Budget(sum(row["timing"]["cpu_seconds"] for row in previous))
    if any(path.exists() for path in (PUBLIC, ANSWERS, SEAL)):
        raise FileExistsError("Use a fresh W174 generated directory for a new sealed run")
    generate(main["cases"])
    entries = load(PUBLIC)
    rows = {}
    for index, entry in enumerate(entries, start=1):
        fits = solve_entry(entry)
        short = replace_right(entry, 20, entry["windows"][1]["actions"])
        short_fits = solve_entry(short)
        rows[entry["case"]] = {
            "fits": fits, "settings": summarized_settings(entry, fits),
            "extra": collect_extra(entry, fits, algebra_probe),
            "short": {"fits": short_fits, "settings": summarized_settings(short, short_fits)},
        }
        if index % 24 == 0:
            print(f"Solved {index}/96 fresh reset-probe menus.", flush=True)
    dump(FORECASTS, rows)
    seal = {"inputs": digest(PUBLIC), "forecasts": digest(FORECASTS)}
    dump(SEAL, seal)
    print("Fresh probe outputs sealed.", flush=True)
    replayed = replay_cuts(entries, load(FORECASTS), budget)
    visits = Counter()
    for entry in entries:
        saved = rows[entry["case"]]
        assert saved["extra"] == collect_extra(entry, saved["fits"], physical_probe, visits)
    result = grade({entry["case"]: entry for entry in entries}, rows, load(SEAL))
    dump(REPORT, {**result, "seal": seal, "replayed": replayed, "probe_replay": dict(visits), "timing": budget.timing()})
    print(f"Fresh probe grade {result['checks']}.", flush=True)
    print(f"Short disclosure grade {result['short_checks']}.", flush=True)


if __name__ == "__main__":
    run()
