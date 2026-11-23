"""Rank exact joint replay classes using the pinned five-gram language table."""

from collections import Counter
from itertools import accumulate, product
from pathlib import Path
from random import Random
import sys

from fm1577_common import encrypt, replay
from je1707_runtime import ASSETS, ROOT, TMP, awake, child, external, pin, read, success, write
from je1707_stock_ending import MODEL_DIR, encode

JOINT_CAP = 300
BINARY = ASSETS / "joint_endings"
JOINT_METHOD = "witness"
RULE = (
    "Fix the first replay's reset and the arm's pins. Exhaust its legal single-row neighborhood "
    "and carry forward the best newly seen overall and per-body reading from each changed row. "
    "In each subsequent round expand up to eight anchors. Take four by overall score, then up to "
    "four distinct per-body leaders by gain over the original body, and fill remaining places "
    "by overall score. Count the union of legal keys in five rounds of neighborhoods and score "
    "every distinct reading by the 1693 five-gram sum over all hidden endpoints within each body. "
    "Resolve ties by first legal key index, with the original replay at zero and then anchor, row "
    "and native menu order. At 300 seconds, 16 million legal keys or 8 million distinct readings "
    "use the stock 1703 ending rule. The class includes only keys in the expanded neighborhoods."
)


def build(end):
    timing = external(("clang++", "-O3", "-std=c++20", ROOT / "scripts/je1707_joint.cpp", "-o", BINARY),
                      "joint-build", min(60, end - awake()))
    success(timing)
    timings = [timing]
    for lang in ("en", "fi"):
        timing = child("je1707_endings.py", ("model", lang), f"joint-model-{lang}", min(30, end - awake()))
        success(timing)
        timings.append(timing)
    return timings


def parse(path, data, q):
    with path.open() as stream:
        state = stream.readline().strip()
        counts = list(map(int, stream.readline().split()))
        leaves, readings, legal_keys, calls, index, ties, windows, known_calls, hidden_calls = counts
        stock_score, best_score = map(float, stream.readline().split())
        variable = list(map(int, stream.readline().split()))
        moves = [list(map(int, stream.readline().split())) for _ in range(data["a"])]
        text = [ord(x) - 65 for x in stream.readline().strip()]
        offsets = list(accumulate(map(len, data["ciphertext"]), initial=0))
        assert len(text) == offsets[-1] and all(len(row) == data["n"] for row in moves)
        bodies = [text[lo:hi] for lo, hi in zip(offsets[:-1], offsets[1:], strict=True)]
        evidence = dict(status=state, projections=leaves, distinct_readings=readings,
                        legal_keys=legal_keys, calls=calls, prefix_nodes=known_calls, suffix_nodes=hidden_calls,
                        key_index=index, score_ties=ties,
                        scored_windows=windows, stock_sum_log2=stock_score, selected_sum_log2=best_score,
                        variable_rows=variable)
        rest, anchors = Counter(), []
        for line in stream:
            if line.startswith("ANCHOR "):
                flat = list(map(int, line.split()[1:]))
                n = data["n"]
                assert len(flat) == data["a"] * n
                anchors.append([flat[lo:lo + n] for lo in range(0, len(flat), n)])
                continue
            flat, count = line.rstrip("\n").rsplit(" ", 1)
            rest[tuple(ord(x) - 65 for x in flat)] += int(count)
        if anchors:
            evidence["anchors"] = anchors
    return dict(q=q, T=moves, plaintext=bodies), evidence, rest


def scan(data, key, fixed, directory, stem, end, lang=None, method=JOINT_METHOD):
    started = awake()
    fixed = set(fixed) | dict(data["moves"]).keys()
    input_path = directory / f"{stem}.input.txt"
    result = directory / f"{stem}.out.txt"
    cutoff = min(JOINT_CAP, end - awake())
    if cutoff < 3:
        return None, dict(status="NOT_RUN_HARD_LIMIT"), Counter()
    encode(input_path, data, key, fixed)
    table = "-" if lang is None else ASSETS / f"joint-{lang}.bin"
    try:
        timing = external((BINARY, input_path, result, table, started + cutoff - 1, method),
                          stem, cutoff, directory)
    finally:
        input_path.unlink()
    if timing["watchdog"] in {"time", "memory"}:
        return None, dict(status=timing["watchdog"].upper() + "_CAP", timing=timing), Counter()
    success(timing)
    chosen, details, projections = parse(result, data, key["q"])
    assert details["status"] in {"COMPLETE", "TIME_CAP", "SIZE_CAP"}
    details.update(timing=timing, enumeration=pin(result))
    if details["status"] != "COMPLETE":
        return None, details, projections
    assert all(chosen["T"][x] == key["T"][x] for x in fixed)
    assert not fixed.intersection(details["variable_rows"])
    replay(data, chosen, "L1249")
    if lang is not None:
        import numpy as np
        model = np.memmap(table, dtype="<f8", mode="r")
        for witness, field in ((key, "stock_sum_log2"), (chosen, "selected_sum_log2")):
            score, windows = 0.0, 0
            for body, crib in zip(witness["plaintext"], data["crib"], strict=True):
                for i in range(4, len(crib)):
                    if crib[i] is not None:
                        continue
                    code = 0
                    for letter in body[i-4:i+1]:
                        code = code * 27 + letter
                    score += float(model[code])
                    windows += 1
            assert score == details[field] and windows == details["scored_windows"]
    out = directory / f"{stem}.selected.json"
    write(out, dict(witness=chosen, **details))
    return chosen, details | dict(snapshot=pin(out)), projections


