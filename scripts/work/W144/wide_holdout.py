"""Transfer names on widened menus and certify the ideal-donor ambiguity."""

import argparse
from collections import Counter
import time

from holdout import donor_layout, grouped_scores, literal_reference, transfer_grade
from packets import ALPHABETS, BULK, RESULTS, bodies, dump, historical, load, pin, read_book
from score import Tetragrams, select, tables_for
from verify import names_for
from wide import load_catalogue


OUT = BULK / "wide_holdout"
WIDTH = 32


def cohort(case):
    if len(case) == 3:
        return "original"
    if case.startswith("stress") and case.endswith("-edited"):
        return "edited_stress"
    return None


def score():
    begun = time.monotonic()
    OUT.mkdir(exist_ok=False)
    path = BULK / "wide/input.json"
    models = {language: Tetragrams(read_book(language)[0], alpha) for language, alpha in ALPHABETS.items()}
    snapshots = []
    for packet in load(path)["packets"]:
        case = packet["case"]
        if not cohort(case):
            continue
        vectors = [list(bodies(bytes.fromhex(vector))) for vector in packet["vectors"]]
        _, mappings = tables_for(packet)
        mask = set(packet["mask_sites"])
        model = models[packet["language"]]
        memo = {}
        folds = []
        for target in range(9):
            crops, indices = donor_layout(vectors, target, WIDTH)
            for crop in crops:
                if crop not in memo:
                    memo[crop] = grouped_scores(crop, mask, mappings, model)
            cube = [memo[crop] for crop in crops]
            folds.append(dict(
                target=target, width=WIDTH, crop_indices=indices, crops=[c.hex() for c in crops],
                scores=cube, picks=[select(cube, column)["winners"] for column in range(2)],
                per_crop=[[[pick[1] for pick in select([scores], column)["winners"]]
                           for column in range(2)] for scores in cube],
            ))
        snapshots.append(dict(case=case, donor_folds=folds))
    destination = OUT / "seal.json"
    dump(destination, dict(input=pin(path), snapshots=snapshots, elapsed_seconds=time.monotonic() - begun))
    print(pin(destination), flush=True)


def conflicting_witness(packet, answer, index, mapping, donor, body, position, helpers):
    vector_id = packet["vectors"][index]
    original = answer["ring"]
    ring = dict(original, x=original["x"][:], y=original["y"][:])
    witness = None
    if vector_id != answer["truth"]:
        primary = load_catalogue(BULK / f'{packet["case"]}.catalogue.txt')
        candidate = next((row for row in primary if row["vector"] == vector_id), None)
        if candidate is None:
            other = load(BULK / f'activity/{packet["case"]}.catalogue.json')
            candidate, = (row for row in other["catalogues"][1]["rows"] if row["vector"] == vector_id)
        witness = candidate["witness"]
        site, first, second = witness
        ring["x"][site] = first
        ring["y"][site] = second
    assert helpers["ring_legal"](ring)
    tokens = bytes.fromhex(vector_id)
    named = tokens.translate(mapping)
    typed = {mapping[site]: site for site in packet["sites"]}
    assert len(typed) == len(packet["sites"]) and bytes(typed[name] for name in named) == tokens
    assert helpers["encrypt_ring"](ring, list(bodies(tokens))) == answer["ciphertext"]
    return dict(
        case=packet["case"], donor=donor, target=body, position=position,
        planted=answer["source"][body][position], alternative=chr(list(bodies(named))[body][position]),
        witness=witness, plaintext_distance=sum(a != b for a, b in zip(named, "".join(answer["source"]).encode("latin-1"))),
    )


