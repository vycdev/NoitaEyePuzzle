"""Independent literal oracles for the bounded two-row search."""

from itertools import permutations, product
from random import Random

import numpy as np

from fm1577_common import awake, replay
from ore1638_checks import legal_witness, literal_emit, literal_read
from ps1690_stream import Readings
from tk1693_search import exact_top


def literal_scores(readings, packet, table):
    if not readings:
        return []
    baseline, *others = readings
    varies = [[{line[b][p] for line in others} - {first} != set()
               for p, first in enumerate(body)] for b, body in enumerate(baseline)]
    ends = [(b, p) for b, body in enumerate(packet["crib"]) for p in range(4, len(body))
            if body[p] is None and any(varies[b][p-4:p+1])]
    scores = []
    for reading in readings:
        total = 0.0
        for b, p in ends:
            gram = 0
            for x in reading[b][p-4:p+1]:
                gram = gram*27 + x
            total += float(table[gram])
        scores.append((total/len(ends) if ends else None, reading))
    return sorted(scores, key=lambda x: -(x[0] or 0.0))


def tiny(stop):
    rng = Random(16930001)
    table = np.zeros(27**5)
    for letters in product(range(3), repeat=5):
        index = 0
        for x in letters:
            index = index*27 + x
        table[index] = -rng.randint(1, 80)/7
    rows = list(map(list, permutations(range(4))))
    result = []
    for attempt in range(1000):
        if len(result) == 12:
            break
        suffix = len(result) % 2 == 1
        single = len(result) in (6, 7)
        empty = len(result) in (8, 9)
        q = rng.sample(range(4), 4)
        key = dict(q=q, T=rng.choices(rows, k=3))
        truth = dict(q=q, T=rng.choices(rows, k=2)+[key["T"][2]])
        text = [([0, 2] if suffix else [0, 1]) + rng.choices(range(3), k=7) for _ in range(2)]
        sites = [0, 1, 3]
        cipher = literal_emit(text, truth, sites)
        if empty:
            cipher[0][0] = (cipher[0][0]+1) % 4
        crib = [body[:2]+[None]*7 for body in text]
        fixed = [body.copy() for body in crib]
        if single:
            fixed[0] = text[0]
        packet = dict(n=4, a=3, sites=sites, crib=crib, ciphertext=cipher)
        readings = {}
        for left, right in product(rows, repeat=2):
            literal = literal_read(packet, key | dict(T=[left, right, key["T"][2]]), fixed)
            if literal is not None:
                reading = tuple(map(bytes, literal))
                readings.setdefault(reading, set()).add((tuple(left), tuple(right)))
        if empty != (not readings) or (single and len(readings) != 1) or (
                not empty and not single and len(readings) < 2):
            continue
        pool = Readings(packet)
        pool.scoring_fixed = fixed
        if len(result) % 3 == 0 and readings:
            reading, witnesses = next(iter(readings.items()))
            pool[reading] = tuple(zip((0, 1), min(witnesses), strict=True))
        run = exact_top(dict(packet=packet, key=key), fixed, (0, 1), pool, stop, table)
        oracle = literal_scores(readings, packet, table)
        assert run["status"] == "COMPLETE", run
        assert [row["score"] for row in run["top"]] == [value for value, _ in oracle[:2]], (attempt, run)
        assert len({row["sha256"] for row in run["top"]}) == min(2, len(readings))
        for row in run["top"]:
            certificate = row["certificate"]
            reading = tuple(map(bytes, certificate["plaintext"]))
            assert readings.get(reading) and (row["score"], reading) in oracle
            assert tuple(tuple(row) for row in certificate["T"][:2]) in readings[reading]
            assert literal_read(packet, certificate, fixed) == certificate["plaintext"]
        result.append(dict(case=len(result), test_case=attempt, suffix_only=suffix, readings=len(readings),
                           scores=[row["score"] for row in run["top"]], pair_assignments=len(rows)**2,
                           bound_search=run.get("bound_search")))
        assert awake() < stop
    assert len(result) == 12
    return dict(status="PASS", cases=result, literal_pair_assignments=sum(r["pair_assignments"] for r in result))


def known(packet, answer):
    assert legal_witness(packet, answer) == replay(packet, answer, "W4") == 9
    assert literal_emit(answer["plaintext"], answer, packet["sites"]) == packet["ciphertext"]
    return dict(status="PASS", round_trips=9, letters=sum(map(len, answer["plaintext"])))


