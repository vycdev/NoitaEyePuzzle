"""One-worker exact return-pattern study for the Noita deck puzzle."""

import argparse
from collections import Counter
from functools import cache
from hashlib import sha256
from itertools import combinations, permutations, product
import json
from math import comb
from operator import itemgetter
from random import Random
import re
from resource import RUSAGE_CHILDREN, getrusage
import subprocess
from time import process_time

from ft1578_runtime import ROOT, awake, environment, pin, read, utc, verify, write

OUT = ROOT / "results/forbid_1804_20261126"
WORK = ROOT / "generated/forbid_1804"
environment(WORK / "tmp")

from cz1759_model import prefix_lengths
from el1774_model import IDENTITY, LANGUAGES, N, Practice, proposal
from el1774_run import FRAME
from fm1577_common import decrypt, encrypt
from nj1775_model import bank
from sa1800_model import brute_update, check_move, move_row
from sa1800_sources import split_book
import fb1804_sources

BASE = ("hop2", "insert2", "reverse5", "back3", "front", "reflect", "advance")
CONTROLS = ("W4", "advance")
EYE = ROOT / "data/derived/messages.json"
NAMES = ("east1", "west1", "east2", "west2", "east3", "west3", "east4", "west4", "east5")
SAVED_GAPS = ROOT / "results/gaplayout_1799_20261126/EYE_PROFILE.json"
OLD_GAPS = ROOT / "results/idprior_1319_20261111/POWER.json"
LEDGERS = ("notes/IDEAS.md", "notes/EYE_FACTS.md", "data/research-map.json")
SOURCE_CANDIDATES = {
    "en": ((78481, "Miss Bracegirdle and others"), (78892, "The flying buccaneer"),
           (77483, "Nelly's Dark Days"), (37405, "A Maid at King Alfred’s Court")),
    "fi": ((79081, "Tyttö ruusutarhassa ynnä muita novelleja"),
           (79524, "Jerusalemin suutari"), (78817, "Kruunun-perämies"),
           (35340, "Kuninkaan toverit"), (34631, "Hovin Roosa"),
           (34241, "Kenelm Chillingly"), (31058, "Reihensteinin perillinen"),
           (30928, "Olli Akselinpoika ja hänen perheensä"), (29974, "Talismani"),
           (29182, "Lähetyssaarnaajan tytär"), (28759, "Neiti Klairon"),
           (28685, "Kuuriruhtinas ja Raharuhtinas"), (28343, "Rahvaan tytär, miljoonain hallitsija"),
           (26343, "Taistelu Roomasta II"), (26055, "Naomi eli Jerusalemin viimeiset paivat"),
           (79287, "Korpi ja puutarha"),
           (79948, "Suomalaisen talonpojan elämänvaiheet"), (79897, "Ahkeruus ja rehellisyys"),
           (79729, "Naurun loppu"), (79718, "Kaunis Ambrosine"),
           (79710, "Auringon nousun maahan"), (79521, "Erkki"),
           (79458, "Oli kerran nuori tyttö"), (79313, "Ruotsin salo-suomalaisia"),
           (79311, "Kevät-unelmia"), (79308, "Kangastusta"),
           (79302, "Varjojen linnan prinssit"), (79301, "Sorron lapset"),
           (79281, "Herrasperheissä")),
}
SOUND = 200
PILOT = 10
MIN_HITS = 8
HARD_CEILING = 10800
BELL = (1, 1, 2, 5, 15, 52, 203, 877, 4140, 21147, 115975, 678570, 4213597, 27644437)
SHARED = (
    "ft1578_runtime.py", "sa1800_model.py", "sa1800_sources.py", "sa1800_stat.py",
    "nj1775_model.py", "nj1775_run.py", "el1774_model.py", "el1774_run.py",
    "fm1577_common.py", "gl1799_profile.py", "cz1759_model.py", "cz1759_packets.py",
    "cz1759_sources.py", "cz1760_packets.py", "cr1413_common.py", "eg1279_generator.py",
    "jp1746_model.py", "ls1748_data.py", "zr1750_data.py", "rn1770_audit.py",
    "rn1770_measure.py", "rr1769_measure.py",
)


@cache
def start():
    return read(OUT / "START.json")


def tick():
    elapsed = awake() - start()["start_awake"]
    if not 0 <= elapsed < HARD_CEILING:
        raise TimeoutError(f"Hard limit after {elapsed:.3f} awake seconds")
    return elapsed


