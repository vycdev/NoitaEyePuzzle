"""Paired zero-overlap and typical-overlap reset experiments."""

from collections import Counter, defaultdict
import hashlib
from itertools import combinations

from reset_screen import (
    ANSWERS as MAIN_ANSWERS, BOOKS, RECEIPT, RESULTS, WORK, Budget, actions_from,
    digest, dump, load, make_plant, packet, physical_replay, read_book, replay_model,
    rng_for, solve_entry, summarized_settings, word,
)
from calibration import CALIBRATION, record
from map_aliases import REPORT as MAP_ALIASES
from probe import ANSWERS as PROBE_ANSWERS, REPORT as PROBE_REPORT, SEAL as PROBE_SEAL
from robustness import ANCHORED, ROBUSTNESS, replace_right, w153

PUBLIC = WORK / "overlap_public.json"
ANSWERS = WORK / "overlap_evaluator.json"
FORECASTS = WORK / "overlap_forecasts.json"
SEAL = WORK / "overlap_seal.json"
REPORT = RESULTS / "overlap.json"
LENGTHS = (23, 26)
ARMS = {"clean": 0, "two": 2, "three": 3}
CONDITIONS = ("none", "shared")


def fresh_sources(edition, occupied):
    runes = read_book(edition)
    pool = [(rune, start) for rune, data in runes.items() for start in range(len(data) - 31)
            if all(rune != r or abs(start - s) >= 32 for r, s in occupied)]
    rng = rng_for("overlap", edition, "source")
    draws = []
    for _ in range(16):
        rune, start = rng.choice(pool)
        span = runes[rune][start:start + 32]
        draws.append((rune, start))
        pool = [(r, s) for r, s in pool if r != rune or abs(s - start) >= 32]
        yield {"rune": rune, "index": start, "line": span[0][1], "last_line": span[-1][1],
               "actions": [action for action, _ in span]}
    assert all(r1 != r2 or abs(s1 - s2) >= 32
               for (r1, s1), (r2, s2) in combinations(occupied + draws, 2))


def paired_reset(edition, index, actions):
    for attempt in range(64):
        key = rng_for("overlap", edition, index, attempt, "key")
        chart = key.sample(range(83), 83)
        slopes = key.sample(range(1, 83), 4)
        selectors = key.sample(range(1, 83), 4)
        left_reset = key.randrange(83)
        identity = list(range(83))
        left = set(physical_replay(83, slopes, selectors, identity, actions[0], left_reset)[:20])
        shifts = {condition: [] for condition in CONDITIONS}
        for right_reset in range(83):
            if right_reset == left_reset:
                continue
            right = physical_replay(83, slopes, selectors, identity, actions[1], right_reset)[:26]
            shared = len(left.intersection(right))
            if shared == 0:
                shifts["none"].append(right_reset)
            if 4 <= shared <= 7:
                shifts["shared"].append(right_reset)
        if all(shifts.values()):
            right = {condition: rng_for("overlap", edition, index, attempt, condition).choice(available)
                     for condition, available in shifts.items()}
            return chart, slopes, selectors, left_reset, right, attempt + 1
    return None


def damaged_words(edition, index, actions):
    word = {}
    for arm, damage in ARMS.items():
        rng = rng_for("overlap", edition, index, arm)
        sites = sorted(rng.sample(range(20), damage))
        altered = list(actions)
        for site in sites:
            altered[site] = rng.choice([j for j in range(4) if j != actions[site]])
        word[arm] = (sites, altered)
    return word


