"""Frozen opening-residue screen for natural Noita puzzle decks."""

import argparse
from collections import Counter, deque
import ctypes
from functools import cache
from hashlib import sha256
from itertools import combinations, permutations, product
import json
from pathlib import Path
from random import Random
import re
from resource import RUSAGE_CHILDREN, getrusage
import subprocess
from time import process_time
from urllib.request import urlopen

from ft1578_runtime import ROOT, awake, environment, pin, read, utc, verify, write

OUT = ROOT / "results/natdeck_1802_20261126"
WORK = ROOT / "generated/natdeck_1802"
FRAME = ROOT / "results/commtrim_1761_20261125/PROTOCOL.json"
BOOKS = ROOT / "results/noadj_1775_20261125/PROTOCOL.json"
EYES = ROOT / "data/derived/messages.json"
SOURCE = ROOT / "scripts/nd1802_score.cpp"
LIBRARY = WORK / "nd1802_score.dylib"
WINDOWS = (8, 16, 32)
PRIMARY = 16
N = 83
SITE_COUNT = 27
PILOT_RENAMES = 1000
EYE_RENAMES = 10000
PILOT_SIZE = 10
ALPHA = 0.01
LAWS = ("L1249", "W4")
LANGS = ("en", "fi")
NAMES = ("east1", "west1", "east2", "west2", "east3", "west3", "east4", "west4", "east5")
IDENTITY = tuple(range(N))
DIRECTIONS = tuple(range(5))
ORDERS = tuple(permutations(range(3)))
REFLECTION = DIRECTIONS[::-1]


@cache
def started():
    return read(OUT / "START.json")


def clock(stage=None):
    elapsed = awake() - started()["start_awake"]
    limit = started()["stage0_limit_seconds" if stage == 0 else "awake_limit_seconds"]
    if not 0 <= elapsed < limit:
        raise TimeoutError(f"Stage {stage} exceeded the awake budget at {elapsed:.3f}s")
    return elapsed


def checkpoint(name, **fields):
    path = OUT / f"{name}.json"
    if path.exists():
        raise FileExistsError(path)
    children = getrusage(RUSAGE_CHILDREN)
    write(path, dict(utc=utc(), awake_seconds=round(clock(), 3),
                     cpu_seconds=round(process_time() + children.ru_utime + children.ru_stime, 3),
                     **fields))
    print(name, fields.get("status"), flush=True)


def seed(*parts):
    label = "/".join(("NATDECK1802", *map(str, parts)))
    return int.from_bytes(sha256(label.encode()).digest()[:16], "big")


@cache
def frame():
    return read(FRAME)["framing"]


def load_eyes():
    raw = EYES.read_bytes()
    messages = json.loads(raw)["messages"]
    cipher = []
    for name in NAMES:
        body = messages[name]
        digits = [tuple(trigram["digits"]) for trigram in body["trigrams"]]
        assert [sum(x * 5**(2-i) for i, x in enumerate(triple)) for triple in digits] == body["values"]
        assert all(len(triple) == 3 and all(0 <= x < 5 for x in triple) for triple in digits)
        cipher.append(body["values"][1:])
    return cipher, dict(path=str(EYES.relative_to(ROOT)), bytes=len(raw), sha256=sha256(raw).hexdigest())


@cache
def opening_nodes():
    pairs = {(a, b): depth for a, b, depth in frame()["opening_pairs"]}
    assert len(pairs) == 36 and set(pairs.values()) == {2, 5, 9, 20, 24}
    tree = frame()["opening_tree"]
    assert [depth for depth, _ in tree] == [2, 5, 9, 20, 24]
    assert all(pairs[min(a, b), max(a, b)] == depth
               for depth, groups in tree for a, b in combinations(sum(groups, []), 2)
               if not any(a in g and b in g for g in groups))
    return tuple((t, b) for t in range(max(WINDOWS)) for b in range(len(NAMES))
                 if not any(t < pairs[a, b] for a in range(b)))