def cpu():
    child = getrusage(RUSAGE_CHILDREN)
    return round(process_time() + child.ru_utime + child.ru_stime, 6)


def record(name, status, **fields):
    path = OUT / f"{name}.json"
    if path.exists():
        raise FileExistsError(path)
    write(path, dict(status=status, utc=utc(), awake_seconds=round(tick(), 3),
                     cpu_seconds_this_process_and_children=cpu(), **fields))
    print(name, status, flush=True)


def begin(name, **fields):
    record(name + "_START", "RUNNING", remaining_awake_seconds=round(HARD_CEILING - tick(), 3),
           **fields)


def seed(*args):
    return int.from_bytes(sha256("/".join(map(str, ("FORBID1804", *args))).encode()).digest()[:8], "big")


@cache
def framing():
    return read(FRAME)["framing"]


def pattern(values):
    labels = {}
    code = 0
    for value in values:
        code = code * 16 + labels.setdefault(value, len(labels))
    return code


def show(code, length):
    return f"{code:0{length}x}"


def check_archive():
    saved = read(SAVED_GAPS)
    old = read(OLD_GAPS)["eye"]
    frame = framing()
    cuts = [0] * len(frame["lengths"])
    for left, right, length in frame["opening_pairs"]:
        cuts[right] = max(cuts[right], length)
    opportunities = [0] * max(frame["lengths"])
    for length, cut in zip(frame["lengths"], cuts, strict=True):
        for gap in range(1, length):
            opportunities[gap] += length - max(cut, gap)
    assert cuts == saved["cuts"] == old["cuts"]
    assert opportunities == saved["possible_by_gap"]
    gaps = saved["equal_by_gap"]
    assert all(gaps[int(gap)] == count for gap, count in old["by_gap"].items())
    for key, counts in (("equal", gaps), ("possible", opportunities)):
        assert [sum(counts[k::N]) for k in range(N)] == saved[key]
    assert (sum(gaps), sum(opportunities)) == (678, 57686)
    return dict(returns=sum(gaps), opportunities=sum(opportunities), raw_eye_reads=0)


def menu(extra=False):
    base = {name: None for name in BASE}
    if not extra:
        return base
    known = {tuple(move_row(name, 13, N)) for name in BASE if name != "advance"}
    known.add(tuple(IDENTITY))
    new = {}
    for size in (2, 3):
        for support in combinations(range(-3, 4), size):
            for images in permutations(support):
                if any(x == y for x, y in zip(support, images, strict=True)):
                    continue
                name = "swap" if size == 2 else "cycle"
                name += "_" + "_".join(f"{value:+d}" for value in (*support, *images))
                shape = (support, images)
                key = tuple(row(name, 13, shape, N))
                if key not in known:
                    new[name] = shape
                    known.add(key)
    assert len(new) == comb(7, 2) + 2 * comb(7, 3) - 2
    return new


def row(name, reader, shape, n):
    if name == "advance":
        return list(range(n))
    if shape is None:
        return move_row(name, reader, n)
    pull = list(range(n))
    support, images = shape
    for source, target in zip(support, images, strict=True):
        pull[(reader - 1 + target) % n] = (reader - 1 + source) % n
    return pull


def physical(deck, r, name, shape=None):
    if name == "advance":
        return deck[1:] + deck[:1]
    if shape is None:
        return brute_update(deck, r, name)
    advanced = deck[1:] + deck[:1]
    placed = advanced.copy()
    support, images = shape
    for source, target in zip(support, images, strict=True):
        placed[(r - 1 + target) % len(deck)] = advanced[(r - 1 + source) % len(deck)]
    return placed


def reversal_pairs(shapes):
    """Pair local shapes whose complete evolutions reverse into each other."""
    shape_names = {tuple(zip(*shape)): name for name, shape in shapes.items()}
    pairs = {}
    for name, shape in shapes.items():
        links = tuple(zip(*shape))
        offset = dict(links).get(0, 0)
        reversed_links = tuple(sorted((offset - dst, offset - src) for src, dst in links))
        peer = shape_names.get(reversed_links)
        if peer is None or peer >= name:
            continue
        # Check the transport on every card and reader, including wrap.
        forward = full_pull(name, shape, N)
        backward = full_pull(peer, shapes[peer], N)
        for r, pull in enumerate(forward):
            shifted_reader = (-r + 1 - offset) % N
            assert all(backward[shifted_reader][(-before) % N] == (-after) % N
                       for after, before in enumerate(pull))
        pairs[name] = peer
    return pairs


