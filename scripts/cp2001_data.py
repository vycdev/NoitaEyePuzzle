"""Synthetic Separator16 packets, physical replay, and archived practice intake."""
from collections import Counter
from hashlib import sha256
from itertools import chain
from pathlib import Path
from random import Random
import sys

from ft1578_runtime import ROOT, awake, environment, free_disk, pin, read, utc, verify, write

OUT = ROOT / "results/cpsat_2001_20261128"
WORK = OUT / "generated"
CLOCK = OUT / "CLOCK.json"
HARD_AWAKE = 14400
LANE1 = ROOT.with_name("NoitaEyePuzzle")
ARCHIVE = ROOT / "results/joinlow_1966_20261128"
WIDE = ROOT / "results/widesep_1993_20261128"
DEV = ("fresh-EN1", "fresh-EN2", "fresh-FI1", "fresh-FI2")
PAIRED = "1993-EN1-m16"
CONTROL_PARENTS = ("fresh-EN1", "fresh-FI1")
CONTROL_KINDS = ("W4", "shuffle")
CONTROL_SEED = "cp2001-paired-controls-v1"


def remaining():
    return read(CLOCK)["start_awake"] + HARD_AWAKE - awake()


def checkpoint(name, **details):
    left = remaining()
    row = dict(utc=utc(), awake_seconds=round(HARD_AWAKE - left, 3),
               remaining_awake_seconds=round(left, 3), **details)
    write(OUT / f"{name}.json", row)
    return row


def begin(name):
    if remaining() < 120:
        raise TimeoutError("Reached the awake closeout reserve")
    return checkpoint(name + "_START", status="RUNNING", free_bytes=free_disk())


def pattern(lines, space):
    names = {space: space}
    return [[names.setdefault(a, len(names) - 1) for a in row] for row in lines], names


def packet(cipher, plain, n, readers, width, k):
    crib, _ = pattern([row[:k] for row in plain], readers - 1)
    return dict(n=n, reader_count=readers, width=width, ciphertext=cipher, pattern=crib)


def encode(key, plain):
    q, pull, sites = (key[name] for name in ("q", "separator_row", "sites"))
    result = []
    for row in plain:
        deck = q[:]
        glyphs = []
        for a in row:
            glyphs.append(deck[sites[a]])
            deck = deck[1:] + deck[:1]
            if a == len(sites) - 1:
                deck = [deck[src] for src in pull]
        result.append(glyphs)
    return result


def decode(key, ciphertext):
    q, pull, sites = (key[name] for name in ("q", "separator_row", "sites"))
    n = len(q)
    reset = [q.index(g) for g in range(n)]
    push = [pull.index(p) for p in range(n)]
    reader = {site: a for a, site in enumerate(sites)}
    result = []
    for row in ciphertext:
        positions = reset[:]
        line = []
        for glyph in row:
            a = reader.get(positions[glyph])
            if a is None:
                return None
            line.append(a)
            positions = [(p - 1) % n for p in positions]
            if a == len(sites) - 1:
                positions = [push[p] for p in positions]
        result.append(line)
    return result


def canonical_key(case, key):
    space = case["reader_count"] - 1
    _, names = pattern([row[:len(pre)] for row, pre in zip(key["plaintext"], case["pattern"], strict=True)],
                       space)
    offset = key["sites"][space]
    n = case["n"]
    sites = [(x - offset) % n for x in key["sites"]]
    absent = sorted(set(range(space)) - names.keys(), key=sites.__getitem__)
    names.update(zip(absent, range(len(names) - 1, space), strict=True))
    move = key["separator_row"]
    return dict(q=key["q"][offset:] + key["q"][:offset],
                separator_row=[(move[(p + offset) % n] - offset) % n for p in range(n)],
                sites=[sites[a] for a in sorted(names, key=names.__getitem__)],
                plaintext=[[names[a] for a in line] for line in key["plaintext"]])


def verify_key(case, key, plain=None):
    q, pull, sites = (key[name] for name in ("q", "separator_row", "sites"))
    n, count = case["n"], case["reader_count"]
    assert sorted(q) == sorted(pull) == list(range(n))
    assert len(sites) == len(set(sites)) == count and all(0 <= p < n for p in sites)
    assert sum(p != src for p, src in enumerate(pull)) == case["width"]
    text = decode(key, case["ciphertext"])
    assert text is not None and (plain is None or text == plain)
    assert pattern([row[:len(pre)] for row, pre in zip(text, case["pattern"], strict=True)],
                   count - 1)[0] == case["pattern"]
    assert encode(key, text) == case["ciphertext"]
    return text


def archived(spec):
    for root in (ROOT, LANE1):
        path = root / spec["path"]
        if path.is_file():
            verify(spec, path)
            return read(path), pin(path)
    raise FileNotFoundError(spec["path"])


def subseed(seed, label):
    return int.from_bytes(sha256(f"{seed}/{label}".encode()).digest()[:8], "big")