def generate():
    prior = [load(MAIN_ANSWERS), load(PROBE_ANSWERS)]
    public = []
    answers = {}
    unavailable = []
    for edition in BOOKS:
        occupied = [(row["rune"], row["index"])
                    for previous in prior for name, result in previous.items() if name.startswith(edition)
                    for row in result["sources"]]
        sources = list(fresh_sources(edition, occupied))
        for index in range(8):
            pair = sources[2 * index:2 * index + 2]
            actions = [source["actions"] for source in pair]
            selected = paired_reset(edition, index, actions)
            if selected is None:
                unavailable.append({"case": f"{edition}{index:02}", "sources": pair})
                continue
            chart, slopes, selectors, left_reset, choices, tries = selected
            reported = damaged_words(edition, index, actions[1])
            for condition, right_reset in choices.items():
                planted = make_plant(83, slopes, chart, selectors, [left_reset, right_reset], actions)
                left, right = planted["emissions"]
                a, b = [chart[glyph] for glyph in left[:2]]
                hint = (right_reset - left_reset) * pow((b - a) % 83, -1, 83) % 83
                truth = {**planted, "actions": actions, "sources": pair, "tries": tries, "packets": {}}
                for arm, (changes, suggestion) in reported.items():
                    tag = f"W174/overlap/{edition}/{index}/{condition}/{arm}"
                    ident = hashlib.sha256(tag.encode("ascii")).hexdigest()[:20]
                    entry = packet(ident, "input", 83, slopes, [actions[0], suggestion], (left, right), 20)
                    entry["windows"][1]["seen"] = right[:26]
                    entry["relative_reset"] = hint
                    public.append(entry)
                    truth["packets"][arm] = {"id": ident, "sites": changes}
                answers[f"{edition}{index:02}/{condition}"] = truth
    assert len({entry["case"] for entry in public}) == 6 * (16 - len(unavailable))
    dump(PUBLIC, sorted(public, key=lambda entry: entry["case"]))
    dump(ANSWERS, {"cases": answers, "unavailable": unavailable})


def coordinates_by_name(q, slopes, selectors, segment, actions, reset):
    positions = physical_replay(q, slopes, selectors, list(range(q)), actions, reset)
    partial = set(zip(segment["seen"], positions))
    assert len(partial) == len({g for g, _ in partial}) == len({x for _, x in partial})
    return dict(partial)


def supports(entry, candidate, selectors):
    q = entry["q"]
    left, right = entry["windows"]
    left_reset = -selectors[left["actions"][0]] % q
    a = coordinates_by_name(q, entry["slopes"], selectors, left, left["actions"], left_reset)
    b = coordinates_by_name(q, entry["slopes"], selectors, right, actions_from(candidate), 0)
    required = {(a[g] - b[g]) % q for g in a.keys() & b.keys()}
    forbidden = {(x - y) % q for g, x in a.items() for h, y in b.items() if g != h}
    base = required if len(required) == 1 else set(range(q)) if not required else set()
    allowed = base - forbidden
    direct = set()
    for right_reset in range(q):
        shifted = {glyph: (coordinate + right_reset) % q for glyph, coordinate in b.items()}
        induced = set(a.items()) | set(shifted.items())
        if len(induced) == len({g for g, _ in induced}) == len({x for _, x in induced}):
            direct.add(right_reset)
    assert direct == allowed
    return allowed


def independent(entries, rows, budget):
    w153.ENGINE = ANCHORED
    totals = Counter()
    for start in range(0, len(entries), 8):
        batch = entries[start:start + 8]
        forward = w153.run_engine([(entry, 2) for entry in batch], budget.remaining() - 3, anchor=True)
        for entry, counts in zip(batch, forward):
            for cutoff in LENGTHS:
                child = replace_right(entry, cutoff, entry["windows"][1]["actions"])
                saved = rows[entry["case"]][str(cutoff)]
                keys = {word(k): v["counts"][cutoff - 20] for k, v in counts.items() if v["counts"][cutoff - 20]}
                assert keys == {candidate: len(models) for candidate, models in saved["fits"].items()}
                for candidate, models in saved["fits"].items():
                    by_book = defaultdict(set)
                    replayed = set()
                    for model in models:
                        key_tuple = tuple(model["key"])
                        assert key_tuple not in replayed
                        replayed.add(key_tuple)
                        assert model == replay_model(child, candidate, model["key"])
                        by_book[key_tuple[:4]].add(key_tuple[-1])
                        totals[f"models_{cutoff}"] += 1
                    for selectors, resets in by_book.items():
                        assert supports(child, candidate, selectors) == resets
                        totals[f"word_book_domains_{cutoff}"] += 1
            totals["full_radius_two_presentations"] += 1
        assert next(forward, None) is None
        print(f"Overlap replay {start + len(batch)}/{len(entries)} menus.", flush=True)
    return dict(totals)