def reversed_census(source):
    result = {}
    for length, row in source.items():
        patterns = sorted(show(pattern(word[::-1]), length) for word in row["minimal"])
        result[length] = dict(allowed=row["allowed"], forbidden=row["forbidden"],
                              search_nodes=0, minimal=patterns)
    return result


def check_physical(name, shape=None, rounds=2):
    for trial in range(rounds):
        rng = Random(seed("roundtrip", name, trial))
        readers = bank("no-adjacent", seed("roundtrip-bank", name, trial))
        reset = rng.sample(IDENTITY, N)
        rows = [row(name, r, shape, N) for r in readers]
        text = [rng.choices(range(27), k=n) for n in framing()["lengths"]]
        cipher = encrypt(text, reset, rows, readers)
        assert text == decrypt(cipher, reset, rows, readers)
        assert cipher == encrypt(decrypt(cipher, reset, rows, readers), reset, rows, readers)
        for letters, glyphs in zip(text, cipher, strict=True):
            state = reset
            for letter, glyph in zip(letters, glyphs, strict=True):
                r = readers[letter]
                assert state[r] == glyph
                state = physical(state, r, name, shape)
    return rounds * sum(framing()["lengths"])


def check_independence(name, shape=None):
    rng = Random(seed("independence", name))
    sites = bank("no-adjacent", seed("independence-bank", name))
    # A shorter, concentrated segment forces repeated readers and exercises
    # nontrivial patterns with any of the randomly renamed reset decks.
    sequence = rng.choices(sites[:6], k=96)
    expected = []
    for index in range(51):
        deck = IDENTITY if index == 0 else rng.sample(IDENTITY, N)
        outputs = []
        for r in sequence:
            outputs.append(deck[r])
            deck = physical(deck, r, name, shape)
        signatures = [pattern(outputs[i:i+12]) for i in range(len(outputs) - 11)]
        if index == 0:
            expected = signatures
        else:
            assert signatures == expected
    assert any(code != int("0123456789ab", 16) for code in expected)
    return dict(reset_decks=50, windows_per_deck=len(expected), glyphs_per_deck=len(sequence))


def git(*args):
    return subprocess.check_output(
        ["git", "-c", "pack.threads=1", "-c", "fetch.parallel=1", *args],
        cwd=ROOT, timeout=90,
    )


def stage0():
    begin("STAGE0", raw_eye_reads=0)
    expression = (r"forbidden.*(pattern|return|gap)|equality.pattern|site.anchor|siteanchor|"
                  r"advance.then.front|hop2|reverse five|insert.*back|reflect.*reader|"
                  r"incompatible.*return|non.adjacent.*(rotation|advance)")
    found = subprocess.run(["rg", "-ni", expression, *LEDGERS], cwd=ROOT, text=True,
                           capture_output=True, check=True, timeout=60).stdout
    hits = Counter(line.split(":", 1)[0] for line in found.splitlines())
    receipt = dict(
        paths=LEDGERS, expression=expression, matching_lines=dict(hits), dropped=[],
        reviewed={
            "recursive-packet-patterns": "Exact patterns for a different practice puzzle and update.",
            "1761": "Exact direct copy-map commutation, different observable and premise.",
            "1323/1328": "Exact forbidden gap residues with evenly spaced readers; not arbitrary banks.",
            "1775/1782": "Nonadjacent pure-advance doubles and one-clock cross-history identity, narrower observables.",
            "1799/1800/1803": "Aggregate return and first-return tests, without an exact equality-language comparison.",
        },
    )
    archive = check_archive()
    checks = {name: dict(historical=check_move(name, seed) if name != "advance" else None,
                         full_physical_roundtrip_glyphs=check_physical(name),
                         independence=check_independence(name)) for name in BASE}
    record("STAGE0", "PASS", ledger=receipt, all_return_replay=archive, checks=checks)


def full_pull(name, shape, n):
    return [[(old + 1) % n for old in row(name, r, shape, n)] for r in range(n)]


def build_native():
    source = ROOT / "scripts/fb1804_exact.cpp"
    binary = WORK / "exact"
    subprocess.run(["clang++", "-std=c++20", "-O3", "-Wall", "-Wextra", "-Werror",
                    str(source), "-o", str(binary)], timeout=45, check=True)
    return binary


