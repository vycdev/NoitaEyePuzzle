"""Pinned public sources and practice packets for the compact Noita rules."""
from functools import cache
from hashlib import sha256
from itertools import combinations
from operator import itemgetter
from pathlib import Path
from random import Random
import shutil
import subprocess

from ft1578_runtime import ROOT, awake, environment, free_disk, pin, read, utc, verify, write

WORK = ROOT / "generated/exacttrack_1814"
OUT = ROOT / "results/exacttrack_1814_20261126"
DRIFT = ROOT / "results/driftrule_1810_20261126"
JOINT = ROOT / "results/jointrule_1807_20261126"
FORBID = ROOT / "results/forbid_1804_20261126"
FRAME = ROOT / "results/commtrim_1761_20261125/PROTOCOL.json"
SOURCE = ROOT / "scripts/et1814_track.cpp"
BINARY = WORK / "track.dylib"
HARD = 12600
N, K = 83, 27
NAMES = ("east1", "west1", "east2", "west2", "east3", "west3", "east4", "west4", "east5")
SHORT = ("E1", "W1", "E2", "W2", "E3", "W3", "E4", "W4", "E5")
LANGUAGES = ("en", "fi")
environment(WORK / "tmp")

from cz1759_model import prefix_lengths
from el1774_model import Practice, proposal
from fm1577_common import decrypt, encrypt
from ls1748_data import alphabet, encode
from nj1775_model import bank, separated
from sa1800_model import brute_update, move_row
from sa1800_sources import digest, download, parse_body, split_book


@cache
def started():
    return read(OUT / "START.json")["start_awake"]


def elapsed():
    return awake() - started()


def tick(limit=HARD):
    current = elapsed()
    if not 0 <= current < min(HARD, limit):
        raise TimeoutError(f"Awake limit reached at {current:.3f} seconds")
    return current


def begin(stage, duration):
    current = tick()
    deadline = min(current + duration, HARD - 120)
    record(f"{stage}_START", "RUNNING", deadline_awake_seconds=round(deadline, 3),
           free_bytes=free_disk())
    return deadline


def record(label, status, **fields):
    path = OUT / f"{label}.json"
    if path.exists():
        raise FileExistsError(path)
    data = dict(status=status, utc=utc(), awake_seconds=round(elapsed(), 3), **fields)
    write(path, data)
    print(f"{label} {status} {data['awake_seconds']:.3f} awake seconds", flush=True)
    return data


def seed(*parts):
    label = "/".join(map(str, ("EXACTTRACK1814", *parts)))
    return int.from_bytes(sha256(label.encode()).digest()[:8], "big")


def git(*args):
    free_disk()
    return subprocess.run(
        ["git", "-c", "pack.threads=1", "-c", "fetch.parallel=1", *args],
        cwd=ROOT, check=True, timeout=75, stdout=subprocess.PIPE,
    ).stdout


def build():
    free_disk()
    subprocess.run(["clang++", "-std=c++20", "-O3", "-Wall", "-Wextra", "-Werror", "-dynamiclib",
                    str(SOURCE), "-o", str(BINARY)], cwd=ROOT, check=True, timeout=45)


@cache
def framing():
    return read(FRAME)["framing"]


@cache
def shapes():
    return {rule: shape for label in ("BASE_PATTERNS", "EXTRA_PATTERNS")
            for rule, shape in read(FORBID / f"{label}.json")["shapes"].items()}


@cache
def pulls(rule, n):
    shape = shapes()[rule]
    rows = []
    for r in range(n):
        if rule == "advance":
            row = list(range(n))
        elif shape is None:
            row = move_row(rule, r, n)
        else:
            support, images = shape
            row = list(range(n))
            for old, new in zip(support, images, strict=True):
                row[(r - 1 + new) % n] = (r - 1 + old) % n
        assert sorted(row) == list(range(n))
        rows.append([(old + 1) % n for old in row])
    return rows


def step(deck, r, rule):
    shape = shapes()[rule]
    if rule == "advance":
        return deck[1:] + deck[:1]
    if shape is None:
        return brute_update(deck, r, rule)
    n = len(deck)
    advanced = deck[1:] + deck[:1]
    result = advanced.copy()
    support, images = shape
    for old, new in zip(support, images, strict=True):
        result[(r - 1 + new) % n] = advanced[(r - 1 + old) % n]
    return result