def donor_oracle(packet, answer, examples, helpers):
    vectors = [list(bodies(bytes.fromhex(vector))) for vector in packet["vectors"]]
    unknown, mappings = names_for(packet)
    unknown = set(unknown)
    actual = ALPHABETS[packet["language"]].encode("latin-1")
    named = bytes(actual[i] if i >= 0 else 0 for i in answer["ring"]["lambda_"])
    true_naming, = (j for j, lookup in enumerate(mappings)
                    if all(lookup[site] == named[site] for site in packet["sites"]))
    truth = answer["orders"]["primary"]["wide"].index(0)
    assert packet["vectors"][truth] == answer["truth"]
    terms = {label: Counter() for label in ("donor_text", "donor_and_names")}
    example_group = cohort(packet["case"])
    for target in range(9):
        donor = (target + 1) % 9
        crop = vectors[truth][donor][32:64].translate(mappings[true_naming])
        target_truth = vectors[truth][target]
        hidden = [p for p, site in enumerate(target_truth) if site in unknown]
        matches = []
        for i, vector in enumerate(vectors):
            fragment = vector[donor][32:64]
            direct = [j for j, lookup in enumerate(mappings) if fragment.translate(lookup) == crop]
            constraints = set(zip(fragment, crop))
            forced = [j for j, lookup in enumerate(mappings) if all(lookup[site] == char for site, char in constraints)]
            assert direct == forced
            matches.extend((i, j) for j in forced)
        assert (truth, true_naming) in matches
        for label, survivors in (
            ("donor_text", matches), ("donor_and_names", [(i, j) for i, j in matches if j == true_naming]),
        ):
            expected = target_truth.translate(mappings[true_naming])
            candidate_targets = set(vectors[i][target].translate(mappings[j]) for i, j in survivors)
            assert expected in candidate_targets
            agreed = [p for p in hidden if all(text[p] == expected[p] for text in candidate_targets)]
            disputed = [p for p in hidden if p not in agreed]
            terms[label].update(
                cells=len(hidden), unanimous=len(agreed), disputed=len(disputed),
                folds=1, uniquely_named_target=int(len(candidate_targets) == 1), named_witnesses=len(survivors),
            )
            exemplar = (example_group, label)
            if disputed and exemplar not in examples:
                position = disputed[0]
                i, j = next((i, j) for i, j in survivors
                            if mappings[j][vectors[i][target][position]] != expected[position])
                examples[exemplar] = conflicting_witness(packet, answer, i, mappings[j], donor, target, position, helpers)
    return terms


def reveal(seal_hash):
    begun = time.monotonic()
    path = OUT / "seal.json"
    assert pin(path)["sha256"] == seal_hash
    report = load(path)
    source = BULK / "wide/input.json"
    assert report["input"] == pin(source)
    payload = load(source)
    packets = [packet for packet in payload["packets"] if cohort(packet["case"])]
    assert len(packets) == len(report["snapshots"]) == 16
    comparisons, largest = 0, 0.0
    for packet, summary in zip(packets, report["snapshots"]):
        assert packet["case"] == summary["case"]
        _, mappings = tables_for(packet)
        for fold in summary["donor_folds"]:
            count, error = literal_reference(packet, fold, mappings)
            comparisons += count
            largest = max(largest, error)
    path = BULK / "wide/evaluator.json"
    assert payload["evaluator"] == pin(path)
    answers = {answer["case"]: answer for answer in load(path)["cases"]}
    helpers = historical()
    cases, examples = [], {}
    for packet, summary in zip(packets, report["snapshots"]):
        case = packet["case"]
        answer = answers[case]
        grades = transfer_grade(summary, packet, answer, tables_for(packet)[1])
        certainty = donor_oracle(packet, answer, examples, helpers)
        cases.append(dict(id=case, cohort=cohort(case), transfer=grades["widths"][WIDTH], oracle=certainty))
    dump(RESULTS / "wide_holdout.json", dict(
        cases=cases, witness_examples=[dict(cohort=a, scope=b, **row) for (a, b), row in examples.items()],
        comparisons=comparisons, max_error=largest, seal=seal_hash, scoring_seconds=report["elapsed_seconds"],
        replay_seconds=time.monotonic() - begun,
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
        score()