def evaluate(rows, public, seal):
    assert seal == {"inputs": digest(PUBLIC), "forecasts": digest(FORECASTS)}
    evaluator = load(ANSWERS)
    totals = defaultdict(Counter)
    details = {}
    laws_seen = defaultdict(Counter)
    n = 16 - len(evaluator["unavailable"])
    for ident, truth in evaluator["cases"].items():
        name, condition = ident.split("/")
        expected = word(truth["actions"][1])
        overlap = len(set(truth["emissions"][0][:20]) & set(truth["emissions"][1][:26]))
        assert overlap == 0 if condition == "none" else 4 <= overlap <= 7
        laws_seen[condition][overlap] += 1
        details[ident] = detail = {"overlap": overlap, "sources": truth["sources"], "tries": truth["tries"],
                                   "clean": {}, "two": {}, "three": {}}
        for arm, record_id in truth["packets"].items():
            entry = public[record_id["id"]]
            assert word(entry["windows"][0]["actions"]) == word(truth["actions"][0])
            assert len(record_id["sites"]) == ARMS[arm]
            assert [i for i, (a, b) in enumerate(zip(word(entry["windows"][1]["actions"]), expected))
                    if a != b] == record_id["sites"]
            for t, data in rows[record_id["id"]].items():
                assert len(truth["emissions"][1][int(t):]) == 32 - int(t)
                for hint, fit in data["settings"].items():
                    forecast = fit["forecast"]
                    actual_tail = truth["emissions"][1][int(t):]
                    values = {
                        **record(fit["words"], expected),
                        "named": sum(f is not None for f in forecast),
                        "correct_names": sum(f == g for f, g in zip(forecast, actual_tail)),
                    }
                    totals[condition, arm, t, hint].update(values)
                    detail[arm][f"{t}/{hint}"] = {**values, "words": fit["words"]}
    rules = {}
    for condition in CONDITIONS:
        clean = totals[condition, "clean", "23", "true"]
        two = totals[condition, "two", "23", "true"]
        short_none = totals[condition, "two", "23", "unknown"]
        long_none = totals[condition, "two", "26", "unknown"]
        wrong = totals[condition, "two", "23", "plus_one"]
        rules[condition] = {
            "all_16_available_and_retained": n == 16 and clean["true_survives"] == two["true_survives"] == 16,
            "no_wrong_unique_true_offset": clean["wrong_unique"] == two["wrong_unique"] == 0,
            "at_least_12_true_unique": two["correct_unique"] >= 12,
            "gain_at_least_4": two["correct_unique"] - short_none["correct_unique"] >= 4,
            "matches_26_without_offset": two["correct_unique"] >= long_none["correct_unique"],
            "at_most_one_wrong_unique_plus_one": wrong["wrong_unique"] <= 1,
        }
    return {"totals": {"/".join(key): dict(counter) for key, counter in totals.items()},
            "checks": rules, "cases": details, "overlap_histogram": laws_seen,
            "unavailable": evaluator["unavailable"], "answers_sha256": digest(ANSWERS)}


def run():
    previous = [load(path) for path in (RECEIPT, CALIBRATION, ROBUSTNESS, PROBE_REPORT, MAP_ALIASES)]
    budget = Budget(sum(row["timing"]["cpu_seconds"] for row in previous))
    assert load(PROBE_SEAL) == previous[3]["seal"]
    assert digest(PROBE_ANSWERS) == previous[3]["answers_sha256"]
    if any(path.exists() for path in (PUBLIC, ANSWERS, SEAL)):
        raise FileExistsError("Use a fresh W174 generated directory for a new sealed run")
    generate()
    entries = load(PUBLIC)
    rows = {}
    for index, entry in enumerate(entries, start=1):
        output = {}
        for cutoff in LENGTHS:
            child = replace_right(entry, cutoff, entry["windows"][1]["actions"])
            fits = solve_entry(child)
            output[str(cutoff)] = {"fits": fits, "settings": summarized_settings(child, fits)}
        rows[entry["case"]] = output
        if index % 16 == 0:
            print(f"Solved {index}/{len(entries)} overlap menus.", flush=True)
    dump(FORECASTS, rows)
    seal = {"inputs": digest(PUBLIC), "forecasts": digest(FORECASTS)}
    dump(SEAL, seal)
    print("Overlap outputs sealed.", flush=True)
    replayed = independent(entries, load(FORECASTS), budget)
    report = evaluate(rows, {entry["case"]: entry for entry in entries}, load(SEAL))
    dump(REPORT, {**report, "seal": seal, "audit": replayed, "timing": budget.timing()})
    print(f"Overlap grade {report['checks']}.", flush=True)


if __name__ == "__main__":
    run()
