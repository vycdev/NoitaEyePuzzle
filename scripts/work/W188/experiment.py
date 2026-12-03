"""Prepare, stage and seal W188's public-text synthetic experiment."""

import argparse
from bisect import bisect_right
from collections import Counter
import itertools
import math
import os
from pathlib import Path
import random
import subprocess
import sys
import time

from models import EPSILON, Model, record_scores, select

ROOT = Path(__file__).resolve().parents[3]
HERE = Path(__file__).resolve().parent
BULK = ROOT / "generated/work_W188"
RESULTS = ROOT / "results/work/W188"
sys.path.insert(0, str(ROOT / "scripts/work/W144"))
from packets import ALPHABETS, BOOK_NUMBERS, LENGTHS, WindowDraws, bodies, dump, encode_source, historical, load, pin
from decoys import book_runes, table
from banks import EulerSampler
from word_order import reorder

ARMS = ("legal", "word", "euler")
PROPOSALS = 128
CASES = 24
WIDTH = sum(LENGTHS)
DENOMINATOR = WIDTH - 2 * len(LENGTHS)
FIBRE = ROOT / "scripts/work/W144/fibre.cpp"


def stamp():
    return subprocess.check_output(["date", "-u", "+%Y-%m-%dT%H:%M:%SZ"], text=True).strip()


def normalize(rune, alpha):
    return " ".join("".join(c if c in alpha else " " for c in rune).split())


def read_runes(language):
    runes, digest = book_runes(language)
    return [normalize(rune, ALPHABETS[language]) for rune in runes], digest


def seed(language, stage):
    return 18800000 + 10000 * stage + BOOK_NUMBERS[language]


def sample_packet(draws, rng, rune_offset):
    examples = [draws.draw(width, rng) for width in LENGTHS]
    return [text for text, _ in examples], [[rune + rune_offset, offset, width]
                                          for _, (rune, offset, width) in examples]


def calibrate():
    started = time.monotonic()
    plans = []
    for language, alpha in ALPHABETS.items():
        runes, digest = read_runes(language)
        model = Model(runes[:20], alpha)
        rng = random.Random(seed(language, 0))
        draws = WindowDraws(runes[20:25])
        records = []
        for _ in range(CASES):
            packet, offsets = sample_packet(draws, rng, 21)
            means = [score / DENOMINATOR for score in record_scores(model, packet)["scores"]]
            records.append({"offsets": offsets, "means": means})
        thresholds = [sorted(column, reverse=True)[17] for column in zip(*(row["means"] for row in records))]
        plans.append(dict(language=language, book_sha256=digest, threshold=thresholds, samples=records))
    receipt = {"utc": stamp(), "wall_seconds": time.monotonic() - started, "editions": plans}
    dump(BULK / "calibration.json", receipt)
    print({plan["language"]: plan["threshold"] for plan in plans})


def freeze():
    # W144's helpers and W089's sampler/parser are imported without running their entry points.
    inputs = [
        ROOT / "notes/work/WORK_W188.md", HERE / "native_tail.cpp", HERE / "experiment.py",
        HERE / "models.py", HERE / "verify.py", FIBRE,
        ROOT / "scripts/work/W144/packets.py", ROOT / "scripts/work/W089/paired.py",
        ROOT / "scripts/work/W089/decoys.py", ROOT / "scripts/work/W089/banks.py",
        ROOT / "scripts/work/W089/word_order.py", ROOT / "scripts/work/W089/close_swaps.py",
        ROOT / "scripts/work/W089/verify_main.py", ROOT / "scripts/work/W028/hidden_cuts.py",
        ROOT / "scripts/lag4_isomorph_precision.py",
        ROOT / "scripts/near_class_recovery_gate_20261025.py",
        ROOT / "scripts/near_class_cycle_view_20261026.py",
        ROOT / "scripts/lag83_and_progressive_form_20261027.py",
        ROOT / "scripts/ring_coverage_solver_20261027.py",
        ROOT / "data/reference_texts/kalevala_manifest.json",
        ROOT / "data/reference_texts/kalevala_english_pg5186.txt",
        ROOT / "data/reference_texts/kalevala_finnish_pg7000.txt",
    ]
    dump(BULK / "freeze.json", {"utc": stamp(), "inputs": [pin(path) for path in inputs]})


