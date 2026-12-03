"""Classify reset-compatible aliases by equality of the forward position maps."""

from collections import Counter, defaultdict
from itertools import product

from reset_screen import (
    ANSWERS, PUBLIC, RECEIPT, RESULTS, SEALED_OUTPUT, SEAL, Budget,
    actions_from, chart_transport, digest, dump, load, menu, physical_replay, rng_for, word,
)
from calibration import CALIBRATION
from probe import REPORT as PROBES
from robustness import BULK, ROBUSTNESS, changed_count

REPORT = RESULTS / "map_aliases.json"


def coefficients(q, slopes, selectors, actions):
    factor, intercept = 1, 0
    for action in actions:
        slope = slopes[action]
        factor = factor * slope % q
        intercept = slope * (intercept - selectors[action]) % q
    return factor, intercept


def reset_adjustment(q, before, after):
    slope, intercept = before
    alternative_slope, alternative_intercept = after
    if slope != alternative_slope:
        return None
    return (alternative_intercept - intercept) * pow(slope, -1, q) % q


def tiny_exhaust():
    checks = Counter()
    for q in (5, 7):
        for i in range(8):
            rng = rng_for("map", q, i, "book")
            slopes = [rng.randrange(1, q) for _ in range(4)]
            selectors = rng.sample(range(1, q), 4)
            for length in (2, 3, 4):
                words = list(product(range(4), repeat=length))
                parameters = {actions: coefficients(q, slopes, selectors, actions) for actions in words}
                placements = {}
                for actions in words:
                    deck = list(range(q))
                    for action in actions:
                        moved = [None] * q
                        for slot, card in enumerate(deck):
                            moved[slopes[action] * (slot - selectors[action]) % q] = card
                        deck = moved
                    final = [0] * q
                    for slot, card in enumerate(deck):
                        final[card] = slot
                    placements[actions] = tuple(final)
                    a, b = parameters[actions]
                    assert tuple((a * x + b) % q for x in range(q)) == placements[actions]
                for actions in words:
                    original = placements[actions]
                    for alternative in menu(actions, length):
                        predicted = reset_adjustment(q, parameters[actions], parameters[alternative])
                        other = placements[alternative]
                        shifts = [s for s in range(q) if other[-s:] + other[:-s] == original]
                        assert shifts == ([] if predicted is None else [predicted])
                        checks[f"F{q}_word_pairs"] += 1
                        checks[f"F{q}_phase_shifts"] += q
    return checks


def traces(q, slopes, selectors, actions, resets):
    return [physical_replay(q, slopes, selectors, list(range(q)), seq, reset)
            for seq, reset in zip(actions, resets)]


def replay_transport(entry, truth, candidate, cutoffs, true_coords, right_reset, alternate_trace):
    selectors, chart, resets = [truth[name] for name in ("selectors", "chart", "resets")]
    left_len, right_len = cutoffs
    untouched = true_coords[0][:left_len]
    transport = chart_transport(untouched + true_coords[1][:right_len],
                                untouched + alternate_trace[:right_len], entry["q"])
    if transport is None:
        return None
    alternate_chart = [transport[x] for x in chart]
    for j, (actions, reset, cutoff) in enumerate(zip(
        (truth["actions"][0], candidate), (resets[0], right_reset), cutoffs,
    )):
        output = physical_replay(entry["q"], entry["slopes"], selectors, alternate_chart, actions, reset)
        assert output[:cutoff] == truth["emissions"][j][:cutoff]
    return alternate_chart


def verify_return(entry, truth, candidate, true_coords, last, shift, cutoffs):
    q, slopes = entry["q"], entry["slopes"]
    selectors = truth["selectors"]
    raw_reset = (truth["resets"][1] + shift) % q
    new_trace = physical_replay(q, slopes, selectors, list(range(q)), candidate, raw_reset)
    assert new_trace[last - 1:] == true_coords[1][last - 1:]
    return replay_transport(entry, truth, candidate, cutoffs, true_coords, raw_reset, new_trace)


def tag(correct, candidate):
    sites = [i for i, (a, b) in enumerate(zip(correct, candidate)) if a != b]
    if len(sites) == 2:
        i, j = sites
        if correct[i] == candidate[j] and correct[j] == candidate[i]:
            if j == i + 1:
                return "leading_adjacent" if i == 0 else "internal_adjacent"
            return "leading_nonadjacent" if i == 0 else "internal_nonadjacent"
    return f"{len(sites)}_edits"