def parse_census(path):
    output = {}
    for line in path.read_text().splitlines(keepends=True):
        # A capped worker's partial final line is never a checkpoint.
        if not line.endswith("\n"):
            break
        fields = line.split()
        length, allowed, forbidden, nodes, count = map(int, fields[:5])
        assert len(fields) == 5 + count
        entries = [show(int(code, 16), length) for code in fields[5:]]
        assert len(entries) == len(set(entries)) and len(entries) <= forbidden
        assert allowed + forbidden == BELL[length] and length == len(output) + 1
        output[length] = dict(allowed=allowed, forbidden=forbidden, search_nodes=nodes,
                              minimal=entries)
    return output


def native_census(binary, name, shape, limit, budget, *, n=N, mode=None):
    file = WORK / f"{name}.{n}.rows"
    file.write_text("\n".join(" ".join(map(str, row)) for row in full_pull(name, shape, n)))
    if mode is None:
        mode = 2 if name == "front" else 1
    result = WORK / f"{name}.{n}.{mode}.l{limit}.census"
    capped = False
    with result.open("w") as out:
        try:
            subprocess.run([str(binary), str(n), str(limit), str(mode), str(file)],
                           stdout=out, timeout=max(.01, budget), check=True)
        except subprocess.TimeoutExpired:
            capped = True
    return parse_census(result), capped


def oracle(name, shape, n, limit):
    seen = [set() for _ in range(limit + 1)]
    neighbors = [(1 << ((r-1) % n)) | (1 << ((r+1) % n)) for r in range(n)]

    def visit(deck, emitted, blocked):
        if emitted:
            seen[len(emitted)].add(pattern(emitted))
        if len(emitted) < limit:
            for r, mask in enumerate(neighbors):
                if not blocked & (1 << r):
                    visit(physical(deck, r, name, shape), (*emitted, deck[r]), blocked | mask)

    visit(list(range(n)), (), 0)
    return seen


def small_audit(binary, shapes, extra):
    length, n = (4, 9) if extra else (5, 9)
    totals = Counter()
    for name, shape in shapes.items():
        tick()
        expected = oracle(name, shape, n, length)
        found, capped = native_census(binary, name, shape, length, 15, n=n)
        assert not capped and len(found) == length
        for l, result in found.items():
            assert len(expected[l]) == result["allowed"]
            for code in result["minimal"]:
                assert int(code, 16) not in expected[l]
                assert pattern(code[:-1]) in expected[l-1] and pattern(code[1:]) in expected[l-1]
            totals[l] += len(expected[l])
    if not extra:
        reduced, capped = native_census(binary, "front", None, 5, 60)
        unreduced, capped2 = native_census(binary, "front", None, 5, 60, mode=0)
        assert not (capped or capped2)
        for l, result in reduced.items():
            assert {k: v for k, v in result.items() if k != "search_nodes"} == {
                k: v for k, v in unreduced[l].items() if k != "search_nodes"}
    return dict(deck_size=n, through=length, physical_languages=len(shapes),
                possible_patterns_summed_by_length=totals)


def sources():
    target = OUT / "SOURCES.json"
    if not target.exists():
        revision = start()["baseline"]
        catalog = fb1804_sources.select(WORK, revision, tick, SOURCE_CANDIDATES)
        write(target, catalog)
    catalog = read(target)
    return {lang: sorted(catalog["selected"][lang], key=lambda spec: spec["id"]) for lang in LANGUAGES}


@cache
def practice(stage):
    books = sources()
    chunks = {b["id"]: split_book(fb1804_sources.read_book(b, WORK), stage)
              for pair in books.values() for b in pair}
    return Practice(framing(), chunks), books


def make_text(stage, purpose, lang, index):
    generator, books = practice(stage)
    book = books[lang][index % 2]
    text, offsets = generator.source(book, seed(purpose, lang, index, "source"))
    return text, book["id"], [int(x) for x in offsets] if isinstance(offsets, (list, tuple)) else offsets


def openings(cipher):
    cuts = [0] * len(cipher)
    for i, j, depth in prefix_lengths(cipher):
        cuts[j] = max(cuts[j], depth)
    return cuts


def geometry(cipher, length, cuts):
    return sum(max(0, len(body) - max(cut, length - 1))
               for body, cut in zip(cipher, cuts, strict=True))


