"""Reversal diagnostics on opening-matched directed Euler controls."""

import itertools
import json
import math
import random
import signal
from collections import Counter
from time import perf_counter

import direction
import trial

PREFIX = 25
NULLS = 999
SEED = 20261203122
MIN_PAIRS = 20
STRATA = ("same", "reciprocal")


def masks(layout):
    eligible = {pair for pair in itertools.product(trial.ALPHABET, repeat=2)
                if layout.same_row(*pair)}
    reciprocal = eligible.intersection({(b, a) for a, b in eligible})
    return {"same": eligible, "reciprocal": reciprocal}


def crop_pairs(packet, phase):
    first = PREFIX + (PREFIX - phase) % 2
    return [(body[i], body[i + 1])
            for body in packet for i in range(first, len(body) - 1, 2)]


def score_stats(pairs, mask, scores):
    selected = [pair for pair in pairs if pair in mask]
    counts = Counter(pairs)
    if len(selected) < MIN_PAIRS:
        return {key: {"n": len(selected), "advantage": None} for key in scores}
    out = {}
    for language, table in scores.items():
        direct = math.fsum(table[pair] for pair in selected) / len(selected)
        reverse = math.fsum(table[b, a] for a, b in selected) / len(selected)
        independently = math.fsum(
            n * (table[b, a] - table[a, b]) for (a, b), n in counts.items() if (a, b) in mask
        ) / len(selected)
        assert abs(independently - (reverse - direct)) < 1e-12
        out[language] = {"n": len(selected), "advantage": reverse - direct}
    return out


def menu(packet, layout_masks, scores):
    output = {}
    for phase in (0, 1):
        pairs = crop_pairs(packet, phase)
        for layout, strata in layout_masks.items():
            for stratum, mask in strata.items():
                for language, values in score_stats(pairs, mask, scores).items():
                    output[f"{layout}-p{phase}-{stratum}-{language}"] = values
    assert len(output) == 32
    return output


def menu_maximum(result):
    cells = [(cell["advantage"], name) for name, cell in result.items()
             if cell["advantage"] is not None]
    assert cells
    return max(cells)


def opening_draw(original, rng, seen):
    packet = []
    for body in original:
        moved = "".join(trial.w060_gate.euler_draw(body[PREFIX - 1:], rng))
        drawn = body[:PREFIX - 1] + moved
        assert drawn[:PREFIX] == body[:PREFIX] and drawn[-1] == body[-1]
        assert Counter(drawn) == Counter(body)
        assert Counter(zip(drawn, drawn[1:])) == Counter(zip(body, body[1:]))
        assert not trial.has_double(drawn)
        packet.append(drawn)
    assert tuple(packet) not in seen
    seen.add(tuple(packet))
    return packet


def population_diagnostic(layout_masks, scores):
    result = {}
    for layout, strata in layout_masks.items():
        for language, table in scores.items():
            selected = {(b, a) for a, b in strata["same"]}
            reciprocal = strata["reciprocal"]
            one_way = selected - reciprocal
            log_ratio = {pair: table[pair] - table[pair[::-1]] for pair in selected}
            weight = {pair: math.exp(value) for pair, value in table.items()}
            mass = [math.fsum(weight[pair] for pair in group) for group in (reciprocal, one_way)]
            contribution = [math.fsum(weight[pair] * log_ratio[pair] for pair in group)
                            for group in (reciprocal, one_way)]
            closed = math.fsum(
                (weight[a, b] - weight[b, a]) * log_ratio[a, b]
                for a, b in reciprocal if a < b
            )
            assert closed >= 0 and abs(closed - contribution[0]) < 1e-13
            result[f"{layout}-{language}"] = {
                "pair_counts": [len(reciprocal), len(one_way)], "mass": mass,
                "contribution": contribution, "reciprocal_unordered_sum": closed,
                "full_expectation": sum(contribution) / sum(mass),
            }
    return result


def planted_replay(books, scores, layouts, layout_masks):
    prior = json.loads((trial.RESULT / "direction.json").read_text(encoding="utf-8"))
    assert prior["script"] == trial.sha256(trial.HERE / "direction.py")
    result = {}
    for layout, phase, language in itertools.product(layouts, (0, 1), books):
        name = f"{layout.name}-p{phase}-{language}"
        result[name] = []
        heldout = books[language][1]
        for plant in prior["plants"][name]:
            known = [
                direction.forward_text("".join(trial.ALPHABET[rank] for rank in heldout[start:stop]),
                                       phase, layout)
                for start, stop in plant["windows"]
            ]
            assert all(body is not None for body in known)
            assert all(direction.packet_diagnostics(known, layout, trial_phase, scores)
                       == plant["diagnostics"][trial_phase] for trial_phase in (0, 1))
            entry = {}
            for stratum, mask in layout_masks[layout.name].items():
                values = [score_stats(crop_pairs(known, p), mask, scores)[language] for p in (0, 1)]
                true_phase = values[phase]["advantage"]
                other_phase = values[1 - phase]["advantage"]
                win = (true_phase is not None and other_phase is not None
                       and true_phase > max(0, other_phase))
                entry[stratum] = {"phases": values, "win": win}
            result[name].append(entry)
    return result


def main():
    signal.alarm(180)
    start = perf_counter()
    timestamp = trial.now()
    original = trial.load_eyes()[0]
    base = json.loads((trial.RESULT / "trial.json").read_text(encoding="utf-8"))
    assert base["pins"] == trial.pinned_inputs()
    assert base["eye_inputs"] == {str(path.relative_to(trial.ROOT)): trial.sha256(path)
                                  for path in (trial.MESSAGES, trial.TRIGRAMS)}
    books, scores = trial.get_books()
    layouts = trial.layouts()
    layout_masks = {layout.name: masks(layout) for layout in layouts}
    for shape in ("7x12", "12x7"):
        assert layout_masks[shape + "-KH"]["reciprocal"] == layout_masks[shape + "-HK"]["reciprocal"]
    known = planted_replay(books, scores, layouts, layout_masks)
    originals = menu(original, layout_masks, scores)
    eye_max, cell = menu_maximum(originals)
    rng = random.Random(SEED)
    seen = {tuple(original)}
    null_maxima = [
        menu_maximum(menu(opening_draw(original, rng, seen), layout_masks, scores))
        for _ in range(NULLS)
    ]
    assert len(seen) == NULLS + 1
    exceed = sum(value >= eye_max for value, _ in null_maxima)
    receipt = {
        "start": timestamp, "end": trial.now(), "wall_seconds": perf_counter() - start,
        "script": trial.sha256(trial.HERE / "opening_null.py"),
        "null_seed": SEED, "null_count": NULLS, "frozen_prefix": PREFIX,
        "population_diagnostic": population_diagnostic(layout_masks, scores),
        "plants": known, "eye": originals, "eye_max": eye_max, "eye_max_cell": cell,
        "null_maxima": null_maxima, "inclusive_tail": [1 + exceed, 1 + NULLS],
    }
    trial.write_json(trial.RESULT / "opening_null.json", receipt)
    signal.alarm(0)
    print("Eye maximum and conditional tail", eye_max, cell, receipt["inclusive_tail"])
    print("Cropped phase wins", {
        key: [sum(plant[stratum]["win"] for plant in plants) for stratum in STRATA]
        for key, plants in known.items()
    })
    print(f'Opening-matched follow-up completed in {receipt["wall_seconds"]:.3f}s')


if __name__ == "__main__":
    main()
