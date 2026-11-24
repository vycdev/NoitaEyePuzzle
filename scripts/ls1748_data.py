"""Synthetic L1249 framing, public practice text and independent replay."""
from collections import Counter
from datetime import datetime, timezone
from functools import cache
from pathlib import Path
from random import Random
import re
import unicodedata

from fm1577_common import LENGTHS, decrypt, encrypt, legal
from ft1578_runtime import ROOT, awake, environment, pin, read, utc, verify, write

TOTAL = sum(LENGTHS)
WORK = ROOT / "generated/ladderscale_1748"
TMP = WORK / "work"
ASSETS = TMP / "assets"
PLANTS = WORK / "plants"
OUT = ROOT / "results/ladderscale_1748_20261124"
BASE = ROOT / "results/shuffleproof43_1710_20261123/FREEZE.json"
HISTORY = ROOT / "results/bracket43_1726_20261124/FREEZE.json"
CORPORA = ROOT / "results/near_class_replication_20261025/SOURCES.json"
GEOMETRY = ROOT / "results/eyegeom_1279_20261110/EYE_GEOMETRY.json"
CONTRACT = ROOT / "results/editcells_1267_20261110/REPAIRED_CONTRACT.json"
NORMAL = "abcdefghijklmnopqrstuvwxyz "
COMMON = "a etoinshrdlucmfwypvbgkjqxz"
assert set(COMMON) == set(NORMAL) and len(COMMON) == 27
RUNGS = (0, 100, 200, 400, 600)
COUNT_RUNGS = (0, 50, 100, 200, 400)


def setup():
    for path in (TMP, ASSETS, PLANTS, OUT):
        path.mkdir(parents=True, exist_ok=True)
    environment(TMP)


def record(name, **fields):
    start = read(OUT / "START.json")
    elapsed = awake() - start["start_awake"]
    row = dict(utc=utc(), awake_s=round(elapsed, 3),
               remaining_awake_s=round(start["hard_awake_seconds"]-elapsed, 3), **fields)
    write(OUT / f"{name}.json", row)
    print(name, row.get("status"), row["awake_s"], flush=True)
    return row


def stage(number, seconds):
    path = OUT / f"STAGE{number}_START.json"
    existing = read(path)
    start = read(OUT / "START.json")
    limit = start["start_awake"] + start["hard_awake_seconds"]
    end = min(limit - 200, awake() + seconds) if not existing else existing["deadline_awake"]
    if awake() >= end:
        raise TimeoutError(f"Stage {number} awake deadline")
    if not existing:
        record(f"STAGE{number}_START", status="RUNNING", deadline_awake=end)
    return end


def alphabet(n):
    return min(27, n - 2)


