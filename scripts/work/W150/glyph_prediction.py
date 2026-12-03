"""Precommit glyph triples and test stochastic versus deterministic alias selection."""

import argparse
import bisect
import itertools
from collections import Counter
from functools import lru_cache
from itertools import accumulate
from math import comb

import prepare
import run
import shadows

GENERATED = prepare.GENERATED
RESULTS = prepare.RESULTS
FIRST = 2000
CASES = 32
ARMS = ("variable", "random_cuts", "aligned_emission", "deterministic_shadow")


def existing_intervals(edition, source):
    taken = {rune: [] for rune in source}
    for cohort in ("primary", "open", "menu"):
        book = prepare.read(GENERATED / f"{cohort}_{edition}_answer.json")
        for packet in book["packets"]:
            if packet["arm"] != "units":
                continue
            for window in packet["windows"]:
                rune, start, stop, _, _ = window["location"]
                taken[rune].append((start, stop))
    return taken


def words_in(crib, by_rune):
    words, ends = by_rune[crib.rune]
    i = bisect.bisect_right(ends, crib.start)
    j = bisect.bisect_left(ends, crib.stop)
    assert i == 0 or ends[i - 1] == crib.start
    remaining = crib.stop - (ends[j - 1] if j else 0)
    return words[i:j] + [words[j][:remaining]]


def extend_shadow(edition, by_glyph, quota, random):
    histogram = Counter(by_glyph.values())
    if sum(max(2, histogram[letter]) for letter in quota) > 83:
        return None
    pools = {letter: sorted(glyph for glyph, label in by_glyph.items() if label == letter)
             for letter in quota}
    available = [glyph for glyph in prepare.chart(random) if glyph not in by_glyph]
    for letter in prepare.ALPHABET[edition]:
        while len(pools[letter]) < 2:
            pools[letter].append(available.pop())
    while available:
        room = [letter for letter, current in pools.items() if len(current) < quota[letter]]
        pools[random.choice(room)].append(available.pop())
    assert sum(map(len, pools.values())) == 83 and all(2 <= len(pools[ch]) <= quota[ch] for ch in pools)
    assert all(glyph in pools[letter] for glyph, letter in by_glyph.items())
    return pools


def encode_homophone(window, pools, by_tag, random, arm):
    stable = window["blocks"]
    glyphs = window["glyphs"]
    if arm == "random_cuts":
        lengths = list(map(len, stable))
        random.shuffle(lengths)
        flat = "".join(stable)
        offsets = list(accumulate(lengths, initial=0))
        blocks = [flat[a:b] for a, b in zip(offsets, offsets[1:])]
        emissions = [random.randrange(len(block)) for block in blocks]
    else:
        blocks = stable
        emissions = [block.index(by_tag[glyph]) for block, glyph in zip(blocks, glyphs)]
    output = []
    for i, (block, selected) in enumerate(zip(blocks, emissions)):
        previous = output[-1] if output else -1
        options = [glyph for glyph in pools[block[selected]] if glyph != previous]
        glyph = glyphs[i] if arm == "deterministic_shadow" else random.choice(options)
        assert glyph in options
        output.append(glyph)
    return dict(blocks=blocks, positions=emissions, glyphs=output)


