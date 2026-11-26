"""Staged exact census of fixed local moves in the Noita Eye puzzle."""
import ctypes as c
from collections import Counter
from functools import cache, lru_cache
from datetime import datetime, timezone
from hashlib import sha256
from itertools import permutations
import json
import os
from pathlib import Path
from random import Random
from resource import RUSAGE_CHILDREN, getrusage
import subprocess
import sys
from time import CLOCK_UPTIME_RAW, clock_gettime, process_time

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results/shape4_1865_20261126"
WORK = OUT / "generated"
CPP = ROOT / "scripts/s41865_exact.cpp"
LIBRARY = WORK / "s41865_exact.dylib"
FRAME = ROOT / "results/commtrim_1761_20261125/PROTOCOL.json"
PRIOR = ROOT / "results/forbidmenu_1863_20261126"
SOURCE_AUDIT = ROOT / "results/driftrule_1810_20261126/SOURCES_FINAL.json"
DECK = 83
BANK = 27
OFFSETS = tuple(range(-3, 4))
LENGTHS = [98, 102, 117, 101, 136, 123, 118, 119, 113]
NAMES = ("east1", "west1", "east2", "west2", "east3", "west3", "east4", "west4", "east5")
SHORT_NAMES = ("E1", "W1", "E2", "W2", "E3", "W3", "E4", "W4", "E5")
ALL_TRIPLES = ("000", "001", "010", "011", "012")
EYE_SHORT = ("01", "010", "012", "0120342")
ALIASES = {
    (-3, -2, 3, 2, 1, 0, -1): "1804 fixed reverse5; practice only",
    (-2, -1, 0, -3, 1, 2, 3): "1804 fixed back3; practice only",
    (-3, -2, -1, 3, 0, 1, 2): "1863 R4 fixed member (0 3 2 1); menu missed power",
    (-1, -2, -3, 1, 0, 2, 3): "1863 R5 fixed member (0 1)(-3 -1); excluded by menu proof",
}
WIDTHS = (8, 10, 12)
SEED = "SHAPE4-1865-v1"
TINY_LIMIT = 20_000_000
POWER_NODE_CAP = 1_000_000
POWER_SHAPE_CPU = 3.0
POWER_CPU_CUTOFF = 6800
EYE_NODE_BASE = 5_000_000
U8 = c.c_uint8
WORD = c.POINTER(U8)
PINT = c.POINTER(c.c_int)
P64 = c.POINTER(c.c_uint64)


def read(path):
    return json.loads(path.read_text())


def write(path, row):
    temporary = path.with_suffix(".tmp")
    temporary.write_text(json.dumps(row, indent=2, sort_keys=True, allow_nan=False) + "\n")
    temporary.replace(path)


@cache
def start():
    return read(OUT / "STAGE0.json")


def elapsed():
    return clock_gettime(CLOCK_UPTIME_RAW) - start()["start_uptime_estimate"]


def cpu():
    usage = getrusage(RUSAGE_CHILDREN)
    return process_time() + usage.ru_utime + usage.ru_stime


def clock():
    age, used = elapsed(), cpu()
    if age >= 10800 or used >= 8000:
        raise TimeoutError(f"Hard research budget: {age:.1f}s awake, {used:.1f}s CPU")
    return dict(utc=datetime.now(timezone.utc).isoformat(), awake_seconds=round(age, 3),
                cpu_seconds=round(used, 4))


def record(name, **row):
    path = OUT / f"{name}.json"
    if path.exists():
        raise FileExistsError(path)
    write(path, dict(**clock(), **row))
    print(name, row.get("status", ""), flush=True)


def pin(path):
    data = path.read_bytes()
    return dict(path=str(path.relative_to(ROOT)), sha256=sha256(data).hexdigest(), bytes=len(data))


def git(*args):
    return subprocess.check_output(["git", *args], cwd=ROOT, text=True).strip()


def pushed(files):
    # Query the remote ref without merging it into this worktree.
    tip = git("ls-remote", "origin", "refs/heads/main").split()[0]
    git("fetch", "--quiet", "origin", "main")
    for path in files:
        relative = str(path.relative_to(ROOT))
        contents = subprocess.check_output(["git", "show", f"{tip}:{relative}"], cwd=ROOT)
        assert contents == path.read_bytes(), relative
    return tip


def seed(*parts):
    name = "/".join(map(str, (SEED, *parts)))
    return int.from_bytes(sha256(name.encode()).digest()[:8], "big")


def canonical(values):
    seen = {}
    return bytes(seen.setdefault(glyph, len(seen)) for glyph in values)


def encode(word):
    return "".join(format(glyph, "x") for glyph in word)


def decode(text):
    return bytes(int(glyph, 16) for glyph in text)