def inventory(cipher):
    from cz1759_model import prefix_lengths

    assert list(map(len, cipher)) == frame()["lengths"]
    assert prefix_lengths(cipher) == list(map(tuple, frame()["opening_pairs"]))
    return dict(glyphs=sum(map(len, cipher)), labels=len(set().union(*map(set, cipher))),
                doubles=sum(a == b for body in cipher for a, b in zip(body, body[1:])))


def observations(cipher):
    return bytes(cipher[b][t] for t, b in opening_nodes())


@cache
def counts():
    return {t: sum(clock < t for clock, _ in opening_nodes()) for t in WINDOWS}


def ranks(order, directions):
    def transformed(label):
        digits = label // 25, label // 5 % 5, label % 5
        return tuple(directions[digits[i]] for i in order)

    result = [0] * N
    for rank, label in enumerate(sorted(IDENTITY, key=transformed)):
        result[label] = rank
    return tuple(result)


@cache
def family(name):
    directions = (DIRECTIONS,) if name == "F" else tuple(permutations(DIRECTIONS))
    maps = []
    seen = set()
    for mapping, order in product(directions, ORDERS):
        rank = ranks(order, mapping)
        reverse = tuple(N - 1 - x for x in rank)
        if rank not in seen and reverse not in seen:
            maps.append((order, mapping, rank))
            seen.add(rank)
    return tuple(maps)


def relabels(label, n):
    rng = Random(seed("relabel", label))
    return b"".join(bytes(rng.sample(IDENTITY, N)) for _ in range(n))


@cache
def scanner():
    byte_ptr = ctypes.POINTER(ctypes.c_uint8)
    func = ctypes.CDLL(str(LIBRARY)).nd1802_scan
    func.argtypes = [byte_ptr, byte_ptr, ctypes.c_int, ctypes.c_int, byte_ptr,
                     ctypes.c_int, byte_ptr, ctypes.c_int, ctypes.POINTER(ctypes.c_int)]
    func.restype = None
    return func


def native(glyphs, maps, relabellings, limit, *, name="F"):
    assert limit in (16, 32) and len(relabellings) % N == 0
    n = counts()[limit]
    assert len(glyphs) >= n
    byte_array = ctypes.c_uint8
    glyphs = (byte_array * n).from_buffer_copy(glyphs[:n])
    times = (byte_array * n)(*(t for t, _ in opening_nodes()[:n]))
    rank_bytes = bytes(x for _, _, rank in maps for x in rank)
    rank_array = (byte_array * len(rank_bytes)).from_buffer_copy(rank_bytes)
    running = scanner()
    block = 32 if name == "F2" else 250
    for start in range(0, len(relabellings), N * block):
        clock()
        perm = relabellings[start:start + N * block]
        draws = len(perm) // N
        values = (ctypes.c_int * (6 * draws))()
        running(glyphs, times, counts()[16], n, rank_array, len(maps),
                (byte_array * len(perm)).from_buffer_copy(perm), draws, values)
        for i in range(0, 6 * draws, 6):
            yield {8: (counts()[8], None, None),
                   16: tuple(values[i:i + 3]), 32: tuple(values[i + 3:i + 6])}


def distribution(glyphs, maps, perm, limit, name):
    scores = {t: Counter() for t in WINDOWS if t <= limit}
    for sample in native(glyphs, maps, perm, limit, name=name):
        for t, values in scores.items():
            values[sample[t][0]] += 1
    return scores


def direct(glyphs, rank, d, t, rename=IDENTITY):
    return Counter((rank[rename[g]] - d*i) % N for g, (i, _) in
                   zip(glyphs[:counts()[t]], opening_nodes()[:counts()[t]], strict=True))


def winner(glyphs, maps, t, selected):
    value, m, d = selected
    order, directions, rank = maps[m]
    bins = direct(glyphs, rank, d, t)
    top = sorted(IDENTITY, key=lambda x: (-bins[x], x))[:SITE_COUNT]
    assert value == sum(bins[x] for x in top)
    return dict(covered=value, observations=counts()[t], fraction=value / counts()[t],
                digit_order=order, direction_order=directions, step=d,
                residues=[dict(value=x, count=bins[x]) for x in top])


