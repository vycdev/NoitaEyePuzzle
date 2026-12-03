"""Replicate short-donor naming with a matched informative-window budget."""

import argparse
from bisect import bisect_right
from collections import Counter
import itertools
import math
import random
import time

from packets import (
    ALPHABETS, BOOK_NUMBERS, BULK, LENGTHS, RESULTS, WindowDraws, bodies, disclose, dump, encode_source,
    hidden_names, historical, load, pin, read_book,
)
from score import Tetragrams, tables_for
from template import copied_openings, edit_shared, source_helpers
from verify import EPSILON, LiteralScorer, names_for


OUT = BULK / "match"
WIDTH = 32
DRAWS = 16


def existing_intervals(language, runes):
    used = set()
    start = list(itertools.accumulate([0, *(len(rune) + 1 for rune in runes)]))
    for folder in (BULK, BULK / "source"):
        for case in load(folder / "evaluator.json")["cases"]:
            if case["language"] != language or "offsets" not in case:
                continue
            for entry in case["offsets"]:
                if isinstance(entry, int):
                    rune = bisect_right(start, entry) - 1
                    relative = entry - start[rune]
                    assert 0 <= relative <= len(runes[rune]) - 700
                    used.add((rune, relative, 700))
                else:
                    used.add(tuple(entry))
    return sorted(used)


def prepare():
    begun = time.monotonic()
    OUT.mkdir(exist_ok=False)
    encoder, source = historical(), source_helpers()
    packets, evaluator = [], []
    for language, number in BOOK_NUMBERS.items():
        alphabet = ALPHABETS[language]
        training, runes = read_book(language)
        hidden = hidden_names(training, alphabet)
        windows = WindowDraws(runes, occupied=existing_intervals(language, runes))
        window_rng = random.Random(14500000 + number)
        key_rng = random.Random(14510000 + number)
        edit_rng = random.Random(14520000 + number)
        for case in range(1, 9):
            independent, offsets = zip(*(windows.draw(width, window_rng) for width in LENGTHS))
            tail, offset = windows.draw(160, window_rng)
            heads = copied_openings(independent, alphabet, source["PREFIX"])
            edited = [(head + edit_shared(tail, alphabet, edit_rng))[:n] for head, n in zip(heads, LENGTHS)]
            assert source["pairs"](edited) == source["PREFIX"]
            key = encoder["single83"](key_rng, len(alphabet))
            ring = encoder["ring_key"](key)
            inverse = {name: site for site, name in enumerate(ring["lambda_"]) if name >= 0}
            sites = sorted(inverse.values())
            mask = [site for site in sites if ring["lambda_"][site] in hidden]
            for variant, texts in (("independent", independent), ("edited", edited)):
                label = f"{language}M{case}-{variant}"
                raw = encode_source(texts, alphabet, inverse)
                numbers = [[alphabet.index(c) for c in text] for text in texts]
                ciphertext = encoder["physical"](key, numbers)
                assert encoder["ring_legal"](ring)
                assert encoder["encrypt_ring"](ring, list(bodies(raw))) == ciphertext
                assert all(a != b for row in ciphertext for a, b in zip(row, row[1:]))
                packets.append(dict(
                    case=label, language=language, variant=variant, vector=raw.hex(), sites=sites,
                    mapping=disclose(ring, hidden), hidden_names=hidden, mask_sites=mask,
                ))
                evaluator.append(dict(
                    case=label, mapping=ring["lambda_"], vectors=[raw.hex()], offsets=[*offsets, offset],
                    ciphertext=ciphertext, ring=ring, sources=texts,
                ))
    dump(OUT / "evaluator.json", dict(cases=evaluator))
    dump(OUT / "input.json", dict(
        packets=packets, evaluator=pin(OUT / "evaluator.json"), elapsed=time.monotonic() - begun,
    ))


def scheduled_groups(counts, rng):
    single = [i for i, count in enumerate(counts) if count == 1]
    multi = [i for i, count in enumerate(counts) if count > 1]
    groups = dict(
        partial=[[i for i, n in enumerate(counts) if n <= 1]], full=[list(range(len(counts)))],
        single_all=[single], mixed=[], matched_single=[], matched_multi=[],
    )
    budget = min(len(single), len(multi))
    for _ in range(DRAWS):
        order = list(range(len(counts)))
        rng.shuffle(order)
        groups["mixed"].append([i for i in order if counts[i]][:len(single)])
        groups["matched_single"].append([i for i in order if counts[i] == 1][:budget])
        groups["matched_multi"].append([i for i in order if counts[i] > 1][:budget])
    return groups


def winners(weights, positions):
    if not positions:
        return []
    scores = [math.fsum(row[position] for position in positions) / len(positions) for row in weights]
    optimum = max(scores)
    return [i for i, value in enumerate(scores) if optimum - value <= EPSILON]


def score():
    begun = time.monotonic()
    inputs = load(OUT / "input.json")
    models = {language: Tetragrams(read_book(language)[0], alpha) for language, alpha in ALPHABETS.items()}
    rng = random.Random(14530144)
    scored = []
    for packet in inputs["packets"]:
        language = packet["language"]
        rows = list(bodies(bytes.fromhex(packet["vector"])))
        mask, mappings = tables_for(packet)
        model = models[language]
        folds = []
        for target in range(len(rows)):
            crop = rows[(target + 1) % len(rows)][32:32 + WIDTH]
            grams = [crop[i:i + 4] for i in range(len(crop) - 3)]
            counts = [sum(site in mask for site in gram) for gram in grams]
            groups = scheduled_groups(counts, rng)
            weights = [[model.log(gram.translate(mapping)) for gram in grams] for mapping in mappings]
            winners_by_arm = {arm: [winners(weights, group) for group in batches] for arm, batches in groups.items()}
            folds.append(dict(groups=groups, picks=winners_by_arm))
        scored.append(dict(case=packet["case"], folds=folds))
    path = OUT / "seal.json"
    dump(path, dict(choices=scored, input=pin(OUT / "input.json"), elapsed=time.monotonic() - begun))
    print(pin(path), flush=True)


