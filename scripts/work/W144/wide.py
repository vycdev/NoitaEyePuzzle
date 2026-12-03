"""Exhaust the available candidate catalogues and compare fixed-position masks."""

import argparse
from array import array
from collections import Counter
import hashlib
import math
import os
import random
import secrets
import subprocess
import time

from packets import ALPHABETS, BULK, HERE, LENGTHS, RESULTS, bodies, disclose, dump, historical, load, pin, read_book, shuffle_menu
from score import Tetragrams, select, tables_for
from verify import EPSILON, LiteralScorer, names_for, ranking_grade


OUT = BULK / "wide"
ARMS = ("partial", "full", "common")


def load_catalogue(path):
    with path.open(encoding="ascii") as handle:
        complete, _, _, count, _ = handle.readline().split()
        assert handle.readline().strip()
        rows = []
        for line in handle:
            site, first, second, vector = line.split()
            rows.append(dict(vector=vector, witness=list(map(int, (site, first, second)))))
    assert complete == "1" and len(rows) == int(count)
    return rows


def reencrypt(answer, known, encrypt):
    ring = answer["ring"]
    for candidate in known:
        site, first, second = candidate["witness"]
        replay = dict(ring, x=ring["x"][:], y=ring["y"][:])
        assert ring["bank"][site]
        replay["x"][site] = first
        replay["y"][site] = second
        assert encrypt["ring_legal"](replay)
        assert encrypt["encrypt_ring"](replay, list(bodies(bytes.fromhex(candidate["vector"])))) == answer["ciphertext"]


def prepare():
    begun = time.monotonic()
    OUT.mkdir(exist_ok=False)
    helpers = historical()
    seed = secrets.token_bytes(32)
    rng = random.Random(int.from_bytes(seed, "big"))
    inputs, answers = [], []
    stocks = [(BULK, load(BULK / "evaluator.json")["cases"]),
              (BULK / "source", load(BULK / "source/evaluator.json")["cases"])]
    for origin, cohort in stocks:
        for original in cohort:
            case = original["case"]
            answer = dict(original, orders=dict(primary={}))
            if not original["construction"].get("complete"):
                answers.append(answer)
                continue
            same = load_catalogue(BULK / f"{case}.catalogue.txt")
            vectors = {row["vector"]: row for row in same}
            if origin == BULK:
                expanded = load(BULK / f"activity/{case}.catalogue.json")
                assert expanded["complete"]
                for row in expanded["catalogues"][1]["rows"]:
                    vectors.setdefault(row["vector"], row)
            assert answer["truth"] not in vectors
            reencrypt(answer, vectors.values(), helpers)
            ring = answer["ring"]
            hidden = answer["hidden"]
            sites = [site for site, in_bank in enumerate(ring["bank"]) if in_bank]
            mask = [site for site in sites if ring["lambda_"][site] in hidden]
            packet, order = shuffle_menu(case, "wide", [answer["truth"], *sorted(vectors)],
                                         answer["language"], disclose(ring, hidden), hidden, sites, mask, rng)
            answer["orders"]["primary"]["wide"] = order
            answer["alternate_count"] = len(vectors)
            inputs.append(packet)
            answers.append(answer)
    dump(OUT / "evaluator.json", dict(cases=answers, seed=seed.hex()))
    dump(OUT / "input.json", dict(
        packets=inputs, evaluator=pin(OUT / "evaluator.json"), elapsed=time.monotonic() - begun,
        side_commitment=hashlib.sha256(seed).hexdigest(),
    ))


def build():
    executable = OUT / "wide-score"
    subprocess.run(
        ["clang++", "-O3", "-std=c++17", "-Wall", "-Wextra", "-pedantic", str(HERE / "wide.cpp"), "-o", str(executable)],
        check=True, env=dict(os.environ, TMPDIR=str(BULK / "tmp")), cwd=OUT,
    )
    weight_files = {}
    for language, alphabet in ALPHABETS.items():
        size = len(alphabet)
        model = Tetragrams(read_book(language)[0], alphabet)
        weights = array("d", [math.log(1 / size)]) * (size ** 4)
        for prefix, total in model.prefix.items():
            a, b, c = prefix
            offset = ((a * size + b) * size + c) * size
            weights[offset:offset + size] = array("d", [math.log(1 / (total + size))]) * size
        for gram in model.joint:
            a, b, c, d = gram
            weights[((a * size + b) * size + c) * size + d] = model.log(gram)
        path = OUT / f"{language}.weights.bin"
        with path.open("xb") as handle:
            weights.tofile(handle)
        weight_files[language] = path
    return executable, weight_files


def read_cube(path, candidates, assignments):
    raw = array("d")
    with path.open("rb") as handle:
        raw.fromfile(handle, candidates * assignments * 3)
        assert not handle.read(1)
    cells = iter(raw)
    return [
        [[x if math.isfinite(x) else None for x in (next(cells), next(cells), next(cells))]
         for _ in range(assignments)] for _ in range(candidates)
    ]


