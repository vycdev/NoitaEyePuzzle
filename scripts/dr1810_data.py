"""Step 1810 inputs and practice model, adapted from step 1807."""

from functools import cache
from hashlib import sha256
from operator import itemgetter
from random import Random
from resource import RUSAGE_CHILDREN, getrusage
import subprocess
from time import process_time

from ft1578_runtime import ROOT, awake, environment, pin, read, utc, verify, write

WORK = ROOT / "generated/driftrule_1810"
OUT = ROOT / "results/driftrule_1810_20261126"
HISTORY = ROOT / "results/forbid_1804_20261126"
HARD = 10800

assert WORK.is_dir()
environment(WORK / "tmp")

from cz1759_model import prefix_lengths
from el1774_model import LANGUAGES, N, Practice, proposal
from el1774_run import FRAME
from fm1577_common import decrypt, encrypt
from fb1804_sources import read_book
from nj1775_model import bank
from sa1800_model import brute_update, move_row
from sa1800_sources import split_book

BANK_SIZE = 27
NAMES = ("east1", "west1", "east2", "west2", "east3", "west3", "east4", "west4", "east5")
SHORT = ("E1", "W1", "E2", "W2", "E3", "W3", "E4", "W4", "E5")
LEGACY = ("BASE_PATTERNS", "EXTRA_PATTERNS")
POWER = 10
MIN_POWER = 8


def git(*args, timeout=100):
    return subprocess.check_output(
        ["git", "-c", "pack.threads=1", "-c", "fetch.parallel=1", *args],
        cwd=ROOT, timeout=timeout, text=True,
    ).strip()


@cache
def elapsed_start():
    return read(OUT / "START.json")["start_awake"]


def elapsed():
    return awake() - elapsed_start()


def tick(limit=HARD):
    age = elapsed()
    if not 0 <= age < min(limit, HARD):
        raise TimeoutError(f"Awake deadline reached at {age:.3f} seconds")
    return age


def cpu():
    child = getrusage(RUSAGE_CHILDREN)
    return round(process_time() + child.ru_utime + child.ru_stime, 6)


def record(label, status, **data):
    OUT.mkdir(parents=True, exist_ok=True)
    path = OUT / f"{label}.json"
    if path.exists():
        raise FileExistsError(path)
    write(path, dict(status=status, utc=utc(), awake_seconds=round(elapsed(), 3),
                     cpu_seconds=cpu(), **data))
    print(label, status, flush=True)


def begin(label, seconds):
    age = tick()
    deadline = min(age + seconds, HARD - 60)
    record(label + "_START", "RUNNING", deadline_awake_seconds=round(deadline, 3),
           remaining_awake_seconds=round(HARD - age, 3))
    return deadline


def seed(*parts):
    label = "/".join(map(str, ("DRIFTRULE1810", *parts)))
    return int.from_bytes(sha256(label.encode()).digest()[:8], "big")


@cache
def frame():
    return read(FRAME)["framing"]


@cache
def catalog():
    models = {}
    tables = {}
    for archive in LEGACY:
        path = HISTORY / f"{archive}.json"
        archive_data = read(path)
        models.update(archive_data["shapes"])
        for group in archive_data["groups"]:
            for rule in group["rules"]:
                tables[rule] = (archive_data["length"], group["minimal"])
    stopped = []
    for receipt in ("STAGE2", "STAGE4_PILOT"):
        stopped.extend(read(HISTORY / f"{receipt}.json")["powered"])
    assert len(models) == 96 and len(stopped) == 13
    active = {name: shape for name, shape in models.items() if name not in stopped}
    assert len(active) == 83
    return models, tables, stopped, active


@cache
def pulls(rule, n=N):
    shape = catalog()[0][rule]
    return [[(old + 1) % n for old in row(rule, r, shape, n)] for r in range(n)]


def row(rule, reader, shape, n):
    if rule == "advance":
        return list(range(n))
    if shape is None:
        return move_row(rule, reader, n)
    support, images = shape
    permutation = list(range(n))
    for before, after in zip(support, images, strict=True):
        permutation[(reader - 1 + after) % n] = (reader - 1 + before) % n
    return permutation


def physical(deck, reader, rule, shape):
    if rule == "advance":
        return deck[1:] + deck[:1]
    if shape is None:
        return brute_update(deck, reader, rule)
    advanced = deck[1:] + deck[:1]
    result = advanced.copy()
    support, images = shape
    for before, after in zip(support, images, strict=True):
        result[(reader - 1 + after) % len(deck)] = advanced[(reader - 1 + before) % len(deck)]
    return result


