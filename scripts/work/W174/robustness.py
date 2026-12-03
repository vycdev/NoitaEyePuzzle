"""Exhaust error centers and disclosure cutoffs using the sealed W174 plants."""

from collections import Counter, defaultdict
from itertools import product

from reset_screen import (
    ANSWERS, PUBLIC, RECEIPT, ROOT, RESULTS, SEALED_OUTPUT, SEAL, WORK,
    Budget, Problem, actions_from, chart_transport, digest, dump, forward_action,
    load, physical_replay, replay_model, swap_site, width_for, word,
)
from calibration import CALIBRATION
import sensitivity as w153

ROBUSTNESS = RESULTS / "robustness.json"
BULK = WORK / "radius_five.json"
ANCHORED = WORK / "anchored_forward"


def changed_count(a, b):
    return sum(x != y for x, y in zip(a, b))


def replace_right(entry, readout, candidate):
    left, right = entry["windows"]
    return {**entry, "windows": [left, {"actions": candidate, "seen": right["seen"][:readout]}]}


def lifetime(candidate, min_seen, fit, claims, q):
    bindings = dict(fit["partial_chart"])
    used = set(bindings.values())
    right_coordinates = fit["emitted_coordinates"][1]
    end = min_seen
    for glyph, coordinate in zip(claims[min_seen:], right_coordinates[min_seen:]):
        if glyph in bindings:
            if bindings[glyph] != coordinate:
                break
        elif coordinate in used:
            break
        else:
            assert 0 <= coordinate < q
            bindings[glyph] = coordinate
            used.add(coordinate)
        end += 1
    return end


def audit_models(entry, forward):
    q = entry["q"]
    width = width_for(q)
    left, right = entry["windows"]
    fits = {}
    for candidate, details in forward.items():
        alternate = replace_right(entry, width, candidate)
        problem = Problem(alternate, (0, 1))
        models = []
        for fit in problem.census():
            *selectors, left_reset, right_reset = fit["selectors_and_resets"]
            assert left_reset == -selectors[left["actions"][0]] % q
            deepest = lifetime(candidate, width, fit, right["seen"], q)
            physical = replace_right(entry, deepest, candidate)
            key = [*selectors, right_reset]
            proof = replay_model(physical, word(candidate), key)
            assert proof["delta"] == (right_reset - left_reset) % q
            models.append({"deepest": deepest, **proof})
        counts = [sum(model["deepest"] >= t for model in models)
                  for t in range(width, len(right["seen"]) + 1)]
        assert counts == details["counts"] and models, (entry["case"], candidate)
        best = {"deepest": width + max(i for i, count in enumerate(counts) if count),
                "key": [*details["selectors"], details["right_reset"]]}
        assert any(all(model[k] == v for k, v in best.items()) for model in models)
        fits[candidate] = models
    return fits


def histogram_for(width, actual, alternatives):
    profile, distances = w153.center_profile(width, alternatives, w153.pack(actual[:width]))
    return Counter((distances[center], first, second) for center, (first, second) in profile.items())


def tally_centers(width, actual, alternatives, right_end, check_tiny):
    histogram = histogram_for(width, actual, alternatives)
    truth_lifetime = alternatives.get(tuple(actual), 0)
    out = {}
    for t in range(width, right_end + 1):
        results = [{"correct_unique": 0, "wrong_unique": 0, "empty": 0, "ambiguous": 0} for _ in range(4)]
        for (distance, first, second), count in histogram.items():
            present = distance <= 2 and truth_lifetime >= t
            if present and first < t:
                field = "correct_unique"
            elif not present and first < t:
                field = "empty"
            elif not present and second < t:
                field = "wrong_unique"
            else:
                field = "ambiguous"
            results[distance][field] += count
        if truth_lifetime >= t:
            all_correct = all(results[k]["correct_unique"] == sum(results[k].values()) for k in range(3))
            alternative_in_range = any(k != tuple(actual) and changed_count(k, actual) <= 4 and d >= t
                                       for k, d in alternatives.items())
            assert all_correct != alternative_in_range
        out[t] = results
    if check_tiny:
        direct = {t: [Counter() for _ in range(4)] for t in out}
        for prefix in product(range(4), repeat=width):
            distance = changed_count(prefix, actual[:width])
            if distance > 3:
                continue
            in_menu = {candidate: deepest for candidate, deepest in alternatives.items()
                       if changed_count(prefix, candidate[:width]) <= 2}
            for t, rows in direct.items():
                legal = [candidate for candidate, deepest in in_menu.items() if deepest >= t]
                if not legal:
                    label = "empty"
                elif len(legal) > 1:
                    label = "ambiguous"
                elif legal[0] == tuple(actual):
                    label = "correct_unique"
                else:
                    label = "wrong_unique"
                rows[distance][label] += 1
        assert all([+Counter(row) for row in out[t]] == direct[t] for t in out)
    return out