def compiled_index(tables):
    index = {}
    for bit, (name, minima) in enumerate(tables.items()):
        for l, codes in minima.items():
            bucket = index.setdefault(int(l), {})
            for code in codes:
                value = int(code, 16)
                bucket[value] = bucket.get(value, 0) | (1 << bit)
    return index


def census_windows(cipher, length, index, names, cuts, witness=False):
    """Count full windows containing at least one minimal forbidden core."""
    counts = dict.fromkeys(names, 0)
    first = {}
    maximum = max(index, default=0)
    if maximum == 0:
        return counts, first
    levels = [index.get(l, {}) for l in range(maximum + 1)]
    for body_id, (glyphs, cut) in enumerate(zip(cipher, cuts, strict=True)):
        floor = max(0, cut - length + 1)
        size = len(glyphs) - length + 1
        if size <= floor:
            continue
        hits = [0] * size
        for start in range(floor, len(glyphs) - 1):
            code = 0
            labels = {}
            for l, value in enumerate(glyphs[start:start + maximum], 1):
                code = (code << 4) | labels.setdefault(value, len(labels))
                seen = levels[l].get(code, 0)
                if not seen:
                    continue
                lo, hi = max(floor, start + l - length), min(start + 1, size)
                for left in range(lo, hi):
                    hits[left] |= seen
        for left in range(floor, size):
            mask = hits[left]
            while mask:
                low = mask & -mask
                name = names[low.bit_length() - 1]
                counts[name] += 1
                mask ^= low
                if witness and name not in first:
                    window = glyphs[left:left + length]
                    cores = []
                    for l, values in index.items():
                        for off in range(length - l + 1):
                            value = pattern(window[off:off+l])
                            if values.get(value, 0) & low:
                                cores.append((l, off, show(value, l)))
                    l, off, code = min(cores)
                    first[name] = dict(message=NAMES[body_id], start_1based=left + 1,
                                       glyphs=window, pattern=show(pattern(window), length),
                                       core_start_1based=left + off + 1,
                                       core_length=l, core_pattern=code)
    return counts, first


def direct_counter(cipher, length, minima, cuts):
    count = 0
    tables = {int(l): set(codes) for l, codes in minima.items()}
    for body, cut in zip(cipher, cuts, strict=True):
        for end in range(max(cut, length - 1), len(body)):
            view = body[end-length+1:end+1]
            count += any(show(pattern(view[i:i + l]), l) in xs
                         for l, xs in tables.items() for i in range(length - l + 1))
    return count


def counter_audit():
    tables = {"a": {"2": ["00"], "4": ["0120"]}, "b": {"4": ["0101"]}}
    index = compiled_index(tables)
    checked = 0
    for trial in range(40):
        rng = Random(seed("counter", trial))
        shared = rng.choices(range(6), k=8)
        cipher = [shared[:k] + rng.choices(range(6), k=66-k) for k in (8, 8, 4, 4, 0)]
        cuts = openings(cipher)
        for l in (4, 6, 11):
            actual, _ = census_windows(cipher, l, index, tuple(tables), cuts)
            assert all(actual[k] == direct_counter(cipher, l, v, cuts) for k, v in tables.items())
            assert geometry(cipher, l, cuts) == len({
                tuple(body[:end+1]) for body in cipher for end in range(l-1, len(body))})
            checked += 1
    return checked


def fast_practice_encrypt(text, reset, pulls, readers):
    """Precompute gather operations for the large optional practice suite."""
    move = [itemgetter(*((old + 1) % N for old in row)) for row in pulls]
    cipher = []
    for body in text:
        deck = reset
        emitted = []
        for token in body:
            emitted.append(deck[readers[token]])
            deck = move[token](deck)
        cipher.append(emitted)
    return cipher