def deck_digest(cipher):
    return sha256(bytes(x for body in cipher for x in body)).hexdigest()


def physical_replay(cipher, seq, reset, rule):
    shape = catalog()[0][rule]
    for body, sites, start in zip(cipher, seq, reset, strict=True):
        deck = list(start)
        for glyph, r in zip(body, sites, strict=True):
            assert glyph == deck[r]
            deck = physical(deck, r, rule, shape)
    return sum(map(len, cipher))


def physical_emit(seq, reset, rule):
    shape = catalog()[0][rule]
    out = []
    for sites, start in zip(seq, reset, strict=True):
        deck = list(start)
        body = []
        for r in sites:
            body.append(deck[r])
            deck = physical(deck, r, rule, shape)
        out.append(body)
    return out


def emit(text, readers, reset, rule):
    gather = [itemgetter(*pulls(rule)[r]) for r in readers]
    output = []
    for txt in text:
        deck = reset
        body = []
        for a in txt:
            body.append(deck[readers[a]])
            deck = gather[a](deck)
        output.append(body)
    return output


def book_intervals(body, part):
    # 1804 sampled within the middle half of each word third after encoding.
    # The first/last fifth of a third stay within the held-out quarters.
    third = split_book(body, 1 + part // 2).split()
    k = len(third) // 5
    candidate = third[:k] if part % 2 == 0 else third[-k:]
    from ls1748_data import alphabet, encode
    whole = list(encode(" ".join(third), alphabet(N)))
    encoded = list(encode(" ".join(candidate), alphabet(N)))
    assert len(encoded) < len(whole) // 4 - 1
    assert encoded == (whole[:len(encoded)] if part % 2 == 0 else whole[-len(encoded):])
    return " ".join(candidate), len(encoded), len(whole)


@cache
def practice(part):
    source = read(OUT / "SOURCES_FINAL.json" if part == 6 else HISTORY / "SOURCES.json")["selected"]
    bodies = {b["id"]: book_intervals(read_book(b, WORK), 4 if part == 6 else part)[0]
              for specs in source.values() for b in specs}
    return Practice(frame(), bodies), source


@cache
def text_packet(purpose, lang, index):
    part = dict(sound=1, quick=3, adjacency=3, power=6)[purpose]
    generator, books = practice(part)
    spec = books[lang][index % len(books[lang])]
    text, offsets = generator.source(spec, seed(purpose, lang, index, "text"))
    return text, dict(book=spec["id"], block=part, offsets=offsets,
                      source_seed=seed(purpose, lang, index, "text"))


def plant(rule, lang, index, purpose="sound", adjacent=False):
    text, meta = text_packet(purpose, lang, index)
    readers = bank("random" if adjacent else "no-adjacent", seed(purpose, lang, index, "readers"))
    reset = Random(seed(purpose, lang, index, "reset")).sample(range(N), N)
    cipher = emit(text, readers, reset, rule)
    seq = [[readers[a] for a in body] for body in text]
    return cipher, seq, readers, reset, meta


def controls(purpose, lang, index):
    text, meta = text_packet(purpose, lang, index)
    for attempt in range(64):
        sites = bank("no-adjacent", seed(purpose, lang, index, "control-readers", attempt))
        rng = Random(seed(purpose, lang, index, "control-key", attempt))
        reset = rng.sample(range(N), N)
        moves = [proposal("W4", letter, rng) for letter in range(BANK_SIZE)]
        w4 = encrypt(text, reset, moves, sites)
        if any(g == h for body in w4 for g, h in zip(body, body[1:])):
            continue
        pure = emit(text, sites, reset, "advance")
        assert not any(g == h for body in pure for g, h in zip(body, body[1:]))
        assert text == decrypt(w4, reset, moves, sites)
        for msg in (w4, pure):
            assert prefix_lengths(msg) == list(map(tuple, frame()["opening_pairs"]))
        return dict(W4=w4, advance=pure), dict(**meta, attempts=attempt + 1,
                                               withheld_range_part=4 if purpose == "power" else meta["block"],
                                               digests=[deck_digest(w4), deck_digest(pure)])
    raise ValueError(f"Zero-double W4 draw failed for {purpose}/{lang}/{index}")