def tiny(end, method=JOINT_METHOD, rng_seed=1707001):
    """Cross-check row discovery, readable classes, and key multiplicities literally."""
    from ds1484_checks import banks
    from sp1665_checks import literal_read

    rng = Random(rng_seed)
    report = []
    for trial in range(16):
        n, a = 6 + trial % 2, 3
        readers = tuple(n * x // a for x in range(a))
        menu = banks(n, readers)
        q = rng.sample(range(n), n)
        rows = [list(rng.choice(options)) for options in menu]
        texts = [[rng.randrange(a) for _ in range(rng.randrange(5, 10))] for _ in range(2)]
        cuts = [1 + rng.randrange(4) for _ in texts]
        cipher = encrypt(texts, q, rows, readers)
        packet = dict(n=n, a=a, sites=readers, names=[], moves=[(0, rows[0])], ciphertext=cipher,
                      crib=[body[:cut] + [None] * (len(body) - cut)
                            for body, cut in zip(texts, cuts, strict=True)])
        key = dict(q=q, T=rows, plaintext=texts)
        pinned = {2} if trial % 4 == 1 else set()
        base = tuple(map(tuple, texts))
        variable, count = [], 0
        for x in range(1, a):
            if x in pinned:
                continue
            for row in menu[x]:
                candidate = rows[:]
                candidate[x] = row
                count += 1
                actual = literal_read(cipher, q, candidate, readers, packet["crib"])
                if actual is not None and actual != base:
                    variable.append(x)
                    break
        chosen, stats, actual = scan(packet, key, pinned, TMP, f"tiny-{trial:02d}", end, method=method)
        anchors = stats.pop("anchors", [])
        if method == "full":
            assert stats["variable_rows"] == variable
            menus = [menu[x] if x in variable else [row] for x, row in enumerate(rows)]
        else:
            assert anchors[0] == rows and len(anchors) <= 33
            menus = [menu[x] if x not in ({0} | pinned) else [row] for x, row in enumerate(rows)]
        expected = Counter()
        joint_readings, single_readings = set(), set()
        for candidates in product(*menus):
            count += 1
            if anchors and not any(sum(tuple(x) != tuple(y) for x, y in zip(candidates, anchor, strict=True)) <= 1
                                   for anchor in anchors):
                continue
            text = literal_read(cipher, q, candidates, readers, packet["crib"])
            if text is not None:
                signature = tuple(x for cut, body in zip(cuts, text, strict=True) for x in body[cut:])
                expected[signature] += 1
                changes = sum(tuple(x) != tuple(y) for x, y in zip(rows, candidates, strict=True))
                (joint_readings if changes > 1 else single_readings).add(signature)
        assert chosen == key, "With no model, index zero must win all ties"
        assert expected == actual and stats["legal_keys"] == expected.total()
        assert stats["distinct_readings"] == len(expected)
        report.append(dict(case=trial, cards=n, fixed_pins=sorted(pinned), rows=variable,
                           literal_keys=count, legal_keys=expected.total(), readings=len(expected),
                           joint_only_readings=len(joint_readings - single_readings), timing=stats["timing"]))
    assert any(row["joint_only_readings"] for row in report), report
    return dict(seed=rng_seed, cases=report, literal_keys=sum(row["literal_keys"] for row in report),
                joint_only_readings=sum(row["joint_only_readings"] for row in report))


if __name__ == "__main__":
    from fm1577_worker import limit_reads
    from ps1648_selector import load_model

    action, lang = sys.argv[1:]
    assert action == "model" and lang in {"en", "fi"}
    source = MODEL_DIR / f"model_{lang}.ngram.gz"
    target = ASSETS / f"joint-{lang}.bin"
    limit_reads([source, target])
    load_model(source)[5].astype("<f8", copy=False).tofile(target)
