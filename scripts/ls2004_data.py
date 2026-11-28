"""Exact input allowlist and physical checks for the Separator16 pilot."""
from collections import Counter
from functools import cache
from hashlib import sha256
from itertools import chain
from math import log2
from pathlib import Path
from random import Random
from struct import unpack
from urllib.request import urlopen

from ft1578_runtime import ROOT, awake, free_disk, pin, read, utc, verify, write

OUT = ROOT / "results/lmsupport_2004_20261128"
WORK = OUT / "generated"
SU = ROOT / "results/movesupport_1981_20261128"
JC = ROOT / "results/joinlow_1966_20261128"
CP = ROOT / "results/cpsat_2001_20261128"
LANE1 = ROOT.with_name("NoitaEyePuzzle")
LANE3 = ROOT.with_name("NoitaEyePuzzle-lane3")
CO = LANE3 / "results/cipheronly_2000_20261128"
FRESH_ARCHIVE = ROOT / "results/seedjoin_1999_20261128"
DEV = ("fresh-EN1", "fresh-EN2", "fresh-FI1", "fresh-FI2")
CONTROLS = ("fresh-FI1-W4", "fresh-EN1-shuffle")
ORACLE = ("fresh-EN1", "fresh-FI1")
FRESH = ("EN1", "EN2", "EN3", "EN4", "FI1", "FI2", "FI3", "FI4")
FRESH_CONTROLS = ("FI1-W4", "EN1-shuffle")
LEVELS = (0, 4, 8, 12, 14, 16)
DRAWS = 20
START = OUT / "START.json"
FREEZE = OUT / "FREEZE.json"
COMPILE = ("clang++", "-std=c++20", "-O3", "-Wall", "-Wextra", "-Werror")
BIN = WORK / "ls2004-v1"
CASE_CPU = 1800
CLOSEOUT = 180
TOYS = 12


def seed(label):
    return int.from_bytes(sha256(f"ls2004-v1/{label}".encode()).digest()[:8], "big")


def deadline():
    start = read(START)
    return start["start_awake"] + start["hard_awake_seconds"] - CLOSEOUT


def checkpoint(stage, **fields):
    now = awake()
    row = dict(utc=utc(), awake_seconds=round(now - read(START)["start_awake"], 3),
               remaining_research_awake_seconds=round(deadline() - now, 3), **fields)
    write(OUT / f"{stage}.json", row)
    print(stage, fields.get("status", ""), row["awake_seconds"], flush=True)
    return row


def begin(stage):
    if awake() >= deadline():
        raise TimeoutError("Step 2004 awake deadline")
    return checkpoint(stage + "_START", status="RUNNING", free_bytes=free_disk())


def path_of(spec):
    return ROOT / spec["path"]


def archived(spec, *roots):
    for root in roots:
        path = root / spec["path"]
        if path.is_file():
            verify(spec, path)
            return path
    raise FileNotFoundError(spec["path"])


def language(tag):
    return tag.removeprefix("fresh-")[:2].lower()


def lm_path(lang):
    return CO / "generated" / f"{lang}.lm"


def pattern(prefixes, space):
    names = {space: space}
    rows = [[names.setdefault(x, len(names) - 1) for x in row] for row in prefixes]
    return rows, names


def sheet(raw, k):
    # First-occurrence order can change when each archived row is shortened.
    a = raw["reader_count"]
    crib, _ = pattern([row[:k] for row in raw["pattern"]], a - 1)
    return dict(n=raw["n"], a=raw["reader_count"], width=raw["width"],
                glyphs=raw["ciphertext"], crib=crib)


def packet(cipher, plain, n, a, width, k):
    crib, _ = pattern([row[:k] for row in plain], a - 1)
    return dict(n=n, a=a, width=width, glyphs=cipher, crib=crib)


def support(key):
    n = len(key["q"])
    space = key["sites"][-1]
    return sorted((p - space) % n for p, src in enumerate(key["separator_row"]) if src != p)


def normalized_key(key):
    n = len(key["q"])
    offset = key["sites"][-1]
    return dict(key, q=key["q"][offset:] + key["q"][:offset],
                sites=[(p - offset) % n for p in key["sites"]],
                separator_row=[(key["separator_row"][(p + offset) % n] - offset) % n
                               for p in range(n)])


def plain_to_canonical(data, answer):
    space = data["a"] - 1
    crib, names = pattern([row[:len(pre)] for row, pre in
                           zip(answer["plaintext"], data["crib"], strict=True)], space)
    assert crib == data["crib"]
    return names


def allowed_key(data, key, expected_support=None, gauge=True):
    n, a = data["n"], data["a"]
    q, row, sites = (key[name] for name in ("q", "separator_row", "sites"))
    assert sorted(q) == sorted(row) == list(range(n))
    assert len(sites) == len(set(sites)) == a and all(0 <= p < n for p in sites)
    assert all((p + 1) % n not in sites for p in sites)
    assert not gauge or sites[-1] == 0
    moved = support(key)
    assert len(moved) == data["width"] and (expected_support is None or moved == expected_support)