def compile_native():
    prefix, end = FIBRE.read_text(encoding="utf-8").split("\nint main() {", 1)
    assert end
    source = BULK / "ring.cpp"
    with source.open("x", encoding="utf-8") as handle:
        handle.write(prefix + "\n" + (HERE / "native_tail.cpp").read_text(encoding="utf-8"))
    binary = BULK / "ring"
    subprocess.run(["clang++", "-std=c++17", "-O3", "-Wall", "-Wextra", "-pedantic", str(source), "-o", str(binary)],
                   cwd=BULK, env=dict(os.environ, TMPDIR=str(BULK / "tmp")), check=True, timeout=60)
    return binary


def native_packet(ring, ciphertext):
    actions = itertools.chain.from_iterable(zip(ring["x"], ring["y"]))
    rows = [(len(LENGTHS),), LENGTHS, ring["phi"], ring["bank"], actions, *ciphertext]
    return "".join(" ".join(map(str, row)) + "\n" for row in rows)


def native(binary, mode, serialized):
    completed = subprocess.run([binary, mode], input=serialized, capture_output=True, cwd=BULK,
                               text=True, timeout=60)
    if "domain CPU cap" in completed.stderr:
        raise TimeoutError("domain CPU cap")
    completed.check_returncode()
    rows = completed.stdout.splitlines()
    marker, count, seconds = rows.pop().split()
    assert marker == "DONE"
    return rows, int(count), float(seconds)


def proposal_domains(output):
    categorized = [[[] for _ in range(83)] for _ in range(2)]
    for line in output:
        site, first, second, visible = map(int, line.split())
        categorized[visible][site].append((site, first, second))
    return categorized


class PairPopulation:
    def __init__(self, groups):
        self.groups = [(left, right) for left, right in groups if left and right]
        self.cumulative = list(itertools.accumulate(len(left) * len(right) for left, right in self.groups))
        self.size = self.cumulative[-1] if self.cumulative else 0

    def at(self, idx):
        group = bisect_right(self.cumulative, idx)
        left, right = self.groups[group]
        idx -= self.cumulative[group - 1] if group else 0
        i, j = divmod(idx, len(right))
        return left[i], right[j]


def propose(domains, rng):
    silent, visible = domains
    visible_pairs = PairPopulation((visible[left], visible[right]) for left in range(83) for right in range(left + 1, 83))
    mixed_pairs = PairPopulation((visible[left], silent[right]) for left in range(83) for right in range(83) if left != right)
    draws = [min(visible_pairs.size, 64), min(mixed_pairs.size, 64)]
    draws[0] = min(visible_pairs.size, PROPOSALS - draws[1])
    draws[1] = min(mixed_pairs.size, PROPOSALS - draws[0])
    populations = (visible_pairs, mixed_pairs)
    return [(kind, population.at(index)) for kind, population in enumerate(populations)
            for index in rng.sample(range(population.size), draws[kind])], [pop.size for pop in populations]


def apply_key(ring, witness):
    changed = dict(ring, x=ring["x"][:], y=ring["y"][:])
    for site, first, second in witness:
        changed["x"][site] = first
        changed["y"][site] = second
    return changed


def plaintext(vector, names):
    return ["".join(names[site] for site in row) for row in bodies(vector)]


