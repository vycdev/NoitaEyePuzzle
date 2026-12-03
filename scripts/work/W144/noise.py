"""Rank the fixed legal menus with a channel-smoothed tetragram model."""

import argparse
from array import array
from functools import lru_cache
import itertools
import math
import random
import subprocess
import time

from packets import ALPHABETS, BOOK_NUMBERS, BULK, LENGTHS, RESULTS, dump, load, pin, read_book
from score import Tetragrams, select, tables_for
from template import natural_late_tree, source_helpers
from verify import EPSILON, names_for, ranking_grade
from wide import ARMS, literal_audit, read_cube


OUT = BULK / "noise"


def spread(values, size, retention, order):
    transformed = values[:]
    for axis in range(order):
        stride = size ** axis
        block = size * stride
        for start in range(0, len(values), block):
            for offset in range(stride):
                group = range(start + offset, start + offset + block, stride)
                share = (1 - retention) / size * math.fsum(transformed[i] for i in group)
                for i in group:
                    transformed[i] = retention * transformed[i] + share
    return transformed


def index(gram, size):
    value = 0
    for name in gram:
        value = value * size + name
    return value


def channel_checks():
    cases = 0
    size = 3
    sources = list(itertools.product(range(size), repeat=4))
    values = array("d", range(1, len(sources) + 1))
    for retention in (0.0, .173, .81, 1.0):
        transformed = spread(values, size, retention, 4)
        floor = (1 - retention) / size
        for i, to in enumerate(sources):
            actual = math.fsum(value * math.prod(floor + retention * (a == b) for a, b in zip(left, to))
                               for value, left in zip(values, sources))
            assert abs(actual - transformed[i]) < 1e-12
            cases += 1
    return cases


def build_weights():
    fixture_checks = channel_checks()
    errors = {}
    paths = {}
    sample_rng = random.Random(14491027)
    for language, alphabet in ALPHABETS.items():
        size = len(alphabet)
        ordinary = Tetragrams(read_book(language)[0], alphabet)
        counts = array("d", [1.0]) * (size ** 4)
        for gram, n in ordinary.joint.items():
            counts[index(gram, size)] += n
        rho = math.exp(-13.2 * size / (130 * (size - 1)))
        noisy = spread(counts, size, rho, 4)
        assert abs(math.fsum(noisy) - math.fsum(counts)) < 1e-8
        weights = array("d", [0.0]) * len(noisy)
        for start in range(0, len(noisy), size):
            denominator = math.fsum(noisy[start:start + size])
            for i in range(start, start + size):
                weights[i] = math.log(noisy[i] / denominator)
        floor = (1 - rho) / size
        samples = sample_rng.sample(sorted(ordinary.joint), 24) + [
            bytes(sample_rng.randrange(size) for _ in range(4)) for _ in range(24)
        ]
        largest = 0.0
        for target in samples:
            joint = 1 + math.fsum(count * math.prod(floor + rho * (x == y) for x, y in zip(gram, target))
                                 for gram, count in ordinary.joint.items())
            prefix = size + math.fsum(count * math.prod(floor + rho * (x == y) for x, y in zip(gram, target[:3]))
                                      for gram, count in ordinary.prefix.items())
            largest = max(largest, abs(math.log(joint / prefix) - weights[index(target, size)]))
        assert largest < 1e-12
        path = OUT / f"{language}.weights.bin"
        with path.open("xb") as handle:
            weights.tofile(handle)
        paths[language] = path
        errors[language] = dict(retention=rho, checked_windows=len(samples), maximum_log_error=largest)
    return paths, errors, fixture_checks


def chosen_source_case(case):
    prefix, _, suffix = case.partition("-")
    return ((prefix.startswith("natural") and suffix in ("independent", "edited")) or
            (prefix.startswith("stress") and suffix in ("shared", "edited")))


