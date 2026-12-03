"""Reproduce the selections from literal named contexts and reveal their grades."""

import argparse
from collections import Counter
from functools import lru_cache
import hashlib
import itertools
import math
import random
import time

from packets import ALPHABETS, BULK, LENGTHS, RESULTS, bodies, dump, historical, load, pin, read_book


ARMS = ("partial", "full")
STAGES = ("primary", "wrong", "oracle")
EPSILON = 1e-10


class LiteralScorer:
    def __init__(self, language):
        self.alphabet = ALPHABETS[language]
        self.count4 = Counter()
        self.count3 = Counter()
        for rune in read_book(language)[0]:
            letters = rune.encode("latin-1")
            for i in range(len(letters) - 3):
                self.count4[letters[i:i + 4]] += 1
                self.count3[letters[i:i + 3]] += 1

    @lru_cache(maxsize=131072)
    def weight(self, gram):
        return math.log(self.count4[gram] + 1) - math.log(self.count3[gram[:-1]] + len(self.alphabet))

    def scores(self, vector, tables, hidden_sites):
        windows = [body for body in bodies(vector)]
        masks = [
            [i for i in range(len(body) - 3) if len([site for site in body[i:i + 4] if site in hidden_sites]) <= 1]
            for body in windows
        ]
        partial_size = sum(map(len, masks))
        total_size = sum(len(body) - 3 for body in windows)
        scores = []
        for table in tables:
            named = [body.translate(table) for body in windows]
            all_terms = [
                [self.weight(body[i:i + 4]) for i in range(len(body) - 3)] for body in named
            ]
            retained = math.fsum(terms[i] for terms, mask in zip(all_terms, masks) for i in mask)
            overall = math.fsum(term for terms in all_terms for term in terms)
            scores.append([retained / partial_size if partial_size else None, overall / total_size])
        return scores, [partial_size, total_size]


def names_for(packet):
    """Build literal translation for the same lexicographic bijection order."""
    alphabet = ALPHABETS[packet["language"]].encode("latin-1")
    hidden = sorted(set(packet["sites"]) - {i for i, value in enumerate(packet["mapping"]) if value >= 0})
    tables = []
    for assignments in itertools.permutations(packet["hidden_names"]):
        table = bytearray(256)
        base = dict(enumerate(packet["mapping"]))
        base.update(zip(hidden, assignments))
        for site in packet["sites"]:
            table[site] = alphabet[base[site]]
        tables.append(bytes(table))
    return hidden, tables


def audit_scores(packets, seal_rows, models, cache):
    checked, max_error = 0, 0.0
    for packet, sealed in zip(packets, seal_rows):
        assert (packet["case"], packet["menu"]) == (sealed["case"], sealed["menu"])
        hidden, tables = names_for(packet)
        assert not hidden or hidden == packet["mask_sites"]
        mask = tuple(packet["mask_sites"])
        seen = [[] for _ in ARMS]
        for i, (vector, scores, sizes) in enumerate(zip(packet["vectors"], sealed["scores"], sealed["sizes"])):
            model = models[packet["language"]]
            key = (packet["language"], vector, mask, tuple(tables))
            if key not in cache:
                cache[key] = model.scores(bytes.fromhex(vector), tables, set(mask))
            independent, actual_sizes = cache[key]
            assert actual_sizes == sizes and len(independent) == len(scores)
            for j, (actual, expected) in enumerate(zip(independent, scores)):
                for column, (measured, stored) in enumerate(zip(actual, expected)):
                    checked += 1
                    if measured is None:
                        assert stored is None
                        continue
                    max_error = max(max_error, abs(measured - stored))
                    seen[column].append((measured, [i, j]))
        for arm, stream in zip(ARMS, seen):
            ranking = sealed["picks"][arm]
            if not stream:
                assert ranking == dict(best=None, lead=None, winners=[])
                continue
            maxima = sorted(stream, key=lambda row: row[0], reverse=True)
            best, _ = maxima[0]
            winners = [tuple(place) for value, place in stream if best - value <= EPSILON]
            assert set(winners) == {tuple(place) for place in ranking["winners"]}
            assert abs(best - ranking["best"]) < EPSILON
            lead = best - maxima[1][0] if len(maxima) > 1 else None
            if lead is not None:
                assert abs(lead - ranking["lead"]) < 2 * EPSILON
    assert max_error < EPSILON
    return checked, max_error