def fixed_key_alias(entry, truth, candidate):
    q, slopes = entry["q"], entry["slopes"]
    selectors, resets, chart = [truth[name] for name in ("selectors", "resets", "chart")]
    left, correct = truth["actions"]
    alternative = list(candidate)
    last = max(i for i, (a, b) in enumerate(zip(correct, alternative), start=1) if a != b)
    after = forward_action(correct, last, slopes, selectors, q) == (
        forward_action(alternative, last, slopes, selectors, q)
    )
    left_coords, good_right, alt_right = [
        physical_replay(q, slopes, selectors, list(range(q)), actions, reset)
        for actions, reset in ((left, resets[0]), (correct, resets[1]), (alternative, resets[1]))
    ]
    transport = chart_transport(left_coords + good_right, left_coords + alt_right, q)
    chart_witness = None
    if transport is not None:
        chart_witness = [transport[x] for x in chart]
        for j, actions in enumerate((left, alternative)):
            assert physical_replay(q, slopes, selectors, chart_witness, actions, resets[j]) == truth["emissions"][j]
    return {"returned_map": after, "chart_transport": chart_witness,
            "changed_coordinates": [i for i, (a, b) in enumerate(zip(good_right, alt_right)) if a != b]}


def make_packets(truths, public):
    for name, truth in truths.items():
        entry = public[truth["packets"]["clean"]["id"]]
        for left_cut in (len(entry["windows"][0]["seen"]), len(truth["actions"][0])):
            model = {
                **entry, "case": f"{name}/{left_cut}", "windows": [
                    {"actions": sequence, "seen": emissions[:cut]}
                    for sequence, emissions, cut in zip(
                        truth["actions"], truth["emissions"], (left_cut, len(truth["actions"][1])),
                    )
                ],
            }
            yield name, left_cut, model


def sample_agreement(truth, entry, fits, public, sealed):
    cutoff = len(public[truth["packets"]["clean"]["id"]]["windows"][1]["seen"])
    matches = 0
    for sample in truth["packets"].values():
        claimed = public[sample["id"]]["windows"][1]["actions"]
        modeled = {
            word(candidate): sorted(tuple(model["key"]) for model in models if model["deepest"] >= cutoff)
            for candidate, models in fits.items() if changed_count(candidate, claimed) <= 2
        }
        modeled = {candidate: keys for candidate, keys in modeled.items() if keys}
        saved = {candidate: sorted(tuple(model["key"]) for model in models)
                 for candidate, models in sealed[sample["id"]]["fits"].items()}
        assert modeled == saved, (sample["id"], entry["case"])
        matches += 1
    return matches


def reduce_table(totals, width, q, left_cut, setting, table):
    for right_cut, rows in table.items():
        for distance, row in enumerate(rows):
            pool = f"F{q}/{left_cut}/{right_cut}/{setting}/{distance}"
            all_clean = distance <= 2 and row["correct_unique"] == sum(row.values())
            totals[pool].update({**row, "centers": sum(row.values()), "all_correct_pairs": all_clean})
        robust = all(row["correct_unique"] == sum(row.values()) for row in rows[:3])
        totals[f"F{q}/{left_cut}/{right_cut}/{setting}/all"].update(
            {"robust_pairs": robust, "pairs": 1})
    assert width in table


