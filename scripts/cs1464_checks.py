"""Exhaustive seven-card and full-size planted checks for arbitrary-position cribs."""
from dataclasses import replace
from functools import cache
from itertools import permutations, product
from pathlib import Path
from random import Random
import sys

from pysat.solvers import Cadical300

from cg1426_pool import MeteredFormula
from nm1399_run import decrypt, encrypt, legal_row, physical
from sc1409_replay_io import Case, parse, pin, read, text_hash, write
from sc1409_replay_sat import TRUE, awake
from to1442_model import Root

from cs1464_common import Job, OUT, PYTHON, WORK, checkpoint, group, require_frozen, setup
from cs1464_engine import BlockPool, blocks_present, opening_length, solve
from cs1464_inputs import PLANTS, RUNGS, packet_path, positions, reframe
from cs1464_preflight import old


@cache
def banks(readers):
    return [[list(row) for row in permutations(range(7)) if legal_row(row, 7, readers, letter)]
            for letter in range(len(readers))]


def frozen_key(q, moves):
    return tuple(q), tuple(map(tuple, moves))


def brute_force(case):
    observed = {}
    slots = [slot for slot in range(case.n) if slot not in case.names]
    unused = sorted(set(range(case.n)) - set(case.names.values()))
    rows = banks(tuple(case.readers))
    for values in permutations(unused):
        mapping = case.names | dict(zip(slots, values, strict=True))
        q = [mapping[i] for i in range(case.n)]
        if any(q[case.readers[crib[0]]] != line[0]
               for crib, line in zip(case.crib, case.ciphertext, strict=True)):
            continue
        for moves in product(*rows):
            try:
                text = decrypt(case.packet(), q, moves)
            except KeyError:
                continue
            if all(x is None or x == y for cr, pt in zip(case.crib, text, strict=True)
                   for x, y in zip(cr, pt, strict=True)):
                observed[frozen_key(q, moves)] = tuple(map(tuple, text))
    return observed


def export(case, rooter, name):
    prefix_only = replace(case, crib=[row[:opening_length(row)] + [None] * (len(row) - opening_length(row))
                                      for row in case.crib])
    return rooter(prefix_only, WORK / "inputs" / name)


def encode(solver, case, root):
    model = BlockPool(MeteredFormula(solver), case, root, 0)
    model.prepare("A")
    return model


def exhaust(case, root):
    observed = {}
    with Cadical300() as solver:
        model = encode(solver, case, root)
        while solver.solve():
            values = set(solver.get_model())
            key, pushes = model.candidate(values)
            text, failures = model.trace(key, pushes, values)
            assert not failures
            physical(case.packet(), key, text, case.names, case.moves)
            signature = frozen_key(key["q"], key["T"])
            assert signature not in observed
            observed[signature] = tuple(map(tuple, text))
            model.block(key, pushes)
    return observed


def toys(freeze):
    spec = freeze["exactness"]
    rng = Random(spec["seed"])
    rooter = Root(old.verified(freeze["endpoint_library"]))
    reference = parse(packet_path("opened_en0", "38", "B"))
    receipts = []
    wrong = None
    for trial in range(spec["toys"]):
        n, a = 7, 2 if trial % 3 else 3
        slots = list(range(n))
        q = rng.sample(slots, n)
        names = dict(zip(range(2 if a == 2 else 4), q))
        case = Case(n, a, names, {0: slots}, [], [], reference.lm, reference.source_model)
        moves = [rng.choice(bank) for bank in banks(tuple(case.readers))]
        # Some toys deliberately leave one row unused so several legal keys
        # can share a text. Other toys use the full alphabet.
        a_used = a - 1 if trial % 6 == 0 else a
        sizes = [rng.randint(20, 25) for _ in range(1 + trial % 2)]
        text = [[rng.randrange(a_used) for _ in range(size)] for size in sizes]
        case.ciphertext = encrypt(case.packet(), q, moves, text)
        plant = dict(q=q, T=moves, plaintext=text)
        mask = [positions(size, RUNGS["38"])["B"] for size in sizes]
        case = reframe(replace(case, crib=text), plant, mask)
        assert blocks_present(case)
        root = export(case, rooter, f"toy_{trial}")
        expected = brute_force(case)
        assert frozen_key(q, moves) in expected
        actual = exhaust(case, root)
        assert actual == expected, (trial, len(actual), len(expected))
        # Check the production lazy enumeration as well as the full key set.
        dest = WORK / "outputs" / f"toy_lazy_{trial}.json"
        start = awake()
        solve(case, root, dest, start + 10, 0, start, start, "adaptive")
        result = read(dest)
        texts = {text_hash(line) for line in actual.values()}
        assert result["status"] == "EXHAUSTED"
        assert {row["text_sha256"] for row in result["certificates"]} == texts
        receipts.append(dict(trial=trial, messages=len(sizes), keys=len(actual), texts=len(texts),
                             interior_units=result["topology"]["interior_crib_units"]))

        if wrong is None:
            message, at = 0, mask[0][-1]
            bad = [row.copy() for row in case.crib]
            assert at > opening_length(bad[0])
            bad[message][at] = (bad[message][at] + 1) % a
            altered = replace(case, crib=bad, names=dict(enumerate(q)), moves=dict(enumerate(moves)))
            wrong_root = export(altered, rooter, "toy_wrong")
            assert wrong_root["status"] == "ROOT_COMPLETE"
            assert not exhaust(altered, wrong_root)
            wrong = dict(trial=trial, message=message+1, position=at, status="UNSAT")
    assert wrong and max(row["keys"] for row in receipts) > 1
    write(WORK / "outputs/check_toys.json", dict(cases=receipts, wrong_late_letter=wrong))