def soundness(shapes, length, tables, extra):
    suite = "extra" if extra else "base"
    result = {name: {lang: Counter() for lang in LANGUAGES} for name in shapes}
    indices = {name: compiled_index({name: table}) for name, table in tables.items()}
    encoder = fast_practice_encrypt if extra else encrypt
    for lang in LANGUAGES:
        for i in range(SOUND):
            tick()
            text, _, _ = make_text(1 if not extra else 3, suite + "-sound", lang, i)
            readers = bank("no-adjacent", seed(suite, "sound-bank", lang, i))
            reset = Random(seed(suite, "sound-reset", lang, i)).sample(IDENTITY, N)
            cuts = openings(text)
            window_count = geometry(text, length, cuts)
            for name, shape in shapes.items():
                pulls = [row(name, r, shape, N) for r in readers]
                cipher = encoder(text, reset, pulls, readers)
                measured, _ = census_windows(cipher, length, indices[name], (name,), cuts)
                if i in (0, SOUND - 1):
                    if extra:
                        assert cipher == encrypt(text, reset, pulls, readers)
                    assert prefix_lengths(cipher) == list(map(tuple, framing()["opening_pairs"]))
                    assert text == decrypt(cipher, reset, pulls, readers)
                    assert measured[name] == direct_counter(cipher, length, tables[name], cuts)
                assert measured[name] == 0, (name, lang, i, measured)
                counts = result[name][lang]
                counts["decks"] += 1
                counts["windows"] += window_count
                counts["violations"] += measured[name]
                counts["natural_zero_double_decks"] += not any(
                    a == b for body in cipher for a, b in zip(body, body[1:]))
    return result


def stage1(extra, target):
    label = "STAGE4_EXACT" if extra else "STAGE1"
    first_start = OUT / f"{label}_START.json"
    if not first_start.exists():
        begin(label, requested_length=target, raw_eye_reads=0)
    else:
        assert not (OUT / f"{label}.json").exists()
    stage_started = read(first_start)["awake_seconds"]
    if extra and HARD_CEILING - stage_started < 3600:
        record(label, "SKIP", reason="Fewer than 60 awake minutes remained")
        return
    source_catalog = sources()
    assert all(len(v) == 2 for v in source_catalog.values())
    models = menu(extra)
    native = build_native()
    audit = small_audit(native, models, extra)
    audit["independent_counter_packets"] = counter_audit()
    stage_limit = min(stage_started + (3300 if extra else 2700), HARD_CEILING - 420)
    # Each requested length is tried per rule. If capped, retain complete
    # length checkpoints only. A common exact length is required for the pilot.
    partial = {}
    caps = []
    reverse_of = reversal_pairs(models) if extra else {}
    search = [(name, shape) for name, shape in models.items() if name not in reverse_of]
    for i, (name, shape) in enumerate(search):
        room = stage_limit - tick()
        reserved = 650 if extra else 80
        remaining_rules = len(search) - i
        budget = max(.1, (room - reserved) / remaining_rules)
        decided, capped = native_census(native, name, shape, target, budget)
        if not decided:
            raise TimeoutError(f"No completed census for {name}")
        if capped:
            caps.append(name)
        partial[name] = decided
        print(label, name, max(decided), "capped" if capped else "complete", flush=True)
    for name, peer in reverse_of.items():
        partial[name] = reversed_census(partial[peer])
    partial = {name: partial[name] for name in models}
    length = min(map(max, partial.values()))
    counts = {name: {l: {k: v for k, v in data.items() if k != "minimal"}
                     for l, data in entries.items() if l <= length}
              for name, entries in partial.items()}
    tables = {name: {l: data["minimal"] for l, data in entries.items() if data["minimal"] and l <= length}
              for name, entries in partial.items()}
    # Group identical local languages to store their pattern tables once.
    groups = {}
    for name, table in tables.items():
        key = json.dumps(table)
        groups.setdefault(key, []).append(name)
    grouped = [dict(rules=names, minimal=json.loads(key)) for key, names in groups.items()]
    filename = "EXTRA_PATTERNS.json" if extra else "BASE_PATTERNS.json"
    write(OUT / filename, dict(length=length, groups=grouped, shapes=models))
    controls = soundness(models, length, tables, extra)
    record(label, "PASS", length=length, target_length=target, caps=caps,
           reached={name: max(x) for name, x in partial.items()}, counts=counts,
           exact_table=pin(OUT / filename), soundness=controls, audit=audit,
           shape_count=len(models), unique_pattern_languages=len(groups),
           reversed_from=reverse_of, raw_eye_reads=0)


def tables_from(path):
    data = read(path)
    return data["length"], {name: group["minimal"] for group in data["groups"] for name in group["rules"]}


def suite_paths(extra):
    return (("STAGE4_EXACT", "EXTRA_PATTERNS", "EXTRA_FREEZE", "STAGE4_PILOT") if extra
            else ("STAGE1", "BASE_PATTERNS", "FREEZE", "STAGE2"))