def diagnostic(request, stop):
    """Recreate the complete 1688 extra pair whose receipt only listed a count."""
    from pr1688_search import pair_search
    from ps1648_selector import load_model
    from ps1690_stream import score_pool
    from sr1652_pool import HIST
    from tk1693_search import LIB

    packet, key, fixed, pair = (request[field] for field in ("packet", "key", "fixed", "pair"))
    literal = Readings(packet)
    literal.scoring_fixed = fixed
    old = pair_search(packet, key, fixed, tuple(pair), LIB/"deadline.dylib", stop, literal, 200_000)
    assert old["status"] == "COMPLETE" and len(literal) == 31552, old
    empty = Readings(packet)
    empty.scoring_fixed = fixed
    model = load_model(HIST/"model_fi.ngram.gz")
    expected, _ = score_pool(literal, model, packet, key, fixed, stop)
    new = exact_top(request, fixed, tuple(pair), empty, stop, model[5])
    assert new["status"] == "COMPLETE", new
    old_row, new_row = expected["5"], new["profiles"]["5"]
    assert old_row["best"] == new_row["best"]
    assert all(old_row["evidence"][name] == new_row["evidence"][name]
               for name in ("best", "lead", "variable_letters", "scored_letters"))
    return dict(status="PASS", distinct_readings=len(literal), matched_scores=True, matched_witness=True,
                score=new_row["evidence"]["best"], bound_search=new["bound_search"],
                materialized_seconds=old["seconds"], projection_seconds=new["domain"]["seconds"])


def materialized_top(items, stop):
    """Sort independently scored, archived complete pools and compare both ranks."""
    from hashlib import sha256
    from pathlib import Path

    from fm1577_common import read
    from ps1648_selector import load_model
    from sr1652_pool import HIST
    from tk1693_search import base_index, base_leaders, base_mask, flags_for_order

    model = load_model(HIST/f"model_{items['language']}.ngram.gz")[5]
    checks = {}
    for item in items["pools"]:
        request = read(item["request"])
        packet, key = request["packet"], request["key"]
        pool = Readings.load(Path(item["pool"]))
        old = read(item["old"])
        tails, signatures = base_index(pool)
        count = len(signatures)
        assert count == old["profiles"]["5"]["evidence"]["candidates"]
        lengths = tuple(map(len, packet["crib"]))
        width = sum(lengths)
        ends = np.zeros(width, dtype=bool)
        values = np.empty(count, dtype=np.float64)

        def restore(signature):
            return b"".join(prefix+tails[b][code] for b, (prefix, code) in enumerate(
                zip(pool.prefixes, pool.indices.unpack(signature), strict=True)))

        if count > 1:
            sample = np.frombuffer(restore(signatures[0]), dtype=np.uint8)
            variable = np.zeros(width, dtype=bool)
            for lo in range(0, count, 4096):
                matrix = np.frombuffer(b"".join(map(restore, signatures[lo:lo+4096])),
                                       dtype=np.uint8).reshape(-1, width)
                variable |= (matrix != sample).any(axis=0)
            position = 0
            for body in packet["crib"]:
                for end in range(4, len(body)):
                    at = position + end
                    ends[at] = body[end] is None and any(variable[at-4:at+1])
                position += len(body)
            assert int(ends.sum()) == old["profiles"]["5"]["evidence"]["scored_letters"]
            end_indices = np.flatnonzero(ends)
            for lo in range(0, count, 4096):
                matrix = np.frombuffer(b"".join(map(restore, signatures[lo:lo+4096])),
                                       dtype=np.uint8).reshape(-1, width)
                total = np.zeros(len(matrix))
                for end in end_indices:
                    codes = matrix[:, end-4:end+1].astype(np.int32) @ np.array([27**4, 27**3, 27**2, 27, 1])
                    total += model[codes]
                values[lo:lo+len(matrix)] = total / len(end_indices)
        indices = list(map(int, np.argsort(-values, kind="stable")[:2])) if count > 1 else list(range(count))
        expected = [(float(values[i]) if count > 1 else None, signatures[i]) for i in indices]
        if "new" in item:
            latest = False
            selected = read(item["new"])["top"]
        else:
            latest = item["latest"]
            variable, _ = base_mask(pool, tails, signatures)
            score_mask = flags_for_order(packet, variable)
            got = base_leaders(pool, tails, signatures, score_mask, model, stop)
            selected = [dict(score=value if count > 1 else None,
                             certificate=pool.candidate(packet, key, sig, tails, latest))
                        for value, sig in got]
        oracle = [dict(score=value, certificate=pool.candidate(packet, key, signature, tails, latest))
                  for value, signature in expected]
        assert len(oracle) == len(selected)
        assert oracle == [{k:v for k,v in row.items() if k != "sha256"} for row in selected], item["label"]
        checks[item["label"]] = dict(count=count, scores=[r["score"] for r in oracle],
            keys_sha256=[sha256(bytes(r["certificate"]["q"])+b"".join(map(bytes, r["certificate"]["T"]))).hexdigest()
                         for r in oracle])
        assert awake() < stop
    return dict(status="PASS", cases=checks)