def compile_native():
    subprocess.run(["clang++", "-std=c++20", "-O3", "-Wall", "-Wextra", "-Werror",
                    "-dynamiclib", str(CPP), "-o", str(LIBRARY)], check=True, timeout=45)


def library():
    native = c.CDLL(str(LIBRARY))
    signatures = {
        "s4_new": (c.c_void_p, (c.c_int, c.c_int, PINT)),
        "s4_free": (None, (c.c_void_p,)),
        "s4_short": (c.c_int, (c.c_void_p,)),
        "s4_supports": (c.c_int, (c.c_void_p, WORD, c.c_int, c.c_uint64, P64, c.c_uint)),
        "s4_possible": (c.c_int, (c.c_void_p, WORD, c.c_int, c.c_uint64, P64)),
        "s4_brute": (c.c_int, (c.c_int, c.c_int, PINT, P64)),
        "s4_brute_word": (c.c_int, (c.c_int, c.c_int, PINT, WORD, c.c_int)),
        "s4_plant": (c.c_int, (c.c_void_p, WORD, WORD, c.c_int, WORD, WORD)),
    }
    for name, (result, args) in signatures.items():
        func = getattr(native, name)
        func.restype, func.argtypes = result, args
    return native


def offsets(images):
    return (c.c_int * 7)(*images)


def u8(data):
    return (U8 * len(data)).from_buffer_copy(bytes(data))


class Matcher:
    def __init__(self, native, images, n=DECK, k=BANK):
        self.native = native
        self.shape = images
        self.model = native.s4_new(n, k, offsets(images))
        self.cache = {}
        self.minimal = {}
        self.work = self.calls = 0

    def __enter__(self):
        return self

    def __exit__(self, *_):
        self.native.s4_free(self.model)

    def raw(self, word, cap):
        used = c.c_uint64()
        grade = self.native.s4_possible(self.model, u8(word), len(word), cap, c.byref(used))
        self.work += used.value
        self.calls += 1
        return grade

    def check(self, word, cap):
        known = self.cache.get(word)
        if known is not None:
            return known
        # A forbidden contiguous subword is an exact obstruction. Cache
        # positive and negative results only, so a cap never changes a verdict.
        for size, cores in self.minimal.items():
            for start in range(len(word) - size + 1):
                if canonical(word[start:start + size]) in cores:
                    self.cache[word] = 0
                    return 0
        grade = self.raw(word, cap)
        if grade >= 0:
            self.cache[word] = grade
        if grade == 0:
            self.minimal.setdefault(len(word), set()).add(word)
        return grade

    def short(self):
        return self.native.s4_short(self.model)

    def plant(self, texts, reset, readers):
        # Every body resets; an independent position push decodes each glyph.
        cipher = []
        reset, readers = u8(reset), u8(readers)
        for text in texts:
            glyphs = (U8 * len(text))()
            assert self.native.s4_plant(self.model, u8(text), glyphs, len(text), reset, readers)
            cipher.append(list(glyphs))
        return cipher


def catalogue():
    rows = []
    for shape in permutations(OFFSETS):
        size = sum(a != b for a, b in zip(OFFSETS, shape, strict=True))
        if size in (4, 5, 6):
            rows.append(dict(id=f"S{size}-{len(rows)+1:04d}", size=size, image=shape,
                             prior_alias=ALIASES.get(shape)))
    assert Counter(row["size"] for row in rows) == {4: 315, 5: 924, 6: 1855}
    return rows


def substrings(body, width):
    return (canonical(body[i:i + width]) for i in range(len(body) - width + 1))


