"""Check every matching toy key and grade the open planted supports separately."""
from contextlib import ExitStack
import ctypes
from hashlib import sha256
import json
from pathlib import Path
from random import Random
import sys

from cl1466_engine import LayoutCase, load_case
from fm1577_common import decrypt, encrypt
from rp1598_clauses import derive, verify_key
from rp1598_runtime import OUT, ROOT, WORK, awake, digest, physical, pin, read, write
from rp1598_search import SupportSearch
from sp1595_toys import TOY_SEED, brute, fingerprint, toy


WIDTHS = {"pilot": 4, "pilot_null": 4, "main_a": 8, "main_a_null": 8,
          "main_b": 4, "main_b_null": 4, "main_c": 8, "main_c_null": 8}


def enumerate_keys(case, width, deadline, prefix, clauses):
    found = set()
    with ExitStack() as stack:
        search = SupportSearch(stack, case, width, prefix, clauses)
        while awake() < deadline:
            status, certificate = search.step(deadline, lambda: None)
            if status == "UNSAT":
                return found
            if status == "REFUTED":
                continue
            assert status == "SAT", status
            signature = search.exact.support_signature(set(search.checker.get_model()))
            support = search.exact.support_assumptions(signature)
            while True:
                q, rows = certificate["q"], certificate["T"]
                key = fingerprint(q, rows)
                assert encrypt(case.crib, q, rows, case.readers) == case.ciphertext
                assert decrypt(case.ciphertext, q, rows, case.readers) == case.crib
                assert key not in found
                found.add(key)
                search.checker.add_clause([-lit for lit in search.exact.assumptions(q, rows)])
                more = search.solve_sliced(search.checker, support, deadline, lambda: None)
                assert more is not None
                if not more:
                    break
                certificate = search.exact.witness(set(search.checker.get_model()))
            search.exclude_last_witness(certificate)
    raise TimeoutError("toy enumeration")


def toy_checks(deadline):
    rng = Random(TOY_SEED)
    expected = {(row["cards"], row["width"], row["condition"]): row["keyset_sha256"]
                for row in read(ROOT / "results/supportfirst_1595_20261122/TOYS_-135.json")["tests"]}
    tests = []
    for n in (5, 6, 7):
        for width in (4, 8):
            plant = toy(n, 2 if n == 5 else 1, width, rng)
            wanted, count = brute(plant, width)
            assert wanted
            cases = [(plant, wanted, count, "plant")]
            for delta in range(1, n):
                changed = plant.ciphertext[0].copy()
                changed[-1] = (changed[-1] + delta) % n
                impossible = LayoutCase(n, plant.a, {}, {}, [changed, *plant.ciphertext[1:]],
                                        plant.crib, "-", "-", plant.readers)
                no_keys, count = brute(impossible, width)
                if not no_keys:
                    break
            else:
                raise AssertionError("no impossible last-symbol mutation")
            cases.append((impossible, no_keys, count, "impossible"))
            for case, keys, count, name in cases:
                derived = derive(case, width)
                for _, rows in keys:
                    verify_key(derived, rows, n)
                for prefix in (-1, -135):
                    assert enumerate_keys(case, width, deadline, prefix, derived["clauses"]) == keys, (
                        n, width, name, prefix)
                fingerprint_hash = sha256(json.dumps(sorted(keys), separators=(",", ":")).encode()).hexdigest()
                assert fingerprint_hash == expected[n, width, name], (n, width, name)
                tests.append(dict(cards=n, width=width, condition=name, clauses=len(derived["clauses"]),
                                  brute_move_tuples=count, matching_keys=len(keys),
                                  keyset_sha256=fingerprint_hash, projection_prefixes=[-1, -135]))
    return dict(seed=TOY_SEED, tests=tests)


def generate_packets():
    stage0 = read(OUT / "STAGE0.json")
    inputs, keys = stage0["inputs"], stage0["grading_keys"]
    checks = {}
    for tag, width in WIDTHS.items():
        packet = ROOT.parent / inputs[tag]["path"]
        pin(packet, inputs[tag])
        case = load_case(packet)
        derived = derive(case, width)
        clauses = derived["clauses"]
        audit = None
        if tag in keys:
            key_path = ROOT.parent / keys[tag]["path"]
            pin(key_path, keys[tag])
            key = read(key_path)
            replay = physical(read(packet), key, width)
            audit = dict(replay=replay, **verify_key(derived, key["T"], case.n))
        path = WORK / f"clauses_{tag}.json"
        write(path, clauses)
        stats = {k: v for k, v in derived.items() if k not in {"clauses", "baseline_units", "final_units"}}
        checks[tag] = dict(pin=dict(path=str(path.relative_to(ROOT.parent)), **digest(path)), clause_count=len(clauses), grading=audit,
                           **stats)
        print(tag, len(clauses), audit, flush=True)
    return checks


if __name__ == "__main__":
    ctypes.CDLL(None).pthread_set_qos_class_self_np(9, 0)
    mode, output, start, cap = sys.argv[1:]
    try:
        data = toy_checks(float(start) + float(cap) - .5) if mode == "toys" else dict(packets=generate_packets())
        write(Path(output), dict(status="PASS", **data))
    except AssertionError as error:
        if "PATH-UNSOUND" not in str(error):
            raise
        write(Path(output), dict(status="PATH-UNSOUND", error=str(error)))