def generate(edition):
    book = run.public_book(edition)
    verse = prepare.verse(edition, (prepare.ROOT / prepare.CORPUS[edition]).read_text(encoding="utf-8-sig"))
    assert prepare.inventory(edition, verse) == book["units"]
    source, candidates = prepare.late_book(verse, book["units"])
    taken = existing_intervals(edition, source)
    by_rune = {}
    for rune in source:
        words = [word for _, line in verse[rune] for word in line]
        by_rune[rune] = words, list(accumulate(map(len, words)))
    quota = dict(zip(prepare.ALPHABET[edition], (cap + 2 for cap in book["capacity"])))
    public = []
    private = []
    for case in range(FIRST, FIRST + CASES):
        cribs = prepare.choose_cribs(candidates, taken, prepare.rng(edition, case, "source"))
        units = dict(zip(book["units"], prepare.chart(prepare.rng(edition, case, "unit-chart"))))
        keys = [dict(blocks=list(crib.units), glyphs=[units[piece] for piece in crib.units],
                     location=crib.location) for crib in cribs]
        training = [dict(glyphs=row["glyphs"], source="".join(row["blocks"])) for row in keys[:6]]
        targets = [words_in(crib, by_rune) for crib in cribs[6:]]
        for words, row in zip(targets, keys[6:]):
            assert [piece for word in words for piece in prepare.segment(word, units)] == row["blocks"]
        public.append(dict(case=case, training=training, target_words=targets))
        match = shadows.matching(shadows.domains(keys), quota)
        if match["status"] == "UNSAT":
            private.append(dict(case=case, available=False, units=units, windows=keys, hall=match["hall"]))
            continue
        pools = extend_shadow(edition, match["key"], quota, prepare.rng(edition, case, "shadow-pools"))
        if pools is None:
            private.append(dict(case=case, available=False, units=units, windows=keys,
                                chart_minimum=shadows.needed_slots(match["key"], quota)))
            continue
        shadows.replay_shadow(keys, match["key"], quota)
        arms = {"variable": keys[6:]}
        for arm in ARMS[1:]:
            arms[arm] = [
                encode_homophone(window, pools, match["key"], prepare.rng(edition, case, f"{arm}-{i}"), arm)
                for i, window in enumerate(keys[6:])
            ]
        private.append(dict(case=case, available=True, units=units, windows=keys,
                            pools=pools, assigned_letters=match["key"], arms=arms))
    shared = dict(edition=edition, units=book["units"], capacity=book["capacity"], quota=quota)
    prepare.write(GENERATED / f"prediction_{edition}_input.json", dict(shared, packets=public))
    prepare.write(GENERATED / f"prediction_{edition}_answer.json", dict(shared, packets=private))


def chosen_blocks(expected):
    blocks = []
    start = 0
    while start + 3 <= len(expected):
        triple = expected[start:start + 3]
        if None not in triple and len(set(triple)) == 3:
            blocks.append(dict(start=start, glyphs=triple))
            start += 3
        else:
            start += 1
    return blocks


def train(edition):
    path = GENERATED / f"prediction_{edition}_input.json"
    book = prepare.read(path)
    records = []
    for packet in book["packets"]:
        began = run.cpu()
        training = packet["training"]
        units, cap = book["units"], book["capacity"]
        primary = run.invoke("primary", "project", "variable", units, cap, training, 7.5)
        audit = run.audit(primary, units, cap, training, "variable", 3.5)
        assessed = run.certified(primary, audit, units)
        forward = {value: glyph for glyph, value in assessed["forced"].items()}
        assert len(forward) == len(assessed["forced"])
        proposals = []
        for words in packet["target_words"]:
            pieces = [piece for word in words for piece in prepare.segment(word, units)]
            assert len(pieces) == 20
            proposals.append(chosen_blocks([forward.get(piece) for piece in pieces]))
        records.append(dict(case=packet["case"], proposals=proposals, status=assessed["status"],
                            complete=assessed["complete"], forced=len(forward), charged=run.cpu() - began))
    prepare.write(GENERATED / f"prediction_{edition}_sealed.json",
                  dict(time=prepare.utc(), input_sha=prepare.sha(path.read_bytes()), records=records))


def seal():
    artifacts = [GENERATED / f"prediction_{edition}_sealed.json" for edition in prepare.ALPHABET]
    files = {path.name: prepare.sha(path.read_bytes()) for path in artifacts}
    prepare.write(RESULTS / "prediction_seal.json", dict(time=prepare.utc(), sha256=files))


def bound_check():
    scenarios = 0
    minimum_denominator = 10 ** 6
    for sizes in itertools.product(range(2, 6), repeat=3):
        dividers = list(accumulate(sizes, initial=0))
        pools = [range(dividers[i], dividers[i + 1]) for i in range(3)]
        for emitted in itertools.product(range(3), repeat=3):
            for previous in range(-1, dividers[-1]):
                for target in itertools.product(*(pools[i] for i in emitted)):
                    if len(set(target)) != 3 or previous == target[0]:
                        continue
                    denominator = 1
                    prev = previous
                    for letter, glyph in zip(emitted, target):
                        denominator *= sizes[letter] - (prev in pools[letter])
                        prev = glyph
                    minimum_denominator = min(minimum_denominator, denominator)
                    assert denominator >= 2
                    scenarios += 1
    assert minimum_denominator == 2
    prepare.write(RESULTS / "triple_bound.json",
                  dict(time=prepare.utc(), events=scenarios, maximum_probability=[1, minimum_denominator]))