def freeze(extra):
    stage, table, freeze_name, _ = suite_paths(extra)
    assert read(OUT / f"{stage}.json")["status"] == "PASS"
    basis = read(FRAME)
    record(
        freeze_name, "FROZEN_BEFORE_POWER_AND_EYE",
        exact_table=pin(OUT / f"{table}.json"),
        exact_checkpoint=pin(OUT / f"{stage}.json"),
        sources=pin(OUT / "SOURCES.json"),
        frame=pin(FRAME),
        code=[pin(ROOT / "scripts" / name) for name in
              ("fb1804_run.py", "fb1804_exact.cpp", "fb1804_sources.py", *SHARED)],
        control_cohort=dict(books_per_language=2, book_third=2, draws_per_language=PILOT,
                            matched_text_and_reset=True, non_adjacent_readers=27,
                            W4="Step 1774 W4 with its identity first row. Keep first no-double key out of 64.",
                            advance="Use same site bank and reset as retained W4.",
                            seed_namespace="FORBID1804 and suite name; suites use disjoint draw seeds."),
        window="Every within-message window. Deduplicate shared openings by endpoint full-prefix identity.",
        gate="At least 8 of 10 per language in each off-rule cohort; pure advance uses W4 alone.",
        eye=dict(source=str(EYE.relative_to(ROOT)), sha256=basis["eye"]["sha256"],
                 body_order=NAMES, omit_first_glyph=True, max_reads_total=1,
                 prior="All nine lengths, opening tree, aggregate returns, legacy short-gap marginals and zero doubles.",
                 prediction="The minimal consecutive equality cores admitted by the powered exact rule tables.",
                 verdict="One or more violations excludes the rule with 27 non-adjacent sites. Zero leaves it compatible."),
        raw_eye_reads=0,
    )


def pushed(path_specs):
    remote = git("ls-remote", "origin", "refs/heads/main").decode().split()[0]
    try:
        git("cat-file", "-e", remote + "^{commit}")
    except subprocess.CalledProcessError:
        git("fetch", "--no-tags", "origin", "main")
    for path in dict.fromkeys(path_specs):
        target = ROOT / path
        exposed = git("show", f"{remote}:{target.relative_to(ROOT)}")
        if exposed != target.read_bytes():
            raise ValueError(f"Frozen path absent or changed at origin/main: {path}")
    return remote


def validated_freeze(extra):
    _, _, name, _ = suite_paths(extra)
    path = OUT / f"{name}.json"
    frozen = read(path)
    specs = [*frozen["code"], *(frozen[k] for k in ("exact_table", "exact_checkpoint", "sources", "frame"))]
    for spec in specs:
        verify(spec)
    origin = pushed([path, *(spec["path"] for spec in specs)])
    return frozen, origin


def pair(lang, i, extra):
    suite = "extra" if extra else "base"
    text, book, offsets = make_text(2, suite + "-pilot", lang, i)
    for attempt in range(64):
        tick()
        readers = bank("no-adjacent", seed(suite, "pilot-bank", lang, i, attempt))
        rng = Random(seed(suite, "pilot-key", lang, i, attempt))
        reset = rng.sample(IDENTITY, N)
        moves = [proposal("W4", letter, rng) for letter in range(27)]
        w4 = encrypt(text, reset, moves, readers)
        if any(x == y for body in w4 for x, y in zip(body, body[1:])):
            continue
        pure = encrypt(text, reset, [IDENTITY] * 27, readers)
        assert text == decrypt(w4, reset, moves, readers)
        assert text == decrypt(pure, reset, [IDENTITY] * 27, readers)
        assert prefix_lengths(w4) == prefix_lengths(pure) == list(map(tuple, framing()["opening_pairs"]))
        assert not any(x == y for body in pure for x, y in zip(body, body[1:]))
        fingerprint = lambda bodies: sha256(bytes(x for body in bodies for x in body)).hexdigest()
        return dict(W4=w4, advance=pure), dict(book=book, offsets=offsets, attempts=attempt + 1,
                                              W4_sha256=fingerprint(w4), advance_sha256=fingerprint(pure))
    raise RuntimeError(f"W4 natural zero-double draw exhausted for {suite}/{lang}/{i}")