def source_practice():
    from cz1759_sources import normalize
    from el1774_model import Practice

    books = read(BOOKS)["books"]
    bodies = {}
    for book in books.values():
        target = ROOT / book["raw"]["path"]
        if not target.is_file():
            target = WORK / Path(book["raw"]["path"]).name
            if not target.is_file():
                with urlopen(book["fetch_url"], timeout=25) as response:
                    payload = response.read(4_000_001)
                assert 1000 < len(payload) <= 4_000_000
                target.write_bytes(payload)
        verify(book["raw"], target)
        raw = target.read_text(encoding="utf-8-sig")
        _, body, _ = re.split(r"^\*\*\*[^\S\n]*(?:START|END) OF [^\n]+\*\*\*[^\S\n]*$",
                               raw, maxsplit=2, flags=re.M)
        text = normalize(body)
        assert len(text) == book["normalized_chars"]
        assert sha256(text.encode()).hexdigest() == book["normalized_sha256"]
        bodies[book["id"]] = text
    return books, Practice(frame(), bodies)


def practice_key(law, label):
    from el1774_model import proposal
    from nj1775_model import bank

    rng = Random(seed(label, "natural-key"))
    order = rng.choice(ORDERS)
    d = rng.randrange(1, N)
    rank = ranks(order, DIRECTIONS)
    inverse = sorted(IDENTITY, key=rank.__getitem__)
    natural = [inverse[d*j % N] for j in IDENTITY]
    assert all(rank[g] == d*j % N for j, g in enumerate(natural))
    random = Random(seed(label, "random-reset")).sample(IDENTITY, N)
    readers = bank("no-adjacent", seed(label, "readers"))
    move_rng = Random(seed(label, "moves"))
    moves = [proposal(law, letter, move_rng) for letter in range(SITE_COUNT)]
    return natural, random, readers, moves, order, d


def independent_roundtrip(text, cipher, reset, moves, readers, order, d):
    site_for_card = {g: j for j, g in enumerate(reset)}
    rank = ranks(order, DIRECTIONS)
    by_site = {site: ch for ch, site in enumerate(readers)}
    clean = Counter()
    for plain, encrypted in zip(text, cipher, strict=True):
        deck = deque(reset)
        untouched = set(IDENTITY)
        for t, (letter, glyph) in enumerate(zip(plain, encrypted, strict=True)):
            site = deck.index(glyph)
            assert by_site[site] == letter
            if glyph in untouched:
                assert site == (site_for_card[glyph] - t) % N
                assert (rank[glyph] - d*t) % N == d*readers[letter] % N
                for cutoff in WINDOWS:
                    if t < cutoff:
                        clean[cutoff] += 1
            deck.rotate(-1)
            row = moves[letter]
            untouched.difference_update(g for i, g in enumerate(deck) if row[i] != i)
            deck = deque(deck[i] for i in row)
    return clean


def build():
    subprocess.run(["clang++", "-O3", "-std=c++17", "-dynamiclib", str(SOURCE),
                    "-o", str(LIBRARY)], check=True, timeout=90)


