"""Compare uniform, greedy and probabilistic walks over fixed bigram tables."""

import argparse
import bisect
import itertools
import math
import random
import statistics
import time
from collections import Counter, defaultdict
from pathlib import Path

from banks import EulerSampler
from decoys import BOOK_NUMBERS, GENERATED, LENGTHS, RESULTS, TOLERANCE, LanguageModel, file_hash, write_json
from verify_main import PositionalModel, counts, load


CHECKPOINTS = (0, 64, 256, 1024, 4096, 16384, 32768)
ARMS = ("unconditional", "nondecreasing", "metropolis")


def canonical_trail(inventory, start, end):
    successors = defaultdict(list)
    for pair, amount in sorted(inventory.items(), reverse=True):
        successors[pair[0]].extend([pair[1]] * amount)
    stack, reverse = [start], []
    while stack:
        node = stack[-1]
        if successors[node]:
            stack.append(successors[node].pop())
        else:
            reverse.append(stack.pop())
    result = "".join(reversed(reverse))
    assert result[0] == start and result[-1] == end and counts(result, 2) == inventory
    return result


def proposed(text, i, j, k):
    return text[:i] + text[j:k] + text[i:j] + text[k:]


def tiny_controls():
    cases = defaultdict(list)
    for symbols, limit in (("AB", 9), ("ABC", 7)):
        for width in range(2, limit + 1):
            for vertices in itertools.product(symbols, repeat=width):
                body = "".join(vertices)
                cases[symbols, body[0], body[-1], tuple(sorted(counts(body, 2).items()))].append(body)
    nontrivial, disconnected, all_moves = 0, 0, 0
    for cases_of_type in cases.values():
        legal = set(cases_of_type)
        neighbourhoods = {}
        for body in cases_of_type:
            by_symbol = defaultdict(list)
            for i, char in enumerate(body):
                by_symbol[char].append(i)
            neighbours = Counter(proposed(body, i, j, k) for positions in by_symbol.values()
                                 for i, j, k in itertools.combinations(positions, 3))
            assert neighbours.keys() <= legal
            all_moves += sum(neighbours.values())
            neighbourhoods[body] = neighbours
        for body, neighbours in neighbourhoods.items():
            assert all(neighbourhoods[friend][body] == n for friend, n in neighbours.items())
        if len(legal) > 1:
            nontrivial += 1
            stack = [cases_of_type[0]]
            touched = set(stack)
            while stack:
                additions = neighbourhoods[stack.pop()].keys() - touched
                touched.update(additions)
                stack.extend(additions)
            disconnected += len(touched) < len(legal)
    return dict(classes=len(cases), nontrivial=nontrivial, disconnected=disconnected, proposals=all_moves)


def joining_score(parts, weights):
    result = 0.0
    tail = ""
    for part in parts:
        if part:
            if len(tail) == 2:
                result += weights[tail + part[0]]
            if len(part) >= 2:
                if tail:
                    result += weights[tail[-1] + part[:2]]
                tail = part[-2:]
            else:
                tail = tail[-1:] + part
    return result


def walk(initial, mode, rng, model, positional, weight, deadline):
    frequency = Counter(initial)
    letters = sorted(frequency)
    end = list(itertools.accumulate(math.comb(frequency[c], 3) for c in letters))
    current = best = initial
    score = best_score = model.score(initial)
    checkpoints = {0: dict(text=initial, score=score)}
    by_letter = {}
    audit_error = 0.0
    audit_checks = 0
    accepted = 0
    for t in range(1, CHECKPOINTS[-1] + 1):
        if t % 256 == 1 and time.monotonic() >= deadline:
            break
        pivot = letters[bisect.bisect_right(end, rng.randrange(end[-1]))]
        positions = by_letter.get(pivot)
        if positions is None:
            positions = [i for i, char in enumerate(current) if char == pivot]
            by_letter[pivot] = positions
        i, j, k = sorted(rng.sample(positions, 3))
        p, a, b, q = current[:i], current[i:j], current[j:k], current[k:]
        gain = joining_score((p, b, a, q), weight) - joining_score((p, a, b, q), weight)
        if t % 4093 == 0:
            candidate = p + b + a + q
            alternate = positional.score(candidate) - positional.score(current)
            audit_error = max(audit_error, abs(gain - alternate))
            audit_checks += 1
        if mode == "unconditional" or gain >= -TOLERANCE or (mode == "metropolis" and rng.random() < math.exp(gain)):
            current = p + b + a + q
            score += gain
            by_letter.clear()
            accepted += 1
            if score > best_score + TOLERANCE:
                best, best_score = current, score
        if t in CHECKPOINTS:
            score = model.score(current)
            best_score = model.score(best)
            checkpoints[t] = dict(text=best, score=best_score, accepted=accepted)
    assert audit_error < TOLERANCE
    return dict(checkpoints=checkpoints, increment_checks=audit_checks, max_increment_error=audit_error)


def path(lang):
    return GENERATED / f"pressure.{lang}.seal.json"


