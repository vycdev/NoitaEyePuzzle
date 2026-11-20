"""Independently replay the archived synthetic inputs and verify both new pins."""
from dataclasses import replace
import gzip
import json
from pathlib import Path
from random import Random
import sys
from unittest.mock import patch

from pysat.solvers import Cadical300

from cl1466_checks import toy_root
from ds1484_checks import banks, brute
from ds1484_packets import encrypt, replay
from kn25_1493_checks import check_plant, load, toy_panel, wrong_row
from mc1533_assume import eager, literals, move_type, selector_builder, solve, stock
from sc1409_replay_io import Case, read, text_hash, verify, write


def pins(dest):
    rng = Random(1533000)
    n, a = 7, 2
    readers = tuple(n * x // a for x in range(a))
    identity = list(range(n))
    for _ in range(100):
        moves = [identity, list(rng.choice(banks(n, readers)[1]))]
        if move_type(moves[1]) == 0:
            continue
        q = rng.sample(identity, n)
        text = [[rng.randrange(a) for _ in range(size)] for size in (11, 13)]
        case = Case(n, a, dict(enumerate(q)), {0: identity}, encrypt(text, q, moves, readers),
                    [body[:6] + [None] * (len(body) - 6) for body in text], "-", "-")
        expected = brute(case)
        wrong_types = set(range(3)) - {move_type(key[1][1]) for key in expected}
        if wrong_types and expected:
            break
    else:
        raise AssertionError("No toy with a provably wrong move type")

    root = toy_root(case)
    with Cadical300() as solver:
        baseline = eager.build(solver, case, root, "E+P")
        counts, phases = baseline.formula.counts(), baseline.formula.phases
    with patch.object(stock, "key_variables", selector_builder()), Cadical300() as solver:
        encoding = eager.build(solver, case, root, "E+P")
        assert encoding.formula.counts() == counts and encoding.formula.phases == phases
        assert literals(encoding, [(0, 0)]) == []
        assert literals(encoding, [(0, 1)]) == [-1]

    result = {}
    for label, value in (("true-T", move_type(moves[1])), ("true-M", moves[1]),
                         ("wrong-T", min(wrong_types))):
        start = eager.awake()
        output = dest.with_name(f"{label}.json")
        solve(case, root, output, start + 10, 0, start, start, stock.SEED, [(1, value)])
        row = read(output)
        assert row["initial_cnf"] == counts
        certificates = row["certificates"]
        if label == "wrong-T":
            assert row["status"] in {"UNSAT", "CAPPED"} and not certificates
        else:
            assert certificates
            for certificate in certificates:
                witness = certificate["witness"]
                replay(case.packet(), witness)
                assert (witness["T"][1] if label == "true-M" else move_type(witness["T"][1])) == value
        result[label] = dict(status=row["status"], certificates=len(certificates))
    return dict(status="PASS", clauses_and_phases_preserved=True, toy_keys=len(expected), **result)


def archive(specs, archive_path):
    archive = json.loads(gzip.decompress(Path(archive_path).read_bytes()))
    counts = {}
    for record in archive:
        root_label = record["job"].split("-percent-", 1)[0]
        if root_label not in specs:
            continue
        case, _ = load(specs[root_label])
        row = record["certificate"]
        key = row["witness"]
        assert len(replay(case.packet(), key)) == 1027
        assert text_hash(key["plaintext"]) == row["text_sha256"]
        counts[root_label] = counts.get(root_label, 0) + 1
    assert counts
    return dict(status="PASS", certificates=counts, exact_messages=9 * sum(counts.values()))


if __name__ == "__main__":
    action, output, manifest, *args = sys.argv[1:]
    dest = Path(output)
    specs = read(manifest)
    if action == "toys":
        result = toy_panel(dest)
    elif action == "pins":
        result = pins(dest)
    elif action == "plant":
        spec = specs["391-open-en0"]
        result = check_plant(spec, spec, "eager", specialize=False)
    elif action == "wrong":
        spec = {"391-open-en0": specs["391-open-en0"], "391-open-en1": specs["391-open-en1"]}
        result = wrong_row(spec, spec)
    elif action == "archive":
        result = archive(specs, verify(read(args[0]))["path"])
    else:
        raise ValueError(action)
    write(dest, result)
