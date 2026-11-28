"""Finite physical oracles and supplied-key checks for step 1971."""
from collections import defaultdict
from itertools import combinations, permutations
from math import factorial
from random import Random
import json
import subprocess

from bc1958_run import command, compile_native, zero_ranks, wire
from ft1578_runtime import ROOT, awake, environment, free_disk, pin, read, utc, write
from jl1966_cases import pattern, rotate
from sf1965_run import replay

OUT = ROOT / "results/movelearn_1971_20261128"
WORK = OUT / "generated"
SOURCE = ROOT / "scripts/ml1971_v1.cpp"
BINARY = WORK / "ml1971-v1"
PRIOR = ROOT / "results/spacefree_1965_20261127"


def clock():
    timing = read(OUT / "START.json")
    now = awake()
    return dict(utc=utc(), awake_clock=now, elapsed_awake=round(now - timing["start_awake"], 3),
                free_bytes=free_disk())


def begin(stage, allowance=None):
    path = OUT / f"{stage}_START.json"
    row = read(path)
    if row is None:
        row = clock()
        timing = read(OUT / "START.json")
        hard = timing["start_awake"] + timing["hard_awake_seconds"]
        base = timing["start_awake"] if stage == "STAGE0" else row["awake_clock"]
        row["deadline"] = min(hard - 150, base + allowance) if allowance else hard - 150
        write(path, row)
    free_disk()
    if awake() >= row["deadline"]:
        raise TimeoutError(f"{stage} reached its measured awake deadline")
    return row["deadline"]


def checkpoint(stage, **data):
    write(OUT / f"{stage}.json", dict(**data, checkpoint=clock()))


def paths_for(group, tag):
    folder = WORK / group / tag
    folder.mkdir(parents=True, exist_ok=True)
    return {k: folder / v for k, v in dict(wire="input.txt", input="input.json", keys="keys.jsonl",
                                          receipt="status.json", progress="progress.jsonl",
                                          errors="stderr.txt").items()}


def prepare(group, tag, case):
    paths = paths_for(group, tag)
    write(paths["input"], case)
    wire(paths["wire"], case, zero_ranks(case))
    return paths


def launch(binary, paths, cap, end):
    free_disk()
    with paths["errors"].open("w") as errors:
        subprocess.run(command(binary, paths, cap, end), check=True, stderr=errors,
                       timeout=max(1, end - awake() + 2))


def natives(binary, case, group, tag, end):
    paths = prepare(group, tag, case)
    launch(binary, paths, 60, end)
    result = read(paths["receipt"])
    keys = [json.loads(line) for line in paths["keys"].read_text().splitlines()]
    assert result["exhausted"] and len(keys) == result["mechanical_keys"]
    trajectories = set()
    for item in keys:
        replay(case, item, trajectories)
    return result, keys, pin(paths["keys"])


def toy(trial):
    rng = Random(1971000 + trial)
    n = (6, 7, 8)[trial % 3]
    a = 3
    width = 2 + trial % 4
    banks = [bank for bank in combinations(range(n), a) if bank[0] == 0
             and all((p + 1) % n not in bank for p in bank)]
    bank = rng.choice(banks)
    sites = rng.sample(bank[1:], a - 1) + [0]
    q = rng.sample(range(n), n)
    support = rng.sample(range(n), width)
    pull = rng.choice(list(moves(n, width, support)))
    prefix = [1, 2] if trial % 2 else [2, 0]
    words = [prefix + [fork] + rng.choices(range(a), k=3) for fork in (0, 1, 2)]
    cipher = []
    for word in words:
        deck, line = q[:], []
        for x in word:
            line.append(deck[sites[x]])
            deck = deck[1:] + deck[:1]
            if x == a - 1:
                deck = [deck[p] for p in pull]
        cipher.append(line)
    # Include eight completely hidden reset decks; anchor the rest to keep the oracle small.
    known = [] if n == 6 else rng.sample(range(n), n - 4)
    case = dict(n=n, a=a, width=width, ciphertext=cipher, sites=[-1, -1, 0],
                q=[g if p in known else -1 for p, g in enumerate(q)], separator_row=[-1] * n)
    return case, dict(q=q, sites=sites, separator_row=list(pull), plaintext=words), banks