def stage1(native):
    record("STAGE1_START", status="RUNNING", raw_eye_reads=0)
    from nj1775_model import bank

    rows = catalogue()
    rng = Random(seed("tiny-long"))
    long_cases = set(rng.sample(range(len(rows)), 48))
    long_checks = checks = branches = branches83 = long_nodes = plant_checks = 0
    for index, row in enumerate(rows):
        if index % 200 == 0:
            clock()
            print("short filter", index, "of", len(rows), flush=True)
        shape = row["image"]
        for n in range(7, 14):
            k = n // 2
            with Matcher(native, shape, n, k) as toy:
                found = toy.short()
                used = c.c_uint64()
                brute = native.s4_brute(n, k, offsets(shape), c.byref(used))
                assert found == brute, (shape, n, k, found, brute)
                for j, word in enumerate(ALL_TRIPLES):
                    assert toy.raw(decode(word), TINY_LIMIT) == ((brute >> j) & 1), (shape, n, word)
                for word, mask in (("00", 0b00011), ("01", 0b11100)):
                    assert toy.raw(decode(word), TINY_LIMIT) == bool(brute & mask), (shape, n, word)
                branches += used.value
                checks += 7
                if index not in long_cases:
                    continue
                width = rng.randrange(4, 9)
                word = canonical(rng.choices(range(rng.randrange(2, 6)), k=width))
                literal = native.s4_brute_word(n, k, offsets(shape), u8(word), width)
                assert toy.raw(word, TINY_LIMIT) == literal, (shape, n, encode(word))
                long_checks += 1

        with Matcher(native, shape) as full:
            mask = full.short()
            branches83 += 81 + 2 * 80 + 78 * 79
            verdicts = {word: bool(mask & (1 << j)) for j, word in enumerate(ALL_TRIPLES)}
            verdicts.update({"00": bool(mask & 3), "01": bool(mask & 0b11100)})
            for word, admitted in verdicts.items():
                assert full.raw(decode(word), TINY_LIMIT) == admitted, (shape, word)
                full.cache[decode(word)] = int(admitted)
            for size in range(4, 8):
                motif = decode("0120342")
                for start in range(8 - size):
                    word = canonical(motif[start:start + size])
                    grade = full.check(word, 2**63)
                    assert grade >= 0
            verdicts["0120342"] = bool(full.cache[motif])
            long_nodes += full.work
            row["short_admitted_mask"] = mask
            row["eye_core_refutations"] = [word for word in EYE_SHORT if not verdicts[word]]
            if row["prior_alias"] and "excluded" in row["prior_alias"]:
                assert "010" in row["eye_core_refutations"]
            rng_plant = Random(seed("stage1-plant", row["id"]))
            readers = bank("no-adjacent", seed("stage1-sites", row["id"]))
            reset = rng_plant.sample(range(DECK), DECK)
            text = [rng_plant.choices(range(BANK), k=length) for length in LENGTHS]
            cipher = full.plant(text, reset, readers)
            allowed2 = {"00": verdicts["00"], "01": verdicts["01"]}
            allowed3 = {word: verdicts[word] for word in ALL_TRIPLES}
            for body in cipher:
                for width, allowed in ((2, allowed2), (3, allowed3)):
                    for word in substrings(body, width):
                        assert allowed[encode(word)], (shape, encode(word))
                        plant_checks += 1
                if not verdicts["0120342"]:
                    assert motif not in substrings(body, 7), shape

    # One row per shape, including the literal permutation and exact verdict.
    write(OUT / "CATALOGUE.json", rows)
    groups = {size: Counter(" ".join(row["eye_core_refutations"]) or "survived"
                            for row in rows if row["size"] == size) for size in (4, 5, 6)}
    record("STAGE1", status="PASS", toy_decisions=checks, toy_long_decisions=long_checks,
           toy_bank_schedules=branches, triples83_schedules=branches83, long_matcher_branches=long_nodes,
           toy_disagreements=0, true_plants=len(rows), true_filter_checks=plant_checks,
           true_rejections=0, counts=groups, catalogue=pin(OUT / "CATALOGUE.json"), raw_eye_reads=0)


def freeze():
    rows = read(OUT / "CATALOGUE.json")
    assert all(row["eye_core_refutations"] is not None for row in rows)
    prior = read(PRIOR / "FREEZE.json")
    inherited_inputs = [FRAME, SOURCE_AUDIT, PRIOR / "SOURCES.json", PRIOR / "FREEZE.json"]
    inherited_inputs += [ROOT / "scripts" / name for name in (
        "fm1863_windows.py", "fm1863_practice.py", "fm1577_common.py", "el1774_model.py",
        "nj1775_model.py", "nj1775_run.py", "cz1759_model.py", "cz1759_packets.py",
    )]
    record("FREEZE", status="BEFORE_STAGE2", cards=DECK, bank=BANK, widths=WIDTHS,
           shape_convention="Image of each source offset -3..+3. Emit, advance left by one, "
                            "then translate the same shape by reader minus one. Wrap modulo 83.",
           stage1_known_patterns=EYE_SHORT, raw_eye_reads=0, key_fit=False,
           stage2=dict(seed=SEED, cutoff_cpu=POWER_CPU_CUTOFF, per_shape_cpu=POWER_SHAPE_CPU,
                       decision_node_cap=POWER_NODE_CAP, sample_seed=seed("sample"),
                       pilot_seed=seed("pilot-shapes"), pilot_count_per_size=3,
                       pilot_case_count_per_language=2, required_control_rejects=8,
                       required_controls_per_cell=10, true_plants_per_language=10,
                       distinct_pilot_power_cohorts=True,
                       width_policy="Shortest of 8,10,12 passing all four cells and all plants.",
                       sample_policy="Budget by size at five times maximum pilot cost, normalized from "
                                     "two to ten cases per cell and clamped to .1–3 CPU seconds per shape. "
                                     "Use 75% of available Stage 2 CPU. Seeded proportional sample "
                                     "if needed, run cheapest size first, then by seeded rank.",
                       classification="A control rejects on its first exact impossible window. "
                                      "Unknowns count as zero rejections. A cell can stop once "
                                      "eight are reached or eight become unattainable."),
           eye=dict(**prior["eye"], reading="Read bytes once only if powered. Use the first frozen "
                    "passing width. Census every window and report smallest contiguous obstruction, "
                    "then count shared prefixes once. Local admission is a necessary condition.",
                    initial_node_cap=EYE_NODE_BASE, maximum_node_cap=100_000_000,
                    first_ten_bank_scope="One bank shared by ten independently reset local window "
                                         "witnesses; banks are unlabeled absolute cyclic subsets.",
                    bank_count_method="Count legal banks in the intersection of ten unions of "
                                      "the rotated reader support sets. Use reduced decision diagrams.",
                    bank_count_support_cap=50_000, bank_count_branch_cap=15_000_000,
                    bank_count_diagram_cap=500_000),
           inputs=[pin(path) for path in inherited_inputs],
           pins=[pin(path) for path in (CPP, Path(__file__).resolve(), OUT / "STAGE0.json",
                                       OUT / "STAGE1.json", OUT / "CATALOGUE.json")])