def stage0():
    clock(0)
    checkpoint("STAGE0_START", status="RUNNING")
    cipher, eye_pin = load_eyes()
    assert inventory(cipher) == dict(glyphs=1027, labels=83, doubles=0)
    assert set().union(*map(set, cipher)) == set(IDENTITY)
    assert counts() == {8: 20, 16: 59, 32: 179}
    # Test the integer residue identity on every label and each local clock,
    # for all steps and orderings under one direction order. F2 complements
    # are checked independently over all direction permutations below.
    for order in ORDERS:
        rank, reverse = ranks(order, DIRECTIONS), ranks(order, REFLECTION)
        assert all(reverse[g] == N - 1 - rank[g] for g in IDENTITY)
        for d, t in product(range(1, N), range(32)):
            assert all((reverse[g] - (N-d)*t) % N == (N - 1 - (rank[g] - d*t)) % N
                       for g in IDENTITY)
    for order, direction in product(ORDERS, permutations(DIRECTIONS)):
        forward = ranks(order, direction)
        reverse = ranks(order, tuple(4-x for x in direction))
        assert reverse == tuple(N - 1 - x for x in forward)

    books, model = source_practice()
    checks = []
    for lang in LANGS:
        label = f"correctness/{lang}"
        book = books[f"{lang}0"]
        text, _ = model.source(book, seed(label, "source"))
        q, _, readers, moves, order, d = practice_key("W4", label)
        encrypted = model.replay(text, q, moves, readers)
        clean = independent_roundtrip(text, encrypted, q, moves, readers, order, d)
        checks.append(dict(language=lang, book=book["id"], letters=sum(map(len, encrypted)),
                           known_key_exact=True, independent_clean_reads_by_window=clean,
                           digit_order=order, step=d))

    clock(0)
    checkpoint("STAGE0", status="PASS", ledger_commit=started()["baseline"],
               ledger_review={
                   "paths": ["notes/IDEAS.md", "data/research-map.json", "notes/EYE_FACTS.md"],
                   "exact_repeat": False,
                   "nearby": ["RESETRES1769 compares equal-label cross-clock pairs without fixed naming.",
                              "RESETNAME1770 infers an unknown reset naming from candidate domains.",
                              "Finite wheel / translated supports use whole bodies and arbitrary naming.",
                              "Progressive Quagmire83 uses whole-message keyword-driven masks.",
                              "DIGITMAP1740 tests copy maps, rather than opening concentration."]},
               eye_input=eye_pin, eye_inventory=inventory(cipher), collapsed_counts=counts(),
               family_pairs={"F": 6*82, "F2": 6*120*82},
               evaluated_rank_maps={name: len(family(name)) for name in ("F", "F2")},
               rank_reflection_direction_maps_checked=720, controls=checks)


def stage1():
    clock(1)
    checkpoint("STAGE1_START", status="RUNNING")
    assert read(OUT / "STAGE0.json")["status"] == "PASS"
    build()
    checks = 0
    for i in range(6):
        glyphs = bytes(Random(seed("standin", i)).sample(list(IDENTITY)*3, counts()[32]))
        perm = relabels(f"standin/{i}", 3)
        maps = family("F") if i < 4 else family("F2")[:13]
        for j, values in enumerate(native(glyphs, maps, perm, 32)):
            rename = perm[j*N:(j+1)*N]
            assert sorted(rename) == list(IDENTITY)
            for t in (16, 32):
                best = (0, 0, 0)
                for m, (_, _, rank) in enumerate(maps):
                    for d in range(1, N):
                        hist = direct(glyphs, rank, d, t, rename)
                        covered = sum(v for _, v in hist.most_common(SITE_COUNT))
                        if covered > best[0]:
                            best = (covered, m, d)
                assert best == values[t]
                checks += 1
    dependencies = [FRAME, BOOKS, SOURCE, Path(__file__).resolve()]
    dependencies += [ROOT / f"scripts/{name}.py" for name in (
        "cz1759_model", "cz1759_packets", "cz1759_sources", "cz1760_packets",
        "el1774_model", "fm1577_common", "ft1578_runtime", "nj1775_model",
        "cr1413_common", "eg1279_generator", "jp1746_model", "ls1748_data",
        "rr1769_measure", "rn1770_measure", "rn1770_audit",
    )]
    checkpoint("STAGE1", status="FROZEN", dependencies=list(map(pin, dependencies)),
               eye_input=read(OUT / "STAGE0.json")["eye_input"],
               hypothesis="An untouched natural-reset card gives N(g_t)-d*t = fixed reader residue mod 83.",
               observation="Zero-based clock, one first-index message per published shared opening node.",
               statistic="Sum of largest 27 integer residue counts, divided by retained observations.",
               primary=PRIMARY, secondary=[8, 32], read_sites=SITE_COUNT,
               degenerate_T8="20 observations, hence every key and permutation has coverage 20/20.",
               family={"F": "6 digit orders; d=1..82", "F2": "F x 120 common direction permutations"},
               tie_rule="First ascending direction permutation, digit order, d; residue ties ascending.",
               optimization="Skip identical and complementary ranks, keeping earliest order. All 82 steps evaluated.",
               seed_rule="SHA-256 first 128 bits, big endian, root NATDECK1802; "
                         "Python 3.12 Random.sample permutes all 83 glyphs independently.",
               tail="One-sided plus-one p=(1+# null score >= observed)/(1+# nulls). Strict p<.01.",
               samples=dict(pilot_per_rule_language_reset=PILOT_SIZE, pilot_nulls=PILOT_RENAMES,
                            eye_nulls=EYE_RENAMES),
               pilot_model="Fresh 1775 source and move draws from its four pinned public books. "
                           "Alternate books by index within language. For each rule and language, "
                           "natural/random reset pairs share a source, non-adjacent reader bank and moves. "
                           "Keep first draws with no conditioning on realized doubles or statistic. "
                           "The random reset is a uniform permutation of all 83 labels.",
               pilot_gate="For each law and language >=8/10 natural hits and <=1/10 random hits.",
               secondary_selection="If 16 fails, order 8 and 32 by passing gate, higher worst natural cell, "
                                   "higher total natural hits, lower total random hits, shorter cutoff. "
                                   "Release Eye score only if the selected window passed.",
               eye_orders="At the one admitted cutoff, independently report F and secondary F2, "
                          "each against its own max on the same 10,000 uniform global relabellings.",
               signal_read="On p<.01, use fixed maximizing order and step. If both signal, F leads. "
                           "Read each family that signals, with residues ascending and '?' for unavailable letters. "
                           "Test strict A-Z, A-Z then space, Finnish A-Z-ÅÄÖ first 27, "
                           "and Finnish A-Z-ÅÄÖ without Q and W for 27 sites.",
               reference_maxima_checked=checks, eye_statistic_scored=False)