def readers(n):
    return [n*x//alphabet(n) for x in range(alphabet(n))]


def scale_budget(n):
    return dict(rung_s=110+5*n, start_s=4+n, root_s=8+n, engine_s=20+3*n,
                repair_s=12+2*n, rerank_s=min(60, 8+n), shuffle_s=25+4*n)


@cache
def book(language):
    spec = read(CORPORA)["corpora"][language]
    verify(spec)
    source = (ROOT / spec["path"]).read_text(encoding="utf-8-sig")
    start = re.search(r"^\*\*\*\s*START OF[^\n]*", source, re.I | re.M)
    end = re.search(r"^\*\*\*\s*END OF[^\n]*", source, re.I | re.M)
    assert start and end and start.end() < end.start()
    text = unicodedata.normalize("NFKD", source[start.end():end.start()].lower())
    text = re.sub("[^a-z]+", " ", "".join(c for c in text if not unicodedata.combining(c)))
    return text.strip()


def code_table(a):
    if a == 27:
        return {c: (i,) for i, c in enumerate(NORMAL)}
    plain = COMMON[:a-1]
    remaining = [c for c in NORMAL if c not in plain]
    base = len(plain)
    width = 2 if base**2 >= len(remaining) else 3
    assert base**width >= len(remaining)
    table = {c: (i,) for i, c in enumerate(plain)}
    for i, c in enumerate(remaining):
        digits = tuple(i//base**k % base for k in reversed(range(width)))
        table[c] = (a-1, *digits)
    return table


def encode(source, a):
    table = code_table(a)
    return bytes(x for c in source for x in table[c])


def render(tokens, a):
    table = {v: c for c, v in code_table(a).items()}
    escape_width = max(map(len, table))
    pending = 0
    result = []
    while pending < len(tokens):
        start = tokens[pending]
        width = escape_width if a < 27 and start == a-1 else 1
        sequence = tuple(tokens[pending:pending+width])
        if sequence in table:
            result.append(table[sequence])
            pending += width
        else:
            result.append("�")
            pending += 1
    return "".join(result)


@cache
def recipe(a):
    from cr1413_common import recipe as source_recipe
    from lf1458_family import make_context  # Loaded only after task-local setup.

    geometry = read(GEOMETRY)
    branches = read(CONTRACT)["selections"]["S3"]["optimal_edit_sets"]
    # The pinned source factory reads a tracked geometry receipt, never an Eye packet.
    scope = source_recipe()
    scope["A"] = a
    return geometry, branches, scope, make_context


def plant(n, language, label, seed):
    from cr1558_rules import direct_supports

    a = alphabet(n)
    geometry, branches, scope, make_context = recipe(a)
    body = book(language)
    corpus = list(encode(body[len(body)//4:], a))
    rng = Random(seed)
    for attempt in range(128):
        source_seed, key_seed = rng.getrandbits(63), rng.getrandbits(63)
        branch = rng.randrange(len(branches))
        edits = branches[branch]
        removed = set(map(tuple, edits))
        keep = [pair for pair in direct_supports(geometry["S3"]["windows"])
                if not removed.intersection(pair)]
        scope["geometry"] = lambda: dict(geometry, S3=dict(geometry["S3"], edit_cells=edits,
                                                           retained_copy_equalities=keep))
        try:
            text, provenance = scope["source"](corpus, source_seed, "P")
        except AssertionError:
            # Reduced alphabets can collapse an imposed fork or edit relationship.
            continue
        # The historical source factory accepts a list. Store ordinary integers in JSON.
        text = [list(row) for row in text]
        key, retries = make_context(readers(n))["keygen"](key_seed, n, a)
        key["plaintext"] = text
        sites = readers(n)
        packet = dict(n=n, a=a, sites=sites, names=[], moves=[[0, list(range(n))]],
                      crib=text, ciphertext=encrypt(text, key["q"], key["T"], sites),
                      lm="-", source_model="-")
        assert tuple(map(len, text)) == LENGTHS
        assert all(left != right for row in packet["ciphertext"] for left, right in zip(row, row[1:]))
        physical = replay(packet, key)
        return packet, key, dict(label=label, source=read(CORPORA)["corpora"][language]["book"],
                                 language=language, seed=seed, source_seed=source_seed,
                                 key_seed=key_seed, branch=branch, rejected_source_draws=attempt,
                                 row_draws=sum(retries), offsets=provenance["prose_draw_offsets"],
                                 known_key=physical)
    raise RuntimeError(f"Exhausted frozen synthetic source draws for {label}")


def replay(packet, key, law="L1249"):
    n, a, sites = (packet[k] for k in ("n", "a", "sites"))
    q, moves, text = (key[k] for k in ("q", "T", "plaintext"))
    assert sites == readers(n) and a == len(sites) == len(moves)
    assert tuple(map(len, text)) == tuple(map(len, packet["ciphertext"]))
    assert sorted(q) == list(range(n))
    assert all(legal(move, x, sites, law, n) for x, move in enumerate(moves))
    assert all(q[i] == g for i, g in packet["names"])
    assert all(moves[x] == row for x, row in packet["moves"])
    assert decrypt(packet["ciphertext"], q, moves, sites) == text
    assert encrypt(text, q, moves, sites) == packet["ciphertext"]
    for body, cipher, crib in zip(text, packet["ciphertext"], packet["crib"], strict=True):
        assert len(body) == len(crib)
        assert all(x is None or x == y for x, y in zip(crib, body, strict=True))
        deck = q[:]
        for x in body:
            deck = [deck[(src + 1) % n] for src in moves[x]]
        for x, glyph in zip(reversed(body), reversed(cipher), strict=True):
            inverse = [None] * n
            for dst, src in enumerate(moves[x]):
                inverse[(src + 1) % n] = deck[dst]
            assert inverse[sites[x]] == glyph
            deck = inverse
        assert deck == q
    return dict(decoded=True, forward=True, reverse=True, letters=sum(map(len, text)),
                messages=len(text))


def cuts_for(rung):
    parts = [divmod(size*rung, TOTAL) for size in LENGTHS]
    cuts = [q for q, _ in parts]
    order = sorted(range(len(cuts)), key=lambda i: (-parts[i][1], i))
    for i in order[:rung-sum(cuts)]:
        cuts[i] += 1
    return cuts


def masked(packet, rung):
    cuts = cuts_for(rung)
    return dict(packet, crib=[row[:cut]+[None]*(len(row)-cut)
                              for row, cut in zip(packet["crib"], cuts, strict=True)])


@cache
def protected_cells():
    return {tuple(cell) for pair in read(GEOMETRY)["S3"]["fixed_background"] for cell in pair}


def matched(packet, seed):
    """Scramble eligible cells with reversible, no-double-preserving transpositions."""
    rng = Random(seed)
    protected = protected_cells()
    cipher, stats = [], []
    for m, (source, crib) in enumerate(zip(packet["ciphertext"], packet["crib"], strict=True)):
        eligible = [i for i, x in enumerate(crib) if x is None and (m, i) not in protected]
        row, accepted = source[:], 0
        for _ in range(40*len(eligible)):
            i, j = rng.sample(eligible, 2)
            if row[i] == row[j]:
                continue
            row[i], row[j] = row[j], row[i]
            neighbors = {k for k in (i-1, i, j-1, j) if 0 <= k < len(row)-1}
            if any(row[k] == row[k+1] for k in neighbors):
                row[i], row[j] = row[j], row[i]
            else:
                accepted += 1
        changed = sum(x != y for x, y in zip(row, source, strict=True))
        assert changed and Counter(row) == Counter(source)
        assert all(crib[i] is None and (m, i) not in protected
                   for i, (x, y) in enumerate(zip(row, source, strict=True)) if x != y)
        assert all(x != y for x, y in zip(row, row[1:]))
        cipher.append(row)
        stats.append(dict(eligible=len(eligible), changed=changed, accepted=accepted))
    return dict(packet, ciphertext=cipher), stats


def seed_for(label):
    from hashlib import sha256

    return int.from_bytes(sha256(f"LADDERSCALE1748/{label}".encode()).digest()[:8], "big")