def get_alternatives(binary, binary_input, original, original_vector, ring, alpha, model, rng):
    rows, tested, domain_seconds = native(binary, "domains", binary_input)
    domains = proposal_domains(rows)
    proposed, sizes = propose(domains, rng)
    pairs_input = binary_input + str(len(proposed)) + "\n" + "".join(
        " ".join(map(str, itertools.chain.from_iterable(witness))) + "\n" for _, witness in proposed
    )
    outputs, trial_count, pair_seconds = native(binary, "pairs", pairs_input)
    assert len(outputs) == trial_count == len(proposed)
    original_score = model.short_score(original)
    names = {i: alpha[v] for i, v in enumerate(ring["lambda_"]) if v >= 0}
    original_hex = original_vector.hex()
    seen = {original_hex}
    proposals, alternatives = [], []
    for i, ((kind, witness), result) in enumerate(zip(proposed, outputs)):
        proposals.append([kind, witness, result])
        if result == "-" or result in seen:
            continue
        seen.add(result)
        vector = bytes.fromhex(result)
        decoded = plaintext(vector, names)
        delta = model.short_score(decoded) - original_score
        distance = sum(a != b for a, b in zip(vector, original_vector))
        alternatives.append(dict(draw=i, margin=delta, distance=distance))
    alternatives.sort(key=lambda row: (abs(row["margin"]), row["distance"], row["draw"]))
    matched = [row for row in alternatives if abs(row["margin"]) <= 2.0 + EPSILON][:8]
    top = matched or alternatives[:1]
    for row in top:
        row["text"] = plaintext(bytes.fromhex(outputs[row["draw"]]), names)
    stats = dict(tested=tested, domains=[sum(map(len, category)) for category in domains],
                 domain_seconds=domain_seconds, pair_seconds=pair_seconds, pair_populations=sizes,
                 proposals=len(proposals), uncovered=outputs.count("-"), unchanged=outputs.count(original_hex),
                 duplicates=trial_count - outputs.count("-") - outputs.count(original_hex) - len(alternatives),
                 distinct=len(alternatives), matched=len(matched))
    return top, stats, proposals


def first_difference(left, right):
    for body, (a, b) in enumerate(zip(left, right)):
        if a != b:
            start = next(i for i in range(len(a)) if a[i] != b[i])
            end = next((i for i in range(start, len(a)) if a[i] == b[i]), len(a))
            return body, start, end
    raise ValueError("pair has no differences")