def emit(sites, reset, rule):
    output = []
    for seq in sites:
        deck = list(reset)
        body = []
        for r in seq:
            body.append(deck[r])
            deck = step(deck, r, rule)
        output.append(body)
    return output


def digest_packet(cipher):
    return sha256(bytes(g for body in cipher for g in body)).hexdigest()


def restore_book(spec):
    pinned = spec["raw"]
    relative = Path(pinned["path"])
    destination = WORK / "sources" / relative.name
    destination.parent.mkdir(exist_ok=True)
    clones = [ROOT, ROOT.parent / "NoitaEyePuzzle"]
    clones.extend(ROOT.parent / f"NoitaEyePuzzle-lane{j}" for j in range(2, 16) if j != 3)
    candidates = [destination, *(clone / relative for clone in clones),
                  ROOT / "generated/jointrule_1807/sources" / relative.name]
    for source in candidates:
        if source.is_file() and source.stat().st_size == pinned["bytes"]:
            try:
                verify(pinned, source)
            except ValueError:
                continue
            if source != destination:
                shutil.copyfile(source, destination)
            break
    else:
        downloaded = destination.with_suffix(".download")
        download(downloaded, spec["url"])
        verify(pinned, downloaded)
        downloaded.replace(destination)
    _, body = parse_body(destination.read_text(encoding=spec["encoding"]))
    assert digest(body) == spec["normalized_sha256"]
    return body, pin(destination)


