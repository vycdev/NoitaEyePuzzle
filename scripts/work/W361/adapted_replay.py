"""Independently replay the no-double plants, complete menus and both null laws."""

import argparse
from itertools import permutations, product
import json
import time

from scripts.work.W361.replay import (
    FAMILIES, OUT, PANELS, arrange, check_arm, independent_counts, independent_rng,
    independent_source, independent_tokenize, load_inputs, maximum, plain, projection, signature,
)


PROFILES = ("repeat_tag", "run_fold", "older", "open")
FLOOR = dict(zip(PROFILES, (4, 4, 1, 1)))


def parse(words, profile):
    if profile in ("older", "open"):
        return independent_tokenize(words, profile)
    head, tail = independent_tokenize(words, "letters")
    if profile == "run_fold":
        return tuple(tuple(token for token, before in zip(line, (None,) + line)
                           if token != before) for line in (head, tail))
    text = head + tail
    labels = tuple(token + ("+" if token == before else "")
                   for token, before in zip(text, (None,) + text))
    return labels[:len(head)], labels[len(head):]


def allowed(packet):
    return all(not any(x == y for x, y in zip(body, body[1:])) for body in packet.values())


def packet_from_charts(background, pair, parsed, keys):
    text = parsed[0] + parsed[1]
    with_plants = {}
    for (panel, a, b), chart in zip(pair, keys):
        edited = dict(zip(range(a, a + len(parsed[0])), parsed[0]))
        edited.update(zip(range(b, b + len(parsed[1])), parsed[1]))
        with_plants[panel] = tuple(chart[edited[i]] if i in edited else glyph
                                   for i, glyph in enumerate(background[panel]))
        assert projection(with_plants, (panel, a, b), parsed) == tuple(chart[t] for t in text)
    return {**background, **with_plants}


def independent_carrier(rng, sizes):
    background = {}
    for panel in PANELS:
        body = [66]
        for _ in range(sizes[panel] - 1):
            possible = tuple(g for g in range(83) if g != body[-1])
            body.append(possible[rng.randrange(len(possible))])
        background[panel] = tuple(body)
    return background


def lower(tokens, values):
    options = []
    for a, b in ((tokens, values), (values, tokens)):
        bound = 0
        for item in set(a):
            ids = [i for i in range(len(a)) if a[i] == item]
            majority = max(sum(b[j] == b[i] for j in ids) for i in ids)
            bound += len(ids) - majority
        options.append(bound)
    return {"same_token": options[0], "same_glyph": options[1], "lower_bound": max(options)}