def run(lang):
    inputs = load(GENERATED / "maximize.input.json")["books"][lang]
    model = LanguageModel(inputs["train"], 3)
    positional = PositionalModel(inputs["train"], 3)
    alphabet = sorted({char for rune in inputs["train"] for char in rune})
    weights = {"".join(gram): model.log(gram) for gram in itertools.product(alphabet, repeat=3)}
    # Keep a log weight for any test-only alphabet entry as well.
    missing = {c for packet in inputs["packets"] for row in packet for pair in row["pairs"] for c in pair} - set(alphabet)
    for gram in itertools.product(sorted(set(alphabet) | missing), repeat=3):
        if any(c in missing for c in gram):
            weights["".join(gram)] = model.log(gram)
    number = BOOK_NUMBERS[lang]
    start_rng = random.Random(9200000 + number)
    arms = {mode: random.Random(9210000 + i * 10000 + number) for i, mode in enumerate(ARMS)}
    started = time.monotonic()
    deadline = started + 720
    packets = []
    for idx, packet in enumerate(inputs["packets"], 1):
        row = []
        for query in packet:
            if time.monotonic() >= deadline:
                break
            base = canonical_trail(query["pairs"], query["start"], query["end"])
            start = "".join(EulerSampler(base).draw(start_rng))
            row.append({arm: walk(start, arm, arms[arm], model, positional, weights, deadline) for arm in ARMS})
        packets.append(row)
        if idx % 2 == 0:
            print(f"{lang}: processed {idx}/16 score-pressure packets.", flush=True)
    write_json(path(lang), dict(
        packets=packets,
        input_sha256=file_hash(GENERATED / "maximize.input.json"),
        code_sha256=file_hash(Path(__file__)),
        elapsed_seconds=time.monotonic() - started,
    ))


def rank():
    checks = load(RESULTS / "pressure_move_replay.json")
    exact = load(RESULTS / "optimized.json")
    inputs = load(GENERATED / "maximize.input.json")
    answers = load(GENERATED / "maximize.evaluator.json")
    results = {}
    for lang in BOOK_NUMBERS:
        seed_data = load(path(lang))
        assert seed_data["input_sha256"] == file_hash(GENERATED / "maximize.input.json") == exact["hashes"]["input"]
        assert seed_data["code_sha256"] == file_hash(Path(__file__))
        reference = PositionalModel(inputs["books"][lang]["train"], 3)
        assert exact["hashes"]["evaluator"] == file_hash(GENERATED / "maximize.evaluator.json")
        comparisons = {arm: {k: [] for k in CHECKPOINTS} for arm in ARMS}
        checked = 0
        max_score_error = 0.0
        for packet, source, exact_bounds in zip(
            seed_data["packets"], answers[lang]["packets"], exact["books"][lang]["packets"]
        ):
            originals = source["original"]
            original_score = math.fsum(reference.score(body) for body in originals)
            rounded_best = math.fsum(body["upper"] / exact["integer_scale"] for body in exact_bounds["controls"])
            references = [counts(body, 2) for body in originals]
            for arm in ARMS:
                for t in CHECKPOINTS:
                    if len(packet) != len(LENGTHS) or not all(str(t) in body[arm]["checkpoints"] for body in packet):
                        continue
                    checkpoints = [body[arm]["checkpoints"][str(t)] for body in packet]
                    scores = []
                    changes = 0
                    for body, witness, bigrams in zip(originals, checkpoints, references):
                        candidate = witness["text"]
                        assert body[0] == candidate[0] and body[-1] == candidate[-1]
                        assert counts(candidate, 2) == bigrams and len(body) == len(candidate)
                        score = reference.score(candidate)
                        max_score_error = max(max_score_error, abs(score - witness["score"]))
                        scores.append(score)
                        changes += sum(a != b for a, b in zip(body, candidate))
                        checked += 1
                    value = math.fsum(scores)
                    comparisons[arm][t].append(dict(
                        score_nats=value,
                        original_margin=value - original_score,
                        gap_to_rounded_optimum=rounded_best - value,
                        changes=changes,
                        material_win=value - original_score > 1e-6 and 4 * changes >= sum(LENGTHS),
                    ))
        assert max_score_error < TOLERANCE
        summary = {
            arm: {t: dict(
                completed=len(rows),
                material_wins=sum(row["material_win"] for row in rows),
                median_gap=statistics.median(row["gap_to_rounded_optimum"] for row in rows) if rows else None,
                median_margin=statistics.median(row["original_margin"] for row in rows) if rows else None,
            ) for t, rows in arms.items()} for arm, arms in comparisons.items()
        }
        results[lang] = dict(
            elapsed_seconds=seed_data["elapsed_seconds"],
            seal_sha256=file_hash(path(lang)),
            absolute_score_checks=checked,
            largest_score_error_nats=max_score_error,
            increment_checks=sum(body[arm]["increment_checks"] for packet in seed_data["packets"]
                                 for body in packet for arm in ARMS),
            summary=summary,
            comparisons=comparisons,
        )
    write_json(RESULTS / "pressure.json", dict(books=results, tiny=checks))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("step", choices=("controls", "EN", "FI", "reveal"))
    args = parser.parse_args()
    if args.step == "controls":
        write_json(RESULTS / "pressure_move_replay.json", tiny_controls())
    elif args.step == "reveal":
        rank()
    else:
        run(args.step)


if __name__ == "__main__":
    main()
