"""Transfer donor-body naming to held-out bodies at three fixed widths."""

import argparse
from array import array
from collections import Counter
import itertools
import math
import subprocess
import time

from packets import ALPHABETS, BULK, RESULTS, bodies, dump, load, pin, read_book
from score import ARMS, Tetragrams, select, tables_for


OUT = BULK / "holdout"
WIDTHS = (16, 32, 64)
COHORTS = {
    "equal_count": (BULK, lambda packet: packet["menu"] == "ring"),
    "changed_count": (BULK / "activity", lambda packet: packet["menu"] == "changed"),
    "edited_stress": (BULK / "source", lambda packet: packet["case"].startswith("stress")
                      and packet["case"].endswith("-edited")),
}


def donor_layout(vectors, patient, width):
    crops = [vector[(patient + 1) % len(vector)][32:32 + width] for vector in vectors]
    unique = list(dict.fromkeys(crops))
    indices = {crop: i for i, crop in enumerate(unique)}
    return unique, [indices[crop] for crop in crops]


def grouped_scores(crop, mask, mappings, model):
    grams = Counter(crop[i:i + 4] for i in range(len(crop) - 3))
    keep = {gram for gram in grams if sum(site in mask for site in gram) <= 1}
    size = sum(grams[gram] for gram in keep)
    rows = []
    for mapping in mappings:
        weights = {gram: count * model.log(gram.translate(mapping)) for gram, count in grams.items()}
        full = math.fsum(weights.values()) / (len(crop) - 3)
        partial = math.fsum(weights[gram] for gram in keep) / size if size else None
        rows.append((partial, full))
    return rows


def score_donors():
    begun = time.monotonic()
    OUT.mkdir(exist_ok=False)
    models = {language: Tetragrams(read_book(language)[0], alphabet)
              for language, alphabet in ALPHABETS.items()}
    snapshots = {}
    cached = {}
    for name, (directory, accept) in COHORTS.items():
        source = directory / "primary.input.json"
        original_seal = load(directory / "primary.seal.json")
        assert original_seal["input"] == pin(source)
        payload = load(source)
        reports = []
        for packet in payload["packets"]:
            if not accept(packet):
                continue
            vectors = [list(bodies(bytes.fromhex(vector))) for vector in packet["vectors"]]
            _, mapping = tables_for(packet)
            mask = set(packet["mask_sites"])
            model = models[packet["language"]]
            reports_for_case = []
            for target in range(9):
                for width in WIDTHS:
                    crops, indices = donor_layout(vectors, target, width)
                    cube = []
                    for crop in crops:
                        key = (packet["language"], mapping[0], tuple(sorted(mask)), crop)
                        if key not in cached:
                            cached[key] = grouped_scores(crop, mask, mapping, model)
                        cube.append(cached[key])
                    reports_for_case.append(dict(
                        target=target, width=width, crop_indices=indices, crops=[crop.hex() for crop in crops],
                        scores=cube, picks=[select(cube, column)["winners"] for column in range(2)],
                        per_crop=[
                            [[pair[1] for pair in select([scores], column)["winners"]]
                             for column in range(2)] for scores in cube
                        ],
                    ))
            reports.append(dict(case=packet["case"], donor_folds=reports_for_case))
        snapshots[name] = dict(input=pin(source), reports=reports)
    destination = OUT / "seal.json"
    dump(destination, dict(cohorts=snapshots, elapsed_seconds=time.monotonic() - begun))
    print(pin(destination), flush=True)


def literal_reference(packet, fold, mappings):
    crops = fold["crops"]
    width = fold["width"]
    language = packet["language"]
    masked = set(packet["mask_sites"])
    header = [
        [len(ALPHABETS[language]), len(crops), len(mappings), 1], [width],
        [int(site in masked) for site in range(83)], *(mapping[:83] for mapping in mappings),
    ]
    text = "\n".join(" ".join(map(str, row)) for row in header) + "\n" + "\n".join(crops) + "\n"
    replay = subprocess.run(
        [BULK / "wide/wide-score", BULK / f"wide/{language}.weights.bin"], input=text.encode("ascii"),
        capture_output=True, check=True, cwd=OUT,
    )
    done, planned, _, _ = replay.stderr.split()
    assert int(done) == int(planned) == len(crops)
    actual = array("d")
    actual.frombytes(replay.stdout)
    assert len(actual) == len(crops) * len(mappings) * 3
    expected = (p for rows in fold["scores"] for pair in rows for p in pair)
    error = 0.0
    for i, placed in enumerate(actual):
        if i % 3 == 2:
            continue
        known = next(expected)
        if known is None:
            assert math.isnan(placed)
        else:
            error = max(error, abs(placed - known))
    assert error < 1e-10
    return 2 * len(crops) * len(mappings), error


def votes(permuted, target_rows, mappings, offsets):
    translated = {target_rows[vector].translate(mappings[naming]) for vector, naming in permuted}
    predictions = []
    for position in offsets:
        options = {row[position] for row in translated}
        possible = {mappings[naming][target_rows[vector][position]] for vector, naming in permuted}
        assert options == possible
        predictions.append(next(iter(options)) if len(options) == 1 else None)
    return predictions