def replay():
    started = time.perf_counter()
    receipt = json.loads((OUT / "adapted.json").read_bytes())
    bodies, intervals, passages, _, _ = load_inputs()
    _, words = independent_source()
    templates = {profile: parse(words, profile) for profile in PROFILES}
    sizes = {panel: len(body) for panel, body in bodies.items()}
    menus = {profile: arrange(tuple(map(len, tokens)), sizes, intervals, passages)
             for profile, tokens in templates.items()}
    template_checks = 0
    local_checks = 0
    for profile, tokens in templates.items():
        assert plain(tokens) == receipt["profiles"][profile]["tokens"]
        assert list(map(len, tokens)) == receipt["profiles"][profile]["widths"]
        assert receipt["profiles"][profile]["floor"] == FLOOR[profile]
        assert [i for i, token in enumerate(tokens[1]) if token in tokens[0]] == (
            receipt["profiles"][profile]["old_offsets"]
        )
        for family in FAMILIES:
            menu = menus[profile][family]
            recorded = receipt["eye"][profile][family]
            check_arm(bodies, tokens, FLOOR[profile], menu, recorded)
            template_checks += 1
            diagnostic = receipt["local_diagnostics"][profile][family]
            fit_sites = set()
            paired = set().union(*(set(pair) for pair in menu[1]))
            signature_expected = signature(tokens[0] + tokens[1])
            for trace in diagnostic["replacement_lower_bounds"]:
                site = tuple(trace["site"])
                glyphs = projection(bodies, site, tokens)
                assert trace["pair_eligible"] == (site in paired)
                assert trace["head"] == lower(tokens[0], glyphs[:len(tokens[0])])
                assert trace["pair"] == lower(tokens[0] + tokens[1], glyphs)
                if signature(glyphs) == signature_expected:
                    fit_sites.add(site)
                local_checks += 1
            both_fit = [pair for pair in sorted(menu[1]) if set(pair) <= fit_sites]
            assert plain(both_fit) == diagnostic["paired_independent_local_fits"]

    all_orders = product(permutations(range(4)), permutations(range(3)))
    exact_scores = {}
    for expected, row in zip(all_orders, receipt["exact_orders"]):
        order = tuple(tuple(index) for index in row["order"])
        assert order == expected
        permuted = tuple(tuple(line[i] for i in indexes) for line, indexes in zip(words, order))
        parsed = {profile: parse(permuted, profile) for profile in PROFILES}
        assert all(tuple(map(len, parsed[p])) == tuple(map(len, templates[p])) for p in PROFILES)
        arms = independent_counts(bodies, parsed, FLOOR, menus)
        assert arms == row["arms"]
        assert maximum(arms) == row["max"]
        exact_scores[order] = row
    assert len(exact_scores) == len(receipt["exact_orders"]) == 144
    assert receipt["eye_max"] == max(
        arm["success_count"] for profile in receipt["eye"].values() for arm in profile.values()
    )
    assert receipt["exact_tail"] == {
        "at_least": sum(row["max"] >= receipt["eye_max"] for row in exact_scores.values()),
        "total": len(exact_scores),
    }
    shuffle_rng = independent_rng("adapted|word_order")
    for row in receipt["shuffles"]:
        order = (tuple(shuffle_rng.sample(range(4), 4)), tuple(shuffle_rng.sample(range(3), 3)))
        assert exact_scores[order] == row

    for i, row in enumerate(receipt["label_shuffles"]):
        rng = independent_rng(f"adapted|label_rename|{i}")
        values = {}
        for panel in PANELS:
            key = dict(enumerate(rng.sample(tuple(range(83)), 83)))
            values[panel] = tuple(key[label] for label in bodies[panel])
        assert row["draw"] == i
        arms = independent_counts(values, templates, FLOOR, menus)
        assert arms == row["arms"]
        assert maximum(arms) == row["max"]

    calibration_packets = 0
    total_draws = 0
    wrong_words = words[0], (words[1][1], words[1][2], words[1][0])
    for profile, trials in receipt["plants"].items():
        truth = templates[profile]
        wrong_text = parse(wrong_words, profile)
        tokens = sorted(set(truth[0] + truth[1]))
        assert len(trials) == 24
        for i, trial in enumerate(trials):
            assert i == trial["trial"]
            rng = independent_rng(f"adapted|plant|{profile}|{i}")
            options = sorted(menus[profile][trial["family"]][1])
            pair = options[rng.randrange(len(options))]
            assert plain(pair) == trial["pair"]
            for attempt in range(1, trial["draws"] + 1):
                background = independent_carrier(rng, sizes)
                original = dict(zip(tokens, rng.sample(range(83), len(tokens))))
                independent = dict(zip(tokens, rng.sample(range(83), len(tokens))))
                positive = packet_from_charts(background, pair, truth, (original, original))
                rekey = packet_from_charts(background, pair, truth, (original, independent))
                wrong = packet_from_charts(background, pair, wrong_text, (original, original))
                assert all(map(allowed, (positive, rekey, wrong))) == (attempt == trial["draws"])
            total_draws += trial["draws"]
            assert original == trial["shared_key"]
            assert independent == trial["independent_key"]
            for mode, packet in (("positive", positive), ("rekey", rekey), ("wrong_source", wrong)):
                arms = independent_counts(packet, templates, FLOOR, menus)
                outcome = trial["outcomes"][mode]
                assert arms == outcome["arms"]
                assert maximum(arms) == outcome["max"]
                nominated = {}
                for other, parsed in templates.items():
                    # A different width profile can name the same geometry key when both allocations are legal.
                    if pair not in menus[other][trial["family"]][1]:
                        nominated[other] = False
                        continue
                    x = projection(packet, pair[0], parsed)
                    y = projection(packet, pair[1], parsed)
                    adequate = sum(symbol in parsed[0] for symbol in parsed[1]) >= FLOOR[other]
                    nominated[other] = adequate and x == y and signature(x) == signature(parsed[0] + parsed[1])
                assert nominated == outcome["nominated"]
                calibration_packets += 1
    for rows, value in (("shuffles", "word_order_tail"), ("label_shuffles", "label_rename_tail")):
        count = len(receipt[rows])
        exceed = sum(row["max"] >= receipt["eye_max"] for row in receipt[rows])
        assert count == 399
        assert receipt[value] == {"at_least": exceed, "total": count, "inclusive": (exceed + 1) / (count + 1)}
    return {
        "template_checks": template_checks, "local_checks": local_checks,
        "exact_orders": len(exact_scores), "word_shuffles": len(receipt["shuffles"]),
        "label_shuffles": len(receipt["label_shuffles"]), "calibration_packets": calibration_packets,
        "candidate_carriers": total_draws, "elapsed_seconds": time.perf_counter() - started,
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--force", action="store_true", help="regenerate this item's own receipt")
    args = parser.parse_args()
    result = replay()
    with (OUT / "adapted_replay.json").open("w" if args.force else "x", encoding="utf-8") as handle:
        json.dump(result, handle, sort_keys=True)
        handle.write("\n")
    print(json.dumps(result))
