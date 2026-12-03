"""Prospectively test the longer-training cell and transfer to an independent reset."""

import argparse
from collections import Counter
from itertools import combinations
import json
from math import comb
from pathlib import Path
import random
import signal
from time import perf_counter

from cycle_preserving import cycle_signature, planted_tables, sparse_conjugation
from experiment import BOOK, BOOK_HASH, FIELD, GENERATED, RESULTS, digest, read, upstream, write
from replay import normalize, trace
from training_length import independent_forecast

RUNES = ("XI", "XII", "XIII", "XIV", "XV", "XVI", "XVII", "XVIII")
SEED = 20261203299
TRAIN = 384
TAIL = 32
WINDOW = TRAIN + 2 * TAIL
DOSES = (32, 48)
AXES = ("A", "B", "either")
KINDS = ("single_swap", "conjugation")


def eligible_bins():
    assert digest(BOOK) == BOOK_HASH
    lines = BOOK.read_text().splitlines()
    for rune, next_rune in zip(RUNES, RUNES[1:] + ("XIX",)):
        heading = lines.index(f"RUNE {rune}.")
        end = lines.index(f"RUNE {next_rune}.")
        start = next(i for i in range(heading + 1, end) if lines[i].strip()) + 1
        bounds = [start + (end - start) * i // 8 for i in range(9)]
        for bin_id, (lo, hi) in enumerate(zip(bounds, bounds[1:]), 1):
            letters = ""
            starts = []
            for index in range(lo, hi):
                verse = normalize(lines[index])
                if verse:
                    starts.append((index + 1, len(letters)))
                    letters += verse
            yield f"{rune}/{bin_id}", [(line, letters[offset:offset + WINDOW])
                                      for line, offset in starts if offset + WINDOW <= len(letters)]


def generate():
    prior = upstream("W032/affine_counterkeys")
    rng = random.Random(SEED)
    public = []
    evaluator = []
    shortfalls = []
    for case_id, choices in eligible_bins():
        seeds = [rng.getrandbits(64) for _ in range(6)]
        if not choices:
            shortfalls.append(case_id)
            continue
        first, quote = random.Random(seeds[0]).choice(choices)
        anchors = random.Random(seeds[3]).sample(range(FIELD), DOSES[-1])
        reset = random.Random(seeds[4]).randrange(FIELD)
        chart, start, key, path = prior.plant(quote, sorted(set(quote)), seeds[1], seeds[2])
        a_path = path[:TRAIN + TAIL + 1]
        b_path = [chart[reset]]
        coordinate = reset
        for letter in quote[-TAIL:]:
            a, b = key[letter]
            coordinate = (a * coordinate + b) % FIELD
            b_path.append(chart[coordinate])
        public.append({
            "id": case_id, "training": sorted(set(zip(quote[:TRAIN], a_path[:TRAIN], a_path[1:TRAIN + 1]))),
            "anchors": [(chart[x], x) for x in anchors], "suffixes": [quote[TRAIN:TRAIN + TAIL], quote[-TAIL:]],
            "connectors": [a_path[TRAIN], b_path[0]],
        })
        evaluator.append({"id": case_id, "first": first, "quote": quote, "seeds": seeds, "start": start, "reset": reset,
                          "key": key, "chart": chart, "paths": [a_path, b_path], "eligible_windows": len(choices)})
    packets = GENERATED / "paired_packets.json"
    answers = GENERATED / "paired_evaluator.json"
    write(packets, {"packets": public, "shortfalls": shortfalls})
    write(answers, evaluator)
    return {"packets": digest(packets), "evaluator": digest(answers), "n": len(public), "shortfalls": shortfalls}


def predict():
    w017 = upstream("W017/affine_quote_moves")
    packets = GENERATED / "paired_packets.json"
    selection = {}
    for packet in read(packets)["packets"]:
        edges = [tuple(edge) for edge in packet["training"]]
        doses = {}
        for dose in DOSES:
            closure = w017.close_training(FIELD, edges, dict(packet["anchors"][:dose]))
            assert closure.conflict is None
            forecasts = []
            for source, suffix in zip(packet["connectors"], packet["suffixes"]):
                prefix = []
                reason = None
                for letter in suffix:
                    target, _, reason = w017.predict(FIELD, closure, letter, source)
                    if reason is not None:
                        break
                    prefix.append(target)
                    source = target
                forecasts.append({"prefix": prefix, "reason": reason})
            doses[dose] = {"forecasts": forecasts, "coordinates": len(closure.coordinates), "moves": closure.moves}
        selection[packet["id"]] = doses
    out = GENERATED / "paired_predictions.json"
    write(out, {"runner": digest(Path(__file__)), "packets": digest(packets), "cases": selection})
    return {"predictions": digest(out)}


def verify_draws(cases, answers):
    rng = random.Random(SEED)
    by_id = {packet["id"]: (packet, answer) for packet, answer in zip(cases["packets"], answers)}
    missing = []
    for case_id, choices in eligible_bins():
        seeds = [rng.getrandbits(64) for _ in range(6)]
        if not choices:
            missing.append(case_id)
            continue
        packet, answer = by_id[case_id]
        assert case_id == answer["id"] and answer["seeds"] == seeds
        line, quote = choices[random.Random(seeds[0]).randrange(len(choices))]
        assert (line, quote, len(choices)) == (answer["first"], answer["quote"], answer["eligible_windows"])
        chart_rng = random.Random(seeds[1])
        chart = list(range(FIELD))
        chart_rng.shuffle(chart)
        assert chart == answer["chart"] and chart_rng.randrange(FIELD) == answer["start"]
        key_rng = random.Random(seeds[2])
        alphabet = sorted(set(quote))
        slopes = key_rng.sample(range(1, FIELD), len(alphabet))
        assert {k: [a, key_rng.randrange(FIELD)] for k, a in zip(alphabet, slopes)} == answer["key"]
        assert packet["anchors"] == [[chart[x], x] for x in random.Random(seeds[3]).sample(range(FIELD), DOSES[-1])]
        assert random.Random(seeds[4]).randrange(FIELD) == answer["reset"]
    assert missing == cases["shortfalls"]


def independent_conjugation(table, inverse, u, v):
    """Apply the input-row exchange, then edit the two moved output sites."""
    patch = {u: table[v], v: table[u]}
    pre_u, pre_v = inverse[u], inverse[v]
    new_pre_u = v if pre_u == u else u if pre_u == v else pre_u
    new_pre_v = v if pre_v == u else u if pre_v == v else pre_v
    patch[new_pre_u] = v
    patch[new_pre_v] = u
    return tuple(sorted((site, target) for site, target in patch.items() if table[site] != target))


def fractions(hist, dose):
    base = 2 if dose == DOSES[0] else 4
    active_masks = (1, 2, 3)
    hit_masks = (1 << base, 1 << (base + 1), 3 << base)
    return {
        label: [sum(hist), sum(n for flags, n in enumerate(hist) if flags & active),
                sum(n for flags, n in enumerate(hist) if flags & hit)]
        for label, active, hit in zip(AXES, active_masks, hit_masks)
    }


def counterkey_counts(tables, fixed, fixed_targets, events, forecasts, paths, quotes):
    """Enumerate settings once with a flag for each run and each predicted prefix."""
    learned = {dose: set(forecasts[str(dose)]["moves"]) for dose in DOSES}
    lengths = {dose: [len(run["prefix"]) for run in forecasts[str(dose)]["forecasts"]] for dose in DOSES}
    menus = {dose: {law: [0] * 64 for law in KINDS} for dose in DOSES}
    samples = {}
    for letter in sorted(set().union(*learned.values())):
        allowed_doses = [dose for dose in DOSES if letter in learned[dose]]
        table = tables[letter]
        inverse = [0] * FIELD
        for source, target in enumerate(table):
            inverse[target] = source
        flags = [0] * FIELD
        for run in (0, 1):
            for source, step in events[run].get(letter, {}).items():
                flags[source] |= 1 << run
                for slot, dose in enumerate(DOSES, 1):
                    if step <= lengths[dose][run]:
                        flags[source] |= 1 << (2 * slot + run)
        source_free = sorted(set(range(FIELD)) - fixed[letter])
        free_both = sorted(set(source_free) - fixed_targets[letter])

        single_hist = [0] * 64
        conjugate_hist = [0] * 64
        witness_by_mask = {law: {} for law in KINDS}
        for u, v in combinations(source_free, 2):
            mask = flags[u] | flags[v]
            single_hist[mask] += 1
            witness_by_mask["single_swap"].setdefault(mask, (letter, u, v))
        for dose in allowed_doses:
            score = fractions(single_hist, dose)
            active_masks = (1, 2, 3)
            base = 2 if dose == DOSES[0] else 4
            detected_masks = (1 << base, 1 << (base + 1), 3 << base)
            for axis, active, detected in zip(AXES, active_masks, detected_masks):
                total = comb(len(source_free), 2)
                assert score[axis] == [
                    total,
                    total - comb(sum(not (flags[x] & active) for x in source_free), 2),
                    total - comb(sum(not (flags[x] & detected) for x in source_free), 2),
                ]

        seen = set()
        for u, v in combinations(free_both, 2):
            patch = sparse_conjugation(table, inverse, u, v)
            assert patch == independent_conjugation(table, inverse, u, v)
            if not patch or patch in seen:
                continue
            seen.add(patch)
            mask = 0
            for source, _ in patch:
                assert source not in fixed[letter]
                mask |= flags[source]
            conjugate_hist[mask] += 1
            witness_by_mask["conjugation"].setdefault(mask, (letter, u, v))
        assert len(seen) == sum(conjugate_hist)

        for dose in allowed_doses:
            base = 2 if dose == DOSES[0] else 4
            for law, hist in zip(KINDS, (single_hist, conjugate_hist)):
                for flag, count in enumerate(hist):
                    menus[dose][law][flag] += count
                for flag, witness in witness_by_mask[law].items():
                    for axis, active, hit in zip(AXES, (1, 2, 3), (1 << base, 1 << (base + 1), 3 << base)):
                        category = "detected" if flag & hit else "active_miss" if flag & active else "dormant"
                        samples.setdefault((dose, law, axis, category), witness)
    count_by_dose = {dose: {law: fractions(hist, dose) for law, hist in by_law.items()} for dose, by_law in menus.items()}

    replays = set()
    for (dose, law, axis, category), witness in samples.items():
        key = (law, witness)
        if key not in replays:
            replays.add(key)
            letter, u, v = witness
            table = list(tables[letter])
            if law == "single_swap":
                table[u], table[v] = table[v], table[u]
            else:
                relabel = list(range(FIELD))
                relabel[u], relabel[v] = relabel[v], relabel[u]
                table = [relabel[table[relabel[x]]] for x in range(FIELD)]
                assert cycle_signature(table) == cycle_signature(tables[letter])
            assert sorted(table) == list(range(FIELD))
            altered = {**tables, letter: table}
            ta, tb = [trace(q, altered, p[0]) for q, p in zip(quotes, paths)]
            assert ta[:TRAIN + 1] == paths[0][:TRAIN + 1]
            differences = [next((i for i in range(1, TAIL + 1) if new[-TAIL + i - 1] != old[-TAIL + i - 1]), TAIL + 1)
                           for new, old in zip((ta, tb), paths)]
            # Every case that selected this witness is checked against the same physical pair.
            for (other_dose, other_law, other_axis, expected), chosen in samples.items():
                if key != (other_law, chosen):
                    continue
                indices = (0,) if other_axis == "A" else (1,) if other_axis == "B" else (0, 1)
                detected = any(differences[i] <= lengths[other_dose][i] for i in indices)
                active = any(differences[i] <= TAIL for i in indices)
                assert expected == ("detected" if detected else "active_miss" if active else "dormant")
    return count_by_dose, len(replays)


def grade(seal):
    prior = upstream("W032/affine_counterkeys")
    public_file = GENERATED / "paired_packets.json"
    answers_file = GENERATED / "paired_evaluator.json"
    selection_file = GENERATED / "paired_predictions.json"
    assert digest(selection_file) == seal
    public, answers, selection = read(public_file), read(answers_file), read(selection_file)
    assert selection["packets"] == digest(public_file) and selection["runner"] == digest(Path(__file__))
    assert len(public["packets"]) == len(answers) == len(selection["cases"])
    verify_draws(public, answers)
    cases = {}
    witnesses = 0
    accidental_shuffles = 0
    for packet, answer in zip(public["packets"], answers):
        case_id = packet["id"]
        assert case_id == answer["id"]
        forecasts = selection["cases"][case_id]
        chart = answer["chart"]
        moves = planted_tables(chart, answer["key"])
        quotes = [answer["quote"][:TRAIN + TAIL], answer["quote"][-TAIL:]]
        paths = answer["paths"]
        assert paths == [trace(q, moves, chart[x]) for q, x in zip(quotes, (answer["start"], answer["reset"]))]
        assert packet["connectors"] == [paths[0][TRAIN], paths[1][0]]
        assert packet["suffixes"] == [quotes[0][-TAIL:], quotes[1]]
        train = [tuple(edge) for edge in packet["training"]]
        assert train == sorted(set(zip(quotes[0][:TRAIN], paths[0][:TRAIN], paths[0][1:TRAIN + 1])))
        coords = {g: x for x, g in enumerate(chart)}
        control, _, accidental = prior.complete_counterkey(sorted(moves), train, coords, answer["seeds"][5])
        accidental_shuffles += len(accidental)
        shuffled = {letter: [chart[table[coords[g]]] for g in range(FIELD)] for letter, table in control.items()}
        control_paths = [trace(q, shuffled, path[0]) for q, path in zip(quotes, paths)]
        assert control_paths[0][:TRAIN + 1] == paths[0][:TRAIN + 1]
        fixed = {letter: set() for letter in moves}
        fixed_targets = {letter: set() for letter in moves}
        for letter, u, v in train:
            fixed[letter].add(u)
            fixed_targets[letter].add(v)
        events = []
        for quote, path in zip(quotes, paths):
            by_letter = {}
            for step, (letter, u) in enumerate(zip(quote[-TAIL:], path[-TAIL - 1:-1]), 1):
                by_letter.setdefault(letter, {}).setdefault(u, step)
            events.append(by_letter)

        scores = {}
        for dose in DOSES:
            row = forecasts[str(dose)]
            scores[dose] = []
            for run, source, suffix, path, control_path in zip(row["forecasts"], packet["connectors"], packet["suffixes"], paths, control_paths):
                replay_pkt = {"anchors": packet["anchors"], "connector": source, "suffix": suffix}
                other = independent_forecast(replay_pkt, train, dose)
                assert other["moves"] == {letter: tuple(move) for letter, move in row["moves"].items()}
                assert other["coordinates"] == row["coordinates"]
                assert all(other[name] == run[name] for name in ("prefix", "reason"))
                prefix, length = run["prefix"], len(run["prefix"])
                assert prefix == path[-TAIL:][:length]
                scores[dose].append({"length": length, "reason": run["reason"], "shuffle_matches": prefix == control_path[-TAIL:][:length]})
        counts, branch_witnesses = counterkey_counts(moves, fixed, fixed_targets, events, forecasts, paths, quotes)
        witnesses += branch_witnesses
        cases[case_id] = {"start_line": answer["first"], "eligible_starts": answer["eligible_windows"], "runs": scores,
                          "counterkeys": counts, "witness_trajectories": branch_witnesses}

    totals = {}
    for dose in DOSES:
        rows = [case["runs"][dose] for case in cases.values()]
        branch_totals = {
            law: {axis: [sum(case["counterkeys"][dose][law][axis][i] for case in cases.values()) for i in range(3)]
                  for axis in AXES}
            for law in KINDS
        }
        totals[dose] = {
            "eight_A": sum(pair[0]["length"] >= 8 for pair in rows),
            "eight_B": sum(pair[1]["length"] >= 8 for pair in rows),
            "eight_both": sum(min(pair[0]["length"], pair[1]["length"]) >= 8 for pair in rows),
            "full_A": sum(pair[0]["length"] == TAIL for pair in rows),
            "full_B": sum(pair[1]["length"] == TAIL for pair in rows),
            "full_both": sum(pair[0]["length"] == pair[1]["length"] == TAIL for pair in rows),
            "shuffles_matching_A": sum(pair[0]["shuffle_matches"] for pair in rows),
            "shuffles_matching_B": sum(pair[1]["shuffle_matches"] for pair in rows),
            "shuffles_matching_both": sum(all(run["shuffle_matches"] for run in pair) for pair in rows),
            "counterkeys": branch_totals,
        }
    selected = totals[48]
    passes = {}
    for name, axis in (("replication", "A"), ("transfer", "either")):
        scores = [selected["counterkeys"][law][axis] for law in KINDS]
        coverage = selected["eight_A" if axis == "A" else "eight_both"]
        passes[name] = len(cases) == 64 and coverage >= 48 and all(active > 0 and 4 * hit >= 3 * active for _, active, hit in scores)
    receipt = {"script_sha256": digest(Path(__file__)), "seed": SEED, "packets_sha256": digest(public_file),
               "evaluator_sha256": digest(answers_file), "predictions_sha256": seal, "shortfalls": public["shortfalls"],
               "menu": {"train": TRAIN, "doses": DOSES, "run_length": TAIL, "counterkey_count_order": ["all", "active", "detected"]},
               "cases": cases, "totals": totals, "passes": passes, "plant_errors": 0, "counterkey_witness_pairs": witnesses,
               "accidental_affine_shuffle_maps": accidental_shuffles}
    write(RESULTS / "paired_runs.json", receipt)
    return {"cases": len(cases), "totals": totals, "passes": passes, "witness_pairs": witnesses}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("phase", choices=("generate", "predict", "grade"))
    parser.add_argument("--seal")
    args = parser.parse_args()
    if args.phase == "grade" and not args.seal:
        parser.error("grade needs the previously recorded predictions SHA-256")
    signal.alarm(300)
    start = perf_counter()
    if args.phase == "grade":
        summary = grade(args.seal)
    else:
        summary = {"generate": generate, "predict": predict}[args.phase]()
    print(json.dumps({**summary, "seconds": round(perf_counter() - start, 3)}))


if __name__ == "__main__":
    main()