def chart_control(confusions, hidden_names):
    ranges = []
    for permutation in itertools.permutations(hidden_names):
        if tuple(hidden_names) == permutation:
            continue
        rename = dict(zip(hidden_names, permutation))
        ranges.append(sum(n for (pred, true), n in confusions.items() if rename[pred] == true))
    assert len(ranges) == 119
    return min(ranges), max(ranges), sum(ranges) / len(ranges)


def transfer_grade(report, packet, answer, mappings):
    result = {}
    truth_slot = answer["orders"]["primary"][packet["menu"]].index(0)
    assert packet["vectors"][truth_slot] == answer["truth"]
    vectors = [list(bodies(bytes.fromhex(vector))) for vector in packet["vectors"]]
    arms_null = [Counter() for _ in ARMS]
    for width in WIDTHS:
        result[width] = {mode: {arm: Counter() for arm in ARMS} for mode in ("joint", "generating_vector")}
    for fold in report["donor_folds"]:
        target = fold["target"]
        width = fold["width"]
        names = answer["hidden"]
        truth_map = answer["ring"]["lambda_"]
        true_body = vectors[truth_slot][target]
        offsets = [i for i, site in enumerate(true_body) if truth_map[site] in names]
        actual = [truth_map[true_body[i]] for i in offsets]
        target_rows = [vector[target] for vector in vectors]
        crop_slots = fold["crop_indices"]
        assert donor_layout(vectors, target, width) == (list(map(bytes.fromhex, fold["crops"])), crop_slots)
        oracle_crop = crop_slots[truth_slot]
        for mode, selections in (
            ("joint", fold["picks"]),
            ("generating_vector", [[(oracle_crop, j) for j in selected]
                                   for selected in fold["per_crop"][oracle_crop]]),
        ):
            matched = all(selections)
            for column, arm in enumerate(ARMS):
                allowed = {tuple(pick) for pick in selections[column]}
                choices = [
                    (i, j) for i, crop in enumerate(crop_slots) if mode == "joint" or i == truth_slot
                    for c, j in allowed if c == crop
                ]
                predicted = votes(choices, target_rows, mappings, offsets)
                stats = result[width][mode][arm]
                correct = sum(truth == call for truth, call in zip(actual, predicted))
                stats.update(
                    cells=len(actual), correct=correct, called=sum(call is not None for call in predicted),
                    no_score=int(not choices), scored_both_cells=len(actual) if matched else 0,
                    scored_both_correct=correct if matched else 0,
                )
                if width == 32 and mode == "generating_vector":
                    arms_null[column].update((call, truth) for truth, call in zip(actual, predicted) if call is not None)
    return dict(case=packet["case"], widths=result,
                wrong_chart=dict(zip(ARMS, (chart_control(counter, answer["hidden"]) for counter in arms_null))))


def reveal(seal_hash):
    begun = time.monotonic()
    path = OUT / "seal.json"
    assert pin(path)["sha256"] == seal_hash
    sealed = load(path)
    compiled = load(BULK / "wide/seal.json")
    assert compiled["executable"] == pin(BULK / "wide/wide-score")
    assert all(artifact == pin(BULK.parents[1] / artifact["path"]) for artifact in compiled["tables"])
    results = {}
    checks = Counter()
    error = 0.0
    for name, (directory, accept) in COHORTS.items():
        cohort = sealed["cohorts"][name]
        source = directory / "primary.input.json"
        assert cohort["input"] == pin(source)
        payload = load(source)
        packets = [packet for packet in payload["packets"] if accept(packet)]
        reports = cohort["reports"]
        assert len(packets) == len(reports) == 8
        for packet, report in zip(packets, reports):
            assert packet["case"] == report["case"]
            _, mappings = tables_for(packet)
            for fold in report["donor_folds"]:
                compared, max_error = literal_reference(packet, fold, mappings)
                checks.update(folds=1, score_cells=compared)
                error = max(error, max_error)
        answers = directory / "evaluator.json"
        assert payload["evaluator_sha256"] == pin(answers)["sha256"]
        evaluator = {answer["case"]: answer for answer in load(answers)["cases"]}
        results[name] = [transfer_grade(report, packet, evaluator[packet["case"]], tables_for(packet)[1])
                         for packet, report in zip(packets, reports)]
    dump(RESULTS / "holdout.json", dict(
        cohorts=results, checks=checks, max_score_error=error, seal=seal_hash,
        scoring_seconds=sealed["elapsed_seconds"], replay_seconds=time.monotonic() - begun,
    ))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("step", choices=("score", "reveal"))
    parser.add_argument("seal_hash", nargs="?")
    args = parser.parse_args()
    if args.step == "reveal":
        if not args.seal_hash:
            parser.error("reveal requires the score seal digest")
        reveal(args.seal_hash)
    else:
        score_donors()