def check_pins(paths):
    for entry in paths:
        assert pin(ROOT / entry["path"]) == entry, entry["path"]


def restore_sources():
    from urllib.error import URLError
    from urllib.request import Request, urlopen
    from nj1775_run import parse_body

    specs = read(SOURCE_AUDIT)["selected"]
    old = {row["id"]: row for row in read(PRIOR / "SOURCES.json")["books"]}
    bodies, receipts = {}, []
    for lang, books in specs.items():
        for book in books:
            clock()
            ident, original = book["id"], book["url"]
            saved = old[ident]
            target = WORK / f"s41865_source_{ident}.txt"
            candidates = [target]
            for name in ("NoitaEyePuzzle-lane3", "NoitaEyePuzzle-lane1", "NoitaEyePuzzle",
                         *(f"NoitaEyePuzzle-lane{i}" for i in range(2, 16) if i != 3)):
                candidates.extend((ROOT.parent / name / saved["source"]["path"],
                                   ROOT.parent / name / book["raw"]["path"]))
            raw = origin = None
            for path in candidates:
                if path.is_file():
                    sample = path.read_bytes()
                    if sha256(sample).hexdigest() == saved["source"]["sha256"]:
                        raw, origin = sample, str(path)
                        break
            if raw is None:
                urls = (original,
                        original.replace("mirrors.xmission.com/gutenberg", "gutenberg.pglaf.org"),
                        original.replace("mirrors.xmission.com/gutenberg", "mirror.csclub.uwaterloo.ca/gutenberg"),
                        f"https://www.gutenberg.org/cache/epub/{ident}/pg{ident}.txt")
                for url in urls:
                    try:
                        with urlopen(Request(url, headers={"User-Agent": "Noita puzzle research"}),
                                     timeout=20) as response:
                            sample = response.read(4_000_001)
                        if sha256(sample).hexdigest() == saved["source"]["sha256"]:
                            raw, origin = sample, url
                            break
                    except (OSError, URLError) as error:
                        print(f"Source {ident} at {url}: {error}", flush=True)
            if raw is None:
                raise RuntimeError(f"Could not restore exact step 1863 public book {ident}")
            if not target.exists():
                target.write_bytes(raw)
            _, body = parse_body(raw.decode(saved["codec"]).replace("\r\n", "\n"))
            assert sha256(body.encode()).hexdigest() == saved["normalized_sha256"]
            words = body.split()
            third = words[2 * len(words) // 3:]
            lo, hi = saved["interval_zero_based"]
            bodies[ident] = " ".join(third[lo:hi])
            assert sha256(bodies[ident].encode()).hexdigest() == saved["segment_sha256"]
            receipts.append(dict(id=ident, language=lang, origin=origin, source=pin(target),
                                 segment_sha256=saved["segment_sha256"]))
            print("public practice source", ident, "verified", flush=True)
    return specs, bodies, receipts


@cache
def stripped(word):
    start, end = 0, len(word)
    while end - start > 1:
        if word.count(word[start], start, end) == 1:
            start += 1
        elif word.count(word[end - 1], start, end) == 1:
            end -= 1
        else:
            break
    return canonical(word[start:end])


def case_patterns(cipher):
    return {width: sorted({stripped(word) for body in cipher for word in substrings(body, width)},
                          key=lambda word: (len(word), word)) for width in WIDTHS}


def zero_double_controls(purpose, text, readers, reset, lang, index, frame):
    from fm1863_practice import CONTROL_LAWS, verify_accepted
    from fm1577_common import encrypt, decrypt
    from el1774_model import proposal

    grades, patterns, attempts_total = {}, {}, 0
    for law, version in CONTROL_LAWS.items():
        for attempt in range(512):
            key_seed = seed(purpose, lang, index, law, "rows", attempt)
            rng = Random(key_seed)
            moves = [proposal(version, a, rng) for a in range(BANK)]
            assert all(sorted(row) == list(range(DECK)) for row in moves)
            if law == "W4":
                assert [sum(i != p for i, p in enumerate(row)) for row in moves] == [0] + [4] * 26
            cipher = encrypt(text, reset, moves, readers)
            assert decrypt(cipher, reset, moves, readers) == text
            attempts_total += 1
            if any(a == b for body in cipher for a, b in zip(body, body[1:])):
                continue
            verify_accepted(cipher, text, readers, reset, moves, frame)
            grades[law] = dict(attempts=attempt + 1, key_seed=key_seed, sha256=digest(cipher))
            patterns[law] = case_patterns(cipher)
            break
        else:
            raise RuntimeError(f"Zero-double draw cap reached: {purpose}/{lang}/{index}/{law}")
    return grades, patterns, attempts_total


def digest(cipher):
    return sha256(bytes(g for body in cipher for g in body)).hexdigest()


def cohort(purpose, per_language, specs, bodies):
    from el1774_model import Practice
    from nj1775_model import bank, separated

    frame = read(FRAME)["framing"]
    generator = Practice(frame, bodies)
    receipts, cases, attempts = [], [], 0
    for lang in ("en", "fi"):
        for index in range(per_language):
            clock()
            source_seed = seed(purpose, lang, index, "source")
            reader_seed = seed(purpose, lang, index, "readers")
            reset_seed = seed(purpose, lang, index, "reset")
            spec = specs[lang][index % 2]
            text, draws = generator.source(spec, source_seed)
            readers = bank("no-adjacent", reader_seed)
            reset = Random(reset_seed).sample(range(DECK), DECK)
            assert separated(readers, DECK) and list(map(len, text)) == LENGTHS
            keys, patterns, used = zero_double_controls(purpose, text, readers, reset, lang, index, frame)
            attempts += used
            cases.append(dict(lang=lang, index=index, text=text, readers=readers, reset=reset,
                              patterns=patterns))
            receipts.append(dict(lang=lang, index=index, book=spec["id"], source_seed=source_seed,
                                 draws=draws, reader_seed=reader_seed, reset_seed=reset_seed, **keys))
    return cases, receipts, attempts


def filter_cache(model, row):
    mask = row["short_admitted_mask"]
    for i, word in enumerate(ALL_TRIPLES):
        grade = (mask >> i) & 1
        model.cache[decode(word)] = grade
        if not grade:
            model.minimal.setdefault(3, set()).add(decode(word))
    for word in row["eye_core_refutations"]:
        model.cache[decode(word)] = 0
        model.minimal.setdefault(len(word), set()).add(decode(word))


def test_control(model, patterns, deadline):
    unknown = False
    for word in patterns:
        if process_time() >= deadline:
            return -1
        grade = model.check(word, POWER_NODE_CAP)
        if grade == 0:
            return 0
        unknown |= grade < 0
    return -1 if unknown else 1


def test_width(model, cases, width, required, deadline, full_cells):
    grade = {}
    for lang in ("en", "fi"):
        lang_cases = [case for case in cases if case["lang"] == lang]
        for law in ("W4", "free"):
            cell = Counter()
            for index, case in enumerate(lang_cases):
                status = test_control(model, case["patterns"][law][width], deadline)
                cell[{-1: "cap", 0: "reject", 1: "accept"}[status]] += 1
                if not full_cells and (
                    cell["reject"] == required
                    or cell["reject"] + len(lang_cases) - index - 1 < required
                ):
                    break
            grade[f"{lang}_{law}"] = [cell[key] for key in ("reject", "accept", "cap")]
    return grade


def test_plants(model, cases, widths):
    from cz1759_model import prefix_lengths

    frame = read(FRAME)["framing"]
    hash_chain = sha256()
    raw_checks = 0
    for case in cases:
        cipher = model.plant(case["text"], case["reset"], case["readers"])
        assert prefix_lengths(cipher) == list(map(tuple, frame["opening_pairs"]))
        # The actual reader trace uses this one bank and hence witnesses
        # every subwindow, including patterns that would cap a blind search.
        hash_chain.update(bytes.fromhex(digest(cipher)))
        raw_checks += sum(sum(len(body) - width + 1 for body in cipher) for width in widths)
        # Spot-check every body's first window independently in the matcher.
        for body in cipher:
            for width in widths:
                word = stripped(canonical(body[:width]))
                assert model.check(word, POWER_NODE_CAP) != 0
    return dict(true_accepted=len(cases), true_certified_windows=raw_checks,
                true_cipher_sha256=hash_chain.hexdigest())


def candidate_rows():
    return [row for row in read(OUT / "CATALOGUE.json") if not row["eye_core_refutations"]]


def stage2(native):
    protocol = read(OUT / "FREEZE.json")
    check_pins(protocol["pins"] + protocol["inputs"])
    tip = pushed([OUT / filename for filename in (
        "STAGE0.json", "STAGE1.json", "FREEZE.json", "CATALOGUE.json")])
    previous_cpu = read(OUT / "STAGE1.json")["cpu_seconds"]
    record("STAGE2_START", status="RUNNING", freeze_remote_tip=tip, raw_eye_reads=0)
    candidates = candidate_rows()
    for row in candidates:
        row["rank"] = seed("sample", row["id"])
    groups = {size: [row for row in candidates if row["size"] == size] for size in (4, 5, 6)}
    specs, sources, sources_receipt = restore_sources()
    pilot_cases, pilot_controls, pilot_roundtrips = cohort("pilot", 2, specs, sources)
    records, costs = {}, {}
    for size, rows in groups.items():
        seconds = []
        plan = sorted(rows, key=lambda row: seed("pilot-shapes", row["id"]))[:3]
        for row in plan:
            with Matcher(native, row["image"]) as model:
                filter_cache(model, row)
                before = process_time()
                pilot = {}
                for width in WIDTHS:
                    started = process_time()
                    pilot[width] = dict(cells=test_width(model, pilot_cases, width, 2,
                                                        before + POWER_SHAPE_CPU, True),
                                        cpu_seconds=round(process_time() - started, 6))
                plants = test_plants(model, pilot_cases, WIDTHS)
                seconds.append(process_time() - before)
                records[row["id"]] = dict(widths=pilot, **plants, search_branches=model.work)
        costs[size] = min(POWER_SHAPE_CPU, max(.1, 25 * max(seconds, default=0)))
    budget = max(0, (POWER_CPU_CUTOFF - previous_cpu - cpu()) * .75)
    weighted = sum(costs[size] * len(rows) for size, rows in groups.items())
    fraction = min(1, budget / weighted) if weighted else 1
    selected = []
    for size in sorted(groups, key=costs.__getitem__):
        rows = sorted(groups[size], key=lambda row: row["rank"])
        selected.extend(rows[:int(len(rows) * fraction)])
    record("PILOT", status="COMPLETE", sources=sources_receipt, pilot_controls=pilot_controls,
           pilot_control_roundtrips=pilot_roundtrips, pilot_rows=records, estimate_cpu=costs,
           estimated_population_cpu=weighted, projected_sample_limit=budget,
           selected_ids=[row["id"] for row in selected], raw_eye_reads=0)
    cases, controls, control_roundtrips = cohort("power", 10, specs, sources)
    results, powered = {}, {}
    for index, row in enumerate(selected):
        if index % 50 == 0:
            print("power", index, "of", len(selected), flush=True)
        if cpu() + previous_cpu >= POWER_CPU_CUTOFF or elapsed() >= 10000:
            break
        with Matcher(native, row["image"]) as model:
            filter_cache(model, row)
            started = process_time()
            widths = {}
            for width in WIDTHS:
                cells = test_width(model, cases, width, 8, started + POWER_SHAPE_CPU, False)
                widths[width] = cells
                if all(cell[0] >= 8 for cell in cells.values()):
                    powered[row["id"]] = width
                    break
            plants = test_plants(model, cases, tuple(widths))
            results[row["id"]] = dict(w=widths, **plants, cpu=round(process_time() - started, 4),
                                       search_branches=model.work)
    # Keep the full per-shape counts compact and split so each blob stays
    # below the repository's staged artifact limit.
    files = []
    for size in (4, 5, 6):
        filename = OUT / f"POWER_W{size}.jsonl"
        rows = {row["id"]: results[row["id"]] for row in groups[size] if row["id"] in results}
        filename.write_text("".join(json.dumps([ident, grade], separators=(",", ":")) + "\n"
                                    for ident, grade in rows.items()))
        files.append(pin(filename))
    record("STAGE2", status="COMPLETE", freeze_remote_tip=tip, powered=powered,
           counts={size: dict(survived=len(groups[size]), attempted=sum(
               row["id"] in results for row in groups[size]), powered=sum(
               row["id"] in powered for row in groups[size])) for size in (4, 5, 6)},
           true_roundtrips=sum(row["true_accepted"] for row in results.values()),
           true_certified_windows=sum(row["true_certified_windows"] for row in results.values()),
           controls=controls, control_roundtrips=control_roundtrips, power_receipts=files,
           cell_order=["reject", "accept", "cap"], raw_eye_reads=0)


def dedup_cuts(bodies):
    from cz1759_model import prefix_lengths

    cuts = [0] * len(bodies)
    for _left, right, length in prefix_lengths(bodies):
        cuts[right] = max(cuts[right], length)
    return cuts


def search_eye(model, word, deadline):
    word = stripped(word)
    allowance = EYE_NODE_BASE
    while True:
        if process_time() >= deadline or elapsed() >= 10500:
            return -1
        result = model.check(word, allowance)
        if result >= 0:
            return result
        allowance = min(2 * allowance, 100_000_000)
        if allowance == 100_000_000:
            return model.check(word, allowance)


def minimal_cores(model, body, left, width, deadline):
    # Ascending lengths ensure each recorded core has no forbidden proper
    # contiguous subword. Propagate unknown if that minimality is unresolved.
    forbidden = []
    unknown = []
    for size in range(2, width + 1):
        for start in range(left, left + width - size + 1):
            end = start + size
            if any(start <= a and b <= end for a, b, _ in forbidden):
                continue
            word = canonical(body[start:end])
            grade = search_eye(model, word, deadline)
            if grade == 0:
                forbidden.append((start, end, encode(word)))
            elif grade < 0:
                unknown.append((start, end))
    return [row for row in forbidden if not any(row[0] <= a and b <= row[1] for a, b in unknown)]


def census_eye(model, bodies, width, deadline):
    cuts = dedup_cuts(bodies)
    raw = kept = raw_hits = kept_hits = unknown = 0
    first_window = first_core = None
    by_message = {}
    for name, body, cut in zip(SHORT_NAMES, bodies, cuts, strict=True):
        total = len(body) - width + 1
        first_kept = min(total, max(0, cut - width + 1))
        stats = dict(raw_windows=total, distinct_opening_windows=total - first_kept,
                     raw_violations=0, distinct_violations=0, caps=0)
        for left, word in enumerate(substrings(body, width)):
            result = search_eye(model, word, deadline)
            if result < 0:
                stats["caps"] += 1
            elif result == 0:
                stats["raw_violations"] += 1
                if left < first_kept:
                    continue
                stats["distinct_violations"] += 1
                if first_window is None:
                    first_window = dict(message=name, positions=[left + 1, left + width],
                                        pattern=encode(word))
                    cores = minimal_cores(model, body, left, width, deadline)
                    if cores:
                        start, stop, motif = min(cores)
                        first_core = dict(message=name, positions=[start + 1, stop], pattern=motif)
                    else:
                        first_core = None
        by_message[name] = stats
        raw += stats["raw_windows"]
        kept += stats["distinct_opening_windows"]
        raw_hits += stats["raw_violations"]
        kept_hits += stats["distinct_violations"]
        unknown += stats["caps"]
    verdict = "REJECTED" if kept_hits else "CAPPED" if unknown else "ADMITTED"
    return dict(length=width, verdict=verdict, raw_windows=raw, distinct_opening_windows=kept,
                raw_violations=raw_hits, violating_windows=kept_hits, capped_windows=unknown,
                first_window=first_window, first_minimal_core=first_core, by_message=by_message)


def stage3(native):
    protocol = read(OUT / "FREEZE.json")
    check_pins(protocol["pins"] + protocol["inputs"])
    power = read(OUT / "STAGE2.json")
    check_pins(power["power_receipts"])
    tip = pushed([OUT / name for name in ("FREEZE.json", "PILOT.json", "STAGE2.json")])
    powered = power["powered"]
    record("STAGE3_START", status="RUNNING", power_remote_tip=tip,
           eligible=powered, raw_eye_reads=0)
    if not powered:
        record("STAGE3", status="SKIP_NO_POWER", raw_eye_reads=0, rows={}, readable=False)
        return
    marker = WORK / "s41865_eye_read_started"
    with marker.open("x") as guard:
        guard.write(f"{tip}\n")
    eye = protocol["eye"]
    data = (ROOT / eye["source"]).read_bytes()
    assert sha256(data).hexdigest() == eye["sha256"]
    messages = json.loads(data)["messages"]
    bodies = [messages[name]["values"][1:] for name in NAMES]
    assert list(map(len, bodies)) == LENGTHS and all(0 <= g < DECK for body in bodies for g in body)
    from cz1759_model import prefix_lengths
    from fm1863_windows import leave_one_out
    assert prefix_lengths(bodies) == list(map(tuple, read(FRAME)["framing"]["opening_pairs"]))

    prior_cpu = read(OUT / "STAGE1.json")["cpu_seconds"] + power["cpu_seconds"]
    catalog = {row["id"]: row for row in candidate_rows()}
    results = {}
    for ident, width in sorted(powered.items()):
        deadline = process_time() + max(0, (7850 - prior_cpu - cpu()) / (len(powered) - len(results)))
        row = catalog[ident]
        with Matcher(native, row["image"]) as model:
            filter_cache(model, row)
            checks = census_eye(model, bodies, width, deadline)
            if checks["verdict"] == "ADMITTED":
                checks["leave_one_out"] = leave_one_out(bodies, width)
                first = [stripped(word) for word in substrings(bodies[0], width)][:10]
                checks["bank_count"] = count_banks(native, row["image"], first, deadline)
            results[ident] = checks
            print("eye", ident, checks["verdict"], checks["violating_windows"], flush=True)
    record("STAGE3", status="COMPLETE", raw_eye_reads=1, readable=False, key_fit=False,
           rows=results, body_lengths=LENGTHS, glyphs=sum(LENGTHS))


class BankDiagram:
    """Reduced ordered decision diagram over required reader sites."""

    def __init__(self, cards, deadline):
        self.cards = cards
        self.deadline = deadline
        self.nodes = [(cards, 0, 0), (cards, 1, 1)]
        self.index = {}
        self.memo = {}

    def make(self, site, lo, hi):
        if lo == hi:
            return lo
        node = (site, lo, hi)
        found = self.index.get(node)
        if found is None:
            found = len(self.nodes)
            if found >= 500_000 or (found % 1024 == 0 and process_time() > self.deadline):
                raise TimeoutError("bank decision diagram budget")
            self.index[node] = found
            self.nodes.append(node)
        return found

    def legal(self, count):
        @cache
        def build(site, remaining, previous, first):
            if remaining < 0 or remaining > (self.cards - site + 1) // 2:
                return 0
            if site == self.cards:
                return int(remaining == 0)
            absent = build(site + 1, remaining, False, first)
            present = 0 if previous or (site == self.cards - 1 and first) else build(
                site + 1, remaining - 1, True, first or site == 0)
            return self.make(site, absent, present)
        return build(0, count, False, False)

    def union(self, terms):
        """Build the union of upward closures of the site sets."""
        @lru_cache(maxsize=200_000)
        def build(rows):
            if not rows:
                return 0
            if rows[0] == 0:
                return 1
            bit = 0
            for row in rows:
                if bit == 0 or (row & -row) < bit:
                    bit = row & -row
            off = tuple(row for row in rows if not row & bit)
            on = tuple(sorted({row & ~bit for row in rows}))
            return self.make(bit.bit_length() - 1, build(off), build(on))
        return build(tuple(sorted(terms)))

    def intersect(self, left, right):
        if 0 in (left, right):
            return 0
        if left == 1 or left == right:
            return right
        if right == 1:
            return left
        key = (min(left, right), max(left, right))
        prior = self.memo.get(key)
        if prior is not None:
            return prior
        a, l0, l1 = self.nodes[left]
        b, r0, r1 = self.nodes[right]
        site = min(a, b)
        if site < a:
            l0 = l1 = left
        if site < b:
            r0 = r1 = right
        value = self.make(site, self.intersect(l0, r0), self.intersect(l1, r1))
        self.memo[key] = value
        return value

    def count(self, root):
        @cache
        def visit(node):
            if node < 2:
                return node
            site, lo, hi = self.nodes[node]
            return sum(visit(child) << (self.nodes[child][0] - site - 1) for child in (lo, hi))
        return visit(root) << self.nodes[root][0]


def count_banks(native, images, patterns, deadline, n=DECK, k=BANK):
    bdd = BankDiagram(n, deadline)
    root = bdd.legal(k)
    all_masks = (1 << n) - 1
    packed = (c.c_uint64 * 100_000)()
    filter_patterns = set(patterns) - {bytes([0])}
    receipt = dict(distinct_nontrivial_patterns=len(filter_patterns),
                   all_banks=bdd.count(root))
    try:
        with Matcher(native, images, n, k) as model:
            for word in sorted(filter_patterns, key=lambda word: (len(word), word)):
                if process_time() >= deadline:
                    raise TimeoutError("bank census CPU budget")
                found = native.s4_supports(model.model, u8(word), len(word), 15_000_000, packed, 50_000)
                if found < 0:
                    raise TimeoutError("reader support enumeration cap")
                terms = set()
                for i in range(found):
                    mask = packed[2 * i] | (packed[2 * i + 1] << 64)
                    for j in range(n):
                        terms.add(((mask << j) | (mask >> (n - j))) & all_masks)
                    if len(terms) > 500_000:
                        raise TimeoutError("rotated reader support cap")
                root = bdd.intersect(root, bdd.union(terms))
        count = bdd.count(root)
    except TimeoutError as error:
        return dict(**receipt, status="CAPPED", reason=str(error), exact_upper_bound=bdd.count(root))
    return dict(**receipt, status="EXACT", compatible_banks=count, diagram_nodes=len(bdd.nodes))


def main():
    command, = sys.argv[1:]
    if command == "stage1":
        compile_native()
        stage1(library())
    elif command == "freeze":
        freeze()
    elif command == "stage2":
        compile_native()
        stage2(library())
    elif command == "stage3":
        compile_native()
        stage3(library())
    else:
        raise ValueError(command)


if __name__ == "__main__":
    main()