def require_freeze():
    receipt = OUT / "STAGE1.json"
    relative = str(receipt.relative_to(ROOT))
    commit = subprocess.check_output(["git", "log", "-1", "--format=%H", "--", relative],
                                     cwd=ROOT, text=True).strip()
    assert commit
    blob = subprocess.check_output(["git", "show", f"{commit}:{relative}"], cwd=ROOT)
    assert blob == receipt.read_bytes()
    for spec in read(receipt)["dependencies"]:
        verify(spec)
        revision = subprocess.check_output(["git", "show", f"{commit}:{spec['path']}"], cwd=ROOT)
        assert len(revision) == spec["bytes"] and sha256(revision).hexdigest() == spec["sha256"]
    return commit


def tail(hist, threshold):
    n = sum(hist.values())
    exceed = sum(count for value, count in hist.items() if value >= threshold)
    return dict(nulls=n, null_at_least=exceed, p=(1+exceed)/(1+n))


def pilot():
    books, model = source_practice()
    maps = family("F")
    rows = []
    for lang, law, i in product(LANGS, LAWS, range(PILOT_SIZE)):
        clock(2)
        label = f"pilot/{lang}/{law}/{i}"
        book = books[f"{lang}{i % 2}"]
        text, offsets = model.source(book, seed(label, "source"))
        natural, random, readers, moves, order, d = practice_key(law, label)
        for kind, reset in (("natural", natural), ("random", random)):
            cipher = model.replay(text, reset, moves, readers)
            stats = inventory(cipher)
            glyphs = observations(cipher)
            nulls = distribution(glyphs, maps, relabels(f"{label}/{kind}", PILOT_RENAMES), 32, "F")
            best, = native(glyphs, maps, bytes(IDENTITY), 32)
            tests = {t: dict(covered=best[t][0], **tail(nulls[t], best[t][0])) for t in WINDOWS}
            rows.append(dict(language=lang, law=law, index=i, book=book["id"], offsets=offsets,
                             reset=kind, input_sha256=sha256(bytes(g for b in cipher for g in b)).hexdigest(),
                             digit_order=order if kind == "natural" else None,
                             step=d if kind == "natural" else None,
                             inventory=stats, tests=tests, null_histograms=nulls))
        assert rows[-1]["inventory"] == rows[-2]["inventory"]
        print(f"Pilot {lang} {law} {i+1}/{PILOT_SIZE}", flush=True)
    return rows


