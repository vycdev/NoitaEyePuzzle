"""Freeze and measure the fixed-rule common-reset tracker on puzzle practice."""
from collections import Counter
from functools import cache
from hashlib import sha256
from itertools import product
import json
from pathlib import Path
from random import Random
import resource
import shutil
import subprocess
import sys
from time import process_time
from unittest.mock import patch

import ft1578_runtime as rt

ROOT = rt.ROOT
OUT = ROOT / "results/sattrack_1867_20261126"
WORK = OUT / "generated"
PAST = ROOT / "results"
FRAME = PAST / "commtrim_1761_20261125/PROTOCOL.json"
CATALOGUE = PAST / "shape4_1865_20261126/CATALOGUE.json"
DISPOSITION = PAST / "shapelong_1866_20261126/DISPOSITION.json"
BOOKS = PAST / "driftrule_1810_20261126/SOURCES_FINAL.json"
BOOK_SEGMENTS = PAST / "forbidmenu_1863_20261126/SOURCES.json"
SOURCE_RECEIPT = PAST / "shape4_1865_20261126/PILOT.json"
ORACLE = PAST / "trackscale_1816_20261126"
N, K = 83, 27
LANGUAGES = ("en", "fi")
GROUPS = ("W4", "advance", "true")
SEED_NAMESPACE = "sattrack-1867-v1"
NAMES = ("east1", "west1", "east2", "west2", "east3", "west3", "east4", "west4", "east5")
SHORT_NAMES = ("E1", "W1", "E2", "W2", "E3", "W3", "E4", "W4", "E5")
READ_CAP = 300
PILOT_CAP = 7000
rt.environment(WORK / "tmp")

# Reuse archived practice generation and the real native toy tracker without
# writing into their original working directories or reading their Eye inputs.
with patch.object(rt, "environment"):
    import et1814_data as archived_data
    import et1814_run as archived_run
    import et1814_solver as archived_solver
archived_data.WORK = WORK
archived_solver.BINARY = WORK / "st1867_et1814.dylib"
from cz1759_model import physical_windows, prefix_lengths
from el1774_model import Practice, proposal
from fm1577_common import decrypt, encrypt
from nj1775_run import parse_body
from st1867_sat import DEPTHS, REACH, Tracker, decision, opening_tree, physical


@cache
def start():
    return rt.read(OUT / "START.json")["start_awake"]


def clock():
    elapsed = rt.awake() - start()
    if not 0 <= elapsed < 12500:
        raise TimeoutError(f"Closeout reserve reached at {elapsed:.3f} awake seconds")
    return elapsed


def cpu():
    children = resource.getrusage(resource.RUSAGE_CHILDREN)
    return process_time() + children.ru_utime + children.ru_stime


def record(name, **fields):
    rt.write(OUT / f"{name}.json", dict(utc=rt.utc(), awake_seconds=rt.awake() - start(), **fields))
    print(name, fields.get("status", ""), flush=True)


def stage(name):
    record(f"{name}_START", status="RUNNING", free_bytes=rt.free_disk(), checked_awake=clock())


def seed(*parts):
    label = "/".join(map(str, (SEED_NAMESPACE, *parts)))
    return int.from_bytes(sha256(label.encode()).digest()[:8], "big")


def digest(cipher):
    return archived_data.digest_packet(cipher)


@cache
def rule_sample():
    historical = rt.read(ORACLE / "ORACLE_FREEZE.json")["rules"]
    eligible = set(rt.read(DISPOSITION)["shapes"]["untestable"])
    catalogue = rt.read(CATALOGUE)
    assert len(eligible) == 3058
    by_size = {size: sorted(row["id"] for row in catalogue
                            if row["id"] in eligible and row["size"] == size)
               for size in (4, 5, 6)}
    return historical + [rule for size, allowed in by_size.items()
                         for rule in Random(seed("rules", size)).sample(allowed, 2)]


@cache
def images():
    return {row["id"]: row["image"] for row in rt.read(CATALOGUE)}


@cache
def pulls(rule, n=N):
    if rule not in images():
        return tuple(map(tuple, archived_data.pulls(rule, n)))
    rows = []
    for r in range(n):
        pull = [(q + 1) % n for q in range(n)]
        for source, target in zip(range(-3, 4), images()[rule], strict=True):
            pull[(r - 1 + target) % n] = (r + source) % n
        rows.append(tuple(pull))
    return tuple(rows)