def controls(case, answer, seed):
    from cd1917_intake import encode as encode_w4
    from cz1759_model import prefix_lengths
    from ra1941_model import wide
    from ra1941_practice import adjacent_count, shuffle_match, supply_positions

    n = case["n"]
    plain = answer["plaintext"]
    glyphs = case["ciphertext"]
    # Same W4 law: ordinary row 0 fixed, other rows of support at most 4.
    rng = Random(subseed(seed, "W4"))
    rows = [list(range(n))] + [wide(rng, 4) for _ in answer["sites"][1:]]
    w4 = encode_w4(answer["sites"], answer["q"], rows, plain)
    opening = prefix_lengths(glyphs)
    assert prefix_lengths(w4) == opening
    shuffled, attempts = shuffle_match(glyphs, supply_positions(glyphs)[:120], opening,
                                       subseed(seed, "shuffle"))
    assert all(Counter(x) == Counter(y) and adjacent_count(x) == adjacent_count(y)
               for x, y in zip(glyphs, shuffled, strict=True))
    return dict(W4=dict(case, ciphertext=w4), shuffle=dict(case, ciphertext=shuffled)), attempts


def persist(base, tag, case, key=None):
    target = base / "packets" / f"{tag}.json"
    target.parent.mkdir(exist_ok=True, parents=True)
    write(target, case)
    record = dict(packet=pin(target))
    if key is not None:
        evaluator = base / "evaluator" / f"{tag}.json"
        evaluator.parent.mkdir(exist_ok=True, parents=True)
        write(evaluator, key)
        record["answer"] = pin(evaluator)
    return record


def intake():
    begin("STAGE0")
    bundle = read(ARCHIVE / "FRESH_PACKETS.json")
    sources = read(ARCHIVE / "FRESH_DRAWS.json")["cases"]
    comparisons = read(ARCHIVE / "STAGE4.json")["cases"]
    wide = read(WIDE / "DEV_PACKETS.json")
    wide_row = read(WIDE / "STAGE2.json")["cases"]["EN1-m16-fixed"]
    base = WORK / "dev"
    rows = {}
    for tag in (*DEV, PAIRED):
        if tag == PAIRED:
            case, input_pin = archived(wide["files"]["EN1-m16-fixed"])
            answer, answer_pin = archived(wide["answer_pins"]["EN1-m16"])
            comparison = wide_row
        else:
            case, input_pin = archived(comparisons[tag]["input"])
            assert case == bundle[tag]
            answer, answer_pin = archived(sources[tag]["encoder_answer"])
            comparison = comparisons[tag]
        assert case == packet(case["ciphertext"], answer["plaintext"], 83, 27, 16, 36)
        assert len(verify_key(case, answer, answer["plaintext"])) == 9
        key = canonical_key(case, answer)
        assert verify_key(case, key, key["plaintext"]) == key["plaintext"]
        rows[tag] = dict(**persist(base, tag, case, key), source_input=input_pin,
                         source_answer=answer_pin, reencrypted_messages=9,
                         characters=sum(map(len, case["ciphertext"])),
                         prior_status=comparison["status"],
                         prior_cpu_seconds=comparison["process"]["process_cpu_seconds"])
        if tag in CONTROL_PARENTS:
            matched, attempts = controls(case, answer, CONTROL_SEED + "/" + tag)
            for kind, control in matched.items():
                rows[f"{tag}-{kind}"] = dict(**persist(base, f"{tag}-{kind}", control),
                                              kind=kind, parent=tag,
                                              shuffle_attempts=attempts if kind == "shuffle" else None)
    assert remaining() > HARD_AWAKE - 1500
    checkpoint("STAGE0", status="PASS", cases=rows,
               panel="All four of step 1966's fresh m=16 decks, now archived development cases",
               book_alphabet="27 tokens for both languages, with accents folded by the archived generator",
               clock=pin(CLOCK), control_seed=CONTROL_SEED)


def grade(case, key, truth):
    from scipy.optimize import linear_sum_assignment

    found = verify_key(case, key)
    original = truth["plaintext"]
    pairs = Counter(zip(chain.from_iterable(found), chain.from_iterable(original), strict=True))
    absent = sorted(set(range(case["reader_count"] - 1)) - set(chain.from_iterable(case["pattern"])))
    weights = [[pairs[a, b] for b in absent] for a in absent]
    renaming = {a: a for a in range(case["reader_count"])}
    if weights:
        left, right = linear_sum_assignment(weights, maximize=True)
        renaming.update({absent[i]: absent[j] for i, j in zip(left, right, strict=True)})
    mapped = [[renaming[a] for a in line] for line in found]
    sites = key["sites"].copy()
    for a, b in renaming.items():
        sites[b] = key["sites"][a]
    assert encode(dict(key, sites=sites), mapped) == case["ciphertext"]
    correct = sum(a == b for a, b in zip(chain.from_iterable(mapped),
                                        chain.from_iterable(original), strict=True))
    total = sum(map(len, original))
    return dict(correct_characters=correct, total_characters=total, exact_read=correct == total,
                equivalent_98=100 * correct >= 98 * total, renaming=renaming)


if __name__ == "__main__":
    environment(WORK / "cache")
    if not CLOCK.exists():
        initial = sys.argv[1]
        from datetime import datetime, timezone
        elapsed = (datetime.now(timezone.utc) - datetime.fromisoformat(initial)).total_seconds()
        write(CLOCK, dict(start_utc=initial, start_awake=awake() - elapsed, hard_awake_seconds=HARD_AWAKE,
                          meter="macOS CLOCK_UPTIME_RAW", initial_free_bytes=free_disk()))
    try:
        intake()
    except Exception as error:
        checkpoint("STAGE0", status="FAIL", error=repr(error))
        raise