def moves(n, width, support=None):
    choices = combinations(range(n), width) if support is None else [support]
    for selected in choices:
        for targets in permutations(selected):
            if any(p == g for p, g in zip(selected, targets, strict=True)):
                continue
            row = list(range(n))
            for p, g in zip(selected, targets, strict=True):
                row[p] = g
            yield tuple(row)


def canonical(rows, space):
    names = {space: space}
    return tuple(tuple(names.setdefault(x, len(names) - 1) for x in row) for row in rows)


def encode_case(case, opening, k, canonicalize=True):
    crib = pattern([row[:k] for row in opening], case["a"] - 1)[0] if canonicalize else [
        row[:k] for row in opening]
    return case | dict(crib=[prefix + [None] * (len(line) - len(prefix))
                             for prefix, line in zip(crib, case["ciphertext"], strict=True)])


def signature(case, key):
    observed = sorted({g for row in case["ciphertext"] for g in row})
    return (tuple(key["separator_row"]), tuple(sorted(key["sites"])),
            tuple(key["q"].index(g) for g in observed))


def physical_paths(cipher, initial, pull, bank):
    bank = set(bank)
    decoded = []
    for line in cipher:
        deck, word = initial, []
        for g in line:
            p = deck.index(g)
            if p not in bank:
                return None
            word.append(p)
            deck = deck[1:] + deck[:1]
            if p == 0:
                deck = tuple(deck[j] for j in pull)
        decoded.append(word)
    return decoded


def oracle(case, banks, end):
    hidden = [p for p, x in enumerate(case["q"]) if x == -1]
    missing = sorted(set(range(case["n"])) - set(case["q"]))
    observed = sorted({g for row in case["ciphertext"] for g in row})
    move_rows = list(moves(case["n"], case["width"]))
    results = {}
    for replacement in permutations(missing):
        if awake() >= end:
            raise TimeoutError("toy enumeration reached the stage deadline")
        q = case["q"].copy()
        for p, g in zip(hidden, replacement, strict=True):
            q[p] = g
        q = tuple(q)
        origins = tuple(q.index(g) for g in observed)
        for bank in banks:
            if q.index(case["ciphertext"][0][0]) not in bank:
                continue
            for move in move_rows:
                key = (move, bank, origins)
                if key in results:
                    continue
                decoded = physical_paths(case["ciphertext"], q, move, bank)
                if decoded is not None:
                    results[key] = decoded
    return results


def filter_pattern(found, case, k):
    space = case["a"] - 1
    clue = canonical([row[:k] for row in case["crib"]], space)
    expected = {}
    for sig, paths in found.items():
        names = {p: x for x, p in enumerate(sig[1][1:])}
        names[0] = space
        prefixes = canonical([[names[p] for p in row[:k]] for row in paths], space)
        if prefixes != clue:
            continue
        observed = {p for row in paths for p in row}
        fixed = {0} | {p for row in paths for p in row[:k]}
        unknown = sum(g not in set(case["q"]) for g in range(case["n"])) - sum(
            case["q"][p] == -1 for p in sig[2])
        expected[sig] = factorial(case["a"] - len(fixed)) * factorial(unknown)
        assert set(sig[1]).issuperset(observed)
    return expected


def intake():
    end = begin("STAGE0", 900)
    paths = paths_for("intake", "EN1-K12")
    baseline = WORK / "intake/sf1965-v1"
    compile_native(ROOT / "scripts/sf1965_v1.cpp", baseline)
    historical = read(PRIOR / "K12.json")["cases"]["EN1"]
    paths["wire"] = ROOT / historical["pins"]["wire"]["path"]
    assert pin(paths["wire"]) == historical["pins"]["wire"]
    launch(baseline, paths, 60, end)
    result = read(paths["receipt"])
    digest = pin(paths["keys"])["sha256"]
    assert digest == historical["pins"]["keys"]["sha256"]
    for field in ("status", "nodes", "mechanical_keys"):
        assert result[field] == historical["solver"][field]
    case = read(ROOT / historical["pins"]["input"]["path"])
    replay(case, json.loads(paths["keys"].read_text()), set())
    rows = []
    for trial in range(4):
        case, answer, _ = toy(trial)
        case["separator_row"] = answer["separator_row"]
        named_to_pattern = []
        for form in (False, True):
            packet = encode_case(case, answer["plaintext"], 4, form)
            row, _, _ = natives(baseline, packet, "baseline-toys", f"{trial}-{form}", end)
            named_to_pattern.append({field: row[field] for field in (
                "status", "mechanical_keys", "labelled_keys", "distinct_text_orbits_counted")})
        assert named_to_pattern[0] == named_to_pattern[1]
        rows.append(named_to_pattern[0])
    checkpoint("STAGE0", status="PASS", exact_vs_pattern=rows,
               baseline=dict(nodes=result["nodes"], cpu_seconds=result["cpu_seconds"],
                             mechanical_keys=result["mechanical_keys"], key_sha256=digest,
                             binary=pin(baseline), agreement=historical["correct_up_to_uncribbed_naming"]))