def pilot(extra):
    _, _, _, label = suite_paths(extra)
    begin(label, raw_eye_reads=0)
    frozen, origin = validated_freeze(extra)
    length, tables = tables_from(ROOT / frozen["exact_table"]["path"])
    indices = compiled_index(tables)
    counts = {rule: {law: {lang: [] for lang in LANGUAGES} for law in CONTROLS}
              for rule in tables}
    detail = {}
    for lang, i in product(LANGUAGES, range(PILOT)):
        packets, metadata = pair(lang, i, extra)
        for law, cipher in packets.items():
            cuts = openings(cipher)
            measured, _ = census_windows(cipher, length, indices, tuple(tables), cuts)
            for rule, count in measured.items():
                counts[rule][law][lang].append(count)
            metadata["windows"] = geometry(cipher, length, cuts)
        detail[f"{lang}/{i}"] = metadata
    results = {}
    powered = []
    for rule, groups in counts.items():
        hits = {law: {lang: sum(x > 0 for x in values) for lang, values in cell.items()}
                for law, cell in groups.items()}
        required = ["W4"] if rule == "advance" else list(CONTROLS)
        passed = all(hits[law][lang] >= MIN_HITS for law in required for lang in LANGUAGES)
        if passed:
            powered.append(rule)
        results[rule] = dict(hits=hits, window_counts=groups, powered=passed)
    record(label, "COMPLETE", length=length, freeze_origin=origin, rows=results,
           powered=powered, by_case=detail, raw_eye_reads=0)


def eye_once():
    begin("STAGE3", raw_eye_reads=0)
    plans = []
    for extra in (False, True):
        stage, _, freeze_name, pilot_name = suite_paths(extra)
        if extra and read(OUT / f"{stage}.json")["status"] == "SKIP":
            continue
        grade_path = OUT / f"{pilot_name}.json"
        grade = read(grade_path)
        assert grade["status"] == "COMPLETE"
        frozen, origin = validated_freeze(extra)
        pushed([grade_path, OUT / f"{freeze_name}.json"])
        length, tables = tables_from(ROOT / frozen["exact_table"]["path"])
        assert length == grade["length"]
        plans.append((extra, length, {rule: tables[rule] for rule in grade["powered"]}, frozen, origin))
    if not any(tables for _, _, tables, _, _ in plans):
        record("STAGE3", "SKIP", reason="No rule met bilingual power", raw_eye_reads=0)
        return
    with (WORK / "eye_read_started").open("x") as lock:
        lock.write(utc() + "\n")
    raw = EYE.read_bytes()
    assert all(sha256(raw).hexdigest() == frozen["eye"]["sha256"] for _, _, _, frozen, _ in plans)
    messages = json.loads(raw)["messages"]
    cipher = [messages[name]["values"][1:] for name in NAMES]
    assert list(map(len, cipher)) == framing()["lengths"]
    assert prefix_lengths(cipher) == list(map(tuple, framing()["opening_pairs"]))
    cuts = openings(cipher)
    results = {}
    for extra, length, tables, frozen, origin in plans:
        if not tables:
            results["extra" if extra else "base"] = dict(length=length, checked_windows=0, rows={})
            continue
        counts, witnesses = census_windows(cipher, length, compiled_index(tables), tuple(tables),
                                           cuts, witness=True)
        rows = {}
        for rule, count in counts.items():
            assert count == direct_counter(cipher, length, tables[rule], cuts)
            rows[rule] = dict(violations=count, verdict="EXCLUDED" if count else "SURVIVOR",
                              first_window=witnesses.get(rule))
        results["extra" if extra else "base"] = dict(length=length, tables_origin=origin,
                                                    checked_windows=geometry(cipher, length, cuts),
                                                    raw_window_count=sum(len(x)-length+1 for x in cipher),
                                                    rows=rows)
    record("STAGE3", "MEASURED_ONCE", raw_eye_reads=1, shared_opening_cuts=cuts,
           framed_values=sum(map(len, cipher)), suites=results, key_search=False)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("check", "exact", "freeze", "pilot", "eye"))
    parser.add_argument("--extra", action="store_true")
    parser.add_argument("--length", type=int, default=12)
    args = parser.parse_args()
    if args.action == "check":
        stage0()
    elif args.action == "exact":
        stage1(args.extra, args.length)
    elif args.action == "freeze":
        freeze(args.extra)
    elif args.action == "pilot":
        pilot(args.extra)
    else:
        eye_once()


if __name__ == "__main__":
    main()
