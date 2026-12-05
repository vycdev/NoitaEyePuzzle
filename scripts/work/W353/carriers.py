"""Generate paired stationary and switched tapes, score before grading."""

import argparse
import hashlib
import json
import random
import time
from collections import Counter
from functools import lru_cache

from screen import GENERATED, NAMES, RESULTS, brief, choose, read_inputs, score, starts_menu, write_json

WIDTH = 8
CASES = 24


def pack_count(starts, number):
    @lru_cache(maxsize=None)
    def count(index, left):
        if left == 0:
            return 1
        return sum(count(j + WIDTH + 1, left - 1) for j in starts if j >= index)
    return count(0, number), count


def sample_pack(starts, number, rng):
    total, ways = pack_count(tuple(starts), number)
    picked = []
    floor = 0
    for remaining in range(number, 0, -1):
        choice = rng.randrange(total)
        for start in starts:
            if start < floor:
                continue
            weight = ways(start + WIDTH + 1, remaining - 1)
            if choice < weight:
                picked.append(start)
                floor, total = start + WIDTH + 1, weight
                break
            choice -= weight
        else:
            raise AssertionError("weighted placement is missing")
    return picked


def plans(cuts, menus):
    result = []
    for focal, (boundaries, allowed) in enumerate(zip(cuts, menus)):
        main_options = [i for i, starts in enumerate(menus)
                        if i != focal and pack_count(tuple(starts), 6)[0]]
        for cut in boundaries:
            left = [i for i in allowed if i + WIDTH <= cut]
            right = [i for i in allowed if i > cut]
            if not pack_count(tuple(left), 3)[0] or not pack_count(tuple(right), 3)[0]:
                continue
            choices = []
            for main in main_options:
                for before, after in auxiliary_pairs(menus, focal, main):
                    choices.append((main, before, after))
            if choices:
                result.append((focal, cut, left, right, choices))
    return result


def auxiliary_pairs(menus, focal, main):
    usable = [i for i, starts in enumerate(menus)
              if i not in (focal, main) and pack_count(tuple(starts), 2)[0]]
    return [(a, b) for a in usable for b in usable if NAMES[a][0] != NAMES[b][0]]


def put(tape, start, word):
    assert all(x is None for x in tape[start:start + len(word)])
    tape[start:start + len(word)] = word


def fill(tape, rng, exclusions=None):
    exclusions = exclusions or {}
    for i, item in enumerate(tape):
        if item is not None:
            continue
        banned = set(exclusions.get(i, ()))
        if i:
            banned.add(tape[i - 1])
        if i + 1 < len(tape):
            banned.add(tape[i + 1])
        tape[i] = rng.choice([x for x in range(83) if x not in banned])
    assert all(x != y for x, y in zip(tape, tape[1:]))
    return tape


def windows(shared, rng):
    words = []
    patterns = set()
    for _ in range(6):
        alphabet = list(shared) + rng.sample([x for x in range(83) if x not in shared], 2)
        while True:
            prefix = rng.sample(alphabet, 4) + rng.sample(alphabet, 2)
            rng.shuffle(prefix)
            word = prefix + rng.sample(alphabet, 2)
            if any(x == y for x, y in zip(word, word[1:])):
                continue
            partition = tuple(word.index(x) for x in word)
            if partition in patterns:
                continue
            words.append(word)
            patterns.add(partition)
            break
    return words


def one_case(index, lengths, menus, plans):
    rng = random.Random(35324000 + index)
    focal, cut, left, right, options = rng.choice(plans)
    main, before, after = rng.choice(options)
    starts = sample_pack(left, 3, rng) + sample_pack(right, 3, rng)
    pin_plan = [(slot, main, pos) for slot, pos in enumerate(sample_pack(menus[main], 6, rng))]
    for donor, slots in ((before, (0, 2)), (after, (3, 5))):
        pin_plan.extend((slot, donor, pos)
                        for slot, pos in zip(slots, sample_pack(menus[donor], 2, rng)))
    shared = rng.sample(range(83), 2)
    words = windows(shared, rng)
    charts = [rng.sample(range(83), 83) for _ in NAMES]
    opening = fill([66] + [None] * 23, rng)
    latents = [[None] * length for length in lengths]
    for slot, pos in enumerate(starts):
        put(latents[focal], pos, words[slot])
    for slot, donor, pos in pin_plan:
        put(latents[donor], pos, words[slot])

    # The chart change leaves the focal histogram identical. Reserve a
    # non-switched glyph at the edge so the two chart regimes join cleanly.
    tape = latents[focal]
    counts = Counter(tape[cut:])
    poor = min(shared, key=lambda x: counts[x])
    need = max(counts[x] for x in shared) - counts[poor]
    free = [i for i in range(cut + 1, len(tape)) if tape[i] is None]
    rng.shuffle(free)
    for i in free:
        if not need:
            break
        if tape[i - 1] != poor and (i == len(tape) - 1 or tape[i + 1] != poor):
            tape[i] = poor
            need -= 1
    assert need == 0
    for p, chart in enumerate(charts):
        inverse = {x: j for j, x in enumerate(chart)}
        put(latents[p], 0, [inverse[x] for x in opening])
        fill(latents[p], rng, {i: shared for i in range(cut, lengths[p])} if p == focal else {})
    stationary = [[charts[p][x] for x in tape] for p, tape in enumerate(latents)]
    switched = [row[:] for row in stationary]
    u, v = [charts[focal][x] for x in shared]
    transposition = {u: v, v: u}
    switched[focal][cut:] = [transposition.get(x, x) for x in switched[focal][cut:]]
    assert Counter(switched[focal]) == Counter(stationary[focal])
    assert all(x != y for tape in switched for x, y in zip(tape, tape[1:]))
    truth = {"case": index, "focal": focal, "cut": cut, "starts": starts,
             "donor_plan": pin_plan, "charts": charts, "shared": shared,
             "output_swap": (u, v), "words": words}
    arms = [switched, stationary]
    switch_arm = rng.randrange(2)
    if switch_arm:
        arms.reverse()
    truth["switch_arm"] = switch_arm
    return arms, truth