def validate():
    assert read(OUT / "STAGE0.json")["status"] == "PASS"
    end = begin("STAGE1", 3600)
    compile_native(SOURCE, BINARY)
    rows, wrong, renamed, full = [], [], [], []
    for trial in range(24):
        case, answer, banks = toy(trial)
        found = oracle(case, banks, end)
        truth = signature(case, answer)
        for k in (0, 2, 5):
            packet = encode_case(case, answer["plaintext"], k)
            expected = filter_pattern(found, packet, k)
            row, keys, digest = natives(BINARY, packet, "withheld-toys", f"{trial}-{k}", end)
            actual = {signature(case, key): int(key["labelled_key_mass"]) for key in keys}
            assert len(actual) == len(keys) and actual == expected and truth in expected, (trial, k)
            assert int(row["labelled_keys"]) == sum(expected.values())
            rows.append(dict(trial=trial, k=k, representatives=len(expected),
                             labelled_keys=sum(expected.values()), nodes=row["nodes"], witnesses=digest))
            if k == 5 and trial < 8:
                # Change the token IDs without changing the equality classes.
                packet["crib"] = [[1 - x if x in (0, 1) else x for x in line]
                                  for line in packet["crib"]]
                other, keys, _ = natives(BINARY, packet, "renamed-toys", str(trial), end)
                assert {signature(case, key) for key in keys} == set(expected)
                assert other["status"] == row["status"] and other["labelled_keys"] == row["labelled_keys"]
                renamed.append(dict(trial=trial, keys=len(keys)))
        # Preserve shared ciphertext prefixes. Repeat a non-space token next to
        # itself, which cannot happen under an ordinary advance with fixed readers.
        invalid = [line[:] for line in answer["plaintext"]]
        for line in invalid:
            line[0] = line[1] = 0
        packet = encode_case(case, invalid, 5)
        # Pick an explicit non-plant shape that the independent oracle rejects.
        # Same-site consecutive reads themselves can be legal, so try seeded shapes.
        rng = Random(19710100 + trial)
        while filter_pattern(found, packet, 5):
            for line in invalid:
                line[3:5] = rng.choices(range(case["a"]), k=2)
            packet = encode_case(case, invalid, 5)
        row, keys, _ = natives(BINARY, packet, "wrong-toys", str(trial), end)
        assert not keys
        wrong.append(dict(trial=trial, nodes=row["nodes"]))
        checkpoint("STAGE1", status="IN_PROGRESS", toys=rows, renamed=renamed, wrong=wrong)
    for tag in ("EN1", "EN2", "FI1", "FI2"):
        original = read(PRIOR / "generated/full-key" / tag / "input.json")
        planted = rotate(dict(q=original["q"], sites=original["sites"],
                              separator_row=original["separator_row"], plaintext=original["crib"][:0]),
                         original["sites"][-1])
        case = original | {key: planted[key] for key in ("q", "sites", "separator_row")}
        row, keys, digest = natives(BINARY, case, "full-key", tag, end)
        assert len(keys) == 1 and keys[0]["separator_row"] == planted["separator_row"]
        full.append(dict(deck=tag, characters=sum(map(len, case["ciphertext"])), nodes=row["nodes"],
                         witnesses=digest))
    checkpoint("STAGE1", status="PASS", toys=rows, renamed=renamed, wrong=wrong, full_keys=full,
               source=pin(SOURCE), binary=pin(BINARY))


if __name__ == "__main__":
    import sys

    environment(WORK / "tmp")
    {"intake": intake, "validate": validate}[sys.argv[1]]()