def score_noise():
    begun = time.monotonic()
    OUT.mkdir(exist_ok=False)
    paths, errors, fixture_checks = build_weights()
    input_path = BULK / "wide/input.json"
    wide_seal = load(BULK / "wide/seal.json")
    assert wide_seal["input"] == pin(input_path)
    executable = BULK / "wide/wide-score"
    assert wide_seal["executable"] == pin(executable)
    results = []
    for packet in load(input_path)["packets"]:
        case = packet["case"]
        if not chosen_source_case(case):
            continue
        language = packet["language"]
        _, mappings = tables_for(packet)
        hidden = set(packet["mask_sites"])
        header = [[len(ALPHABETS[language]), len(packet["vectors"]), len(mappings), len(LENGTHS)], LENGTHS,
                  [int(site in hidden) for site in range(83)], *(mapping[:83] for mapping in mappings)]
        text = "\n".join(" ".join(map(str, row)) for row in header) + "\n" + "\n".join(packet["vectors"]) + "\n"
        destination = OUT / f"{case}.scores.bin"
        with destination.open("xb") as handle:
            process = subprocess.run(
                [executable, paths[language]], input=text.encode("ascii"), stdout=handle,
                stderr=subprocess.PIPE, check=True, cwd=OUT,
            )
        finished, total, common, cpu = process.stderr.decode("ascii").split()
        record = dict(id=case, scores=pin(destination), candidates=int(total), finished=int(finished),
                      common_positions=int(common), cpu_seconds=float(cpu), completed=finished == total)
        if record["completed"]:
            cube = read_cube(destination, int(total), len(mappings))
            record["picks"] = {arm: select(cube, column) for column, arm in enumerate(ARMS)}
        results.append(record)
    destination = OUT / "seal.json"
    dump(destination, dict(
        input=pin(input_path), conditional_table_checks=errors, small_exact_checks=fixture_checks,
        weights={language: pin(path) for language, path in paths.items()},
        records=results, elapsed_seconds=time.monotonic() - begun,
    ))
    print(pin(destination), flush=True)


class TableLiteral:
    def __init__(self, path, alphabet):
        self.size = len(alphabet)
        self.indices = {ord(c): i for i, c in enumerate(alphabet)}
        self.values = array("d")
        with path.open("rb") as handle:
            self.values.fromfile(handle, self.size ** 4)

    @lru_cache(maxsize=131072)
    def weight(self, gram):
        return self.values[index((self.indices[c] for c in gram), self.size)]


def clean_natural(answers):
    language = "EN"
    alpha = ALPHABETS[language]
    _, late = read_book(language)
    text, tree, _ = natural_late_tree(late)
    generators = source_helpers()
    source = dict(alphabet=alpha, text=text, tree=tree)
    rng = random.Random(14440000 + BOOK_NUMBERS[language])
    origins = {}
    for group in range(1, 5):
        case = f"natural{group}-edited"
        gold = answers[case]
        clone = random.Random()
        clone.setstate(rng.getstate())
        positions = generators["source_packet"](text, alpha, tree, clone)["positions"]
        assert positions == gold["offsets"]
        provider = clone.randrange(9)
        edited = generators["source"](source, rng)
        assert ["".join(alpha[i] for i in row) for row in edited] == gold["source"]
        depths = (24, 24, 24, 5, 9, 5, 20, 20, 20)
        p = positions[provider]
        finish = text.index(" ", p + depths[provider])
        tail = text[finish:p + 700]
        lead = " " if tail.startswith(" ") else ""
        tail = " ".join(tail.split())
        assert len(tail) >= 130
        clean, eligible = [], []
        for position, depth, width in zip(positions, depths, LENGTHS):
            end = text.index(" ", position + depth)
            begin = end - position + len(lead)
            clean.append((text[position:end] + lead + tail)[:width])
            eligible.append([begin <= i < begin + 130 for i in range(width)])
        origins[case] = (clean, eligible)
    return origins


def oracle(packet, answer, baseline, origin, tables):
    clean, windows = origin
    alpha = ALPHABETS[packet["language"]]
    true_table = bytes(ord(alpha[i]) if i >= 0 else 0 for i in answer["ring"]["lambda_"])
    mapping, = (i for i, table in enumerate(tables)
                if all(table[site] == true_table[site] for site in packet["sites"]))
    true_slot = answer["orders"]["primary"]["wide"].index(0)
    assert packet["vectors"][true_slot] == answer["truth"]
    target = "".join(clean).encode("latin-1")
    eligible = list(itertools.chain.from_iterable(windows))
    mismatches = []
    for candidate in packet["vectors"]:
        named = bytes.fromhex(candidate).translate(tables[mapping])
        changed = [i for i, value in enumerate(named) if value != target[i]]
        mismatches.append(len(changed) if all(eligible[i] for i in changed) else None)
    truth_changes = mismatches[true_slot]
    assert truth_changes is not None
    most_likely = min(count for count in mismatches if count is not None)
    winners = [i for i, count in enumerate(mismatches) if count == most_likely]
    size = len(alpha)
    rho = math.exp(-13.2 * size / (130 * (size - 1)))
    unchanged = rho + (1 - rho) / size
    changed = (1 - rho) / size
    tied = sum(count == truth_changes for count in mismatches)
    more_likely = sum(count is not None and count < truth_changes for count in mismatches)
    base_score = baseline[true_slot][mapping][1]
    better_language = [i for i, scores in enumerate(baseline) if scores[mapping][1] > base_score + EPSILON]
    return dict(
        truth_edits=truth_changes, supported=sum(c is not None for c in mismatches), best_distance=most_likely,
        unique_exact=winners == [true_slot] and len(mismatches) > 1, equal_likelihood=tied,
        higher_likelihood=more_likely, best_log_ratio=(truth_changes - most_likely) * math.log(unchanged / changed),
        better_language=len(better_language),
        better_language_and_closer=sum(mismatches[i] is not None and mismatches[i] < truth_changes for i in better_language),
        better_language_but_unsupported=sum(mismatches[i] is None for i in better_language),
    )