def encode(key, text, rows=None):
    q, row, sites = (key[name] for name in ("q", "separator_row", "sites"))
    n = len(q)
    ordinary = list(range(n))
    if rows is None:
        rows = [ordinary] * (len(sites) - 1) + [row]
    result = []
    for body in text:
        deck = q[:]
        glyphs = []
        for x in body:
            glyphs.append(deck[sites[x]])
            deck = [deck[(src + 1) % n] for src in rows[x]]
        result.append(glyphs)
    return result


def projection(key, glyphs):
    q, pull, sites = (key[name] for name in ("q", "separator_row", "sites"))
    n = len(q)
    push = [pull.index(p) for p in range(n)]
    start = [q.index(g) for g in range(n)]
    where = {p: x for x, p in enumerate(sites)}
    result = []
    for body in glyphs:
        positions = start[:]
        text = []
        for g in body:
            x = where.get(positions[g], 27)
            text.append(x)
            positions = [(p - 1) % n for p in positions]
            if x == len(sites) - 1:
                positions = [push[p] for p in positions]
        result.append(text)
    return result


@cache
def table(lang):
    return unpack(f"<{28**3 * 27}f27i", lm_path(lang).read_bytes())


def letter_score(text, names, lang):
    logp = table(lang)
    total = 0.0
    for body in text:
        history = [27] * 3
        for x in body:
            if x == 27:
                total -= log2(27.0)
                history = [27] * 3
            else:
                letter = names[x]
                i, j, k = history
                total += logp[((i * 28 + j) * 28 + k) * 27 + letter]
                history = [j, k, letter]
    return total


def verify_result(data, result, lang):
    witness = result.get("witness")
    if witness is None:
        assert result["bits"] is None
        return None
    allowed_key(data, witness, result["support"])
    projected = projection(witness, data["glyphs"])
    assert all(t[:len(pre)] == pre for t, pre in zip(projected, data["crib"], strict=True))
    full = result["exact_status"] == "KEY_LIMIT"
    ciphertext = data["glyphs"] if full else [g[:len(t)] for t, g in
                                               zip(data["crib"], data["glyphs"], strict=True)]
    text = projected if full else data["crib"]
    assert witness["plaintext"] == text and encode(witness, text) == ciphertext
    assert sum(x != 27 for x in chain.from_iterable(projected)) == result["covered"]
    names = result["names"]
    assert len(names) == 27 and names[data["a"] - 1] == 26
    assert all(0 <= x < 27 for x in names) and len(set(names[:data["a"]])) == data["a"]
    assert abs(letter_score(projected, names, lang) - result["bits"]) < 1e-6
    return projected


def grade(data, result, answer):
    from scipy.optimize import linear_sum_assignment

    witness = result["witness"]
    text = witness["plaintext"]
    assert encode(witness, text) == data["glyphs"]
    a = data["a"]
    truth = answer["plaintext"]
    mapping = {v: k for k, v in plain_to_canonical(data, answer).items()}
    remaining = sorted(set(range(a)) - mapping.keys())
    target = sorted(set(range(a)) - set(mapping.values()))
    pairs = Counter(zip(chain.from_iterable(text), chain.from_iterable(truth), strict=True))
    if remaining:
        ii, jj = linear_sum_assignment([[pairs[x, y] for y in target] for x in remaining],
                                       maximize=True)
        mapping.update({remaining[i]: target[j] for i, j in zip(ii, jj, strict=True)})
    mapped = [[mapping[x] for x in body] for body in text]
    renamed = dict(witness, sites=[0] * a)
    for token, letter in mapping.items():
        renamed["sites"][letter] = witness["sites"][token]
    assert encode(renamed, mapped) == data["glyphs"]
    total = sum(map(len, truth))
    correct = sum(pairs[x, y] for x, y in mapping.items())
    automatic = (sum(pairs[x, y] for x, y in enumerate(result["names"][:a]))
                 if "names" in result else None)
    return dict(read=correct == total, total=total, correct_after_renaming=correct,
                automatic_named_correct=automatic, certified_differences=total - correct,
                replayed_messages=len(text), renaming=mapping)


