"""Long independent equality windows for the Noita Eye puzzle."""
from collections import Counter
import ctypes as c
from datetime import datetime, timezone
from hashlib import sha256
from itertools import combinations, product
from pathlib import Path
from random import Random
from resource import RUSAGE_CHILDREN, getrusage
import json
import sys
from time import CLOCK_UPTIME_RAW, clock_gettime, process_time

import s41865_run as fixed
from cz1759_model import prefix_lengths
from el1774_model import Practice, proposal
from fm1577_common import decrypt, encrypt
from fm1863_practice import CONTROL_LAWS, verify_accepted
from fm1863_shapes import MENUS
from fm1863_windows import leave_one_out
from nj1775_model import bank, separated
from nj1775_run import parse_body
from sl1866_native import MenuMatcher, build, libraries

ROOT = fixed.ROOT
OUT = ROOT / "results/shapelong_1866_20261126"
WORK = OUT / "generated"
OLD = fixed.OUT
MENUS_OLD = fixed.PRIOR
FRAME = fixed.FRAME
WIDTHS = (16, 20, 24)
SIZES = (4, 5, 6)
MENU_IDS = ("R1", "R2", "R3", "R4", "F1", "F2")
LANGS = ("en", "fi")
CELLS = tuple((lang, law) for lang in LANGS for law in CONTROL_LAWS)
NODE_CAP = 1_000_000
MENU_CAP = 100_000
CONTROL_CPU = .60
PLANT_SPOT_CAP = 100_000
MAIN_CPU_STOP = 6600
EYE_CPU_STOP = 9700
SEED = "SHAPELONG-1866-v1"
START = fixed.read(OUT / "STAGE0.json")
FROZEN_NAMES = ("STAGE0", "STAGE1", "FREEZE")
PREVIOUS_CPU = 0.0


def seed(*parts):
    name = "/".join(map(str, (SEED, *parts)))
    return int.from_bytes(sha256(name.encode()).digest()[:8], "big")


def reading():
    children = getrusage(RUSAGE_CHILDREN)
    seconds = process_time() + children.ru_utime + children.ru_stime
    return dict(utc=datetime.now(timezone.utc).isoformat(),
                awake_seconds=round(clock_gettime(CLOCK_UPTIME_RAW) - START["start_uptime"], 3),
                cpu_seconds=round(PREVIOUS_CPU + seconds, 6))


def clock(awake=10800, cpu=10000):
    counters = reading()
    if counters["awake_seconds"] >= awake or counters["cpu_seconds"] >= cpu:
        raise TimeoutError(counters)
    return counters


def record(name, **row):
    path = OUT / f"{name}.json"
    if path.exists():
        raise FileExistsError(path)
    fixed.write(path, dict(**clock(), **row))
    print(name, row.get("status", ""), clock(), flush=True)


def stored(name):
    return fixed.read(OUT / f"{name}.json")


def mark_previous(name):
    global PREVIOUS_CPU
    PREVIOUS_CPU = stored(name)["cpu_seconds"]


def rows():
    catalog = fixed.read(OLD / "CATALOGUE.json")
    prior = fixed.read(OLD / "DISPOSITION.json")["groups"]
    for size in SIZES:
        assert [row["id"] for row in catalog if row["size"] == size
                and not row["eye_core_refutations"]] == prior[str(size)]["untestable"]
    return catalog


def survivors():
    return [row for row in rows() if not row["eye_core_refutations"]]


def pilot_ids(catalog):
    result = []
    for size in SIZES:
        group = [row["id"] for row in catalog if row["size"] == size and not row["eye_core_refutations"]]
        result.extend(sorted(group, key=lambda name: seed("pilot-arm", name))[:10])
    return result


def fixed_moves(shape, readers, n):
    moves = []
    for reader in readers:
        pull = list(range(n))
        for src, dst in zip(fixed.OFFSETS, shape, strict=True):
            pull[(reader - 1 + dst) % n] = (reader - 1 + src) % n
        moves.append(pull)
    return moves


def toy_bank(n, k, rng):
    legal = [sites for sites in combinations(range(n), k) if separated(sites, n)]
    return rng.choice(legal)


def literal_menu_patterns(name, n, k, width):
    model = MENUS[name]
    allowed = set()
    for readers in combinations(range(n), k):
        if not separated(readers, n) or (model.rotational and 0 not in readers):
            continue

        def visit(deck, glyphs):
            if len(glyphs) == width:
                allowed.add(fixed.canonical(glyphs))
                return
            for reader in ((0,) if model.rotational and not glyphs else readers):
                emitted = glyphs + [deck[reader]]
                if len(emitted) == width:
                    allowed.add(fixed.canonical(emitted))
                else:
                    for choice in range(len(model.shapes)):
                        visit(model.physical(deck, reader, choice), emitted)

        visit(list(range(n)), [])
    return allowed