def materialized_verify(evaluator, helpers):
    ring = evaluator["ring"]
    ciphertext = evaluator["ciphertext"]
    active = sum(first >= 0 for first in ring["x"])
    truth = bytes.fromhex(evaluator["truth"])
    alphabet = ALPHABETS[evaluator["language"]]
    assert all(
        "".join(alphabet[ring["lambda_"][site]] for site in body) == text
        for body, text in zip(bodies(truth), evaluator["source"])
    )
    previous = ""
    for row in [dict(vector=evaluator["truth"], witness=None), *evaluator["menu"]]:
        tokens = bytes.fromhex(row["vector"])
        changed_key = dict(ring, x=ring["x"][:], y=ring["y"][:])
        if row["witness"]:
            site, first, second = row["witness"]
            assert changed_key["x"][site] >= 0 and ring["bank"][site]
            assert (changed_key["x"][site], changed_key["y"][site]) != (first, second)
            changed_key["x"][site], changed_key["y"][site] = first, second
            assert row["vector"] > previous and tokens != truth
            previous = row["vector"]
        assert sum(first >= 0 for first in changed_key["x"]) == active
        assert helpers["ring_legal"](changed_key)
        assert all(ring["bank"][site] for site in tokens)
        assert helpers["encrypt_ring"](changed_key, list(bodies(tokens))) == ciphertext


def ranking_grade(packet, result, answers, stage, positions, true_table):
    hidden, tables = names_for(packet)
    vectors = list(map(bytes.fromhex, packet["vectors"]))
    true_names = bytes("".join(answers["source"]), "latin-1")
    display_order = answers["orders"][stage][packet["menu"]]
    correct_slots = [i for i, position in enumerate(display_order) if position == 0]
    truth_slot = correct_slots[0] if stage != "wrong" else None
    representative = {}
    grades = {}
    for column, arm in enumerate(ARMS):
        choice = result["picks"][arm]
        selected = choice["winners"]
        named = {vectors[i].translate(tables[j]) for i, j in selected}
        called, correct = 0, 0
        for i in positions:
            cell = {text[i] for text in named}
            if len(cell) == 1:
                called += 1
                correct += true_names[i] in cell
        mapping_correct, mapping_called = 0, 0
        for site in hidden:
            options = {tables[j][site] for _, j in selected}
            if len(options) == 1:
                mapping_called += 1
                mapping_correct += true_table[site] in options
        grade = dict(
            correct=correct, called=called, withheld=len(positions),
            map_correct=mapping_correct, map_called=mapping_called, map_total=len(hidden),
            unique_exact=named == {true_names} and len(set(vectors)) > 1,
            exact_vector=bool(selected) and {vectors[i].hex() for i, _ in selected} == {answers["truth"]},
            named_winners=len(named), tied_assignments=len(selected), lead=choice["lead"],
            best=choice["best"], candidates=len(vectors),
        )
        if truth_slot is not None:
            names_slot, = (i for i, table in enumerate(tables)
                           if all(table[site] == true_table[site] for site in packet["sites"]))
            value = result["scores"][truth_slot][names_slot][column]
            rank = None if value is None else 1 + sum(
                row[column] > value + EPSILON
                for scores in result["scores"] for row in scores if row[column] is not None
            )
            grade.update(generating_score=value, generating_rank=rank)
        if selected:
            i, j = min(selected)
            reference = vectors[i].translate(tables[j])
            grade["representative_altered_cells"] = sum(x != y for x, y in zip(true_names, reference))
            representative[arm] = [body.decode("latin-1") for body in bodies(reference)]
            grade["representative_diff"] = [
                [i, chr(x), chr(y)] for i, (x, y) in enumerate(zip(true_names, reference)) if x != y
            ]
        grades[arm] = grade
    return grades, representative


def verify_control(packet, answer, true_table):
    gold = [text.encode("latin-1") for text in answer["source"]]
    target = [Counter(zip(body, body[1:])) for body in gold]
    sizes = Counter()
    for candidate in packet["vectors"]:
        actual = list(bodies(bytes.fromhex(candidate).translate(true_table)))
        for left, right, bigrams in zip(gold, actual, target):
            assert (len(left), left[0], left[-1]) == (len(right), right[0], right[-1])
            assert Counter(zip(right, right[1:])) == bigrams
            assert Counter(left) == Counter(right)
        sizes[sum(x != y for lbody, rbody in zip(gold, actual) for x, y in zip(lbody, rbody))] += 1
    return dict(
        distinct=len(set(packet["vectors"])),
        unchanged_attempts=sum(attempt is None for attempts in answer["attempts"] for attempt in attempts),
        distances=dict(sorted(sizes.items())),
    )


