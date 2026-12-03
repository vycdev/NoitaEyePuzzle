"""A physically legal wrong-offset challenge for the sealed W174 repair rule."""

from collections import Counter, defaultdict
import hashlib

from reset_screen import (
    ANSWERS as MAIN_ANSWERS, BOOKS, RECEIPT, RESULTS, WORK, Budget,
    audit, chart_transport, compensated_reset, consensus, digest, dump, load, make_plant,
    packet, physical_replay, read_book, rng_for, solve_entry, summarized_settings, word,
)
from calibration import CALIBRATION, record
from map_aliases import REPORT as MAP_ALIASES, traces
from probe import ANSWERS as PROBE_ANSWERS, REPORT as PROBE_REPORT
from robustness import ROBUSTNESS

OVERLAP_ANSWERS = WORK / "overlap_evaluator.json"
OVERLAP_REPORT = RESULTS / "overlap.json"
PUBLIC = WORK / "matched_hint_public.json"
ANSWERS = WORK / "matched_hint_evaluator.json"
FORECASTS = WORK / "matched_hint_forecasts.json"
SEAL = WORK / "matched_hint_seal.json"
REPORT = RESULTS / "matched_hint.json"


def pairs(edition, occupied):
    runes = read_book(edition)
    pool = [(rune, start) for rune, data in runes.items() for start in range(len(data) - 31)
            if all(rune != r or abs(start - s) >= 32 for r, s in occupied)]
    rng = rng_for("stress", edition, "source")
    for _ in range(8):
        pair = []
        for j in range(2):
            candidates = pool if j == 0 else [(r, s) for r, s in pool if runes[r][s][0] != runes[r][s + 1][0]]
            rune, start = rng.choice(candidates)
            pool = [(r, s) for r, s in pool if r != rune or abs(s - start) >= 32]
            excerpt = runes[rune][start:start + 32]
            pair.append({"rune": rune, "index": start, "line": excerpt[0][1], "last_line": excerpt[-1][1],
                         "actions": [action for action, _ in excerpt]})
        yield pair


def reconstruct(q, slopes, selectors, chart, actions, resets):
    return [physical_replay(q, slopes, selectors, chart, window, reset)
            for window, reset in zip(actions, resets)]


def generate_witness(edition, index, sources):
    q = 83
    left, right = [row["actions"] for row in sources]
    i, j = right[:2]
    alternative = [j, i, *right[2:]]
    for trial in range(64):
        key = rng_for("stress", edition, index, trial, "key")
        chart = key.sample(range(q), q)
        slopes = key.sample(range(1, q), 4)
        selectors = key.sample(range(1, q), 4)
        resets = [key.randrange(q) for _ in range(2)]
        wrong_reset, _ = compensated_reset(q, slopes[i], slopes[j], selectors[i], selectors[j], resets[1])
        true_coords = traces(q, slopes, selectors, (left, right), resets)
        a, b = true_coords[0][:2]
        scale = pow((b - a) % q, -1, q)
        if (wrong_reset - resets[1]) * scale % q in (0, 1):
            continue
        alternate_trace = physical_replay(q, slopes, selectors, list(range(q)), alternative, wrong_reset)
        transport = chart_transport(true_coords[0] + true_coords[1], true_coords[0] + alternate_trace, q)
        if transport is None:
            continue
        substitute_chart = [transport[x] for x in chart]
        original = make_plant(q, slopes, chart, selectors, resets, (left, right))
        substitute_reset = [resets[0], wrong_reset]
        assert original["emissions"] == reconstruct(q, slopes, selectors, substitute_chart,
                                                    (left, alternative), substitute_reset)
        return {
            **original, "sources": sources, "actions": [left, right], "alternate_word": alternative,
            "alternate_chart": substitute_chart, "alternate_resets": substitute_reset, "slopes": slopes,
            "hint": (resets[1] - resets[0]) * scale % q,
            "wrong_hint": (wrong_reset - resets[0]) * scale % q, "tries": trial + 1,
        }
    return None


def generate():
    prior_overlap = load(OVERLAP_ANSWERS)
    prior = [load(MAIN_ANSWERS), load(PROBE_ANSWERS)]
    public = []
    evaluator = {}
    unavailable = []
    for edition in BOOKS:
        occupied = [(row["rune"], row["index"])
                    for previous in prior for name, result in previous.items() if name.startswith(edition)
                    for row in result["sources"]]
        for name, data in prior_overlap["cases"].items():
            if name.startswith(edition) and name.endswith("/none"):
                occupied.extend((row["rune"], row["index"]) for row in data["sources"])
        for data in prior_overlap["unavailable"]:
            if data["case"].startswith(edition):
                occupied.extend((row["rune"], row["index"]) for row in data["sources"])
        for index, sources in enumerate(pairs(edition, occupied)):
            truth = generate_witness(edition, index, sources)
            name = f"{edition}{index:02}"
            if truth is None:
                unavailable.append({"case": name, "sources": sources})
                continue
            left, right = truth["actions"]
            two_rng = rng_for("stress", edition, index, "two")
            options = [j for j in range(4) if j not in right[:2]]
            two = [two_rng.choice(options), two_rng.choice(options), *right[2:]]
            three_rng = rng_for("stress", edition, index, "three")
            third = three_rng.randrange(2, 20)
            three = list(two)
            three[third] = three_rng.choice([j for j in range(4) if j != two[third]])
            truth["packets"] = {}
            for arm, claimed in (("clean", right), ("two", two), ("three", three)):
                token = f"W174/stress/{edition}/{index}/{arm}"
                ident = hashlib.sha256(token.encode("ascii")).hexdigest()[:20]
                entry = packet(ident, "input", 83, truth["slopes"], [left, claimed], truth["emissions"], 20)
                entry["windows"][1]["seen"] = truth["emissions"][1][:26]
                entry["relative_reset"] = truth["hint"]
                entry["matched_offset"] = truth["wrong_hint"]
                public.append(entry)
                truth["packets"][arm] = ident
            evaluator[name] = truth
    dump(PUBLIC, sorted(public, key=lambda entry: entry["case"]))
    dump(ANSWERS, {"cases": evaluator, "unavailable": unavailable})