def windows(body, start, end):
    seen = set()
    center = (start + end - 1) // 2
    for width in (48, 80, len(body)):
        left = min(max(center - width // 2, 0), len(body) - width)
        bounds = left, left + width
        if bounds not in seen:
            seen.add(bounds)
            yield bounds


def word_draw(body, rng):
    words = body.split()
    if len(words) < 4:
        return body
    shuffled = reorder(words, "same_boundary_letters", rng)
    return (" " if body.startswith(" ") else "") + " ".join(shuffled) + (" " if body.endswith(" ") else "")


def euler_generator(body):
    graph = EulerSampler([body[i:i + 2] for i in range(len(body) - 1)])

    def draw(rng):
        path = graph.draw(rng)
        return path[0] + "".join(vertex[-1] for vertex in path[1:])

    return draw


def replace_body(packet, index, left, right, altered):
    body = packet[index]
    result = packet.copy()
    result[index] = body[:left] + altered + body[right:]
    return result


def decoy_pair(original, rival, mode, rng):
    b, start, end = first_difference(original, rival)
    trials, sampler_caps = 0, 0
    for left, right in windows(original[b], start, end):
        a, c = original[b][left:right], rival[b][left:right]
        generate_a = euler_generator(a) if mode == "euler" else lambda r: word_draw(a, r)
        generate_c = euler_generator(c) if mode == "euler" else lambda r: word_draw(c, r)
        for _ in range(16):
            trials += 1
            try:
                x, y = generate_a(rng), generate_c(rng)
            except RuntimeError as err:
                if "Wilson walk step cap" not in str(err):
                    raise
                sampler_caps += 1
                continue
            if x == a or y == c:
                continue
            left_control = replace_body(original, b, left, right, x)
            right_control = replace_body(rival, b, left, right, y)
            if left_control == rival or right_control == original or left_control == right_control:
                continue
            for parent, result in ((a, x), (c, y)):
                assert len(parent) == len(result) and parent[:2] == result[:2] and parent[-2:] == result[-2:]
                assert table(parent, 3) == table(result, 3)
            return [left_control, right_control], dict(body=b, bounds=[left, right], attempts=trials, caps=sampler_caps)
    return [], dict(body=b, bounds=None, attempts=trials, caps=sampler_caps)


def reorder_menu(candidates, rng):
    order = list(range(len(candidates)))
    rng.shuffle(order)
    return [candidates[i] for i in order], order


def prepare():
    started = time.monotonic()
    calibration = load(BULK / "calibration.json")
    helpers = historical()
    binary = compile_native()
    prepared, answers = [], []
    for cal in calibration["editions"]:
        language = cal["language"]
        alpha = ALPHABETS[language]
        runes, _ = read_runes(language)
        model = Model(runes[:20], alpha)
        source_rng, key_rng, pair_rng, word_rng, euler_rng, order_rng = (
            random.Random(seed(language, stage)) for stage in range(1, 7)
        )
        draws = WindowDraws(runes[25:49])
        for case in range(CASES):
            original, offsets = sample_packet(draws, source_rng, 26)
            ordinary = helpers["single83"](key_rng, len(alpha))
            ring = helpers["ring_key"](ordinary)
            inverse = {name: site for site, name in enumerate(ring["lambda_"]) if name >= 0}
            original_vector = encode_source(original, alpha, inverse)
            ciphertext = helpers["physical"](ordinary, [[alpha.index(c) for c in body] for body in original])
            assert all(a != b for body in ciphertext for a, b in zip(body, body[1:]))
            binary_input = native_packet(ring, ciphertext)
            try:
                top, stats, proposals = get_alternatives(binary, binary_input, original, original_vector, ring, alpha, model, pair_rng)
            except (subprocess.TimeoutExpired, TimeoutError) as err:
                top, stats, proposals = [], {"matched": 0, "cap": type(err).__name__}, []
            matches = [row["text"] for row in top] if stats["matched"] else []
            menus = {"legal": [original, *matches], "word": [], "euler": [],
                     "diagnostic": [original, top[0]["text"]] if top and not matches else []}
            paired = {}
            for mode, rng in (("word", word_rng), ("euler", euler_rng)):
                if matches:
                    menus[mode], paired[mode] = decoy_pair(original, matches[0], mode, rng)
            shuffled, orders = {}, {}
            for mode, menu in menus.items():
                shuffled[mode], orders[mode] = reorder_menu(menu, order_rng)
            label = f"{language}{case + 1:02}"
            answers.append(dict(case=label, language=language, offsets=offsets, original=original,
                                original_vector=original_vector.hex(), ciphertext=ciphertext, ring=ring,
                                alternatives=top, stats=stats, proposals=proposals, paired=paired, orders=orders))
            prepared.append(dict(case=label, language=language, menus=shuffled))
    dump(BULK / "inputs.json", prepared)
    dump(BULK / "evaluator.json", answers)
    dump(BULK / "preparation.json", {"utc": stamp(), "wall_seconds": time.monotonic() - started,
                                      "cases": len(prepared), "pins": [pin(BULK / name) for name in ("inputs.json", "evaluator.json", "ring.cpp")]})
    print(f"Prepared and shuffled {len(prepared)} cases")


def score():
    started = time.monotonic()
    calibration = load(BULK / "calibration.json")
    models, thresholds = {}, {}
    for cal in calibration["editions"]:
        language = cal["language"]
        runes, digest = read_runes(language)
        assert digest == cal["book_sha256"]
        models[language] = Model(runes[:20], ALPHABETS[language])
        thresholds[language] = cal["threshold"]
    sealed = []
    for packet in load(BULK / "inputs.json"):
        language = packet["language"]
        menus = {}
        for mode, candidates in packet["menus"].items():
            records = [record_scores(models[language], candidate) for candidate in candidates]
            menus[mode] = dict(records=records, selection=select(records, thresholds[language], DENOMINATOR))
        sealed.append(dict(case=packet["case"], menus=menus))
    output = BULK / "seal.json"
    dump(output, dict(utc=stamp(), wall_seconds=time.monotonic() - started, input=pin(BULK / "inputs.json"), rows=sealed))
    print(pin(output)["sha256"])


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("stage", choices=("freeze", "calibrate", "prepare", "score"))
    globals()[cli.parse_args().stage]()