def run():
    main = load(RECEIPT)
    previous = load(CALIBRATION)
    budget = Budget(main["timing"]["cpu_seconds"] + previous["timing"]["cpu_seconds"])
    assert load(SEAL) == main["seal"] == {"public": digest(PUBLIC), "forecasts": digest(SEALED_OUTPUT)}
    truths = load(ANSWERS)
    public = {entry["case"]: entry for entry in load(PUBLIC)}
    saved = load(SEALED_OUTPUT)
    source = ROOT / "scripts/work/W153/forward_search.cpp"
    budget.child(["clang++", "-std=c++17", "-O3", source, "-o", ANCHORED])
    w153.ENGINE = ANCHORED
    packets = list(make_packets(truths, public))
    comparisons = Counter()
    totals = defaultdict(Counter)
    details = {}
    for index in range(0, len(packets), 8):
        batch = packets[index:index + 8]
        searched = w153.run_engine([(entry, 5) for _, _, entry in batch], budget.remaining() - 3, anchor=True)
        for (name, left_cut, entry), forward in zip(batch, searched):
            actual = truths[name]["actions"][1]
            q, hint = entry["q"], entry["relative_reset"]
            right_end = len(actual)
            width = width_for(q)
            fits = audit_models(entry, forward)
            comparisons[f"F{q}_word_cutoffs"] += len(fits) * (right_end - width + 1)
            comparisons[f"F{q}_models"] += sum(map(len, fits.values()))
            if left_cut == width:
                comparisons["matched_main_menus"] += sample_agreement(truths[name], entry, fits, public, saved)
            else:
                earlier = details[f"{name}/{width}"]["fits"]
                for candidate, models in fits.items():
                    known = {tuple(model["key"]): model["deepest"] for model in earlier[word(candidate)]}
                    assert all(model["deepest"] <= known[tuple(model["key"])] for model in models)
            alt_reports = []
            offset_menus = {}
            for setting, offset in (("unknown", None), ("true", hint), ("plus_one", (hint + 1) % q)):
                deepest = {}
                for candidate, models in fits.items():
                    eligible = [model["deepest"] for model in models
                                if offset is None or offset == model["delta"]]
                    if eligible:
                        deepest[candidate] = max(eligible)
                table = tally_centers(width, actual, deepest, right_end, q == 5)
                reduce_table(totals, width, q, left_cut, setting, table)
                offset_menus[setting] = table
                if q != 83 or setting != "true" or left_cut != right_end:
                    continue
                for candidate, depth in deepest.items():
                    distance = changed_count(candidate, actual)
                    if depth == right_end and 0 < distance <= 4:
                        alt_reports.append({
                            "word": word(candidate), "distance": distance,
                            "adjacent_swap_at": swap_site(candidate, actual, width),
                            **fixed_key_alias(entry, truths[name], candidate),
                            "models": [model for model in fits[candidate]
                                       if model["deepest"] == right_end and model["delta"] == hint],
                        })
            details[entry["case"]] = {
                "menus": offset_menus, "fits": {word(candidate): models for candidate, models in fits.items()},
                "full_fixed_offset_aliases": alt_reports,
            }
            budget.remaining()
        assert next(searched, None) is None
        print(f"Completed exposure batch {index + len(batch)}/{len(packets)}", flush=True)
    dump(BULK, details)
    dump(ROBUSTNESS, {
        "totals": {key: dict(counter) for key, counter in totals.items()},
        "comparisons": dict(comparisons),
        "full_fixed_offset_aliases": {key: data["full_fixed_offset_aliases"] for key, data in details.items()
                                      if data["full_fixed_offset_aliases"]},
        "bulk": {"sha256": digest(BULK), "bytes": BULK.stat().st_size},
        "anchored_engine_source_sha256": digest(source),
        "timing": budget.timing(),
    })


if __name__ == "__main__":
    run()