def score_wide():
    begun = time.monotonic()
    executable, models = build()
    packets = load(OUT / "input.json")["packets"]
    seals = []
    for packet in packets:
        case = packet["case"]
        _, mappings = tables_for(packet)
        masked = set(packet["mask_sites"])
        header = [
            [len(ALPHABETS[packet["language"]]), len(packet["vectors"]), len(mappings), len(LENGTHS)],
            LENGTHS, [int(site in masked) for site in range(83)], *(names[:83] for names in mappings),
        ]
        data = "\n".join(" ".join(map(str, row)) for row in header) + "\n" + "\n".join(packet["vectors"]) + "\n"
        path = OUT / f"{case}.scores.bin"
        with path.open("xb") as output:
            process = subprocess.run(
                [executable, models[packet["language"]]], input=data.encode("ascii"), stdout=output,
                stderr=subprocess.PIPE, cwd=OUT, check=True,
            )
        finished, total, common, cpu = process.stderr.decode("ascii").split()
        stat = dict(
            id=case, scores=pin(path), candidates=int(total), finished=int(finished),
            common_positions=int(common), cpu_seconds=float(cpu), completed=finished == total,
        )
        if stat["completed"]:
            cube = read_cube(path, len(packet["vectors"]), len(mappings))
            stat["picks"] = {arm: select(cube, column) for column, arm in enumerate(ARMS)}
        seals.append(stat)
    dump(OUT / "seal.json", dict(
        input=pin(OUT / "input.json"), executable=pin(executable), tables=[pin(path) for path in models.values()],
        selections=seals, elapsed_seconds=time.monotonic() - begun,
    ))
    print(pin(OUT / "seal.json"), flush=True)


def literal_audit(packet, record, cube, model, tables, cpu_deadline):
    # Different arithmetic from the native position loop. Score a reference
    # and signed named-gram multiplicities for each changed set of windows.
    masks = set(packet["mask_sites"])
    all_windows = [
        [body[i:i + 4] for body in bodies(bytes.fromhex(vector)) for i in range(len(body) - 3)]
        for vector in packet["vectors"]
    ]
    eligibility = {gram: sum(site in masks for site in gram) <= 1
                   for windows in all_windows for gram in set(windows)}
    common = [all(eligibility[gram] for gram in column) for column in zip(*all_windows)]
    assert sum(common) == record["common_positions"]
    gram_lists = [
        Counter(gram for gram, include in zip(all_windows[0], selector) if include)
        for selector in ([eligibility[g] for g in all_windows[0]], [True] * len(common), common)
    ]
    baseline = [[math.fsum(n * model.weight(g.translate(table)) for g, n in counts.items()) for table in tables]
                for counts in gram_lists]
    reference = all_windows[0]
    max_error, compared = 0.0, 0
    for i, current in enumerate(all_windows):
        if time.process_time() >= cpu_deadline:
            return dict(completed=False, comparisons=compared, max_error=max_error)
        differences = [Counter() for _ in ARMS]
        for old, new, included in zip(reference, current, common):
            if old == new:
                continue
            if eligibility[old]:
                differences[0][old] -= 1
            if eligibility[new]:
                differences[0][new] += 1
            differences[1][old] -= 1
            differences[1][new] += 1
            if included:
                differences[2][old] -= 1
                differences[2][new] += 1
        for column, (counter, base) in enumerate(zip(differences, baseline)):
            denominator = sum(gram_lists[column].values()) + sum(counter.values())
            expected_size = (sum(eligibility[gram] for gram in current), len(current), sum(common))[column]
            assert denominator == expected_size
            terms = [(gram, count) for gram, count in counter.items() if count]
            for j, table in enumerate(tables):
                native = cube[i][j][column]
                if not denominator:
                    assert native is None
                    continue
                actual = (base[j] + math.fsum(count * model.weight(gram.translate(table)) for gram, count in terms)) / denominator
                max_error = max(max_error, abs(actual - native))
                near = record["picks"][ARMS[column]]["best"] - actual <= EPSILON
                if near != (record["picks"][ARMS[column]]["best"] - native <= EPSILON):
                    raise AssertionError("independent score changed winner set")
                compared += 1
    assert max_error < EPSILON
    return dict(completed=True, comparisons=compared, max_error=max_error)