def emit(paths, reset, rule):
    n = len(reset)
    if rule not in images():
        return archived_data.emit(paths, reset, rule)
    cipher = []
    for path in paths:
        deck, body = list(reset), []
        for r in path:
            body.append(deck[r])
            advanced = deck[1:] + deck[:1]
            deck = advanced.copy()
            for a, b in zip(range(-3, 4), images()[rule], strict=True):
                deck[(r - 1 + b) % n] = advanced[(r - 1 + a) % n]
        cipher.append(body)
    return cipher


@cache
def framing():
    return rt.read(FRAME)["framing"]


@cache
def sources():
    specs = rt.read(BOOKS)["selected"]
    earlier = {row["id"]: row for row in rt.read(BOOK_SEGMENTS)["books"]}
    latest = {row["id"]: row for row in rt.read(SOURCE_RECEIPT)["sources"]}
    texts, audit = {}, []
    for language, books in specs.items():
        for book in books:
            clock()
            ident = book["id"]
            segment, recent = earlier[ident], latest[ident]
            assert recent["source"]["sha256"] == segment["source"]["sha256"] == book["raw"]["sha256"]
            pin = recent["source"]
            relative = Path(pin["path"])
            raw = None
            for clone in [ROOT, ROOT.parent / "NoitaEyePuzzle",
                          *(ROOT.parent / f"NoitaEyePuzzle-lane{i}" for i in range(2, 16))]:
                candidate = clone / relative
                if candidate.is_file():
                    raw = candidate.read_bytes()
                    if sha256(raw).hexdigest() == pin["sha256"]:
                        break
                    raw = None
            if raw is None:
                # The archived downloader verifies the same raw and normalized pins.
                archived_data.restore_book(book)
                candidate = WORK / "sources" / Path(book["raw"]["path"]).name
                raw = candidate.read_bytes()
            assert len(raw) == pin["bytes"] and sha256(raw).hexdigest() == pin["sha256"]
            _, body = parse_body(raw.decode(segment["codec"]).replace("\r\n", "\n"))
            normalized = sha256(body.encode()).hexdigest()
            assert normalized == segment["normalized_sha256"] == book["normalized_sha256"]
            words = body.split()
            third = words[2 * len(words) // 3:]
            lo, hi = segment["interval_zero_based"]
            texts[ident] = " ".join(third[lo:hi])
            section = sha256(texts[ident].encode()).hexdigest()
            assert section == recent["segment_sha256"] == segment["segment_sha256"]
            audit.append(dict(id=ident, lang=language, file=rt.pin(candidate), normalized=normalized,
                              segment=section, reused_from_steps=[1810, 1863, 1865, 1866]))
    return specs, Practice(framing(), texts), audit


def stage1_archived():
    binary = archived_solver.BINARY
    subprocess.run(["clang++", "-std=c++20", "-O3", "-dynamiclib",
                    str(ROOT / "scripts/et1814_track.cpp"), "-o", str(binary)],
                   cwd=ROOT, check=True, timeout=45)
    old = rt.read(PAST / "exacttrack_1814_20261126/STAGE0.json")
    historical = [r for r in old["toy_rows"] if r["tier"] == "B"]
    checks = []
    for replay in historical:
        clock()
        i = replay["i"]
        cipher, rule, n, k, adjacent = archived_run.toy_case(i)
        got = decision(cipher, pulls(rule, n), n, k, sum(map(len, cipher)), 4,
                       adjacent=adjacent)
        # The expected verdict came from direct exhaustive search and et1814_track.
        expected = {"FEASIBLE": "SAT", "INFEASIBLE": "UNSAT"}[replay["verdict"]]
        assert got["verdict"] == expected, (i, cipher, rule, got, expected)
        if i < 96:
            native = archived_solver.check(cipher, rule, "B", 2, limit=12500,
                                           n=n, k=k, adjacent=adjacent)
            assert native["verdict"] == replay["verdict"], (i, native, replay)
        checks.append(got["verdict"])
    assert len(historical) == 320
    return dict(archived_counts=Counter(checks), native_reruns=96, binary=rt.pin(binary))


def stage1_toys():
    rows = []
    rules = ("advance", "hop2", "back3", "insert2", "reverse5",
             "swap_-1_+0_+0_-1", "cycle_-2_-1_+0_-1_+0_-2", *rule_sample()[4:])
    for i in range(360):
        clock()
        rng = Random(seed("toy", i))
        n, k = 7 + i % 7, 1 + (i // 7) % 3
        r = archived_data.bank("no-adjacent", rng.getrandbits(64), n=n, k=k)
        rule = rules[i % len(rules)]
        a = rng.choices(r, k=3 + (i % 3))
        b = a[:1 + (i % 3)] + rng.choices(r, k=2)
        live = emit([a, b], rng.sample(range(n), n), rule)
        if i % 3 == 1:
            live[-1][-1] = rng.randrange(n)
        if i % 3 == 2:
            live = [[rng.randrange(n) for _ in p] for p in live]
        expected = exhaustive(live, rule, n, k)
        tested = decision(live, pulls(rule, n), n, k, sum(map(len, live)), 5)
        assert tested["verdict"] == ("SAT" if expected else "UNSAT"), (i, live, rule, tested)
        rows.append(tested["verdict"])
    return dict(counts=Counter(rows), decision_count=len(rows))


def exhaustive(cipher, rule, n, k):
    from itertools import combinations
    for bank in combinations(range(n), k):
        if any((r + 1) % n in bank for r in bank):
            continue

        def extend(b, t, deck, mapping, occupied):
            if t == len(cipher[b]):
                if b + 1 == len(cipher):
                    return True
                return extend(b + 1, 0, list(range(n)), mapping, occupied)
            g = cipher[b][t]
            for r in bank:
                q = deck[r]
                if g in mapping and mapping[g] != q or g not in mapping and q in occupied:
                    continue
                after = emit_move(deck, r, rule)
                if extend(b, t + 1, after, {**mapping, g: q}, occupied | {q}):
                    return True
            return False

        if extend(0, 0, list(range(n)), {}, set()):
            return True
    return False


def emit_move(deck, r, rule):
    if rule not in images():
        return archived_data.step(deck, r, rule)
    n = len(deck)
    advanced = deck[1:] + deck[:1]
    result = advanced.copy()
    for a, b in zip(range(-3, 4), images()[rule], strict=True):
        result[(r - 1 + b) % n] = advanced[(r - 1 + a) % n]
    return result


def stage1_historical():
    rows = rt.read(ORACLE / "STAGE1.json")["controls"]
    replays = []
    for row in rows:
        clock()
        if row["index"] not in (0, 1):
            continue
        rule, group, lang, i, d = (row[k] for k in ("rule", "group", "lang", "index", "depth"))
        stage_name = f"trackscale1816/oracle/{rule}/{group}"
        pair, meta = archived_data.controls(stage_name, lang, i)
        cipher = pair[group]
        assert digest(cipher) == row["cipher_sha256"]
        text, _ = archived_data.text_packet(stage_name, lang, i)
        bank = archived_data.bank("no-adjacent", archived_data.seed(
            stage_name, lang, i, "control-bank", meta["attempts"] - 1))
        paths = [[bank[a] for a in body] for body in text]
        before = decision(cipher, pulls(rule), N, K, d - 1, 10, paths=paths)
        at = decision(cipher, pulls(rule), N, K, d, 10, paths=paths)
        assert (before["verdict"], at["verdict"]) == ("SAT", "UNSAT"), (row, before, at)
        replays.append(dict(rule=rule, group=group, lang=lang, index=i, depth=d,
                            cipher_sha256=digest(cipher), before=before, at=at))
    assert len(replays) == 32
    return replays


def stage1_plants():
    old = rt.read(PAST / "exacttrack_1814_20261126/STAGE0.json")
    rows = []
    for archived in old["supplied_key_rows"]:
        clock()
        rule, lang, i = (archived[k] for k in ("rule", "lang", "i"))
        cipher, paths, bank, reset, _ = archived_data.plant(rule, "correctness", lang, i)
        assert digest(cipher) == archived["cipher_sha256"]
        tested = decision(cipher, pulls(rule), N, K, 1027, 45, bank=bank, paths=paths, reset=reset)
        assert tested["verdict"] == "SAT" and tested["replayed"] == 1027, (rule, i, tested)
        rows.append(dict(rule=rule, index=i, cipher_sha256=digest(cipher), **tested))
    assert len(rows) == 10
    return rows


def stage1():
    stage("STAGE1")
    began = cpu()
    old_start = rt.read(PAST / "exacttrack_1814_20261126/START.json")
    assert old_start["hard_awake_seconds"] > 0
    archived_solver.started = start
    paths = rt.read(OUT / "STAGE0.json")["pins"]
    for pin in paths:
        rt.verify(pin)
    _, _, books = sources()
    checks = stage1_toys()
    print("Fresh small-deck checks", checks, flush=True)
    historical = stage1_archived()
    print("Archived toy checks", historical["archived_counts"], flush=True)
    replays = stage1_historical()
    print("Supplied site contradictions", len(replays), flush=True)
    plants = stage1_plants()
    record("STAGE1", status="PASS", eye_reads=0, cpu_seconds=cpu() - began, books=books,
           toys=checks, archived_toys=historical, oracle_depths=replays, supplied_plants=plants)


def freeze():
    clock()
    assert rt.read(OUT / "STAGE1.json")["status"] == "PASS"
    specs, _, audit = sources()
    import pysat
    record("FREEZE", status="FROZEN_BEFORE_PILOT", eye_reads=0, rules=rule_sample(),
           shape_draw_seeds={s: seed("rules", s) for s in (4, 5, 6)},
           pysat_version=pysat.__version__, solver="CaDiCaL 1.9.5, 300-conflict slices",
           model="Common reset; cyclic 27-site independent set; first merged read rotated to zero",
           depth_order="Clock-major; archived body order breaks ties; shared prefixes counted once",
           reach_cut_horizon=REACH, depths=DEPTHS, sources=audit,
           book_order={lang: [b["id"] for b in rows] for lang, rows in specs.items()},
           pins=[rt.pin(ROOT / "scripts" / name) for name in ("st1867_sat.py", "st1867_run.py")],
           historical=[rt.pin(OUT / f"{name}.json") for name in ("START", "STAGE0", "STAGE1")],
           seed_namespace=SEED_NAMESPACE, sample_per_language={"W4": 5, "advance": 5, "true": 2},
           matched="The same 5 source, reset and bank draws per language feed both controls; "
                   "the first 2 also feed the true rule. Controls are reused across rules.",
           controls="Use the first zero-double W4 row draw (up to 512); pure advance admits no doubles. "
                    "Keep all true-rule plants, including those with doubles.",
           power="At least four UNSAT out of five in each of four control cells; "
                 "no true-rule plant UNSAT and at least one true-rule plant SAT across languages",
           decision_cpu_max=READ_CAP, stage2_cpu_limit=PILOT_CAP,
           cost_probe=dict(rule=rule_sample()[0], seed_split="probe", one_matched_triplet_per_language=True,
                           caps=[2, 3, 5, 8]),
           budget_policy="Select main caps based on probe cost only. Weight each depth by its "
                         "75th percentile charged probe cost, floored at 1, capped at 10; "
                         "allocate 27 CPU seconds across four depths per packet, rounded down "
                         "to tenths, for all 10 rules. No uncapped runs. No intra-depth resizing.",
           whole_tree_policy="Add whole tree only if at least 5 of 6 probe packets resolve at depth 100, "
                             "depth-100 maximum CPU < 0.25, and at least one true plant reaches SAT; "
                             "then use up to 0.8 CPU s per full decision from the Stage 2 reserve.",
           release_eye_min_powered_rules=2,
           reading_policy="Capped decisions count as missing refutations. UNSAT at a shorter exact "
                          "prefix implies UNSAT at all deeper prefixes on that packet, charged once. "
                          "All other decisions reuse clauses in the same solver per packet.")


def pushed(filename):
    relative = str((OUT / filename).relative_to(ROOT))
    revision = subprocess.check_output(["git", "log", "-1", "--format=%H", "--", relative],
                                       cwd=ROOT, text=True).strip()
    assert revision
    subprocess.run(["git", "merge-base", "--is-ancestor", revision, "origin/main"], cwd=ROOT,
                   check=True)
    subprocess.run(["git", "diff", "--exit-code", revision, "--", relative], cwd=ROOT, check=True)
    return revision


def double_count(cipher):
    return sum(a == b for body in cipher for a, b in zip(body, body[1:]))


@cache
def matched(split, lang, index):
    specs, practice, _ = sources()
    spec = specs[lang][index % 2]
    source_seed, bank_seed, reset_seed = (seed(split, lang, index, part)
                                         for part in ("text", "bank", "reset"))
    text, offsets = practice.source(spec, source_seed)
    bank = archived_data.bank("no-adjacent", bank_seed)
    reset = Random(reset_seed).sample(range(N), N)
    advance_rows = [list(range(N)) for _ in range(K)]
    advance = practice.replay(text, reset, advance_rows, bank)
    assert double_count(advance) == 0
    for attempt in range(512):
        rng = Random(seed(split, lang, index, "W4", attempt))
        moves = [proposal("W4", letter, rng) for letter in range(K)]
        assert [sum(j != q for j, q in enumerate(row)) for row in moves] == [0] + [4] * (K - 1)
        w4 = encrypt(text, reset, moves, bank)
        assert decrypt(w4, reset, moves, bank) == text
        if not double_count(w4):
            assert prefix_lengths(w4) == list(map(tuple, framing()["opening_pairs"]))
            assert not physical_windows(dict(n=N, ciphertext=w4),
                                        dict(q=reset, T=moves, plaintext=text),
                                        framing()["planted_windows"])
            break
    else:
        raise ValueError((split, lang, index, "512 W4 draws had doubles"))
    meta = dict(language=lang, index=index, book=spec["id"], text_seed=source_seed,
                bank_seed=bank_seed, reset_seed=reset_seed, offsets=offsets, w4_attempt=attempt,
                ciphertext_sha256={g: digest(c) for g, c in (("W4", w4), ("advance", advance))})
    return {"W4": w4, "advance": advance}, text, bank, reset, meta


def packet(split, rule, language, group, index):
    controls, text, bank, reset, _ = matched(split, language, index)
    if group != "true":
        return controls[group]
    paths = [[bank[a] for a in body] for body in text]
    cipher = emit(paths, reset, rule)
    moves = [[(q - 1) % N for q in pulls(rule)[r]] for r in bank]
    assert cipher == encrypt(text, reset, moves, bank)
    assert decrypt(cipher, reset, moves, bank) == text
    assert prefix_lengths(cipher) == list(map(tuple, framing()["opening_pairs"]))
    assert not physical_windows(dict(n=N, ciphertext=cipher),
                                dict(q=reset, T=moves, plaintext=text), framing()["planted_windows"])
    return cipher


def measure(cipher, rule, depths, caps):
    start_case = process_time()
    tracker = Tracker(cipher, pulls(rule), N, K, max(depths))
    constructor = process_time() - start_case
    rows, refuted = [], None
    try:
        for d, cap in zip(depths, caps, strict=True):
            clock()
            if refuted is not None:
                rows.append(dict(depth=d, verdict="UNSAT", cpu_seconds=0, follows_depth=refuted))
                continue
            begin = start_case if not rows else process_time()
            tracker.extend(d)
            built = process_time() - begin
            value, calls = tracker.solve(begin + cap)
            verdict = {True: "SAT", False: "UNSAT", None: "CAP"}[value]
            replayed = 0
            if value:
                paths, reset, bank = tracker.witness()
                replayed = physical([cipher[b][:len(path)] for b, path in enumerate(paths)],
                                    paths, reset, bank, pulls(rule), N, K)
            elif value is False:
                refuted = d
            rows.append(dict(depth=d, verdict=verdict, cpu_seconds=round(process_time() - begin, 6),
                             build_cpu_seconds=round(built, 6), clauses=tracker.clauses,
                             return_clauses=tracker.cut_clauses, variables=tracker.ids.top,
                             calls=calls, synthetic_replayed=replayed))
    finally:
        tracker.close()
    return dict(cipher_sha256=digest(cipher), doubles=double_count(cipher),
                constructor_seconds=round(constructor, 6), total_cpu_seconds=round(process_time() -
                start_case, 6), depths=rows)


def percentile75(values):
    ordered = sorted(values)
    return ordered[(3 * len(ordered) - 1) // 4]


def sizing(probe):
    weights = [max(1., min(10., percentile75([row["depths"][i]["cpu_seconds"] for row in probe])))
               for i in range(len(DEPTHS))]
    caps = [int(270 * weight / sum(weights)) / 10 for weight in weights]
    final = [row["depths"][-1] for row in probe]
    cheap = (sum(row["verdict"] != "CAP" for row in final) >= 5 and
             max(row["cpu_seconds"] for row in final) < .25 and
             any(r["group"] == "true" and row["verdict"] == "SAT"
                 for r, row in zip(probe, final, strict=True)))
    return (*DEPTHS, 1027) if cheap else DEPTHS, [*caps, .8] if cheap else caps


def summarize(rows, rules, depths):
    report = {}
    for d in depths:
        depth = {}
        for rule in rules:
            arms = {f"{g}/{l}": dict(Counter(row["verdict"]
                     for case in rows if (case["rule"], case["language"], case["group"]) == (rule, l, g)
                     for row in case["depths"] if row["depth"] == d))
                    for g, l in product(GROUPS, LANGUAGES)}
            controls = [arms[f"{g}/{l}"] for g, l in product(GROUPS[:2], LANGUAGES)]
            plants = [arms[f"true/{l}"] for l in LANGUAGES]
            passed = (all(cell.get("UNSAT", 0) >= 4 for cell in controls) and
                      all(sum(cell.values()) == 2 and not cell.get("UNSAT", 0) for cell in plants) and
                      any(cell.get("SAT", 0) for cell in plants))
            selected = [row for case in rows if case["rule"] == rule
                        for row in case["depths"] if row["depth"] == d]
            depth[str(rule)] = dict(cells=arms, powered=passed,
                                    cpu_seconds=round(sum(r["cpu_seconds"] for r in selected), 6),
                                    inherited_unsat=sum("follows_depth" in r for r in selected))
        report[str(d)] = depth
    return report


def stage2():
    stage("STAGE2")
    began = cpu()
    revision = pushed("FREEZE.json")
    frozen = rt.read(OUT / "FREEZE.json")
    for pin in frozen["pins"] + frozen["historical"]:
        rt.verify(pin)
    rules = frozen["rules"]
    formula = rules[0]
    probe = [dict(rule=formula, language=l, group=g, **measure(packet("probe", formula, l, g, 0),
                        formula, DEPTHS, frozen["cost_probe"]["caps"]))
             for l, g in product(LANGUAGES, GROUPS)]
    depths, caps = sizing(probe)
    record("COST_PROBE", status="COMPLETE", freeze_revision=revision, eye_reads=0, cases=probe,
           matched=[matched("probe", l, 0)[-1] for l in LANGUAGES], main_caps=caps,
           main_depths=depths, main_rules=rules, cpu_seconds=cpu() - began)
    cases, exceeded = [], False
    progress = WORK / "st1867_pilot_progress.jsonl"
    with progress.open("x") as stream:
        for rule, language, group in product(rules, LANGUAGES, GROUPS):
            for index in range(2 if group == "true" else 5):
                if cpu() - began + sum(caps) >= PILOT_CAP or clock() + 2 * sum(caps) > 12300:
                    exceeded = True
                    break
                row = dict(rule=rule, language=language, group=group, index=index,
                           **measure(packet("main", rule, language, group, index), rule, depths, caps))
                assert group != "true" or all(r["verdict"] != "UNSAT" for r in row["depths"]), row
                stream.write(json.dumps(row, separators=(",", ":")) + "\n")
                stream.flush()
                cases.append(row)
            if exceeded:
                break
            if group == "true" and language == "fi":
                print(rule, summarize(cases, [rule], depths), flush=True)
    report = summarize(cases, rules, depths)
    powered = {d: [r for r in rules if table[r]["powered"]] for d, table in report.items()}
    matched_rows = [matched("main", l, i)[-1] for l, i in product(LANGUAGES, range(5))]
    record("STAGE2", status="RESOURCE_LIMIT" if exceeded else "COMPLETE", freeze_revision=revision,
           packets=cases, matched=matched_rows, eye_reads=0, total_cpu_seconds=cpu() - began,
           power_table=report, powered_by_depth=powered,
           power_pass=any(len(r) >= 2 for r in powered.values()), depth_caps=caps)


if __name__ == "__main__":
    entry = {"stage1": stage1, "freeze": freeze, "stage2": stage2}
    entry[sys.argv[1]]()