@lru_cache(maxsize=None)
def tail_count(n, observed):
    direct = sum(comb(n, k) for k in range(observed, n + 1))
    independent = sum(sum(mask) >= observed for mask in itertools.product((0, 1), repeat=n))
    assert independent == direct
    return direct, 2 ** n


def replay_ciphers(book, secret):
    windows = secret["windows"]
    units = secret["units"]
    for row in windows:
        assert [units[piece] for piece in row["blocks"]] == row["glyphs"]
        assert all(a != b for a, b in zip(row["glyphs"], row["glyphs"][1:]))
    if not secret["available"]:
        return
    pools = secret["pools"]
    hidden = {int(glyph): ch for glyph, ch in secret["assigned_letters"].items()}
    assert set(pools) == set(book["quota"]) and len({g for pool in pools.values() for g in pool}) == 83
    assert sum(map(len, pools.values())) == 83 and all(2 <= len(pools[ch]) <= book["quota"][ch] for ch in pools)
    assert all(glyph in pools[ch] for glyph, ch in hidden.items())
    shadows.replay_shadow(windows, hidden, book["quota"])
    for arm in ARMS[1:]:
        for expected, actual in zip(windows[-2:], secret["arms"][arm]):
            assert "".join(expected["blocks"]) == "".join(actual["blocks"])
            assert sorted(map(len, expected["blocks"])) == sorted(map(len, actual["blocks"]))
            assert len(actual["glyphs"]) == len(actual["blocks"]) == len(actual["positions"]) == 20
            previous = -1
            for glyph, block, offset in zip(actual["glyphs"], actual["blocks"], actual["positions"]):
                assert glyph in pools[block[offset]] and glyph != previous
                previous = glyph
            if arm == "deterministic_shadow":
                assert actual["glyphs"] == expected["glyphs"]
    assert secret["arms"]["variable"] == windows[-2:]


def score(packet, sealed, secret):
    triples = sum(map(len, sealed["proposals"]))
    for blocks in sealed["proposals"]:
        ends = []
        for block in blocks:
            assert len(set(block["glyphs"])) == len(block["glyphs"]) == 3
            if ends:
                assert block["start"] >= ends[-1]
            ends.append(block["start"] + 3)
    output = {}
    if not secret["available"]:
        return dict(case=packet["case"], available=False, triples=triples, output=output)
    for arm, pair in secret["arms"].items():
        hits = 0
        for expected, truth in zip(sealed["proposals"], pair):
            for predicted in expected:
                start = predicted["start"]
                hits += truth["glyphs"][start:start + 3] == predicted["glyphs"]
        count, total = tail_count(triples, hits)
        output[arm] = dict(hits=hits, tail=[count, total], flag=count * 100 <= total,
                           distinct=len({g for row in pair for g in row["glyphs"]}))
    assert output["variable"]["hits"] == triples
    assert output["variable"] == output["deterministic_shadow"]
    return dict(case=packet["case"], available=True, triples=triples, output=output)


def reveal(edition):
    path = GENERATED / f"prediction_{edition}_sealed.json"
    assert prepare.sha(path.read_bytes()) == prepare.read(RESULTS / "prediction_seal.json")["sha256"][path.name]
    sealed = prepare.read(path)
    public = GENERATED / f"prediction_{edition}_input.json"
    assert prepare.sha(public.read_bytes()) == sealed["input_sha"]
    book = prepare.read(public)
    secret = prepare.read(GENERATED / f"prediction_{edition}_answer.json")
    reports = []
    for packet, predicted, answer in zip(book["packets"], sealed["records"], secret["packets"]):
        began = run.cpu()
        assert packet["case"] == predicted["case"] == answer["case"]
        replay_ciphers(book, answer)
        result = score(packet, predicted, answer)
        result["cpu"] = predicted["charged"] + run.cpu() - began
        assert result["cpu"] < 30
        reports.append(result)
    assert len(reports) == CASES
    prepare.write(RESULTS / f"prediction_{edition}.json", dict(time=prepare.utc(), records=reports))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("generate", "train", "seal", "reveal", "bounds"))
    parser.add_argument("edition", choices=prepare.ALPHABET, nargs="?")
    args = parser.parse_args()
    if args.stage in ("seal", "bounds"):
        {"seal": seal, "bounds": bound_check}[args.stage]()
    else:
        {"generate": generate, "train": train, "reveal": reveal}[args.stage](args.edition)


if __name__ == "__main__":
    main()