def matched_answer(entry, fits):
    by_word = {text: [model["forecast"] for model in models if model["delta"] == entry["matched_offset"]]
               for text, models in fits.items()}
    return {"words": sorted(text for text, forecasts in by_word.items() if forecasts),
            "forecast": consensus([r for forecasts in by_word.values() for r in forecasts], 6)}


def grade(public, cons, seal):
    assert seal == {"inputs": digest(PUBLIC), "forecasts": digest(FORECASTS)}
    evaluator = load(ANSWERS)
    counts = defaultdict(Counter)
    details = {}
    for case, truth in evaluator["cases"].items():
        left, right = truth["actions"]
        expected = word(right)
        alternate = word(truth["alternate_word"])
        assert truth["emissions"] == reconstruct(83, truth["slopes"], truth["selectors"], truth["chart"],
                                               (left, right), truth["resets"])
        assert truth["emissions"] == reconstruct(83, truth["slopes"], truth["selectors"], truth["alternate_chart"],
                                               (left, truth["alternate_word"]), truth["alternate_resets"])
        details[case] = details_row = {
            "source": truth["sources"], "tries": truth["tries"],
            "hint": truth["hint"], "matched_offset": truth["wrong_hint"], "arms": {},
        }
        for arm, ident in truth["packets"].items():
            entry = public[ident]
            claimed = word(entry["windows"][1]["actions"])
            wrong_sites = sum(x != y for x, y in zip(expected, claimed))
            other_sites = sum(x != y for x, y in zip(alternate, claimed))
            assert (wrong_sites, other_sites) == {"clean": (0, 2), "two": (2, 2), "three": (3, 3)}[arm]
            data = cons[ident]
            modes = {**data["settings"], "matched_offset": data["matched_offset"]}
            details_row["arms"][arm] = arm_row = {}
            if arm != "three":
                assert expected in modes["unknown"]["words"] and alternate in modes["unknown"]["words"]
                assert alternate in modes["matched_offset"]["words"]
            for mode, output in modes.items():
                values = {
                    **record(output["words"], expected),
                    "competing_survives": alternate in output["words"],
                    "unique_competing": output["words"] == [alternate],
                    "named": sum(f is not None for f in output["forecast"]),
                    "correct_names": sum(f == g for f, g in zip(output["forecast"], truth["emissions"][1][26:])),
                }
                counts[arm, mode].update(values)
                arm_row[mode] = {**values, "words": output["words"]}
    two_true = counts["two", "true"]
    checks = {
        "all_16_available_and_retained": len(evaluator["cases"]) == 16 and two_true["true_survives"] == 16,
        "true_hint_recovers_at_least_12": two_true["correct_unique"] >= 12 and two_true["wrong_unique"] == 0,
        "matched_wrong_hint_selects_at_least_12_competitors": counts["two", "matched_offset"]["unique_competing"] >= 12,
        "plus_one_has_at_most_two_wrong_unique": counts["two", "plus_one"]["wrong_unique"] <= 2,
    }
    return {"totals": {"/".join(key): dict(counter) for key, counter in counts.items()}, "checks": checks,
            "cases": details, "unavailable": evaluator["unavailable"], "answers_sha256": digest(ANSWERS)}


def run():
    stage_receipts = [RECEIPT, CALIBRATION, ROBUSTNESS, PROBE_REPORT, MAP_ALIASES, OVERLAP_REPORT]
    budget = Budget(sum(load(path)["timing"]["cpu_seconds"] for path in stage_receipts))
    if any(path.exists() for path in (PUBLIC, ANSWERS, SEAL)):
        raise FileExistsError("Use a fresh W174 generated directory for a new sealed run")
    generate()
    entries = load(PUBLIC)
    solved = {}
    for index, entry in enumerate(entries, start=1):
        fits = solve_entry(entry)
        solved[entry["case"]] = {
            "fits": fits, "settings": summarized_settings(entry, fits), "matched_offset": matched_answer(entry, fits),
        }
        if index % 16 == 0:
            print(f"Solved {index}/{len(entries)} matched-hint menus.", flush=True)
    dump(FORECASTS, solved)
    seal = {"inputs": digest(PUBLIC), "forecasts": digest(FORECASTS)}
    dump(SEAL, seal)
    print("Matched-hint outputs sealed.", flush=True)
    replayed = audit(entries, load(FORECASTS), budget)
    for entry in entries:
        sealed = solved[entry["case"]]
        assert sealed["matched_offset"] == matched_answer(entry, sealed["fits"])
    report = grade({entry["case"]: entry for entry in entries}, solved, load(SEAL))
    dump(REPORT, {**report, "seal": seal, "audit": replayed, "timing": budget.timing()})
    print(f"Matched-hint grade {report['checks']}.", flush=True)


if __name__ == "__main__":
    run()