def clean_scan(entry, truth, stored):
    q, slopes = entry["q"], entry["slopes"]
    selectors, resets = truth["selectors"], truth["resets"]
    correct = truth["actions"][1]
    true_coords = traces(q, slopes, selectors, truth["actions"], resets)
    cutoffs = (20, 26)
    anchor = (true_coords[0][1] - true_coords[0][0]) % q
    scale = pow(anchor, -1, q)
    normalized_book = [scale * selector % q for selector in selectors]
    counts = defaultdict(Counter)
    certificates = {}
    bases = [coefficients(q, slopes, selectors, correct[:i]) for i in range(21)]
    for candidate in menu(correct, 20):
        counts["all"]["candidates"] += 1
        sites = [i for i, (a, b) in enumerate(zip(correct, candidate)) if a != b]
        if not sites:
            continue
        category = tag(correct, candidate)
        row = counts[category]
        row["candidates"] += 1
        last = sites[-1] + 1
        change = reset_adjustment(q, bases[last], coefficients(q, slopes, selectors, candidate[:last]))
        if change is None:
            continue
        row["equal_slope"] += 1
        alternate_chart = verify_return(entry, truth, candidate, true_coords, last, change, cutoffs)
        row["equal_maps_at_unchanged_reset"] += change == 0
        if alternate_chart is None:
            continue
        row["legal_compensated_chart"] += 1
        row["legal_compensation_at_unchanged_reset"] += change == 0
        row["compensation_needs_chart_change"] += alternate_chart != truth["chart"]
        target = word(candidate)
        relative = (entry["relative_reset"] + scale * change) % q
        assert any(model["delta"] == relative and model["key"][:4] == normalized_book
                   for model in stored["fits"][target])
        certificates[target] = {"category": category, "sites": sites, "raw_delta_change": change,
                                "canonical_delta": relative, "chart": alternate_chart}
    return counts, certificates


def characterize(entry, truth, fits, cutoffs):
    q, slopes = entry["q"], entry["slopes"]
    selectors, resets = truth["selectors"], truth["resets"]
    correct = truth["actions"][1]
    expected = word(correct)
    true_coords = traces(q, slopes, selectors, truth["actions"], resets)
    scale = pow((true_coords[0][1] - true_coords[0][0]) % q, -1, q)
    normalized_book = [scale * selector % q for selector in selectors]
    fit_counts = defaultdict(Counter)
    witnesses = []
    left_len, right_len = cutoffs
    for candidate, models in fits.items():
        if candidate == expected:
            continue
        live = [model for model in models if model["deepest"] >= right_len]
        if not live:
            continue
        alternative = actions_from(candidate)
        kind = tag(correct, alternative)
        last = max(i for i, (a, b) in enumerate(zip(correct, alternative), start=1) if a != b)
        before = coefficients(q, slopes, selectors, correct[:last])
        after = coefficients(q, slopes, selectors, alternative[:last])
        compensation = reset_adjustment(q, before, after)
        correct_reset = entry["relative_reset"]
        for setting in ("unknown", "true"):
            active = [model for model in live if setting == "unknown" or model["delta"] == correct_reset]
            if not active:
                continue
            row = fit_counts[f"{setting}/{kind}"]
            row["words"] += 1
            same_book = [model for model in active if model["key"][:4] == normalized_book]
            row["same_book"] += bool(same_book)
            forced_return = (compensation is not None and
                             any((model["delta"] - correct_reset) % q == compensation * scale % q
                                 for model in same_book))
            row["return_map"] += forced_return
            row["unchanged_reset_return_map"] += forced_return and compensation == 0
            if left_len == right_len == 32 and setting == "true" and forced_return:
                chart = verify_return(entry, truth, alternative, true_coords, last, compensation, cutoffs)
                assert chart is not None and compensation == 0
                witnesses.append({"word": candidate, "distance": changed_count(alternative, correct),
                                  "category": kind, "alternative_chart": chart,
                                  "right_reset": resets[1]})
    return fit_counts, witnesses


def run():
    primary = load(RECEIPT)
    robustness = load(ROBUSTNESS)
    budget = Budget(sum(r["timing"]["cpu_seconds"] for r in (
        primary, load(CALIBRATION), robustness, load(PROBES),
    )))
    assert primary["seal"] == load(SEAL) == {"public": digest(PUBLIC), "forecasts": digest(SEALED_OUTPUT)}
    assert digest(BULK) == robustness["bulk"]["sha256"]
    public = {row["case"]: row for row in load(PUBLIC)}
    saved, truths, expanded = load(SEALED_OUTPUT), load(ANSWERS), load(BULK)
    tiny = tiny_exhaust()
    totals = defaultdict(Counter)
    details = {}
    for name, truth in truths.items():
        if not name.startswith(("EN", "FI")):
            continue
        ident = truth["packets"]["clean"]["id"]
        entry = public[ident]
        stats, certificates = clean_scan(entry, truth, saved[ident])
        for kind, values in stats.items():
            totals[f"clean/{kind}"].update(values)
        row = {"compensated_clean_witnesses": certificates, "survivors": {}}
        for left, right in ((20, 26), (32, 32)):
            fits = expanded[f"{name}/{left}"]["fits"]
            counts, witnesses = characterize(entry, truth, fits, (left, right))
            for kind, values in counts.items():
                totals[f"{left}/{right}/{kind}"].update(values)
            row["survivors"][f"{left}/{right}"] = {"counts": counts, "return_aliases": witnesses}
        if row["survivors"]["32/32"]["return_aliases"]:
            row["plant"] = {
                "actions": truth["actions"], "chart": truth["chart"], "slopes": entry["slopes"],
                "selectors": truth["selectors"], "resets": truth["resets"], "glyphs": truth["emissions"],
            }
        details[name] = row
        budget.remaining()
    dump(REPORT, {"totals": {key: dict(values) for key, values in totals.items()},
                  "tiny": dict(tiny), "cases": details, "timing": budget.timing()})
    print(f"General map formula passed {sum(tiny[k] for k in tiny if k.endswith('word_pairs'))} tiny comparisons.")


if __name__ == "__main__":
    run()
