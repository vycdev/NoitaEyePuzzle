"""Compare the bounded SAT union with literal tiny W4 key enumeration."""

from itertools import combinations, permutations, product
from random import Random

from ep1681_worker import suffix_touches
from fm1577_common import awake
from ore1638_checks import literal_emit, literal_read
from pr1688_search import ranked_rows, search_pair


def tiny(library, stop):
    rng = Random(16880001)
    cases = []
    stream = library.with_name("tiny-pair.bin")
    n, a, sites = 4, 3, [0, 1, 3]
    rows = list(map(list, permutations(range(n))))
    for attempt in range(1, 2001):
        if len(cases) == 4:
            break
        q = rng.sample(range(n), n)
        truth = dict(q=q, T=rng.choices(rows, k=a))
        key = dict(q=q, T=[rng.choice(rows), rng.choice(rows), truth["T"][2]])
        if any(key["T"][i] == truth["T"][i] for i in (0, 1)):
            continue
        target = [rng.choices(range(a), k=13) for _ in range(3)]
        cipher = literal_emit(target, truth, sites)
        known = [line[:2] + [None] * 11 for line in target]
        packet = dict(n=n, a=a, sites=sites, names=[], moves=[], crib=known, ciphertext=cipher)
        if literal_emit([line[:2] for line in target], key, sites) != [line[:2] for line in cipher]:
            continue
        fixed = [line.copy() for line in known]
        if len(cases) == 1:
            fixed[1] = target[1]
        if len(cases) == 2:
            cipher[0][0] = (cipher[0][0]+1) % n
        first, cuts, _ = suffix_touches(packet, key)
        expected, actual, witnesses, records = set(), {}, set(), []
        for pair in combinations(ranked_rows(packet, first, cuts)[1], 2):
            needs = fixed
            literal = set()
            for chosen in product(rows, repeat=2):
                trial = dict(q=q, T=key["T"].copy())
                changed = sum(key["T"][row] != value for row, value in zip(pair, chosen, strict=True))
                for row, replacement in zip(pair, chosen, strict=True):
                    trial["T"][row] = replacement
                text = literal_read(packet, trial, needs)
                if text is not None:
                    literal.add(tuple(map(bytes, text)))
                    if text == target:
                        witnesses.add(changed)
            local = {}
            report = search_pair(packet, key, needs, pair, library, min(stop, awake()+10), local, 200_000, stream)
            assert report["status"] == "COMPLETE" and set(local) == literal, (pair, report, len(literal))
            expected.update(literal)
            actual.update(local)
            records.append(report)
        assert set(actual) == expected
        if not cases and witnesses != {2}:
            continue
        if len(cases) == 2:
            assert not expected
        if expected:
            pair = next(record["pair"] for record in records if record["new_readings"])
            needs = fixed
            cap_check = search_pair(packet, key, needs, pair, library, min(stop, awake()+10), {}, 0, stream)
            assert cap_check["status"] == "OVERFLOW" and cap_check.get("pair_local_readings", cap_check["new_readings"]) == 1
        cases.append(dict(attempt=attempt, literal_keys=3*len(rows)**2, exact_union_size=len(actual),
                          planted_change_counts=sorted(witnesses), impossible=len(cases) == 2,
                          pair_results=records))
    assert len(cases) == 4 and awake() < stop
    return dict(status="PASS", cases=cases, literal_keys=sum(row["literal_keys"] for row in cases))
