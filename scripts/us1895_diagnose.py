"""Measure the source of step-1893 ambiguity in physical key and text units."""

from collections import defaultdict
from itertools import permutations, product
from math import log2, perm
import numpy as np
import sys

from un1893_core import emit, legal_guard, menu
from un1893_count import Scores, canonical, mappings
from un1893_toy import seed_replay
from un1893_source import generator, toy_models
from us1895_census import compile_census, count
from us1895_common import OLD, checkpoint, clock, cpu, framing, read

FAMILIES = ("L1249", "W4", "free")
DIAG_BUDGET = 800
PAIR_COLUMNS = ("named_texts", "physical_pairs", "guarded_pairs", "named_with_guarded_key")


def load():
    points, cases = {}, {}
    for family in FAMILIES:
        curve = read(OLD / f"un1893_CURVES_{family.upper() if family == 'free' else family}.json")
        for row in curve["curves"]:
            key = tuple(row[c] for c in ("family", "lang", "n", "a", "seed", "arm"))
            cases[key] = row
            for p in row["curve"]:
                if p["complete"]:
                    points[key + (p["independent_letters"],)] = dict(
                        projected=p["projected"], named=p["named"], better=p["better"],
                        tied_other=p["tied_other"], model_top=p["model_top"], primary=True)
    for p in read(OLD / "un1893_SUPPLEMENT.json")["points"]:
        if p["exact"]:
            key = tuple(p[c] for c in ("family", "lang", "deck", "alphabet", "seed", "arm", "dose"))
            row = {c: p[c] for c in ("named", "better", "tied_other", "model_top")}
            row["projected"] = p["projected_count"]
            if key in points:
                assert all(points[key][c] == row[c] for c in row)
                points[key]["physical"] = True
            else:
                points[key] = dict(**row, physical=True)
    return points, cases


