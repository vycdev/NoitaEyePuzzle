"""Literal Cartesian enumeration for nine-body, small-deck practice packets."""

from itertools import combinations, permutations, product
from random import Random
from time import process_time


from fm1577_common import awake, decrypt, draw_row, utc, write
from ore1638_checks import literal_emit, literal_read
from tr1663_pool import Pool, WORK, search


def brute(packet, key, target):
    n, a = packet["n"], packet["a"]
    catalogue = [list(row) for row in permutations(range(n)) if sum(i != x for i, x in enumerate(row)) <= 4]
    texts, counts = set(), {}
    minimum = None
    for x, y in combinations(range(a), 2):
        rows = key["T"].copy()
        crop_count = count = 0
        for left, right in product(catalogue, repeat=2):
            rows[x], rows[y] = left, right
            candidate = dict(q=key["q"], T=rows)
            crop = literal_read(packet["crop"], candidate, packet["crop"]["crib"])
            if crop is None:
                continue
            crop_count += 1
            text = literal_read(packet, candidate, packet["crib"])
            if text is None:
                continue
            count += 1
            texts.add(tuple(map(bytes, text)))
            if text == target:
                changes = (left != key["T"][x]) + (right != key["T"][y])
                minimum = changes if minimum is None else min(minimum, changes)
        counts[x, y] = (crop_count, count)
    return texts, counts, minimum, len(catalogue)**2 * len(counts)


def toy(seed, errors):
    rng = Random(seed)
    n, a, sites = 5, 4, [0, 1, 2, 3]
    changed = rng.sample(range(a), errors)
    available = [x for x in range(a) if x not in changed]
    text, cuts = [], []
    for body in range(9):
        cut = rng.randrange(0 if body == 0 else 1, 5)
        cuts.append(cut)
        text.append([rng.choice(available) for _ in range(cut)] + [rng.randrange(a) for _ in range(5)])
    truth = dict(q=rng.sample(range(n), n), T=[draw_row(rng, n, "W4") for _ in sites])
    cipher = literal_emit(text, truth, sites)
    known = [line[:cut] + [None] * (len(line)-cut) for line, cut in zip(text, cuts, strict=True)]
    packet = dict(n=n, a=a, sites=sites, names=[], moves=[], ciphertext=cipher, crib=known)
    packet["crop"] = dict(packet, ciphertext=[line[:cut] for line, cut in zip(cipher, cuts, strict=True)],
                          crib=[line[:cut] for line, cut in zip(text, cuts, strict=True)])
    key = dict(q=truth["q"], T=truth["T"].copy())
    for x in changed:
        while key["T"][x] == truth["T"][x]:
            key["T"][x] = draw_row(rng, n, "W4")
    assert decrypt(packet["crop"]["ciphertext"], key["q"], key["T"], sites) == packet["crop"]["crib"]
    return packet, key, text


def run(output):
    started, cpu = awake(), process_time()
    records = []
    for i, errors in enumerate((0, 1, 2, 0, 1, 2)):
        seed = 1663000 + i
        packet, key, text = toy(seed, errors)
        expected, counts, minimum, tested = brute(packet, key, text)
        assert minimum == errors, (seed, minimum)
        stream = WORK / f"tmp/toy-{i}.bin"
        result = search(packet, key, stream, awake() + 20)
        assert result["status"] == "COMPLETE"
        pool = Pool(stream, packet, key, result["distinct_texts"])
        observed = set()
        for index in range(result["distinct_texts"]):
            certificate = pool.candidate(index)
            assert literal_emit(certificate["plaintext"], certificate, packet["sites"]) == packet["ciphertext"]
            observed.add(tuple(map(bytes, certificate["plaintext"])))
        assert observed == expected and len(observed) == result["distinct_texts"]
        assert counts == {(r["x"], r["y"]): (r["crop_keys"], r["full_keys"]) for r in result["pair_records"]}
        overflow = search(packet, key, stream.with_suffix(".overflow"), awake() + 20, cap=0)
        assert overflow["status"] == "OVERFLOW" and overflow["distinct_texts"] == 1
        expired = search(packet, key, stream.with_suffix(".expired"), awake() - 1)
        assert expired["status"] == "TIME_CAP" and expired["pairs_complete"] == 0
        records.append(dict(seed=seed, planted_wrong_rows=errors, min_rows_for_planted_text=minimum,
                            pairs=result["pairs_complete"], keys_tested=tested, distinct_texts=len(expected),
                            crop_keys=result["crop_keys"], full_keys=result["full_keys"]))
    write(output, dict(utc=utc(), status="PASS", cases=records, overflow_cases=6, deadline_cases=6,
                       awake_seconds=awake()-started, cpu_seconds=process_time()-cpu,
                       literal_keys=sum(x["keys_tested"] for x in records)))


if __name__ == "__main__":
    run(WORK / "tmp/toys.json")