def reveal(seal_hashes):
    started = time.monotonic()
    stage_payloads = {}
    checks = {}
    models = {language: LiteralScorer(language) for language in ALPHABETS}
    cache = {}
    for stage, expected_hash in zip(STAGES, seal_hashes):
        path = BULK / f"{stage}.seal.json"
        assert pin(path)["sha256"] == expected_hash
        seal = load(path)
        source = BULK / f"{stage}.input.json"
        assert seal["input"] == pin(source)
        payload = load(source)
        packets, rows = payload["packets"], seal["results"]
        assert len(packets) == len(rows)
        count, largest = audit_scores(packets, rows, models, cache)
        checks[stage] = dict(comparisons=count, max_error=largest, scoring_seconds=seal["elapsed_seconds"])
        stage_payloads[stage] = (payload, list(zip(packets, rows)))
    answer_path = BULK / "evaluator.json"
    evaluator = load(answer_path)
    side_seed = bytes.fromhex(evaluator["side_seed"])
    for input_json, _ in stage_payloads.values():
        assert input_json["evaluator_sha256"] == pin(answer_path)["sha256"]
        assert input_json["side_commitment"] == hashlib.sha256(side_seed).hexdigest()

    rng = random.Random(int.from_bytes(side_seed, "big"))
    helpers = historical()
    results = []
    readings = []
    characters = 0
    for answer in evaluator["cases"]:
        case = answer["case"]
        row = dict(id=case, construction=answer["construction"], offsets=answer["offsets"])
        materialized_verify(answer, helpers)
        characters += sum(LENGTHS) * (1 + len(answer["menu"]))
        true_table = bytearray(256)
        alphabet = ALPHABETS[answer["language"]]
        for site, name in enumerate(answer["ring"]["lambda_"]):
            if name >= 0:
                true_table[site] = ord(alphabet[name])
        positions = [i for i, site in enumerate(bytes.fromhex(answer["truth"]))
                     if answer["ring"]["lambda_"][site] in answer["hidden"]]
        row["hidden_names"] = [alphabet[name] for name in answer["hidden"]]
        row["active"] = sum(first >= 0 for first in answer["ring"]["x"])
        row["menu_distances"] = [
            sum(a != b for a, b in zip(bytes.fromhex(answer["truth"]), bytes.fromhex(candidate["vector"])))
            for candidate in answer["menu"]
        ]
        for stage, (_, pairs) in stage_payloads.items():
            row[stage] = {}
            for packet, scored in pairs:
                if packet["case"] != case:
                    continue
                menu = packet["menu"]
                order = list(range(len(packet["vectors"])))
                rng.shuffle(order)
                assert order == answer["orders"][stage][menu]
                if menu == "ring":
                    vectors = [answer["truth"], *(item["vector"] for item in answer["menu"])]
                    assert [vectors[i] for i in order] == packet["vectors"]
                if menu.startswith("wrong"):
                    start = 8 * (int(menu[-1]) - 1)
                    vectors = [item["vector"] for item in answer["menu"][start:start + 8]]
                    assert [vectors[i] for i in order] == packet["vectors"]
                if menu == "bigram":
                    assert packet["vectors"][order.index(0)] == answer["truth"]
                grades, named = ranking_grade(packet, scored, answer, stage, positions, true_table)
                row[stage][menu] = grades
                if stage == "primary" and menu == "bigram":
                    row["bigram_control"] = verify_control(packet, answer, true_table)
                if stage == "wrong":
                    for arm, grade in grades.items():
                        inclusive = row["primary"]["ring"][arm]["lead"]
                        lead = grade["lead"]
                        grade["meets_inclusive_lead"] = (
                            None if len(vectors) < 2 or lead is None or inclusive is None
                            else lead >= inclusive - EPSILON
                        )
                if named and (stage == "wrong" or (stage == "primary" and menu == "bigram")):
                    readings.append(dict(case=case, menu=menu, representatives=named))
        results.append(row)

    scored = [row for row in results if "ring" in row["primary"]]
    totals = {
        arm: dict(
            correct=sum(row["primary"]["ring"][arm]["correct"] for row in scored),
            cells=sum(row["primary"]["ring"][arm]["withheld"] for row in scored),
            exact=sum(row["primary"]["ring"][arm]["unique_exact"] for row in scored),
        ) for arm in ARMS
    }
    gain = (totals["full"]["correct"] - totals["partial"]["correct"]) / max(1, totals["full"]["cells"])
    qualified = len(scored) == 8 and gain >= .10 and totals["full"]["exact"] >= 6
    dump(BULK / "readings.json", readings)
    dump(RESULTS / "main.json", dict(
        cases=results, totals=totals, gain=gain, qualified=qualified, checks=checks,
        materialized_replayed_characters=characters, elapsed_seconds=time.monotonic() - started,
        seal_hashes=dict(zip(STAGES, seal_hashes)), prepare=load(BULK / "prepare.json"),
    ))
    print(totals, "gain", gain, "qualified", qualified, flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("seal_hashes", metavar="SHA256", nargs=3)
    reveal(parser.parse_args().seal_hashes)