def write_sheet(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w") as out:
        print(data["n"], data["a"], data["width"], len(data["glyphs"]), file=out)
        for glyphs, crib in zip(data["glyphs"], data["crib"], strict=True):
            print(len(glyphs), len(crib), *glyphs, *crib, file=out)
    return path


def shuffle(data, trial_seed):
    from cz1759_model import prefix_lengths
    from ra1941_practice import adjacent_count, shuffle_match

    glyphs = data["glyphs"]
    assert not any(map(adjacent_count, glyphs)), "no-repeat parent required for the shuffle"
    fixed = [(b, j) for b, pre in enumerate(data["crib"]) for j in range(len(pre))]
    opening = prefix_lengths(glyphs)
    shuffled, attempts = shuffle_match(glyphs, fixed, opening, trial_seed)
    assert prefix_lengths(shuffled) == opening and not any(map(adjacent_count, shuffled))
    assert all(Counter(x) == Counter(y) and x[:len(p)] == y[:len(p)]
               for x, y, p in zip(glyphs, shuffled, data["crib"], strict=True))
    return dict(data, glyphs=shuffled), attempts


def dev_cases(plan):
    data, keys = {}, {}
    for tag in DEV:
        row = plan["dev"][tag]
        verify(row["packet"])
        verify(row["answer"])
        answer = read(path_of(row["answer"]))
        data[tag] = sheet(read(path_of(row["packet"])), 24)
        keys[tag] = answer
        allowed_key(data[tag], answer, gauge=False)
        plain_to_canonical(data[tag], answer)
        assert encode(answer, answer["plaintext"]) == data[tag]["glyphs"]
    control = plan["dev"]["fresh-FI1-W4"]
    verify(control["packet"])
    data["fresh-FI1-W4"] = sheet(read(path_of(control["packet"])), 24)
    assert data["fresh-FI1-W4"]["crib"] == data["fresh-FI1"]["crib"]
    tag = "fresh-EN1-shuffle"
    data[tag], attempts = shuffle(data["fresh-EN1"], plan["seeds"]["shuffle"][tag])
    refs = {tag: support(key) for tag, key in keys.items()}
    refs[tag] = refs["fresh-EN1"]
    refs["fresh-FI1-W4"] = sorted(Random(plan["seeds"]["w4_reference"]).sample(range(83), 16))
    return data, keys, refs, attempts


def source_path(spec):
    raw = spec["raw"]
    for root in (ROOT, LANE1):
        path = root / raw["path"]
        if path.is_file():
            verify(raw, path)
            return path
    path = WORK / "fresh" / "sources" / f"pg{spec['id']}.txt"
    path.parent.mkdir(parents=True, exist_ok=True)
    if not path.exists():
        with urlopen(spec["fetch_url"], timeout=30) as stream:
            payload = stream.read(raw["bytes"] + 1)
        assert len(payload) == raw["bytes"] and sha256(payload).hexdigest() == raw["sha256"]
        path.write_bytes(payload)
    verify(raw, path)
    return path


def draw_fresh(plan):
    """Produce evaluator files and return only ciphertext and canonical pattern inputs."""
    from cz1759_model import prefix_lengths
    from cz1760_packets import practice_recipe
    from nj1775_run import parse_body
    from ra1941_model import A, N, key, wide
    from ra1941_practice import adjacent_count, tokens

    frame_pin = plan["fresh_frame"]
    verify(frame_pin)
    frame = read(path_of(frame_pin))["framing"]
    openings = [tuple(pair) for pair in frame["opening_pairs"]]
    recipe = practice_recipe(openings, frame["opening_tree"])
    recipe["A"] = A
    files, cases = {}, {}
    for tag in FRESH:
        if awake() >= deadline():
            raise TimeoutError("Fresh generation reached the awake deadline")
        spec = plan["fresh_books"][tag]
        path = source_path(spec)
        body = parse_body(path.read_text(encoding="utf-8-sig"))[1]
        assert sha256(body.encode()).hexdigest() == spec["normalized_sha256"]
        corpus = tokens(body[len(body) // 4:3 * len(body) // 4])
        subseeds = plan["seeds"]["fresh"][tag]
        # A no-repeat parent is needed only for the matched shuffle.
        for draw in range(512):
            plain, offsets = recipe["tree_source"](corpus, subseeds["source"], "P")
            q, moves, sites = key("Separator16", subseeds["bank"], subseeds["move"] + draw)
            answer = dict(q=q, sites=sites, separator_row=moves[-1], plaintext=plain)
            cipher = encode(answer, plain)
            if tag != "EN1" or not any(map(adjacent_count, cipher)):
                break
        else:
            raise RuntimeError("No suitable shuffle parent under the frozen draw limit")
        assert list(map(len, cipher)) == frame["lengths"] and prefix_lengths(cipher) == openings
        data = packet(cipher, plain, N, A, 16, 24)
        allowed_key(data, answer, gauge=False)
        path = WORK / "fresh" / "evaluator" / f"{tag}.json"
        path.parent.mkdir(parents=True, exist_ok=True)
        write(path, answer)
        files[tag] = dict(answer=pin(path), book=pin(source_path(spec)),
                          offsets=offsets, move_draw=draw)
        cases[tag] = data
        if tag == "FI1":
            seed_w4 = plan["seeds"]["fresh_control"]["FI1-W4"]
            rng = Random(seed_w4)
            w4 = [list(range(N))] + [wide(rng, 4) for _ in range(A - 1)]
            null = encode(answer, plain, w4)
            assert prefix_lengths(null) == openings
            cases["FI1-W4"] = dict(data, glyphs=null)
        if tag == "EN1":
            cases["EN1-shuffle"], attempts = shuffle(data, plan["seeds"]["shuffle"]["EN1-shuffle"])
            files["EN1-shuffle"] = dict(attempts=attempts)
    checkpoint("FRESH_PACKETS", status="COMPLETE", evaluator=files)
    return cases