def decide(rows):
    summaries = {}
    for t in WINDOWS:
        cells = []
        for language, law in product(LANGS, LAWS):
            hits = {kind: sum(row["tests"][t]["p"] < ALPHA for row in rows
                              if row["reset"] == kind and row["language"] == language and row["law"] == law)
                    for kind in ("natural", "random")}
            cells.append(dict(language=language, law=law, **hits,
                              passed=hits["natural"] >= 8 and hits["random"] <= 1))
        summaries[t] = dict(cells=cells, passed=all(c["passed"] for c in cells))

    def priority(t):
        cells = summaries[t]["cells"]
        positive = [c["natural"] for c in cells]
        return (summaries[t]["passed"], min(positive), sum(positive),
                -sum(c["random"] for c in cells), -t)

    secondary = max((8, 32), key=priority)
    selected = PRIMARY if summaries[PRIMARY]["passed"] else (
        secondary if summaries[secondary]["passed"] else None)
    return summaries, secondary, selected


def stage2():
    clock(2)
    freeze = require_freeze()
    checkpoint("STAGE2_START", status="RUNNING", stage1_commit=freeze)
    rows = pilot()
    summary, secondary, selected = decide(rows)
    checkpoint("PILOT", status="PASS" if selected else "UNPOWERED", cases=rows, windows=summary,
               best_secondary=secondary, selected=selected, stage1_commit=freeze)

    # Nulls use the actual opening observations only in their uniformly
    # renamed form. There is no identity scan or adaptive stopping here.
    cipher, eye_pin = load_eyes()
    assert eye_pin == read(OUT / "STAGE0.json")["eye_input"]
    glyphs = observations(cipher)
    perm = relabels("eye", EYE_RENAMES)
    assert all(perm[i:i+N] != bytes(IDENTITY) for i in range(0, len(perm), N))
    f = distribution(glyphs, family("F"), perm, 32, "F")
    f2 = None
    if selected:
        f2 = distribution(glyphs, family("F2"), perm, selected, "F2")[selected]
    checkpoint("STAGE2", status="PASS" if selected else "UNPOWERED", selected=selected,
               best_secondary=secondary, permutations_sha256=sha256(perm).hexdigest(),
               F=f, F2=f2, stage1_commit=freeze, eye_statistic_scored=False)


def stage3():
    clock(3)
    require_freeze()
    frozen = read(OUT / "STAGE2.json")
    t = frozen["selected"]
    if t is None:
        checkpoint("STAGE3", status="SKIPPED_UNPOWERED", eye_statistic_scored=False)
        return
    checkpoint("STAGE3_START", status="RUNNING", cutoff=t, null_receipt=pin(OUT / "STAGE2.json"))
    cipher, eye_pin = load_eyes()
    assert eye_pin == read(OUT / "STAGE0.json")["eye_input"]
    glyphs = observations(cipher)
    results = {}
    for name in ("F", "F2"):
        maps = family(name)
        scores, = native(glyphs, maps, bytes(IDENTITY), t, name=name)
        result = winner(glyphs, maps, t, scores[t])
        hist = frozen["F"][str(t)] if name == "F" else frozen["F2"]
        ranks_in_null = tail({int(k): v for k, v in hist.items()}, result["covered"])
        results[name] = dict(**result, **ranks_in_null, signal=ranks_in_null["p"] < ALPHA)
    checkpoint("STAGE3", status="SIGNAL" if any(v["signal"] for v in results.values()) else "NEGATIVE",
               cutoff=t, results=results, eye_statistic_scored=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", type=int, choices=range(4))
    stage = parser.parse_args().stage
    environment(WORK / "tmp")
    (stage0, stage1, stage2, stage3)[stage]()


if __name__ == "__main__":
    main()
