"""Independent literal oracles for the bounded two-row search."""

from itertools import permutations, product
from random import Random

import numpy as np

from fm1577_common import awake, replay
from ore1638_checks import legal_witness, literal_emit, literal_read
from ps1690_stream import Readings
from fb1701_search import exact_top as predecessor
from rf1706_search import exact_top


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
    from rf1706_search import LIB
    import fb1701_search
    fb1701_search.LIB = LIB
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
        request = dict(packet=packet, key=key)
        run = exact_top(request, fixed, (0, 1), pool, stop, table)
        legacy = predecessor(request, fixed, (0, 1), pool, stop, table)
        for field in ("top", "profiles", "absolute"):
            assert run[field] == legacy[field], (attempt, field, run, legacy)
        from tk1693_selector import decide
        rule = dict(stock=dict(null_margin=0, min_nulls=1, min_variable=1, min_lead=0.1),
                    absolute=dict(min_mean_log2_bits=-5.45718828602887), threshold=1.574744)
        for refs in ([], [{"best": -12}], [{"best": 0}]):
            assert decide(run, refs, rule) == decide(legacy, refs, rule)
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
        from fb1701_bound import layout, opened_bodies, static_upper
        from sr1652_rule import suffix_scores

        opened = opened_bodies(fixed, fixed)
        _, _, report = layout(packet, fixed, opened, table)
        root = static_upper(report)
        maximum = max((min(float(suffix_scores(table, np.frombuffer(line, dtype=np.uint8)[None, :], packet["crib"][b])[0])
                           for b, line in enumerate(reading) if b in opened)
                       for reading in readings), default=None)
        assert maximum is None or root >= maximum
        request = dict(packet=packet, key=key)
        cutoff = maximum + 1e-6 if maximum is not None else -5
        refutation = exact_top(request, fixed, (0, 1), pool, stop, table, floor=cutoff, silence_only=True)
        both = exact_top(request, fixed, (0, 1), pool, stop, table, floor=cutoff)
        assert both["floor_proof"]["status"] == "FLOOR_SILENT" and both["top"] == run["top"]
        assert refutation["status"] == "FLOOR_SILENT", refutation
        bound = refutation["floor_proof"]["upper_bits"]
        assert maximum is None or (bound is not None and bound >= maximum), refutation
        if maximum is not None:
            possible = exact_top(request, fixed, (0, 1), pool, stop, table, floor=maximum, silence_only=True)
            assert possible["status"] == "POSSIBLE", possible
        result.append(dict(case=len(result), test_case=attempt, suffix_only=suffix, readings=len(readings),
                           scores=[row["score"] for row in run["top"]], selector_checks=3, same_keys=True, pair_assignments=len(rows)**2,
                           literal_body_maximum_bits=maximum, static_upper_bits=root,
                           certified_upper_bits=bound, cutoff_bits=cutoff,
                           bound_search=run.get("bound_search")))
        assert awake() < stop
    assert len(result) == 12
    return dict(status="PASS", cases=result, literal_pair_assignments=sum(r["pair_assignments"] for r in result))



def stock_ranks(request, pool, stop):
    """Rank the complete one-row index by the unchanged adaptive score."""
    from hashlib import sha256

    from ps1648_selector import load_model
    from rf1706_search import base_index, base_leaders, base_mask, flags_for_order
    from sr1652_pool import HIST

    tails, readings = base_index(pool)
    mask, _ = base_mask(pool, tails, readings)
    ends = flags_for_order(request["packet"], mask)
    table = load_model(HIST/f"model_{request['language']}.ngram.gz")[5]
    best = base_leaders(pool, tails, readings, ends, table, stop)
    keys = [pool.candidate(request["packet"], request["key"], sig, tails,
                           latest=request["latest"]) for _, sig in best]
    return dict(count=len(readings), scores=[v if ends.any() else None for v, _ in best],
                keys_sha256=[sha256(bytes(key["q"])+b"".join(map(bytes, key["T"]))).hexdigest()
                              for key in keys])
