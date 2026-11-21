"""Build predetermined assumption packets and audit their exact finite key sets."""

from collections import Counter
from dataclasses import replace
from itertools import chain
from math import comb
from pathlib import Path
from random import Random
import sys

from cl1466_checks import toy_root
from cl1466_engine import LayoutCase, load_case
from ds1484_checks import banks, signature
from ds1484_packets import encrypt, legal_row
from dt1568_prepare import write_case
import kn25_1493_eager as eager
from mp1575_runtime import WORK
from mp1575_worker import assumptions, audit_key, build, solver_type
from rd1572_toys import exhaustive_keys, fixture
from sc1409_replay_io import native_input, pin, read, write
from sc1409_replay_sat import FALSE
from sc1409_sat import FixedValues, SEED
from cg1426_pool import ProjectedModel

WRONG_SEED = 15754310
NULL_SEED = 15754398


def uniform_wrong(rng, n, readers, letter, forbidden):
    """Sample uniformly over legal rows after excluding the given true row."""
    if letter == 0:
        return forbidden.copy()
    triangles, doubles = 2 * comb(n, 3), 3 * comb(n, 4)
    while True:
        category = rng.randrange(1 + triangles + doubles)
        row = list(range(n))
        if 1 <= category <= triangles:
            a, b, c = rng.sample(range(n), 3)
            row[a], row[b], row[c] = b, c, a
        elif category > triangles:
            a, b, c, d = rng.sample(range(n), 4)
            row[a], row[b], row[c], row[d] = b, a, d, c
        if row != forbidden and legal_row(row, letter, readers, n):
            return row


def arm_specs(n):
    case = load_case(WORK / "inputs" / f"{n}-en-full.json")
    truth = read(WORK / "answers" / f"{n}-en.json")
    assert case.crib == truth["plaintext"] and len(case.crib) == 9
    counts = Counter(chain.from_iterable(case.crib))
    assert counts.total() == 1027
    frequent = sorted(counts, key=lambda x: (-counts[x], x))
    rare = sorted(counts, key=lambda x: (counts[x], x))
    rows = truth["T"]
    by_letter = lambda letters: [[x, rows[x]] for x in letters]
    specs = {
        "names": dict(kind="true", names=list(enumerate(truth["q"]))),
        "all": dict(kind="true", rows=by_letter(range(case.a))),
    }
    for k in (2, 5, 10, 15):
        specs[str(k)] = dict(kind="true", rows=by_letter(frequent[:k]))
    if n == 43:
        rng = Random(WRONG_SEED)
        wrong = [[x, uniform_wrong(rng, n, case.readers, x, rows[x])] for x in frequent[:10]]
        assert all((x in case.moves) == (row == rows[x]) for x, row in wrong)
        specs["rare10"] = dict(kind="true", rows=by_letter(rare[:10]))
        specs["wrong10"] = dict(kind="wrong", rows=wrong)
        specs["null"] = dict(kind="true", rows=specs["all"]["rows"])
    pins = {}
    for label, spec in specs.items():
        dest = WORK / "arms" / f"{n}-A-{label}.json"
        write(dest, spec)
        pins[label] = pin(dest)
    return dict(frequencies=dict(sorted(counts.items())), frequent=frequent, rare=rare,
                fixed_letters=sorted(case.moves), unused_letters=sorted(set(range(case.a)) - counts.keys()),
                arms=pins)


def shuffle_text():
    case = load_case(WORK / "inputs/43-en-full.json")
    masked = load_case(WORK / "inputs/43-en-7_8.json")
    assert masked.ciphertext == case.ciphertext
    rng = Random(NULL_SEED)
    text, counts = [], []
    for line, mask in zip(case.crib, masked.crib, strict=True):
        end = mask.index(None)
        assert line[:end] == mask[:end] and all(x is None for x in mask[end:])
        suffix = line[end:]
        changed = suffix.copy()
        rng.shuffle(changed)
        counts.append(dict(kept=end, eligible=len(suffix),
                           changed=sum(a != b for a, b in zip(suffix, changed, strict=True))))
        text.append(line[:end] + changed)
    assert sum(row["eligible"] for row in counts) == 128 and text != case.crib
    result = replace(case, crib=text, lm=str((WORK / "assets/lm_en.bin").resolve()),
                     source_model=str((WORK / "assets/S_en.bin").resolve()))
    packet = WORK / "inputs/43-en-null.json"
    prefix = packet.with_suffix(".prefix.txt")
    write_case(result, packet)
    native_input(result, prefix, 60)
    return dict(seed=NULL_SEED, by_message=counts, packet=pin(packet), prefix=pin(prefix))


