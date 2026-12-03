"""W118 supplied-chart phase calibration and directed-neighbor controls."""

import itertools
import json
import random
import signal
from collections import Counter
from time import perf_counter

import oracle
import trial

PLANT_SEED = 20261203119
EULER_SEED = 20261203120
BLOCK_SEED = 20261203121
BLOCK_CASES = {("7x12-KH", 0, "EN"), ("12x7-KH", 1, "FI")}


def forward_text(source, phase, layout):
    ciphertext = trial.apply(source, phase, layout.encode_pair)
    if None in ciphertext or trial.has_double(ciphertext):
        return None
    assert ciphertext == oracle.apply(source, layout.forward, phase)
    assert oracle.apply(ciphertext, layout.inverse, phase) == list(source)
    return "".join(ciphertext)


def draw_known(heldout, layout, phase, rng):
    offsets = [len(heldout) * k // 19 for k in range(1, 19)]
    exclude = [(start, start + trial.LENGTHS[i % 9]) for i, start in enumerate(offsets)]
    packet, used, tries = [], [], []
    for length in trial.LENGTHS:
        for attempt in range(1, 4097):
            start = rng.randrange(len(heldout) - length + 1)
            end = start + length
            if any(start < high and end > low for low, high in itertools.chain(exclude, used)):
                continue
            source = "".join(trial.ALPHABET[rank] for rank in heldout[start:end])
            ciphertext = forward_text(source, phase, layout)
            if ciphertext is not None:
                used.append((start, end))
                packet.append(ciphertext)
                tries.append(attempt)
                break
        else:
            raise RuntimeError(f"No-repeat plant capped at {layout.name} phase {phase}")
    return packet, used, tries


def packet_diagnostics(packet, layout, phase, scores):
    pairs = list(itertools.chain.from_iterable(trial.paired_text(body, phase) for body in packet))
    result = trial.diagnostics(pairs, layout, scores)
    # Recompute the signed score from unique pair counts and a rectangle-only mask.
    classes = Counter(pairs)
    same = {
        pair: n for pair, n in classes.items()
        if any(pair[0] in right and pair[1] in left
               for left, right in zip(layout.oracle_left, layout.oracle_right))
    }
    assert sum(same.values()) == result["same"]
    for language, table in scores.items():
        if same:
            value = sum(n * (table[b, a] - table[a, b]) for (a, b), n in same.items())
            assert abs(result["same_scores"][language][2] - value / result["same"]) < 1e-12
    return result


def block_control(packet, layout, phase, scores, rng):
    output = []
    moved = []
    tries = []
    for body in packet:
        original = trial.paired_text(body, phase)
        end = phase + 2 * len(original)
        for attempt in range(1, 4097):
            shuffled = list(original)
            rng.shuffle(shuffled)
            changed = sum(first != second for first, second in zip(original, shuffled))
            candidate = body[:phase] + "".join(a + b for a, b in shuffled) + body[end:]
            if 4 * changed >= 3 * len(original) and not trial.has_double(candidate):
                break
        else:
            raise RuntimeError("Pair-preserving control capped")
        assert Counter(trial.paired_text(candidate, phase)) == Counter(original)
        plain = oracle.apply(candidate, layout.inverse, phase)
        assert None not in plain and oracle.apply(plain, layout.forward, phase) == list(candidate)
        assert plain == trial.apply(candidate, phase, layout.decode_pair)
        output.append(trial.render(plain))
        moved.append(changed)
        tries.append(attempt)
    assert packet_diagnostics(packet, layout, phase, scores) == packet_diagnostics(
        ["".join(oracle.apply(body, layout.forward, phase)) for body in output],
        layout, phase, scores,
    )
    return output, moved, tries


def draw_euler(eye, rng, seen):
    packet = []
    for body in eye:
        generated = "".join(trial.w060_gate.euler_draw(body, rng))
        assert generated[0] == body[0] and generated[-1] == body[-1]
        assert len(generated) == len(body) and not trial.has_double(generated)
        assert Counter(generated) == Counter(body)
        assert Counter(zip(generated, generated[1:])) == Counter(zip(body, body[1:]))
        packet.append(generated)
    assert tuple(packet) not in seen
    seen.add(tuple(packet))
    return packet


def max_advantage(settings):
    return max(views[2] for setting in settings
               for views in setting["diagnostics"]["same_scores"].values())


def min_sentinel(settings):
    return min(sum(len(body["sentinel_stops"]) for body in setting["bodies"]) for setting in settings)


def main():
    signal.alarm(120)
    start = perf_counter()
    timestamp = trial.now()
    base = json.loads((trial.RESULT / "trial.json").read_text(encoding="utf-8"))
    assert base["pins"] == trial.pinned_inputs()
    books, scores = trial.get_books()
    layouts = trial.layouts()
    plant_rng = random.Random(PLANT_SEED)
    block_rng = random.Random(BLOCK_SEED)
    plants = {}
    block_outputs = {}
    block_receipts = {}
    for layout, phase, language in itertools.product(layouts, (0, 1), books):
        name = f"{layout.name}-p{phase}-{language}"
        plants[name] = []
        for replicate in range(8):
            known, windows, attempts = draw_known(books[language][1], layout, phase, plant_rng)
            diags = [packet_diagnostics(known, layout, ix, scores) for ix in (0, 1)]
            same = [d["same_scores"].get(language) for d in diags]
            true_score, other_score = same[phase], same[1 - phase]
            win = bool(true_score and other_score and true_score[2] > max(0, other_score[2]))
            plants[name].append({
                "windows": windows, "attempts": attempts, "diagnostics": diags, "win": win,
            })
            if replicate == 0 and (layout.name, phase, language) in BLOCK_CASES:
                output, moved, tries = block_control(known, layout, phase, scores, block_rng)
                block_outputs[name] = output
                block_receipts[name] = {"moved": moved, "attempts": tries}
    assert len(plants) == 16 and len(block_outputs) == 2
    eye = trial.load_eyes()[0]
    verified = {str(path.relative_to(trial.ROOT)): trial.sha256(path)
                for path in (trial.MESSAGES, trial.TRIGRAMS)}
    assert base["eye_inputs"] == verified
    seen = {tuple(eye)}
    euler_rng = random.Random(EULER_SEED)
    null_settings = {}
    null_outputs = {}
    for n in range(1, 13):
        packet = draw_euler(eye, euler_rng, seen)
        settings = []
        for layout, phase in itertools.product(layouts, (0, 1)):
            result, output = trial.evaluate(packet, layout, phase, scores)
            settings.append(result)
            if result["legal_bodies"] == len(trial.NAMES):
                null_outputs.setdefault(n, {})[f"{layout.name}-p{phase}"] = output
        null_settings[n] = settings
    trial.write_json(trial.BULK / "block_control_projections.json", block_outputs)
    trial.write_json(trial.BULK / "euler_admitted_nulls.json", null_outputs)
    base_settings = base["packets"]["Eye"]["settings"]
    matched_settings = {name: data["settings"] for name, data in base["packets"].items() if name != "Eye"}
    eye_max, eye_min = max_advantage(base_settings), min_sentinel(base_settings)
    comparisons = {}
    for family, settings in (("shuffle", matched_settings), ("euler", null_settings)):
        comparison = {key: [max_advantage(setting), min_sentinel(setting)]
                      for key, setting in settings.items()}
        comparisons[family] = {
            "controls": comparison,
            "reversal_at_or_above_eye": sum(value[0] >= eye_max for value in comparison.values()),
            "sentinel_at_or_below_eye": sum(value[1] <= eye_min for value in comparison.values()),
            "fully_legal": sum(s["legal_bodies"] == len(trial.NAMES)
                              for packet in settings.values() for s in packet),
        }
    compact_euler = [
        {"packet": n, "settings": [
            {"layout": item["layout"], "phase": item["phase"], "legal_bodies": item["legal_bodies"],
             "failures": [len(body["sentinel_stops"]) for body in item["bodies"]],
             "diagnostics": item["diagnostics"]}
            for item in settings]}
        for n, settings in null_settings.items()
    ]
    receipt = {
        "start": timestamp, "end": trial.now(), "wall_seconds": perf_counter() - start,
        "seeds": [PLANT_SEED, EULER_SEED, BLOCK_SEED],
        "plants": plants, "block_controls": block_receipts, "euler": compact_euler,
        "eye_reversal_max": eye_max, "eye_min_sentinel": eye_min, "comparisons": comparisons,
        "eye_inputs": verified, "script": trial.sha256(trial.HERE / "direction.py"),
        "projections": {str(path.relative_to(trial.ROOT)): trial.sha256(path) for path in (
            trial.BULK / "block_control_projections.json", trial.BULK / "euler_admitted_nulls.json")},
    }
    trial.write_json(trial.RESULT / "direction.json", receipt)
    signal.alarm(0)
    print("Phase wins", {name: sum(item["win"] for item in items) for name, items in plants.items()})
    print("Eye reversal maximum", eye_max, "minimum sentinel stops", eye_min)
    print("Reversal/exceedance and sentinel/inclusive counts by null", {
        family: (row["reversal_at_or_above_eye"], row["sentinel_at_or_below_eye"], row["fully_legal"])
        for family, row in comparisons.items()
    })
    print(f'Direction follow-up completed in {receipt["wall_seconds"]:.3f}s')


if __name__ == "__main__":
    main()
