"""Run the frozen W275 palette and copy-transport follow-ups."""

import json
import random
import time
from collections import Counter

import copies
import palette
import torus
import trial


def physical_sequences():
    messages = json.loads(trial.JSON.read_bytes())["messages"]
    sequences = {}
    for name in trial.NAMES:
        rows = messages[name]["rows"]
        output = []
        for upper, lower in zip(rows[::2], rows[1::2]):
            for i in range(0, len(upper), 3):
                up = upper[i:i + 2] + [lower[i]]
                output.append(int("".join(map(str, up)), 5))
                if i + 2 < len(upper):
                    down = [lower[i + 2], lower[i + 1], upper[i + 2]]
                    output.append(int("".join(map(str, down)), 5))
        assert 3 * len(output) == sum(map(len, rows))
        sequences[name] = output
    return sequences


def common_label_packet(sequences, chart, seed):
    protected = {glyph for values in sequences.values() for glyph in values[1:1 + trial.PREFIX]}
    movable = sorted(set(chart) - protected)
    shuffled = list(movable)
    random.Random(seed).shuffle(shuffled)
    rename = dict(zip(movable, shuffled))
    rename.update((glyph, glyph) for glyph in protected)
    assert sorted(rename.values()) == chart
    packet = {name: [values[0]] + [rename[glyph] for glyph in values[1:]]
              for name, values in sequences.items()}
    for name in sequences:
        assert packet[name][:1 + trial.PREFIX] == sequences[name][:1 + trial.PREFIX]
        assert trial.no_double(packet[name][1:])
        assert Counter(packet[name][1:]) == Counter({rename[c]: count for c, count in Counter(sequences[name][1:]).items()})
    return packet, {"seed": seed, "number_movable": len(movable),
                    "moved": sum(a != b for a, b in rename.items()),
                    "permutation": [rename[glyph] for glyph in chart]}


def score_menu(packet, chart, passages, outputs):
    scores = {}
    for setting in torus.PRIMARY:
        label = setting.label
        score = copies.named_scores(outputs[label], passages)
        assert copies.exact_scores(packet, chart, setting, passages) == score
        scores[label] = score
    return scores


def max_match(scores):
    return max(score["match"] for score in scores.values())


def main():
    start = time.monotonic()
    passages = copies.windows()
    palette_controls = palette.qualification(trial.NAMES)
    copy_controls = copies.qualification(passages)
    print(f"Follow-up qualification passed in {time.monotonic() - start:.3f}s", flush=True)

    sequences, chart, geometry, pins = trial.read_inputs()
    independent_eye = physical_sequences()
    assert independent_eye == sequences
    receipt = json.loads((trial.RESULTS / "trial.json").read_bytes())
    assert receipt["input_sha256"] == pins
    path = trial.BULK / "outputs.json"
    main_output = path.read_bytes()
    assert trial.digest(main_output) == receipt["generated"][0]["sha256"]
    outputs = json.loads(main_output)
    eye_scores = score_menu(sequences, chart, passages, outputs["eye"])
    eye_top = max_match(eye_scores)
    histogram, relabeled, histogram_scores, relabeled_scores, label_draws = [], [], [], [], []
    master = random.Random(trial.MASTER_SEED)
    for info, output in zip(receipt["histogram_nulls"], outputs["histogram_nulls"]):
        seed = master.getrandbits(64)
        assert seed == info["seed"]
        packet, attempts = trial.histogram_packet(sequences, seed)
        assert attempts == info["attempts"]
        histogram.append(packet)
        histogram_scores.append(score_menu(packet, chart, passages, output))
    assert len(histogram) == trial.NULL_COUNT
    for draw in range(40, 79):
        packet, info = common_label_packet(sequences, chart, master.getrandbits(64))
        relabeled.append(packet)
        label_draws.append({"draw": draw, **info})
        _, output = trial.run_menu(packet, chart, trial.matched_physical(packet, geometry), torus.PRIMARY)
        relabeled_scores.append(score_menu(packet, chart, passages, output))

    hist_tail = (1 + sum(max_match(row) >= eye_top for row in histogram_scores)) / (1 + len(histogram_scores))
    label_tail = (1 + sum(max_match(row) >= eye_top for row in relabeled_scores)) / (1 + len(relabeled_scores))
    top_exact = any(row["match"] == eye_top and row["exact_windows"] for row in eye_scores.values())
    candidate = top_exact and hist_tail <= 0.05 and label_tail <= 0.05
    transport = {setting.label: copies.certify(sequences, independent_eye, setting, passages)
                 for setting in torus.PRIMARY}
    atlas_digest = trial.digest(copies.ATLAS.read_bytes())
    trial.save_json(trial.RESULTS / "copy_transport.json", {
        "atlas_sha256": atlas_digest, "qualification": copy_controls, "eye": eye_scores,
        "eye_menu_max": eye_top, "histogram_menu_max_tail": hist_tail,
        "common_label_menu_max_tail": label_tail, "conditional_signal": candidate,
        "histogram_scores": histogram_scores, "common_label_scores": relabeled_scores,
        "common_label_draws": label_draws, "independent_common_label_physical_replays": 39 * 8 * 9,
        "unknown_common_chart_certificates": transport,
    })
    trial.save_json(trial.RESULTS / "palette_bounds.json", palette.study(sequences, histogram, relabeled, palette_controls))
    print(f"Total follow-up runtime {time.monotonic() - start:.3f}s")


if __name__ == "__main__":
    main()