def enumerate_formula(case, root, variant, spec):
    results = {}
    with solver_type(variant)() as solver:
        solver.configure({"seed": SEED})
        model = build(solver, case, root, variant)
        given, missing = assumptions(model, spec)
        if spec.get("kind") != "wrong":
            assert not missing and FALSE not in given
        while solver.solve(assumptions=given):
            key, pushes = eager.decode(model, ProjectedModel(FixedValues(solver)))
            audit_key(key, spec)
            sig = signature(key["q"], key["T"])
            assert sig not in results
            results[sig] = tuple(map(tuple, key["plaintext"]))
            model.block(key, pushes)
    return results, len(given), missing


def ambiguous_toy(n):
    seed = 15750100 + n
    rng = Random(seed)
    readers = [0, n // 2]
    q = rng.sample(range(n), n)
    moves = [list(range(n)) for _ in readers]
    text = [[0, 1, 0]]
    names = {s: g for s, g in enumerate(q) if s < n - 2}
    case = LayoutCase(n, 2, names, {0: moves[0]}, encrypt(text, q, moves, readers),
                      text, "-", "-", readers)
    return seed, case, dict(q=q, T=moves, plaintext=text)


def matches(sig, spec):
    q, rows = sig
    return (all(q[s] == g for s, g in spec.get("names", []))
            and all(rows[x] == tuple(row) for x, row in spec.get("rows", [])))


def toys(output):
    results = []
    for n in (7, 9):
        cases = [fixture(n, trial) for trial in range(4)] + [ambiguous_toy(n)]
        for trial, (seed, case, key) in enumerate(cases):
            valid = exhaustive_keys(case)
            planted = signature(key["q"], key["T"])
            assert planted in valid
            letter = 1
            possible = {sig[1][letter] for sig in valid}
            wrong = sorted(set(banks(n, tuple(case.readers))[letter]) - possible)
            wrong = list(Random(seed + 1575).choice(wrong))
            specs = {
                "none": {},
                "names": dict(names=list(enumerate(key["q"]))),
                "one_row": dict(rows=[[letter, key["T"][letter]]]),
                "all_rows": dict(rows=list(enumerate(key["T"]))),
                "both": dict(names=list(enumerate(key["q"])), rows=list(enumerate(key["T"]))),
                "wrong": dict(kind="wrong", rows=[[letter, wrong]]),
            }
            root = toy_root(case)
            trial_rows = {}
            for label, spec in specs.items():
                expected = {sig: text for sig, text in valid.items() if matches(sig, spec)}
                assert (not expected) if label == "wrong" else (planted in expected)
                row = dict(expected=len(expected))
                for variant in ("stock", "compact"):
                    actual, literals, missing = enumerate_formula(case, root, variant, spec)
                    assert actual == expected, (n, trial, label, variant)
                    row[variant] = dict(keys=len(actual), literals=literals, absent=missing)
                trial_rows[label] = row
            if trial == 4:
                assert 1 < trial_rows["all_rows"]["expected"] < len(valid)
                assert trial_rows["names"]["expected"] < len(valid)
            results.append(dict(cards=n, trial=trial, seed=seed, legal_wrong_row=wrong,
                                wrong_rejected_without_missing_arc=not trial_rows["wrong"]["stock"]["absent"],
                                arms=trial_rows))
    write(output, dict(status="PASS", fixtures=results, enumeration_checks=12 * len(results)))


if __name__ == "__main__":
    toys(Path(sys.argv[1]))