def named_batches(values, a, family, dose):
    groups = defaultdict(list)
    for text, totals in values.items():
        groups[max(text)].append((text, totals))
    for blocks in groups.values():
        names = np.array(list(mappings(blocks[0][0], a, family)), dtype=np.int8)
        width = max(1, 200_000 // (len(names) * dose))
        for i in range(0, len(blocks), width):
            batch = blocks[i:i+width]
            anonymous = np.array([text for text, _ in batch], dtype=np.int8)
            all_names = names[:, anonymous].transpose(1, 0, 2)
            yield batch, all_names.reshape(-1, dose), len(names)


def shape(text):
    order = {}
    return tuple(order.setdefault(x, len(order)) for x in text)


def bins():
    return {label: [0] * len(PAIR_COLUMNS) for label in ("same_text", "rename", "different")}


def summarize(buckets):
    out = {}
    for label, vals in buckets.items():
        row = dict(zip(PAIR_COLUMNS, vals, strict=True))
        row["guard_invalid_pairs"] = vals[1] - vals[2]
        row["texts_without_guarded_key"] = vals[0] - vals[3]
        row["physical_pair_bits"] = log2(vals[1]) if vals[1] else None
        row["named_text_bits"] = log2(vals[0]) if vals[0] else None
        row["guard_invalid_pair_bits"] = log2(row["guard_invalid_pairs"]) if row["guard_invalid_pairs"] else None
        out[label] = row
    return out


def classify(frame, a, family, lang, arm, dose, truth, values, expected):
    anchored = family != "free"
    true_model = toy_models(lang, a)[int(arm == "shuffle")]
    scores = Scores(frame, true_model, dose)
    true = tuple(truth[:dose])
    p0 = float(scores.evaluate(np.asarray([true], dtype=np.int8))[0])
    truth_shape = shape(true)
    all_text, competitors = bins(), bins()
    classes = {0: all_text, 1: competitors}
    better = tied = 0
    best = dict(rename=None, different=None)
    best_text = {}
    for batch, texts, orbit_size in named_batches(values, a, family, dose):
        deltas = (scores.evaluate(texts) - p0).reshape(-1, orbit_size)
        for i, ((anonymous, (total, guarded)), row) in enumerate(zip(batch, deltas, strict=True)):
            category = "rename" if shape(anonymous) == truth_shape else "different"
            source_is_here = anonymous == canonical(true, family)
            ahead = int(np.sum(row > 1e-9))
            equal = int(np.sum(np.abs(row) <= 1e-9))
            better += ahead
            tied += equal - source_is_here
            if source_is_here:
                all_text["same_text"] = [1, total, guarded, int(guarded > 0)]
                competitors["same_text"] = [0, max(0, total - 1), 0, 0]
                # All other exact keys for the true text are class ii. The
                # original key guard is recorded separately when interpreted.
            for turn, number in ((0, orbit_size-source_is_here), (1, ahead+equal-source_is_here)):
                bucket = classes[turn][category]
                for j, add in enumerate((number, number*total, number*guarded, number*int(guarded > 0))):
                    bucket[j] += add
            best_index = int(np.argmax(row))
            if source_is_here and abs(row[best_index]) <= 1e-9:
                named = texts[i*orbit_size:(i+1)*orbit_size]
                valid = np.flatnonzero(np.any(named != np.asarray(true), axis=1))
                if not len(valid):
                    continue
                best_index = int(valid[np.argmax(row[valid])])
            delta = float(row[best_index])
            if best[category] is None or delta > best[category]:
                best[category] = delta
                best_text[category] = tuple(map(int, texts[i*orbit_size + best_index]))
    named = sum(row[0] for row in all_text.values())
    model_top = "loses" if better else "tied" if tied else "strict"
    assert (named, better, tied, model_top) == tuple(expected[k] for k in (
        "named", "better", "tied_other", "model_top")), (family, lang, dose, named, better, tied, expected)
    assert all_text["same_text"][0] == 1
    # A different anchor choice may realize another named copy of the same unrestricted shape.
    orbit = 1 + all_text["rename"][0]
    return dict(named=named, better=better, tied_other=tied, model_top=model_top,
                anchor_required_in_old_domain=anchored,
                same_shape_named_orbit=orbit, same_shape_orbit_bits=log2(orbit),
                score_advantage_bits=best, census=summarize(all_text),
                competing=summarize(competitors)), best_text


def small_pair_control(frame):
    """Brute-force every normalized physical key in three independently emitted packs."""
    n, a, dose = 4, 2, 4
    nodes = frame.nodes[:frame.end_at[dose]]
    checks = {}
    for law in FAMILIES:
        raw = sorted(menu(n, law))
        q, sites = (0, 1, 2, 3), (0, 1)
        identity = tuple(range(n))
        actual = (identity, (1, 2, 0, 3))
        ct = emit([[0, 1, 0], [0, 0]], q, actual, sites)
        glyphs = [ct[0][0], ct[0][1], ct[1][1], ct[0][2]]
        assert len(nodes) == 4
        brute = defaultdict(lambda: [0, 0])
        free = law == "free"
        resets = [q] if free else list(permutations(range(n)))
        read_banks = list(permutations(range(n), a)) if free else [(0, x) for x in range(1, n)]
        first = raw if free else [identity]
        for reset, bank, row0, row1 in product(resets, read_banks, first, raw):
            for x0, x1, x2, x3 in product(range(a), repeat=dose):
                if x1 == x2:
                    continue
                test = emit([[x0, x1, x3], [x0, x2]], reset, (row0, row1), bank)
                if [test[0][0], test[0][1], test[1][1], test[0][2]] == glyphs:
                    text = (x0, x1, x2, x3)
                    if text == canonical(text, law):
                        brute[text][0] += 1
                        brute[text][1] += all(legal_guard(row, r, bank)
                                              for row, r in zip((row0, row1), bank, strict=True))
        found, metrics = count(frame, n, a, law, glyphs, dose, 2, int(free))
        assert metrics["exact"] and found == {k: tuple(v) for k, v in brute.items()}
        checks[law] = dict(shape_count=len(found), normalized_pair_count=sum(r[0] for r in found.values()))
    return checks


def orbit_entropy(frame, lang, a, arm, endpoints):
    """Conditional naming cost from the same model and source-only seeds as step 1893."""
    model = toy_models(lang, a)[int(arm == "shuffle")]
    texts = [frame.samples(model, generator("source-only", lang, a, arm, i))[0]
             for i in range(96)]
    out = {}
    for dose in endpoints:
        scorer = Scores(frame, model, dose)
        all_values = []
        for text in texts:
            _, logs = scorer.orbit(canonical(text[:dose], "L1249"), "L1249")
            weights = np.exp2(logs - max(logs))
            weights /= weights.sum()
            positive = weights[weights > 0]
            all_values.append(float(np.sum(-positive * np.log2(positive))))
        out[dose] = sum(all_values)/len(all_values)
    return out


def stage1(budget_total=DIAG_BUDGET):
    start = cpu()
    recovery = budget_total != DIAG_BUDGET
    checkpoint("STAGE1_RECOVERY_START" if recovery else "STAGE1_START", budget=budget_total)
    frame = framing()
    compile_census()
    controls = small_pair_control(frame)
    points, cases = load()
    outcomes, short_cache = [], {}
    hit = 0
    # Cases are sorted, then counted once per dose even if both prior counters exhausted.
    for key, expected in sorted(points.items(), key=lambda item: (item[0][-1] != 203, item[0])):
        family, lang, n, a, seed, arm, dose = key
        if not (expected["better"] or expected["tied_other"] or dose == 203):
            continue
        clock()
        budget = min(65, budget_total - (cpu() - start) - (2 if recovery else 30))
        if budget <= 0.25:
            break
        truth, glyphs, digest = seed_replay(frame, n, a, family, lang, seed, arm)
        assert digest == cases[key[:-1]]["ciphertext_sha256"]
        short_key = (n, a, family, shape(glyphs[:4])) if dose == 4 else None
        if short_key in short_cache:
            values, metrics = short_cache[short_key]
        else:
            values, metrics = count(frame, n, a, family, glyphs, dose, budget, int(family == "free"))
            if short_key is not None and metrics["exact"]:
                short_cache[short_key] = values, metrics
        if not metrics["exact"]:
            outcomes.append(dict(case=key, **metrics, status="CAPPED"))
            continue
        assert metrics["projected"] == expected["projected"], (key, metrics, expected)
        record, _ = classify(frame, a, family, lang, arm, dose, truth, values, expected)
        row = dict(case=key, **metrics, **record, original_predicted=cases[key[:-1]]["predicted"])
        outcomes.append(row)
        hit += 1
        if recovery:
            print(key, "exhausted", metrics["native_cpu"], flush=True)
    # Exhausted 203-letter orbits always contain every named letter of the four-letter toys.
    long_cases = read(OLD / "un1893_STAGE3.json")["supplemental_crossing_diagnostics"]
    predictions = []
    for item in long_cases:
        key = tuple(item["case"])
        family, lang, n, a, seed, arm = key
        old = cases[key]
        end = next((r for r in outcomes if r["case"] == key + (203,) and r["exact"]), None)
        if end is None:
            continue
        ent = ({} if recovery else
               orbit_entropy(frame, lang, a, arm, [24, 36, 52, 75, 105, 145, 203]))
        repeats = end["census"]["same_text"]["physical_pairs"]
        d = log2(a) - old["entropy"]
        replay_adjusted = (old["key_bits"]-log2(repeats))/d
        predictions.append(dict(case=key, exact_crossing_bracket=item["crossing"],
                                old_predicted=old["predicted"],
                                true_replay_class_keys=repeats,
                                prediction_with_endpoint_replay_discount=replay_adjusted,
                                posterior_name_entropy_bits_by_dose=ent,
                                prediction_with_max_possible_post_orbit_discount=
                                    max(0., replay_adjusted-log2(perm(a - 1))/d),
                                observed_203_non_strict=end["model_top"] != "strict"))
    checkpoint("STAGE1", checked=hit, recovery_budget=budget_total if recovery else None,
               target=sum(bool(x["better"] or x["tied_other"]) or k[-1] == 203
                                                for k, x in points.items()),
               historical_distinct_exhausted=len(points), independent_pair_oracle=controls,
               outcomes=outcomes, corrected_historical_forecasts=predictions,
               cpu_seconds=cpu() - start)


if __name__ == "__main__":
    stage1(float(sys.argv[1])) if len(sys.argv) > 1 else stage1()