def member(label, freeze):
    rooter = Root(old.verified(freeze["endpoint_library"]))
    truth = read(WORK / "answers" / f"{label}.json")
    result = {}
    for rung in RUNGS:
        case = parse(old.verified(freeze["packets"][label][rung]["B"]))
        physical(case.packet(), truth, truth["plaintext"], case.names, case.moves)
        fixed = replace(case, names=dict(enumerate(truth["q"])), moves=dict(enumerate(truth["T"])))
        root = export(fixed, rooter, f"member_{label}_{rung}")
        assert root["status"] == "ROOT_COMPLETE"
        with Cadical300() as solver:
            model = encode(solver, fixed, root)
            assert solver.solve()
            values = set(solver.get_model())
            key, pushes = model.candidate(values)
            text, bad = model.trace(key, pushes, values)
            assert not bad and text == truth["plaintext"]
            assert all(model.letters[e][model.known[e]] != TRUE for e in model.late_known)
            assert all(key[k] == truth[k] for k in ("q", "T"))
        result[rung] = dict(known=sum(letter is not None for row in case.crib for letter in row),
                            interior_units=len(model.late_known), exact_messages=len(text))
    write(WORK / "outputs" / f"check_{label}.json", result)


def canonical(record, skip):
    if isinstance(record, dict):
        return {k: canonical(v, skip) for k, v in record.items() if k not in skip}
    if isinstance(record, list):
        return [canonical(v, skip) for v in record]
    return record


def checks():
    setup()
    freeze = require_frozen()
    for spec in [freeze["stage0"], *freeze["implementation"]]:
        old.verified(spec)
    checkpoint("STAGE1_CHECKS_START", status="CHECKING")
    checked = lambda name, cap, *args: Job(name, cap, lambda _: [PYTHON, "-B", __file__, *args])
    jobs = [checked("check_toys", 300, "toys")]
    jobs += [checked(f"check_{label}", 120, "member", label) for label in PLANTS]
    timings = group(jobs)
    assert all(row["returncode"] == 0 for row in timings.values())
    comparisons = {}
    for tag, specs in freeze["stored_prefix_checks"].items():
        packet, root, historical = (old.verified(specs[k]) for k in ("packet", "root", "historical"))
        case = parse(packet)
        assert not blocks_present(case)
        # Coincident blocks and prefixes present the same observation list.
        assert packet.read_bytes() == packet_path(f"opened_{tag}", "38", "P").read_bytes()
        outputs = {arm: WORK / "outputs" / f"identity_{tag}_{arm}.json" for arm in ("old", "blocks")}
        cap = freeze["budget"]["compatibility"]
        legacy = Job(f"identity_{tag}_old", cap, lambda begin: [
            PYTHON, "-B", "scripts/cg1426_pool.py", "solve", "B", packet, root, outputs["old"],
            begin + cap - .8, 1, begin, "adaptive"])
        blocks = Job(f"identity_{tag}_blocks", cap, lambda begin: [
            PYTHON, "-B", "scripts/cs1464_engine.py", "solve", packet, root, outputs["blocks"],
            begin + cap - .8, 1, begin])
        timing = group([legacy, blocks])
        assert all(row["returncode"] == 0 for row in timing.values())
        before, after = (read(outputs[arm]) for arm in ("old", "blocks"))
        skip = freeze["exactness"]["search_volatile_fields"]
        assert before["status"] == after["status"] == "TEXT_LIMIT", (tag, before["status"], after["status"])
        stable = outputs["blocks"].with_suffix(".canonical.json")
        old_stable = outputs["old"].with_suffix(".canonical.json")
        write(stable, canonical(after, skip))
        write(old_stable, canonical(before, skip))
        assert stable.read_bytes() == old_stable.read_bytes()
        first = read(historical)["certificates"][0]
        assert canonical(first, skip) == canonical(after["certificates"][0], skip)
        comparisons[tag] = dict(output=pin(stable), old=pin(old_stable), historical=pin(historical), timings=timing)
    checkpoint("STAGE1", status="PASS", toys=read(WORK / "outputs/check_toys.json"),
               planted={label: read(WORK / "outputs" / f"check_{label}.json") for label in PLANTS},
               timings=timings, coincident_masks=comparisons)


if __name__ == "__main__":
    if len(sys.argv) == 1:
        checks()
    elif sys.argv[1] == "toys":
        toys(read(OUT / "FREEZE.json"))
    else:
        member(sys.argv[2], read(OUT / "FREEZE.json"))