def reveal(seal_hash):
    begun = time.monotonic()
    deadline = time.process_time() + 420.0
    path = OUT / "seal.json"
    assert pin(path)["sha256"] == seal_hash
    seal = load(path)
    input_path = BULK / "wide/input.json"
    assert seal["input"] == pin(input_path)
    bundle = load(input_path)
    packets = {packet["case"]: packet for packet in bundle["packets"] if chosen_source_case(packet["case"])}
    for language, artifact in seal["weights"].items():
        assert artifact == pin(OUT / f"{language}.weights.bin")
    models = {language: TableLiteral(OUT / f"{language}.weights.bin", alphabet)
              for language, alphabet in ALPHABETS.items()}
    audits = {}
    for record in seal["records"]:
        case = record["id"]
        packet = packets[case]
        if not record["completed"] or time.process_time() >= deadline:
            audits[case] = dict(completed=False)
            continue
        _, tables = names_for(packet)
        scored = OUT / f"{case}.scores.bin"
        assert pin(scored) == record["scores"]
        cube = read_cube(scored, record["candidates"], len(tables))
        audits[case] = literal_audit(packet, record, cube, models[packet["language"]], tables, deadline)
    answer_path = BULK / "wide/evaluator.json"
    assert bundle["evaluator"] == pin(answer_path)
    answers = {answer["case"]: answer for answer in load(answer_path)["cases"]}
    clean = clean_natural(answers)
    for case in packets:
        if case.startswith("stress") and case.endswith("-edited"):
            shared = case.replace("-edited", "-shared")
            source = answers[shared]["source"]
            limits = (25, 25, 25, 6, 10, 6, 21, 21, 21)
            clean[case] = (source, [[p >= start for p in range(n)] for n, start in zip(LENGTHS, limits)])
    result = []
    baseline = {record["id"]: record for record in load(BULK / "wide/seal.json")["selections"]}
    for record in seal["records"]:
        case = record["id"]
        if not audits[case]["completed"]:
            result.append(dict(id=case, capped=True))
            continue
        answer, packet = answers[case], packets[case]
        _, tables = names_for(packet)
        cube = read_cube(OUT / f"{case}.scores.bin", record["candidates"], len(tables))
        old_path = BULK / f"wide/{case}.scores.bin"
        assert pin(old_path) == baseline[case]["scores"]
        old = read_cube(old_path, record["candidates"], len(tables))
        alpha = ALPHABETS[packet["language"]]
        true_table = bytes(ord(alpha[i]) if i >= 0 else 0 for i in answer["ring"]["lambda_"])
        withheld = [i for i, site in enumerate(bytes.fromhex(answer["truth"]))
                    if answer["ring"]["lambda_"][site] in answer["hidden"]]
        newer, _ = ranking_grade(packet, dict(picks=record["picks"], scores=cube),
                                 answer, "primary", withheld, true_table)
        older, _ = ranking_grade(packet, dict(picks=baseline[case]["picks"], scores=old),
                                 answer, "primary", withheld, true_table)
        row = dict(id=case, ordinary=older, noise=newer)
        if case in clean:
            row["source_oracle"] = oracle(packet, answer, old, clean[case], tables)
        result.append(row)
    dump(RESULTS / "noise.json", dict(
        cases=result, checks=audits, table_checks=seal["conditional_table_checks"],
        small_exact_checks=seal["small_exact_checks"], seal=seal_hash,
        scoring_seconds=seal["elapsed_seconds"], replay_seconds=time.monotonic() - begun,
    ))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("step", choices=("score", "reveal"))
    parser.add_argument("hash", nargs="?")
    args = parser.parse_args()
    if args.step == "reveal":
        if not args.hash:
            parser.error("reveal requires the score seal digest")
        reveal(args.hash)
    else:
        score_noise()