def validate(native, support, menu_native):
    catalog = rows()
    fixed_counts, menu_counts, menu_long = Counter(), Counter(), Counter()
    for size in SIZES:
        shapes = [row for row in catalog if row["size"] == size]
        shapes = sorted(shapes, key=lambda row: seed("toy-arm", row["id"]))[:6]
        for row in shapes:
            shape = row["image"]
            for n in range(7, 14):
                k = n // 2
                rng = Random(seed("toy-words", row["id"], n))
                readers = toy_bank(n, k, rng)
                reset = rng.sample(range(n), n)
                moves = fixed_moves(shape, readers, n)
                with fixed.Matcher(native, shape, n, k) as matcher:
                    for width in (14, 15, 16):
                        text = [rng.choices(range(k), k=width)]
                        cipher = encrypt(text, reset, moves, readers)
                        assert decrypt(cipher, reset, moves, readers) == text
                        word = fixed.canonical(cipher[0])
                        mutated = bytearray(word)
                        mutated[width // 2] = rng.choice(word)
                        dense = fixed.canonical(rng.choices(range(3), k=width))
                        for pattern in (word, fixed.canonical(mutated), dense):
                            literal = native.s4_brute_word(n, k, fixed.offsets(shape),
                                                           fixed.u8(pattern), width)
                            exact = matcher.raw(pattern, 20_000_000)
                            assert literal == exact, (row["id"], n, list(pattern), literal, exact)
                            fixed_counts[f"{n}/{width}/{exact}"] += 1
                        assert matcher.raw(word, 20_000_000) == 1

    for name in MENU_IDS:
        for n in (7, 8):
            allowed = literal_menu_patterns(name, n, 2, 4)
            checks = {fixed.canonical(pattern) for pattern in product(range(4), repeat=4)}
            with MenuMatcher(menu_native, name, n, 2) as matcher:
                for pattern in checks:
                    assert matcher.raw(pattern, MENU_CAP) == (pattern in allowed), (name, n, pattern)
                    menu_counts[name] += 1
            with MenuMatcher(menu_native, name, n, 2) as matcher:
                rng = Random(seed("toy-menu-long", name, n))
                readers = toy_bank(n, 2, rng)
                for _ in range(3):
                    deck = rng.sample(range(n), n)
                    glyphs = []
                    for _ in range(16):
                        r, choice = rng.choice(readers), rng.randrange(len(MENUS[name].shapes))
                        glyphs.append(deck[r])
                        deck = MENUS[name].physical(deck, r, choice)
                    grade = matcher.raw(fixed.canonical(glyphs), 1_000_000)
                    assert grade != 0, (name, n, glyphs)
                    menu_long[f"{name}/{grade}"] += 1

    # The bank enumerator must retain full requirements even on a singleton
    # endpoint. Exhaust a tiny eligible bank family against literal schedules.
    toy_shape = fixed.OFFSETS
    n, k = 13, 4
    word = bytes((0, 1, 0, 2))
    packed = (c.c_uint64 * 100_000)()
    with fixed.Matcher(support, toy_shape, n, k) as matcher:
        found = support.s4_supports(matcher.model, fixed.u8(word), len(word),
                                    1_000_000, packed, 50_000)
    assert found >= 0
    masks = set()
    for i in range(found):
        b = packed[2 * i]
        masks.update(((b << shift) | (b >> (n - shift))) & ((1 << n) - 1) for shift in range(n))
    literal_banks = reduced_banks = 0
    for readers in combinations(range(n), k):
        if not separated(readers, n):
            continue
        moves = fixed_moves(toy_shape, readers, n)
        direct = any(fixed.canonical(encrypt([text], list(range(n)), moves, readers)[0]) == word
                     for text in product(range(k), repeat=len(word)))
        mask = sum(1 << site for site in readers)
        inferred = any(mask & term == term for term in masks)
        assert direct == inferred
        literal_banks += int(direct)
        reduced_banks += 1
    assert fixed.count_banks(support, toy_shape, [word], process_time() + 5,
                             n=n, k=k)["compatible_banks"] == literal_banks
    assert 0 < literal_banks < reduced_banks

    class_plants = {}
    for size in SIZES:
        row = min((row for row in catalog if row["size"] == size and not row["eye_core_refutations"]),
                  key=lambda row: seed("class-plant", row["id"]))
        rng = Random(seed("class-plant", size))
        readers = bank("no-adjacent", seed("class-sites", size))
        reset = rng.sample(range(fixed.DECK), fixed.DECK)
        text = [rng.choices(range(fixed.BANK), k=20)]
        moves = fixed_moves(row["image"], readers, fixed.DECK)
        cipher = encrypt(text, reset, moves, readers)
        assert decrypt(cipher, reset, moves, readers) == text
        with fixed.Matcher(native, row["image"]) as matcher:
            assert matcher.plant(text, reset, readers) == cipher
            assert matcher.raw(fixed.canonical(cipher[0]), 20_000_000) == 1
            class_plants[row["id"]] = dict(width=20, sha256=fixed.digest(cipher), work=matcher.work)
    record("STAGE1", status="PASS", fixed_toy_decisions=sum(fixed_counts.values()),
           fixed_toy_outcomes=dict(fixed_counts), menu_toy_checks=dict(menu_counts),
           long_menu_plants=dict(menu_long),
           toy_disagreements=0, fixed_false_rejections=0, full_size_class_plants=class_plants,
           bank_toy=dict(legal=reduced_banks, compatible=literal_banks), raw_eye_reads=0)


def freeze():
    # Ledger pins are historical review evidence. Other lanes may advance them.
    adopted = [pin for pin in START["pins"] if pin["path"].startswith(("scripts/", "results/"))]
    fixed.check_pins(adopted)
    code = [Path(__file__), Path(__file__).with_name("sl1866_native.py")]
    eye = fixed.read(OLD / "FREEZE.json")["eye"]
    record("FREEZE", status="BEFORE_STAGE2", widths=WIDTHS, seed_label=SEED,
           shapes=pilot_ids(rows()), menus=MENU_IDS, cards=83, bank=27, windows_independent=True,
           caps=dict(fixed_branches=NODE_CAP, menu_nodes=MENU_CAP, control_cpu=CONTROL_CPU,
                     plant_spot_nodes=PLANT_SPOT_CAP, main_total_cpu_stop=MAIN_CPU_STOP,
                     eye_total_cpu_stop=EYE_CPU_STOP, hard_total_cpu=10000, hard_awake=10800),
           protocol=dict(controls_per_language_per_law=10, laws=CONTROL_LAWS,
                         total_true_plants_per_arm=20, plant_check="Full-deck independent physical replay plus matcher spot-checks. A replay supplies an exact witness even if blind matching caps.",
                         control_check="1865 sorted deduplicated canonical patterns, with exactly removable singleton endpoints; reject on first exact false, count caps as accepts for power.",
                         control_draw="Up to 512 draws per case and control law. Round-trip all draws, keep the first whole-deck no-double draw. Match sources, reset and bank as in 1865.",
                         shortest_width_rule="At least 15 of the 30 fixed pilot shapes must reach eight control rejections in each of four cells and accept all plants. Test menus separately at that frozen width.",
                         main_selection="Use fresh cohort. Reserve 30% of remaining Stage 2 CPU. Cost each size at the 1.25 times maximum corresponding pilot arm CPU, with a 0.025s floor; if needed allocate a proportional seeded sample, cheapest size first. Main panel may stop cells once pass or fail is determined. Exclude pilot arms from fresh sampling only if sample must be reduced, since their preliminary tests already ran; every survivor is tested fresh when budget fits.",
                         classification="If no length qualifies, end the line without the main or Eye census.",
                         menu_semantics="Exact per-read union as in 1863. Use native fallback without the front-table projector. All six tested menus include identity.",
                         bank_count="Full-length supports for the first ten deduplicated windows, no singleton stripping in enumeration; intersect rotated upward closures with legal banks. Report caps as unknown."),
           eye=dict(source=eye["source"], sha256=eye["sha256"], max_reads=1, framing="omit first glyph",
                    prior=eye["prior"], prediction=START["stage3_prediction"],
                    caps=[1_000_000, 5_000_000, 20_000_000], dedup="identical shared opening windows at their same clocks"),
           inputs=adopted, pins=[fixed.pin(path) for path in
                                 (*code, OUT / "STAGE0.json", OUT / "STAGE1.json")],
           raw_eye_reads=0)


def sources():
    specs = fixed.read(fixed.SOURCE_AUDIT)["selected"]
    receipts = {row["id"]: row for row in fixed.read(MENUS_OLD / "SOURCES.json")["books"]}
    bodies, pins = {}, []
    for lang in LANGS:
        for spec in specs[lang]:
            ident = spec["id"]
            receipt = receipts[ident]
            cached = OLD / "generated" / f"s41865_source_{ident}.txt"
            path = cached if cached.is_file() else WORK / f"sl1866_source_{ident}.txt"
            if not path.is_file():
                # The prior restorer has the byte-pinned mirrors. Route its
                # copy and budget checks into this step's owned directory.
                original_clock, original_work = fixed.clock, fixed.WORK
                fixed.clock, fixed.WORK = clock, WORK
                try:
                    _, _, _ = fixed.restore_sources()
                finally:
                    fixed.clock, fixed.WORK = original_clock, original_work
                for book in receipts:
                    restored = WORK / f"s41865_source_{book}.txt"
                    if restored.is_file():
                        restored.replace(WORK / f"sl1866_source_{book}.txt")
            raw = path.read_bytes()
            assert sha256(raw).hexdigest() == receipt["source"]["sha256"]
            _, body = parse_body(raw.decode(receipt["codec"]).replace("\r\n", "\n"))
            assert sha256(body.encode()).hexdigest() == receipt["normalized_sha256"]
            words = body.split()
            third = words[2 * len(words) // 3:]
            low, high = receipt["interval_zero_based"]
            bodies[ident] = " ".join(third[low:high])
            assert sha256(bodies[ident].encode()).hexdigest() == receipt["segment_sha256"]
            pins.append(dict(id=ident, language=lang, source=fixed.pin(path),
                             segment_sha256=receipt["segment_sha256"]))
    return specs, bodies, pins


def patterns(cipher, width):
    return sorted({fixed.stripped(word) for body in cipher
                   for word in fixed.substrings(body, width)}, key=lambda word: (len(word), word))


def cohort(purpose, widths):
    specs, bodies, books = sources()
    frame = fixed.read(FRAME)["framing"]
    generator = Practice(frame, bodies)
    cases, receipts = [], []
    for lang in LANGS:
        for index in range(10):
            clock()
            spec = specs[lang][index % 2]
            source_seed = seed(purpose, lang, index, "source")
            reader_seed = seed(purpose, lang, index, "readers")
            reset_seed = seed(purpose, lang, index, "reset")
            text, draws = generator.source(spec, source_seed)
            readers = bank("no-adjacent", reader_seed)
            reset = Random(reset_seed).sample(range(fixed.DECK), fixed.DECK)
            assert len(readers) == fixed.BANK and separated(readers, fixed.DECK)
            assert list(map(len, text)) == fixed.LENGTHS
            controls, control_keys = {}, {}
            for law, version in CONTROL_LAWS.items():
                for attempt in range(512):
                    clock()
                    key = seed(purpose, lang, index, law, "rows", attempt)
                    rng = Random(key)
                    moves = [proposal(version, letter, rng) for letter in range(fixed.BANK)]
                    assert all(sorted(move) == list(range(fixed.DECK)) for move in moves)
                    if law == "W4":
                        assert [sum(i != p for i, p in enumerate(move)) for move in moves] == [0] + [4] * 26
                    cipher = encrypt(text, reset, moves, readers)
                    assert decrypt(cipher, reset, moves, readers) == text
                    if any(a == b for body in cipher for a, b in zip(body, body[1:])):
                        continue
                    verify_accepted(cipher, text, readers, reset, moves, frame)
                    controls[law] = {width: patterns(cipher, width) for width in widths}
                    control_keys[law] = dict(attempts=attempt + 1, seed=key,
                                             sha256=fixed.digest(cipher))
                    break
                else:
                    raise RuntimeError(f"No double-free draw within 512 attempts: {purpose}/{lang}/{index}/{law}")
            cases.append(dict(lang=lang, index=index, text=text, readers=readers, reset=reset,
                              controls=controls))
            receipts.append(dict(lang=lang, index=index, book=spec["id"], source_seed=source_seed,
                                 draw_offsets=draws, reader_seed=reader_seed, reset_seed=reset_seed,
                                 **control_keys))
    return cases, frame, dict(books=books, cases=receipts,
                              control_roundtrips=sum(row[law]["attempts"] for row in receipts
                                                     for law in CONTROL_LAWS))


def menu_plant(name, purpose, case, frame):
    menu = MENUS[name]
    readers, reset, text = (case[key] for key in ("readers", "reset", "text"))
    rng = Random(seed(purpose, name, case["lang"], case["index"], "menu"))
    choices = [rng.randrange(len(menu.shapes)) for _ in readers]
    moves = [menu.pull(reader, fixed.DECK, choice) for reader, choice in zip(readers, choices)]
    cipher = encrypt(text, reset, moves, readers)
    verify_accepted(cipher, text, readers, reset, moves, frame)
    for plain, emitted in zip(text, cipher, strict=True):
        deck = reset
        for a, glyph in zip(plain, emitted, strict=True):
            r = readers[a]
            assert deck[r] == glyph
            deck = menu.physical(deck, r, choices[a])
    return cipher


def grade_control(model, words, cap):
    deadline = process_time() + CONTROL_CPU
    unknown = False
    checked = caps = 0
    for word in words:
        if process_time() >= deadline:
            return -1, checked, caps, True
        verdict = model.check(word, cap)
        checked += 1
        caps += verdict < 0
        if verdict == 0:
            return 0, checked, caps, False
        unknown |= verdict < 0
    return (-1 if unknown else 1), checked, caps, False


def grade_width(model, cases, width, cap, full):
    work0, calls0, started = model.work, model.calls, process_time()
    cells, attempted, windows, native_caps, cpu_caps = {}, 0, 0, 0, 0
    for lang, law in CELLS:
        rejections = accepts = caps = 0
        for case in cases:
            if case["lang"] != lang:
                continue
            verdict, checked, window_caps, timed_out = grade_control(
                model, case["controls"][law][width], cap)
            rejections += verdict == 0
            accepts += verdict == 1
            caps += verdict < 0
            attempted += 1
            windows += checked
            native_caps += window_caps
            cpu_caps += timed_out
            if not full and (rejections >= 8 or accepts + caps >= 3):
                break
        cells[f"{lang}_{law}"] = [rejections, accepts, caps]
    return dict(cells=cells, powered=all(cell[0] >= 8 for cell in cells.values()),
                attempted_controls=attempted, checked_windows=windows,
                native_decisions=model.calls - calls0, window_caps=native_caps, cpu_caps=cpu_caps,
                search_work=model.work - work0, cpu_seconds=round(process_time() - started, 6))


def grade_arm(native, menu_native, row, cases, frame, widths, purpose, full):
    name, shape = row["id"], row.get("image")
    started = process_time()
    model = (fixed.Matcher(native, shape) if shape is not None else MenuMatcher(menu_native, name))
    cap = NODE_CAP if shape is not None else MENU_CAP
    true_hash = sha256()
    plant_spots = Counter()
    with model:
        if shape is not None:
            fixed.filter_cache(model, row)
        width_grades = {width: grade_width(model, cases, width, cap, full) for width in widths}
        for case in cases:
            if shape is None:
                cipher = menu_plant(name, purpose, case, frame)
            else:
                readers, reset, text = (case[key] for key in ("readers", "reset", "text"))
                cipher = model.plant(text, reset, readers)
                moves = fixed_moves(shape, readers, fixed.DECK)
                assert decrypt(cipher, reset, moves, readers) == text
                assert prefix_lengths(cipher) == list(map(tuple, frame["opening_pairs"]))
            true_hash.update(bytes.fromhex(fixed.digest(cipher)))
            for width in widths:
                verdict = model.check(fixed.stripped(fixed.canonical(cipher[0][:width])),
                                      PLANT_SPOT_CAP)
                assert verdict != 0, (name, width)
                plant_spots["ok" if verdict == 1 else "cap"] += 1
    certified = len(cases) * sum(sum(length - width + 1 for length in fixed.LENGTHS) for width in widths)
    return dict(widths=width_grades, true_accepted=len(cases), true_sha256=true_hash.hexdigest(),
                true_windows_certified=certified, blind_plant_spots=dict(plant_spots),
                total_cpu_seconds=round(process_time() - started, 6))


def summarize(grades, menus):
    result = {}
    for width in WIDTHS:
        arms = {name: row["widths"][width] for name, row in grades.items()
                if (name in MENU_IDS) == menus}
        seconds = sum(row["cpu_seconds"] for row in arms.values())
        keys = ("attempted_controls", "checked_windows", "native_decisions", "window_caps", "cpu_caps")
        totals = {key: sum(row[key] for row in arms.values()) for key in keys}
        cell_counts = {f"{lang}_{law}": [sum(row["cells"][f"{lang}_{law}"][i]
                                             for row in arms.values()) for i in range(3)]
                       for lang, law in CELLS}
        result[width] = dict(powered=[name for name, row in arms.items() if row["powered"]],
                             arms=len(arms), pooled_cells=cell_counts,
                             control_cpu_seconds=round(seconds, 6),
                             cpu_per_control=seconds / totals["attempted_controls"],
                             amortized_cpu_per_window=seconds / totals["checked_windows"],
                             amortized_cpu_per_native_decision=seconds / totals["native_decisions"],
                             **totals)
    return result


def pushed(names):
    return fixed.pushed([OUT / f"{name}.json" for name in names])


def pilot(native, _support, menu_native):
    protocol = stored("FREEZE")
    fixed.check_pins(protocol["inputs"] + protocol["pins"])
    tip = pushed(FROZEN_NAMES)
    record("STAGE2_START", status="RUNNING", freeze_remote_tip=tip, raw_eye_reads=0)
    catalog = {row["id"]: row for row in survivors()}
    arms = [catalog[name] for name in protocol["shapes"]] + [dict(id=name) for name in MENU_IDS]
    cases, frame, receipt = cohort("pilot", WIDTHS)
    grades = {}
    for row in arms:
        clock()
        grade = grade_arm(native, menu_native, row, cases, frame, WIDTHS, "pilot", True)
        grades[row["id"]] = grade
        print(row["id"], [(w, [v[0] for v in grade["widths"][w]["cells"].values()])
                          for w in WIDTHS], grade["total_cpu_seconds"], flush=True)
    shapes, menus = summarize(grades, False), summarize(grades, True)
    width = next((w for w in WIDTHS if len(shapes[w]["powered"]) >= 15), None)
    record("PILOT", status="COMPLETE", width=width, shapes=shapes, menus=menus, arms=grades,
           cell_order=["exact_reject", "exact_accept", "capped_counts_as_accept"],
           practice=receipt, raw_eye_reads=0)


def main_plan():
    pilot = stored("PILOT")
    width = pilot["width"]
    if width is None:
        record("STAGE2", status="STOP_NO_POWER", width=None, tested_shape_ids=[name for name in pilot["arms"] if name not in MENU_IDS],
               tested_menu_ids=list(MENU_IDS), powered_shapes=[], powered_menus=[],
               population_without_pilot_test=len(survivors()) - 30, raw_eye_reads=0)
        return
    catalog = survivors()
    groups = {size: [r for r in catalog if r["size"] == size] for size in SIZES}
    estimates = {}
    for size in SIZES:
        estimates[size] = max(.025, 1.25 * max(arm["total_cpu_seconds"]
            - sum(row["cpu_seconds"] for w, row in arm["widths"].items() if int(w) != width)
            for name, arm in pilot["arms"].items() if name.startswith(f"S{size}-")))
    now = clock()
    available = max(0, min(MAIN_CPU_STOP - now["cpu_seconds"], 10000 - now["awake_seconds"]) * .70)
    cost = sum(len(members) * estimates[size] for size, members in groups.items())
    fraction = min(1., available / cost)
    selected = []
    pilot_shapes = set(stored("FREEZE")["shapes"])
    for size in sorted(SIZES, key=estimates.__getitem__):
        members = groups[size]
        if fraction < 1:
            members = [row for row in members if row["id"] not in pilot_shapes]
        members = sorted(members, key=lambda row: seed("main-sample", row["id"]))
        selected.extend(row["id"] for row in members[:int(fraction * len(members))])
    record("MAIN_FREEZE", status="BEFORE_FRESH_POWER", width=width, estimates=estimates,
           selected_ids=selected, fresh_seed_label="main", estimated_population_cpu=cost,
           allowed_cpu_estimate=available, raw_eye_reads=0)


def main_power(native, _support, menu_native):
    pilot = stored("PILOT")
    plan = stored("MAIN_FREEZE")
    tip = pushed((*FROZEN_NAMES, "PILOT", "MAIN_FREEZE"))
    width = plan["width"]
    record("MAIN_START", status="RUNNING", width=width, freeze_remote_tip=tip, raw_eye_reads=0)
    cases, frame, receipt = cohort("main", (width,))
    catalog = {row["id"]: row for row in survivors()}
    finished, powered = [], []
    paths = {size: OUT / f"POWER_S{size}.jsonl" for size in SIZES}
    for path in paths.values():
        with path.open("x"):
            pass
    for name in plan["selected_ids"]:
        try:
            clock(awake=9900, cpu=MAIN_CPU_STOP)
        except TimeoutError:
            break
        row = catalog[name]
        verdict = grade_arm(native, menu_native, row, cases, frame, (width,), "main", False)
        with paths[row["size"]].open("a") as file:
            file.write(json.dumps([name, verdict], separators=(",", ":")) + "\n")
        finished.append(name)
        if verdict["widths"][width]["powered"]:
            powered.append(name)
        if len(finished) % 50 == 0:
            print("fresh power", len(finished), len(plan["selected_ids"]), len(powered), flush=True)
    # The pilot remains the frozen power test for pilot shapes outside the
    # fresh panel. A selected shape uses the fresh result if completed.
    pilot_ids = set(stored("FREEZE")["shapes"])
    powered = sorted(set(powered) | (set(pilot["shapes"][str(width)]["powered"]) - set(finished)))
    record("STAGE2", status="COMPLETE", width=width, main_tested=finished,
           tested_shape_ids=sorted(pilot_ids | set(finished)), tested_menu_ids=MENU_IDS,
           powered_shapes=powered, powered_menus=pilot["menus"][str(width)]["powered"],
           population_without_pilot_or_main_test=len(catalog) - len(pilot_ids | set(finished)),
           plan_unfinished=sorted(set(plan["selected_ids"]) - set(finished)),
           receipts=[fixed.pin(path) for path in paths.values()], main_practice=receipt,
           raw_eye_reads=0)


def eye_windows(bodies, width):
    result = []
    for index, (body, cut) in enumerate(zip(bodies, fixed.dedup_cuts(bodies), strict=True)):
        for left in range(max(0, cut - width + 1), len(body) - width + 1):
            result.append((index, left, fixed.canonical(body[left:left + width])))
    return result


def eye_grade(model, word, deadline, shape):
    word = fixed.stripped(word)
    caps = (1_000_000, 5_000_000, 20_000_000) if shape else (MENU_CAP, 1_000_000, 5_000_000)
    for cap in caps:
        if process_time() >= deadline:
            return -1
        answer = model.check(word, cap)
        if answer >= 0:
            return answer
    return -1


def first_core(model, window, index, left, deadline, shape):
    """Certify minimality by checking the two immediate proper subwindows."""
    decisions = {}
    for span in range(1, len(window) + 1):
        for start in range(len(window) - span + 1):
            stop = start + span
            word = fixed.canonical(window[start:stop])
            verdict = eye_grade(model, word, deadline, shape)
            decisions[start, stop] = verdict
            if verdict == 0 and (span == 1 or (
                    decisions[start + 1, stop] == 1 and decisions[start, stop - 1] == 1)):
                return dict(message=fixed.SHORT_NAMES[index], positions=[left + start + 1, left + stop],
                            pattern=list(word))
    return None


def eye_arm(native, support, menu_native, row, windows, bodies, width, deadline):
    name, shape = row["id"], row.get("image")
    model = (fixed.Matcher(native, shape) if shape is not None else MenuMatcher(menu_native, name))
    rejected, unknown = 0, 0
    first_window = core = None
    by_message = {name: [0, 0, 0] for name in fixed.SHORT_NAMES}
    with model:
        if shape is not None:
            fixed.filter_cache(model, row)
        for ordinal, (index, left, word) in enumerate(windows):
            verdict = eye_grade(model, word, deadline, shape is not None)
            by_message[fixed.SHORT_NAMES[index]][0 if verdict == 0 else 1 if verdict == 1 else 2] += 1
            if verdict == 0:
                rejected |= 1 << ordinal
                if first_window is None:
                    first_window = dict(message=fixed.SHORT_NAMES[index], positions=[left + 1, left + width],
                                        pattern=list(word))
                    core = first_core(model, word, index, left, deadline, shape is not None)
            elif verdict < 0:
                unknown |= 1 << ordinal
    result = dict(verdict="REFUTED" if rejected else "UNTESTABLE" if unknown else "ADMITTED",
                  by_message=by_message, violating_windows=rejected.bit_count(),
                  rejected_window_bitmap=f"{rejected:x}", capped_windows=unknown.bit_count(),
                  capped_window_bitmap=f"{unknown:x}", first_window=first_window,
                  first_minimal_core=core)
    if result["verdict"] == "ADMITTED" and shape is not None:
        result["leave_one_message_out"] = leave_one_out(bodies, width)
        result["first_ten_site_banks"] = fixed.count_banks(
            support, shape, [item[2] for item in windows[:10]], deadline)
        result["solver_move_version"] = (
            f"Use {name} as a fixed action version. For any reader r and pre-advance site p, "
            "advance p to p−1, and apply the seven-offset destination image around r−1. "
            "Outside the support, the site advances unchanged by the shape. Enforce the same "
            "action version and legal 27-site bank across all reads, with emitted glyph equal "
            "to the card at r before updating. The independent window matches supply only "
            "local feasibility evidence and no shared-key witness."
        )
    return result


def eye_census(native, support, menu_native):
    protocol, powered = stored("FREEZE"), stored("STAGE2")
    fixed.check_pins(protocol["inputs"] + protocol["pins"] + powered.get("receipts", []))
    eligible = powered["powered_shapes"] + powered["powered_menus"]
    if not eligible:
        record("STAGE3", status="SKIP_NO_POWER", rows={}, raw_eye_reads=0, readable=False)
        return
    tip = pushed((*FROZEN_NAMES, "PILOT", "STAGE2", "MAIN_FREEZE"))
    record("STAGE3_START", status="RUNNING", width=powered["width"], eligible=eligible,
           cutoff_revision=tip, raw_eye_reads=0)
    with (WORK / "sl1866_eye_read_started").open("x") as marker:
        marker.write(tip + "\n")
    source = (ROOT / protocol["eye"]["source"]).read_bytes()
    assert sha256(source).hexdigest() == protocol["eye"]["sha256"]
    messages = json.loads(source)["messages"]
    bodies = [messages[name]["values"][1:] for name in fixed.NAMES]
    assert list(map(len, bodies)) == fixed.LENGTHS
    assert all(0 <= glyph < fixed.DECK for body in bodies for glyph in body)
    frame = fixed.read(FRAME)["framing"]
    assert prefix_lengths(bodies) == list(map(tuple, frame["opening_pairs"]))
    width = powered["width"]
    windows = eye_windows(bodies, width)
    ordinal_map = dict(window_order="zero-based row ordinals, LSB is ordinal zero",
                       windows=[[fixed.SHORT_NAMES[index], left + 1, left + width]
                                for index, left, _ in windows])
    fixed.write(OUT / "EYE_WINDOWS.json", ordinal_map)
    catalog = {row["id"]: row for row in survivors()}
    grades = {}
    path = OUT / "EYE_VERDICTS.jsonl"
    with path.open("x") as file:
        for index, name in enumerate(eligible):
            now = clock()
            share = max(0, min(EYE_CPU_STOP - now["cpu_seconds"], 10500 - now["awake_seconds"]))
            deadline = process_time() + share / (len(eligible) - index)
            grade = eye_arm(native, support, menu_native, catalog.get(name, dict(id=name)),
                            windows, bodies, width, deadline)
            file.write(json.dumps([name, grade], separators=(",", ":")) + "\n")
            file.flush()
            grades[name] = {key: grade[key] for key in ("verdict", "violating_windows",
                                                       "capped_windows", "first_minimal_core")}
    record("STAGE3", status="COMPLETE", width=width, rows=grades, raw_eye_reads=1, readable=False,
           distinct_opening_windows=len(windows), per_message_cell_order=["reject", "accept", "cap"],
           raw_windows=sum(length - width + 1 for length in fixed.LENGTHS), receipts=[
               fixed.pin(path), fixed.pin(OUT / "EYE_WINDOWS.json")])


def disposition():
    stage2, stage3 = (stored(name) for name in ("STAGE2", "STAGE3"))
    tested = set(stage2["tested_shape_ids"] + stage2["tested_menu_ids"])
    catalog = rows()
    historical_shapes = [row["id"] for row in catalog if row["eye_core_refutations"]]
    historical_menus = ["R5"]
    results = {}
    for kind, all_ids, historical in (("shapes", [row["id"] for row in catalog], historical_shapes),
                                     ("menus", [*MENU_IDS, *historical_menus], historical_menus)):
        census_rows = {name: grade for name, grade in stage3["rows"].items() if name in all_ids}
        exact = dict(inherited_refuted=historical, refuted=[], admitted=[], untestable=[],
                     untested_population=[], pilot_or_main_no_power=[], eye_capped=[])
        for name in all_ids:
            if name in historical:
                continue
            grade = census_rows.get(name)
            if grade and grade["verdict"] in ("REFUTED", "ADMITTED"):
                exact[grade["verdict"].lower()].append(name)
            else:
                exact["untestable"].append(name)
                bucket = ("eye_capped" if grade else "pilot_or_main_no_power" if name in tested
                          else "untested_population")
                exact[bucket].append(name)
        assert len(historical) + sum(len(exact[key]) for key in ("refuted", "admitted", "untestable")) == len(all_ids)
        results[kind] = dict(counts={key: len(ids) for key, ids in exact.items()}, **exact)
    record("DISPOSITION", status="COMPLETE", width=stage2["width"], raw_eye_reads=stage3["raw_eye_reads"],
           historical_core=fixed.read(OLD / "DISPOSITION.json")["archived_eye_core"], **results)


def main():
    command, = sys.argv[1:]
    previous = {"validate": "STAGE0", "freeze": "STAGE1", "pilot": "FREEZE",
                "plan": "PILOT", "power": "MAIN_FREEZE", "eye": "STAGE2",
                "disposition": "STAGE3", "close": "DISPOSITION"}
    mark_previous(previous[command])
    clock()
    if command == "validate":
        record("STAGE1_START", status="RUNNING", raw_eye_reads=0)
        build(WORK)
        validate(*libraries(WORK))
    elif command == "freeze":
        freeze()
    elif command == "pilot":
        build(WORK)
        pilot(*libraries(WORK))
    elif command == "plan":
        main_plan()
    elif command == "power":
        build(WORK)
        main_power(*libraries(WORK))
    elif command == "eye":
        if stored("STAGE2")["width"] is None:
            eye_census(None, None, None)
        else:
            build(WORK)
            eye_census(*libraries(WORK))
    elif command == "disposition":
        disposition()
    elif command == "close":
        record("CLOSE", status="COMPLETE", prior_stage1_attempt_cpu_accounting="First aborted menu probe and ad hoc confirmation were outside the cumulative in-driver meter. Conservatively reserved 180 CPU seconds for these, setup and closeout.",
               limits=dict(cpu=10000, awake=10800),
               own_generated_scratch_remaining=[fixed.pin(p) for p in sorted(WORK.glob("sl1866_*"))
                                                if p.is_file()],
               raw_eye_reads=stored("STAGE3")["raw_eye_reads"],
               readable=False, recovery_gate_credit=False)


if __name__ == "__main__":
    main()