def grade(packet, answer, record, cube, tables):
    case = packet["case"]
    alphabet = ALPHABETS[answer["language"]]
    tested = answer["ring"]["lambda_"]
    true_table = bytes(ord(alphabet[name]) if name >= 0 else 0 for name in tested)
    hidden = [i for i, site in enumerate(bytes.fromhex(answer["truth"])) if tested[site] in answer["hidden"]]
    truth_slot = answer["orders"]["primary"]["wide"].index(0)
    true_names_slot, = (i for i, table in enumerate(tables)
                        if all(table[site] == true_table[site] for site in packet["sites"]))
    true_vector_scores = cube[truth_slot][true_names_slot]
    first, _ = ranking_grade(packet, dict(picks=record["picks"], scores=cube), answer, "primary", hidden, true_table)
    alternate = dict(picks={"partial": record["picks"]["common"], "full": record["picks"]["full"]},
                     scores=[[[row[2], row[1]] for row in named] for named in cube])
    common, _ = ranking_grade(packet, alternate, answer, "primary", hidden, true_table)
    named_only = [[names[true_names_slot]] for names in cube]
    oracle = {}
    readings = []
    for column, arm in enumerate(ARMS):
        if arm == "common":
            first[arm] = common["partial"]
        pick = select(named_only, column)
        oracle[arm] = dict(
            unique_exact=pick["winners"] == [[truth_slot, 0]] and len(cube) > 1,
            rank=(None if true_vector_scores[column] is None else 1 + sum(
                row[0][column] > true_vector_scores[column] + EPSILON
                for row in named_only if row[0][column] is not None
            )),
        )
        if len(cube) < 3 or len(case) != 3:
            continue
        wrong_ids = [i for i in range(len(cube)) if i != truth_slot]
        wrong = select([cube[i] for i in wrong_ids], column)
        first[arm]["wrong_lead"] = wrong["lead"]
        if wrong["lead"] is None or first[arm]["lead"] is None:
            continue
        display, mapping = wrong["winners"][0]
        candidate = bytes.fromhex(packet["vectors"][wrong_ids[display]]).translate(tables[mapping])
        readings.append(dict(
            case=case, language=answer["language"], arm=arm,
            excess=wrong["lead"] - first[arm]["lead"],
            bodies=[body.decode("latin-1") for body in bodies(candidate)],
            best_distance=sum(a != b for a, b in zip(candidate, "".join(answer["source"]).encode("latin-1"))),
        ))
    return dict(id=case, arms=first, oracle=oracle), readings


def reveal(seal_hash):
    begun = time.monotonic()
    deadline = time.process_time() + 420.0
    path = OUT / "seal.json"
    assert pin(path)["sha256"] == seal_hash
    seal = load(path)
    assert seal["input"] == pin(OUT / "input.json")
    packet_file = load(OUT / "input.json")
    models = {language: LiteralScorer(language) for language in ALPHABETS}
    checks = {}
    for packet, record in zip(packet_file["packets"], seal["selections"]):
        assert packet["case"] == record["id"]
        if not record["completed"] or time.process_time() >= deadline:
            checks[record["id"]] = dict(completed=False, comparisons=0, max_error=None)
            continue
        score_path = OUT / f'{record["id"]}.scores.bin'
        assert pin(score_path) == record["scores"]
        _, tables = names_for(packet)
        cube = read_cube(score_path, record["candidates"], len(tables))
        checks[record["id"]] = literal_audit(packet, record, cube, models[packet["language"]], tables, deadline)
    assert packet_file["evaluator"] == pin(OUT / "evaluator.json")
    evaluator = load(OUT / "evaluator.json")
    seed = bytes.fromhex(evaluator["seed"])
    assert hashlib.sha256(seed).hexdigest() == packet_file["side_commitment"]
    rng = random.Random(int.from_bytes(seed, "big"))
    answers = {answer["case"]: answer for answer in evaluator["cases"]}
    grades, exemplars = [], {}
    for packet, record in zip(packet_file["packets"], seal["selections"]):
        case = packet["case"]
        answer = answers[case]
        order = list(range(len(packet["vectors"])))
        rng.shuffle(order)
        assert order == answer["orders"]["primary"]["wide"]
        assert packet["vectors"][order.index(0)] == answer["truth"]
        if not checks[case]["completed"]:
            grades.append(dict(id=case, audit_incomplete=True))
            continue
        _, tables = names_for(packet)
        cube = read_cube(OUT / f"{case}.scores.bin", record["candidates"], len(tables))
        measured, selections = grade(packet, answer, record, cube, tables)
        for text in selections:
            key = (text["language"], text["arm"])
            if key not in exemplars or text["excess"] > exemplars[key]["excess"]:
                exemplars[key] = text
        grades.append(measured)
    dump(OUT / "readings.json", list(exemplars.values()))
    dump(RESULTS / "wide.json", dict(
        cases=grades, checks=checks, native=seal["selections"], seal=seal_hash,
        scorer_seconds=seal["elapsed_seconds"], replay_seconds=time.monotonic() - begun,
    ))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("step", choices=("prepare", "score", "reveal"))
    parser.add_argument("seal_hash", nargs="?")
    args = parser.parse_args()
    if args.step == "reveal":
        if not args.seal_hash:
            parser.error("reveal requires the score seal digest")
        reveal(args.seal_hash)
    else:
        {"prepare": prepare, "score": score_wide}[args.step]()
