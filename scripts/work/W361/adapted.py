"""Recheck the registered couplet with no-double encodings and a one-TA rule."""

import argparse
from collections import Counter, defaultdict
from itertools import groupby
import time

from scripts.work.W361.screen import (
    FAMILIES, FROZEN, RESULTS, build_menus, counts, exact_plant, load_experiment, orders,
    rng_for, score_orders, score_packet, source_properties, tail, tokenize, write,
)


PROFILES = ("repeat_tag", "run_fold", "older", "open")
ATTAINABLE = PROFILES[:3]
FLOORS = {"repeat_tag": 4, "run_fold": 4, "older": 1, "open": 1}
WRONG_SOURCE = FROZEN[0], FROZEN[1][1:] + FROZEN[1][:1]


def adapted_tokens(words, profile):
    if profile == "run_fold":
        letters = tokenize(words, "letters")
        return tuple(tuple(symbol for symbol, _ in groupby(line)) for line in letters)
    if profile == "repeat_tag":
        a, b = tokenize(words, "letters")
        previous = None
        tagged = []
        for symbol in a + b:
            tagged.append(symbol + "+" if symbol == previous else symbol)
            previous = symbol
        return tuple(tagged[:len(a)]), tuple(tagged[len(a):])
    return tokenize(words, profile)


def replacement_lower_bounds(tokens, glyphs):
    forward, inverse = defaultdict(Counter), defaultdict(Counter)
    for token, glyph in zip(tokens, glyphs):
        forward[token][glyph] += 1
        inverse[glyph][token] += 1
    bounds = [sum(sum(group.values()) - max(group.values()) for group in classes.values())
              for classes in (forward, inverse)]
    return {"same_token": bounds[0], "same_glyph": bounds[1], "lower_bound": max(bounds)}


def local_diagnostic(tokens, arm, menu):
    first, second = tokens
    paired_sites = {site.key() for pair in menu.pairs for site in pair}
    fit_sites = set()
    bounds = []
    for trace in arm["local_traces"]:
        site = tuple(trace["site"])
        glyphs = trace["glyphs"]
        if trace["chart"] is not None and trace["floor_ok"]:
            fit_sites.add(site)
        bounds.append({
            "site": site,
            "pair_eligible": site in paired_sites,
            "head": replacement_lower_bounds(first, glyphs[:len(first)]),
            "pair": replacement_lower_bounds(first + second, glyphs),
        })
    local_pairs = [tuple(site.key() for site in pair) for pair in sorted(menu.pairs)
                   if all(site.key() in fit_sites for site in pair)]
    return {"paired_independent_local_fits": local_pairs, "replacement_lower_bounds": bounds}


def has_no_double(packet):
    return all(a != b for body in packet.values() for a, b in zip(body, body[1:]))


def wrong_source_packet(positive, pair, source, key):
    alternative = dict(positive)
    for site in pair:
        body = list(positive[site.panel])
        body[site.first:site.first + len(source[0])] = [key[token] for token in source[0]]
        body[site.second:site.second + len(source[1])] = [key[token] for token in source[1]]
        alternative[site.panel] = tuple(body)
    return alternative


def calibration(templates, menus, sizes):
    records = {}
    for profile in ATTAINABLE:
        template = templates[profile]
        alternative = adapted_tokens(WRONG_SOURCE, profile)
        assert tuple(map(len, alternative)) == tuple(map(len, template))
        assert set(alternative[0] + alternative[1]) == set(template[0] + template[1])
        families = [family for family in FAMILIES if menus[profile][family].pairs]
        records[profile] = trials = []
        if not families:
            continue
        for i in range(24):
            family = families[i % len(families)]
            rng = rng_for(f"adapted|plant|{profile}|{i}")
            pair = rng.choice(sorted(menus[profile][family].pairs))
            key = tuple(site.key() for site in pair)
            for attempt in range(1, 1001):
                positive, negative, shared, independent = exact_plant(rng, template, sizes, pair)
                wrong = wrong_source_packet(positive, pair, alternative, shared)
                if all(map(has_no_double, (positive, negative, wrong))):
                    break
            else:
                raise RuntimeError(f"No valid no-double carrier for {profile} case {i}")
            outcomes = {}
            for mode, packet in (("positive", positive), ("rekey", negative), ("wrong_source", wrong)):
                grades, maximum = score_packet(packet, templates, FLOORS, menus)
                outcomes[mode] = {
                    "nominated": {
                        arm: key in grades[arm][family]["successes"] for arm in PROFILES
                    },
                    "arms": counts(grades),
                    "max": maximum,
                }
            trials.append({
                "trial": i, "family": family, "pair": key, "draws": attempt,
                "shared_key": shared, "independent_key": independent, "outcomes": outcomes,
            })
    return records


def relabel_packet(packet, index):
    rng = rng_for(f"adapted|label_rename|{index}")
    renamed = {}
    for panel, body in packet.items():
        chart = rng.sample(range(83), 83)
        renamed[panel] = tuple(chart[glyph] for glyph in body)
    return renamed


def run():
    started = time.perf_counter()
    _, bounds, atlas, bodies, sizes = load_experiment()
    templates = {profile: adapted_tokens(FROZEN, profile) for profile in PROFILES}
    menus = {profile: build_menus(tuple(map(len, tokens)), sizes, bounds, atlas)
             for profile, tokens in templates.items()}
    plants = calibration(templates, menus, sizes)
    actual, value = score_packet(bodies, templates, FLOORS, menus, detail=True)
    local = {
        profile: {family: local_diagnostic(tokens, actual[profile][family], menus[profile][family])
                  for family in FAMILIES}
        for profile, tokens in templates.items()
    }

    exact = score_orders(bodies, FLOORS, menus, adapted_tokens, PROFILES, tuple(orders()))
    by_order = {row["order"]: row for row in exact}
    rng = rng_for("adapted|word_order")
    shuffles = [
        by_order[(tuple(rng.sample(range(4), 4)), tuple(rng.sample(range(3), 3)))]
        for _ in range(399)
    ]

    label_references = []
    for i in range(399):
        alternative = relabel_packet(bodies, i)
        assert has_no_double(alternative)
        renamed, maximum = score_packet(alternative, templates, FLOORS, menus)
        for profile, arms in actual.items():
            for family, arm in arms.items():
                assert arm["local_fits"] == renamed[profile][family]["local_fits"]
        label_references.append({"draw": i, "arms": counts(renamed), "max": maximum})
    return {
        "profiles": {p: {"floor": FLOORS[p], **source_properties(t)} for p, t in templates.items()},
        "eye": actual, "eye_max": value, "local_diagnostics": local, "plants": plants,
        "shuffles": shuffles, "exact_orders": exact,
        "word_order_tail": tail(shuffles, value),
        "exact_tail": {"at_least": sum(row["max"] >= value for row in exact), "total": len(exact)},
        "label_shuffles": label_references,
        "label_rename_tail": tail(label_references, value),
        "elapsed_seconds": time.perf_counter() - started,
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--force", action="store_true", help="regenerate this item's own receipt")
    args = parser.parse_args()
    result = run()
    write(RESULTS / "adapted.json", result, args.force)
    print("eye", counts(result["eye"]), "tails", result["word_order_tail"], result["label_rename_tail"])
    for profile, trials in result["plants"].items():
        print(profile, {phase: sum(record["outcomes"][phase]["nominated"][profile]
                                   if phase == "positive" else record["outcomes"][phase]["max"] > 0
                                   for record in trials)
                        for phase in ("positive", "rekey", "wrong_source")})