def generate():
    begin = time.perf_counter()
    tapes, cuts, masks = read_inputs()
    lengths = list(map(len, tapes))
    menus = starts_menu(lengths, masks)[WIDTH]
    possible = plans(cuts, menus)
    packs, truth = zip(*(one_case(i, lengths, menus, possible) for i in range(CASES)))
    path = GENERATED / "carrier_inputs.json"
    digest = write_json(path, {"packets": packs, "cuts": cuts, "masks": [sorted(x) for x in masks]})
    answer = write_json(GENERATED / "carrier_truth.json", truth)
    write_json(RESULTS / "carrier_inputs.json",
               {"sha256": digest, "truth_commitment": answer,
                "feasible_panel_cuts": [[p, c] for p, c, *_ in possible],
                "plan_counts": [[p, c, len(options)] for p, c, _, _, options in possible],
                "seconds": time.perf_counter() - begin})


def score_sealed():
    begin = time.perf_counter()
    source = json.loads((GENERATED / "carrier_inputs.json").read_text())
    cuts = source["cuts"]
    masks = list(map(set, source["masks"]))
    scores = []
    for pair in source["packets"]:
        out = []
        for tapes in pair:
            starts = starts_menu(list(map(len, tapes)), masks)
            rows, counts, groups, evaluated = score(tapes, cuts, starts)
            item = brief(rows, groups, evaluated)
            selected = choose(evaluated)
            item.update(registry=rows, selected=selected, width_counts=counts)
            out.append(item)
        scores.append(out)
    path = GENERATED / "carrier_scored.json"
    digest = write_json(path, scores)
    write_json(RESULTS / "carrier_seal.json",
               {"sha256": digest, "bytes": path.stat().st_size,
                "seconds": time.perf_counter() - begin})


def grade():
    begin = time.perf_counter()
    sealed = (GENERATED / "carrier_scored.json").read_bytes()
    receipt = json.loads((RESULTS / "carrier_seal.json").read_text())
    assert hashlib.sha256(sealed).hexdigest() == receipt["sha256"]
    answer = (GENERATED / "carrier_truth.json").read_bytes()
    commitment = json.loads((RESULTS / "carrier_inputs.json").read_text())
    assert hashlib.sha256(answer).hexdigest() == commitment["truth_commitment"]
    cuts = json.loads((GENERATED / "carrier_inputs.json").read_text())["cuts"]
    scores = []
    for pair, truth in zip(json.loads(sealed), json.loads(answer)):
        positive, stationary = pair[truth["switch_arm"]], pair[1 - truth["switch_arm"]]
        selected = positive["selected"]
        focal, boundary = truth["focal"], truth["cut"]
        native = cuts[focal]
        accurate = bool(selected is not None and selected["panel"] == focal
                        and abs(native.index(selected["cut"]) - native.index(boundary)) <= 1)
        scores.append({"case": truth["case"], "truth": [focal, boundary],
                       "positive": {k: v for k, v in positive.items() if k != "registry"},
                       "stationary": {k: v for k, v in stationary.items() if k != "registry"},
                       "correct": accurate})
    true = sum(x["correct"] for x in scores)
    false = sum(bool(x["stationary"]["calls"]) for x in scores)
    write_json(RESULTS / "calibration.json",
               {"correct": true, "false": false, "cases": scores,
                "qualified": true >= 18 and false <= 2, "seconds": time.perf_counter() - begin})
    print(json.dumps({"correct": true, "false": false, "qualified": true >= 18 and false <= 2}))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("generate", "score", "grade"))
    args = parser.parse_args()
    {"generate": generate, "score": score_sealed, "grade": grade}[args.stage]()