@cache
def practice():
    selected = read(DRIFT / "SOURCES_FINAL.json")["selected"]
    bodies, pins = {}, {}
    for specs in selected.values():
        for spec in specs:
            body, pinned = restore_book(spec)
            third = split_book(body, 3).split()
            first_fifth = " ".join(third[:len(third) // 5])
            symbols = list(encode(first_fifth, alphabet(N)))
            assert len(symbols) == spec["held_out_range"]["depth_encoded"]
            bodies[spec["id"]] = first_fifth
            pins[spec["id"]] = pinned
    return Practice(framing(), bodies), selected, pins


@cache
def text_packet(stage, lang, index):
    maker, books, _ = practice()
    spec = books[lang][index % len(books[lang])]
    text_seed = seed(stage, lang, index, "book")
    text, offsets = maker.source(spec, text_seed)
    assert list(map(len, text)) == framing()["lengths"]
    assert prefix_lengths(text) == list(map(tuple, framing()["opening_pairs"]))
    return text, dict(book=spec["id"], source_seed=text_seed, offsets=offsets)


def plant(rule, stage, lang, index):
    text, meta = text_packet(stage, lang, index)
    readers = bank("no-adjacent", seed(stage, lang, index, "bank"))
    reset = Random(seed(stage, lang, index, "reset")).sample(range(N), N)
    sites = [[readers[a] for a in body] for body in text]
    cipher = emit(sites, reset, rule)
    assert prefix_lengths(cipher) == list(map(tuple, framing()["opening_pairs"]))
    return cipher, sites, readers, reset, meta


@cache
def controls(stage, lang, index):
    text, meta = text_packet(stage, lang, index)
    for attempt in range(64):
        readers = bank("no-adjacent", seed(stage, lang, index, "control-bank", attempt))
        rng = Random(seed(stage, lang, index, "control-key", attempt))
        reset = rng.sample(range(N), N)
        moves = [proposal("W4", a, rng) for a in range(K)]
        w4 = encrypt(text, reset, moves, readers)
        if any(a == b for body in w4 for a, b in zip(body, body[1:])):
            continue
        sites = [[readers[a] for a in body] for body in text]
        advance = emit(sites, reset, "advance")
        assert decrypt(w4, reset, moves, readers) == text
        for cipher in (w4, advance):
            assert prefix_lengths(cipher) == list(map(tuple, framing()["opening_pairs"]))
        return {"W4": w4, "advance": advance}, dict(**meta, attempts=attempt + 1)
    raise ValueError(f"No zero-double W4 draw for {stage}/{lang}/{index}")


def complete_bank(reads, n, k, adjacent):
    def room(occupied):
        if not occupied:
            return n if adjacent else n // 2
        if adjacent:
            return n
        blocked = set(occupied)
        blocked.update((r + d) % n for r in occupied for d in (-1, 1))
        anchor = min(blocked)
        run, maximum = 0, len(occupied)
        for i in range(1, n + 1):
            if (anchor + i) % n in blocked:
                maximum += (run + 1) // 2
                run = 0
            else:
                run += 1
        return maximum
    out = set(reads)
    assert len(out) <= k and (adjacent or separated(out, n))
    for r in range(n):
        if len(out) == k:
            break
        if r in out or (not adjacent and any((r + d) % n in out for d in (-1, 1))):
            continue
        if room(out | {r}) >= k:
            out.add(r)
    assert len(out) == k
    return sorted(out)


def physical_check(cipher, sites, resets, rule, n, k, adjacent):
    assert len(sites) == len(cipher) == len(resets)
    legal_bank = complete_bank((r for body in sites for r in body), n, k, adjacent)
    seen = 0
    for body, readers, reset in zip(cipher, sites, resets, strict=True):
        assert sorted(reset) == list(range(n))
        seq = [legal_bank.index(r) for r in readers]
        replay = emit([[legal_bank[a] for a in seq]], reset, rule)[0]
        assert len(replay) == len(body)
        assert all(g == -1 or g == actual for g, actual in zip(body, replay, strict=True))
        seen += sum(g != -1 for g in body)
    return seen


def match_sites(expected, found, n):
    from scipy.optimize import linear_sum_assignment
    import numpy as np

    contingency = np.zeros((n, n), dtype=int)
    for a, b in zip(expected, found, strict=True):
        for r, q in zip(a, b, strict=True):
            contingency[r, q] += 1
    row, column = linear_sum_assignment(contingency, maximize=True)
    return int(contingency[row, column].sum())


def toy_oracle(cipher, rule, tier, n, k, adjacent):
    """Enumerate concrete banks and all wire paths compatible with the naming."""
    identity = tuple(range(n))
    literal_actions = [itemgetter(*step(list(identity), r, rule)) for r in identity]
    bodies = sorted(cipher, key=lambda body: (len(set(body)) - len(body), -len(body)))

    def walks(body, clock, deck, naming, occupied, readers):
        if clock == len(body):
            yield naming, occupied
            return
        glyph = body[clock]
        for r in readers:
            card = deck[r]
            other = naming.get(glyph)
            if glyph == -1 or other == card:
                yield from walks(body, clock + 1, literal_actions[r](deck), naming, occupied, readers)
            elif other is None and card not in occupied:
                yield from walks(body, clock + 1, literal_actions[r](deck), naming | {glyph: card},
                                 occupied | {card}, readers)

    def match(b, naming, occupied, readers):
        if b == len(bodies):
            return True
        return any(match(b + 1, images, used, readers)
                   for images, used in walks(bodies[b], 0, identity, naming, occupied, readers))

    def compatible(readers):
        if tier == "A":
            return all(next(walks(body, 0, identity, {}, set(), readers), None) is not None
                       for body in bodies)
        return match(0, {}, set(), readers)

    return any(compatible(readers) for readers in combinations(range(n), k)
               if adjacent or separated(readers, n))


def rule_plan():
    frozen = read(DRIFT / "FREEZE.json")
    stage = read(DRIFT / "STAGE1.json")["rules"]
    rules = [rule for rule in frozen["rule_order"] if rule != "hop2"]
    assert len(rules) == len(set(rules)) == 80

    def drift(rule):
        datum = stage[rule]["bounds"]["unread"]
        sizes = datum["sizes"]
        return (sum(sizes[min(i, len(sizes) - 1)] for i in range(1, 13)),
                len(datum["increments"]), rule)

    ordered = sorted(rules, key=drift)
    named = [r for r in ordered if not r.startswith(("swap_", "cycle_"))]
    swaps = [r for r in ordered if r.startswith("swap_")]
    cycles = [r for r in ordered if r.startswith("cycle_")]
    assert list(map(len, (named, swaps, cycles))) == [3, 18, 59]
    chosen = set(named + [swaps[i * (len(swaps) - 1) // 3] for i in range(4)] +
                 [cycles[i * (len(cycles) - 1) // 4] for i in range(5)])
    return ordered, [r for r in ordered if r in chosen], {r: drift(r)[:2] for r in ordered}
