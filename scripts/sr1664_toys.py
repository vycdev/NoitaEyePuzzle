"""Compare projected suffix readings with literal row enumeration."""

from itertools import combinations, permutations, product
from random import Random
from time import process_time

from fm1577_common import awake, draw_row, read, utc, write
from ore1638_checks import literal_emit, literal_read
from sr1664_pool import Pool, search, WORK
from tr1663_toys import toy


def literal_sets(packet, key, target):
    n, a = packet["n"], packet["a"]
    legal = [list(row) for row in permutations(range(n)) if sum(i != x for i, x in enumerate(row)) <= 4]
    readings = [set(), set(), set()]
    answer_at = None
    tested = 0
    for k in range(3):
        for changed in combinations(range(a), k):
            other = [[row for row in legal if row != key["T"][x]] for x in changed]
            for replacements in product(*other):
                candidate = dict(q=key["q"], T=key["T"].copy())
                for x, row in zip(changed, replacements, strict=True):
                    candidate["T"][x] = row
                tested += 1
                decoded = literal_read(packet, candidate, packet["crib"])
                if decoded is not None:
                    readings[k].add(tuple(map(bytes, decoded)))
                    if decoded == target and answer_at is None:
                        answer_at = k
        if k:
            readings[k].update(readings[k-1])
    return readings, answer_at, tested


def crop_used_toy(seed):
    """Put both wrong rows at crop boundaries, where they can change later glyphs."""
    rng = Random(seed)
    n, a, sites = 5, 4, [0, 1, 2, 3]
    truth = dict(q=rng.sample(range(n), n), T=[draw_row(rng, n, "W4") for _ in sites])
    key = dict(q=truth["q"], T=truth["T"].copy())
    changes = rng.sample(range(a), 2)
    unchanged = [x for x in range(a) if x not in changes]
    cuts = []
    text = []
    for body in range(9):
        first = [rng.choice(unchanged) for _ in range(rng.randrange(5))] + [changes[body % 2]]
        cuts.append(len(first))
        text.append(first + [rng.randrange(a) for _ in range(5)])
    for x in changes:
        while key["T"][x] == truth["T"][x]:
            key["T"][x] = draw_row(rng, n, "W4")
    cipher = literal_emit(text, truth, sites)
    crib = [body[:cut] + [None] * (len(body)-cut) for body, cut in zip(text, cuts, strict=True)]
    return dict(n=n, a=a, sites=sites, names=[], moves=[], ciphertext=cipher, crib=crib), key, text


def reading_set(stream, packet, key, count, repairs=None):
    pool = Pool(stream, packet, key, count)
    observed = set()
    for i in range(count):
        certificate = pool.candidate(i)
        assert literal_emit(certificate["plaintext"], certificate, packet["sites"]) == packet["ciphertext"]
        assert literal_read(packet, certificate, packet["crib"]) == certificate["plaintext"]
        if repairs is not None:
            assert sum(x != y for x, y in zip(certificate["T"], key["T"], strict=True)) <= repairs
        observed.add(tuple(map(bytes, certificate["plaintext"])))
    assert len(observed) == count
    return observed


def validate(output):
    started, cpu = awake(), process_time()
    archived = read(WORK.parents[1] / "results/tworow770_1663_20261123/TOYS.json")["cases"]
    earlier = WORK.parent / "tworow770_1663/tmp"
    records = []
    for i in range(10):
        if i < len(archived):
            seed = archived[i]["seed"]
            packet, key, text = toy(seed, archived[i]["planted_wrong_rows"])
        elif i < 8:
            seed = 1664000 + i
            packet, key, text = toy(seed, 2)
        else:
            seed = 1664000 + i
            packet, key, text = crop_used_toy(seed)
        expected, minimum, tested = literal_sets(packet, key, text)
        if i < len(archived):
            assert minimum == archived[i]["min_rows_for_planted_text"]
            old = reading_set(earlier / f"toy-{i}.bin", packet, key, archived[i]["distinct_texts"])
            assert old == expected[2]
        elif i < 8:
            assert minimum == 2

        stream = WORK / f"tmp/toy-{i}.bin"
        for k in range(3):
            result = search(packet, key, stream.with_suffix(f".k{k}.bin"), awake()+20, repairs=k)
            assert result["status"] == "COMPLETE"
            observed = reading_set(stream.with_suffix(f".k{k}.bin"), packet, key, result["distinct_texts"], k)
            assert observed == expected[k], (seed, k, len(observed), len(expected[k]))
        assert expected[2]
        for cap in (0, len(expected[2])-1, len(expected[2])):
            result = search(packet, key, stream.with_suffix(f".cap{cap}.bin"), awake()+20, cap=cap)
            assert result["status"] == ("COMPLETE" if cap == len(expected[2]) else "OVERFLOW")
            assert result["distinct_texts"] == min(len(expected[2]), cap+1)
        result = search(packet, key, stream.with_suffix(".expired"), awake()-1)
        assert result["status"] == "TIME_CAP" and not result["distinct_texts"]
        records.append(dict(seed=seed, minimum_repairs=minimum,
                            both_wrong_rows_crop_absent=6 <= i < 8 or i in (2, 5),
                            both_wrong_rows_crop_used=i >= 8, literal_keys=tested,
                            distinct_readings_at_k=[len(x) for x in expected]))
    write(output, dict(status="PASS", utc=utc(), cases=records, reading_set_checks=30,
                       archived_stream_checks=6, below_cap_checks=20, exact_cap_checks=10,
                       expired_cases=10, literal_keys=sum(x["literal_keys"] for x in records),
                       awake_seconds=awake()-started, cpu_seconds=process_time()-cpu))


if __name__ == "__main__":
    validate(WORK / "tmp/toys.json")