def audit(packet, sealed, rng, model):
    hidden, tables = names_for(packet)
    rows = list(bodies(bytes.fromhex(packet["vector"])))
    widths = Counter()
    for body_index, fold in enumerate(sealed["folds"]):
        donor = rows[(body_index + 1) % len(rows)][32:32 + WIDTH]
        classification = [len(set(i for i, site in enumerate(donor[j:j + 4]) if site in hidden))
                          for j in range(len(donor) - 3)]
        raw_groups = fold["groups"]
        lone = {i for i, n in enumerate(classification) if n == 1}
        joint = {i for i, n in enumerate(classification) if n >= 2}
        paired = min(len(lone), len(joint))
        assert raw_groups["partial"] == [[i for i, n in enumerate(classification) if n < 2]]
        assert raw_groups["full"] == [list(range(len(classification)))]
        assert raw_groups["single_all"] == [sorted(lone)]
        for draw in range(DRAWS):
            ordered = list(range(len(classification)))
            rng.shuffle(ordered)
            rank = {offset: position for position, offset in enumerate(ordered)}
            assert raw_groups["mixed"][draw] == sorted(lone | joint, key=rank.get)[:len(lone)]
            assert raw_groups["matched_single"][draw] == sorted(lone, key=rank.get)[:paired]
            assert raw_groups["matched_multi"][draw] == sorted(joint, key=rank.get)[:paired]
        weight_columns = [
            [model.weight(named[i:i + 4]) for i in range(len(named) - 3)]
            for named in (donor.translate(table) for table in tables)
        ]
        for arm, batches in raw_groups.items():
            for draw, positions in enumerate(batches):
                by_name = [sum(column[i] for i in positions) for column in weight_columns]
                target = max(by_name)
                numerical_winners = [i for i, value in enumerate(by_name) if target - value <= EPSILON * len(positions)]
                assert fold["picks"][arm][draw] == (numerical_winners if positions else [])
                widths["assignment_scores"] += len(tables)
        widths.update(folds=1, single=len(lone), multi=len(joint), both=int(paired > 0), mixed=int(bool(lone)))
    return widths


def grade(packet, sealed, answer):
    rows = list(bodies(bytes.fromhex(packet["vector"])))
    hidden, mappings = tables_for(packet)
    hidden = set(hidden)
    correct = answer["mapping"]
    results = {}
    for row, fold in zip(rows, sealed["folds"]):
        expected = [site for site in row if site in hidden]
        for arm, selections in fold["picks"].items():
            summary = results.setdefault(arm, Counter())
            for places, positions in zip(selections, fold["groups"][arm]):
                if not positions and arm not in ("full", "partial", "single_all"):
                    continue
                if arm == "single_all" and not positions:
                    continue
                mapping_votes = {site: {mappings[j][site] for j in places} for site in hidden}
                score = sum(mapping_votes[site] == {correct[site]} for site in expected)
                calls = sum(len(mapping_votes[site]) == 1 for site in expected)
                refs = {row.translate(mappings[j]) for j in places}
                check = [
                    {mapped[i] for mapped in refs} for i, site in enumerate(row) if site in hidden
                ]
                assert [bool(cell == {correct[site]}) for site, cell in zip(expected, check)] == [
                    mapping_votes[site] == {correct[site]} for site in expected
                ]
                assert calls == sum(len(cell) == 1 for cell in check)
                summary.update(correct=score, cells=len(expected), called=calls, slices=1)
    return results


def reveal(seal_hash):
    begun = time.monotonic()
    path = OUT / "seal.json"
    assert pin(path)["sha256"] == seal_hash
    sealed = load(path)
    source = OUT / "input.json"
    assert sealed["input"] == pin(source)
    payload = load(source)
    boxes = list(zip(payload["packets"], sealed["choices"]))
    assert len(boxes) == len(payload["packets"]) == len(sealed["choices"]) == 32
    rng = random.Random(14530144)
    models = {language: LiteralScorer(language) for language in ALPHABETS}
    checks = Counter()
    for packet, report in boxes:
        assert packet["case"] == report["case"]
        checks.update(audit(packet, report, rng, models[packet["language"]]))
    answer_path = OUT / "evaluator.json"
    assert payload["evaluator"] == pin(answer_path)
    answers = {item["case"]: item for item in load(answer_path)["cases"]}
    results = [
        dict(case=packet["case"], variant=packet["variant"], language=packet["language"], offsets=answers[packet["case"]]["offsets"],
             evidence=grade(packet, report, answers[packet["case"]]))
        for packet, report in boxes
    ]
    dump(RESULTS / "match.json", dict(
        cases=results, checks=checks, seal=seal_hash, scoring_seconds=sealed["elapsed"],
        replay_seconds=time.monotonic() - begun,
    ))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("step", choices=("prepare", "score", "reveal"))
    parser.add_argument("hash", nargs="?")
    args = parser.parse_args()
    if args.step == "reveal":
        if not args.hash:
            parser.error("reveal requires the score seal digest")
        reveal(args.hash)
    else:
        {"prepare": prepare, "score": score}[args.step]()
