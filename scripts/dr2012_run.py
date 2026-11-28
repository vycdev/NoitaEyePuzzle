"""Run the synthetic deck-supplied crib-free reader with sealed grading."""

import argparse
from collections import Counter
from hashlib import sha256
from itertools import permutations, product
from pathlib import Path
from random import Random
import shutil
import subprocess
import sys
import time

sys.dont_write_bytecode = True

from ft1578_runtime import ROOT, awake, environment, interruptible, pin, read, utc, verify, write

OUT = ROOT / "results/deckready_2012_20261128"
WORK = OUT / "generated"
environment(WORK / "tmp")

import numpy as np

from dr2012_model import (
    BLANK, CELLS, IDENTITY, LENGTHS, MAX_SIZE, MIN_CORRECT, MIN_SIZE, N, SPACE, corpus,
    draw, encrypt, legal, make_factory, make_key, physical, replay, shuffle_control,
    split, support, trace, w4_control,
)
from eh1991_run import readability
from ls1748_data import encode as tokenize
from nj1775_run import parse_body
from pl1988_model import Sheets
from sz1996_practice import GEOMETRY, digest
from ws1993_cases import separator_key

ARCHIVE = ROOT / "results/cipheronly_2000_20261128"
LANE3 = ROOT.parent / "NoitaEyePuzzle-lane3"
ARCHIVE_FILES = LANE3 / ARCHIVE.relative_to(ROOT) / "generated"
A27_CONFIG = ROOT / "results/eyeharness_1991_20261128/CONFIG.json"
OLD = WORK / "co2000"
BOOKS = WORK / "books"
EXE = WORK / "co2012-v1"
BUILD = ["clang++", "-O3", "-std=c++20", "-Wall", "-Wextra", "-Werror"]
ARCHIVED = ("en1", "en2", "fi1", "fi2")
LOOP_SEED = "2026-11-28/noita-eye-practice/step-2012/v1/863b3bdc"
CLOSEOUT_AWAKE = 120
WORKERS = 2


def check():
    if awake() >= deadline():
        raise TimeoutError("3.5-hour awake deadline less the 120-second closeout reserve")


def deadline():
    start = read(OUT / "START.json")
    return start["start_awake"] + start["hard_awake_seconds"] - CLOSEOUT_AWAKE


def checkpoint(name, **row):
    data = dict(utc=utc(), awake_s=round(awake() - read(OUT / "START.json")["start_awake"], 3), **row)
    write(OUT / (name + ".json"), data)
    print(name, data.get("status"), data["awake_s"], flush=True)
    return data


def derived(label):
    return int.from_bytes(sha256(f"{LOOP_SEED}/{label}".encode()).digest()[:8], "big")


def files():
    return read(ARCHIVE / "PROTOCOL.json")


def frame():
    return read(ROOT / GEOMETRY)["geometry"]["frame"]


def archive_case(tag, role="answer"):
    pins = read(ARCHIVE / "STAGE1_SEAL.json")["cases"][tag]
    item = pins[role]
    path = ARCHIVE_FILES / Path(item["path"]).relative_to(ARCHIVE.relative_to(ROOT) / "generated")
    verify(item, path)
    return read(path) if role == "answer" else path


def lm(language):
    return OLD / f"{language}.lm"


def build(src, target):
    subprocess.run([*BUILD, str(ROOT / "scripts" / src), "-o", str(target)],
                   check=True, timeout=60)


def counts(body, order):
    padded = np.concatenate((np.full(order, BLANK, dtype=np.int32),
                             np.frombuffer(body, dtype=np.uint8).astype(np.int32)))
    code = np.zeros(len(body), dtype=np.int32)
    for j in range(order):
        code = code * (BLANK + 1) + padded[j:j + len(body)]
    return np.bincount(code * BLANK + padded[order:],
                       minlength=(BLANK + 1)**order * BLANK).reshape(-1, BLANK)


def rebuild_models():
    protocol = files()
    result = {}
    for language, specs in protocol["training_pins"].items():
        check()
        bodies = []
        for spec in specs.values():
            verify(spec)
            path = ROOT / spec["path"]
            bodies.append(tokenize(parse_body(path.read_text(encoding="utf-8-sig"))[1], BLANK))
        uni = sum(counts(body, 0) for body in bodies)
        p = (uni + 1.0) / (uni.sum() + BLANK)
        for order, weight in enumerate((16., 24., 36.), 1):
            freq = sum(counts(body, order) for body in bodies)
            backs = np.arange(len(freq)) % (BLANK + 1)**(order - 1)
            p = (freq + weight * p[backs]) / (freq.sum(axis=1, keepdims=True) + weight)
        table = np.log2(p).astype("<f4")
        frequency = np.asarray(sorted(range(BLANK), key=lambda a: (-uni[0, a], a)), dtype="<i4")
        model = lm(language).with_suffix(".rebuilt")
        model.write_bytes(table.tobytes() + frequency.tobytes())
        verify(protocol["model_pins"][language]["pin"], model)
        if lm(language).exists():
            verify(protocol["model_pins"][language]["pin"], lm(language))
            model.unlink()
        else:
            model.replace(lm(language))
        result[language] = pin(lm(language))
    return result


def assets():
    check()
    OLD.mkdir(exist_ok=True)
    BOOKS.mkdir(exist_ok=True)
    inputs = []
    for item in files()["input_pins"]:
        inputs.append(verify(item))
    old = OLD / "co2000-v1"
    if not old.exists():
        build("co2000_v1.cpp", old)
    archive_build = verify(files()["executable"], old)
    for spec in files()["plant_specs"].values():
        raw = spec["raw"]
        path = BOOKS / f'pg{spec["id"]}.txt'
        if not path.exists():
            shutil.copyfile(LANE3 / raw["path"], path)
        inputs.append(verify(raw, path))
    data = read(A27_CONFIG)["readability"]
    for label in ("table", "books"):
        specs = [data[label]] if label == "table" else data[label]
        for spec in specs:
            source = LANE3 / spec["path"]
            dest = WORK / source.name
            if not dest.exists():
                shutil.copyfile(source, dest)
            spec.update(verify(spec, dest))
            inputs.append(spec)
    for spec in [data["rule"], *data["sources"]]:
        inputs.append(verify(spec))
    write(WORK / "readability.json", {"readability": data})
    if not EXE.exists():
        build("dr2012_v1.cpp", EXE)
    return dict(archive_build=archive_build, models=rebuild_models(), source_pins=inputs,
                a27_pins=data)


def wire(glyphs, key, budget, seed, known=False):
    rows = [[-1 if known else 0, key["advance"], seed, budget, deadline()], key["physical"]]
    rows.extend([len(row), *row] for row in glyphs)
    if known:
        rows.extend([key["sites"], key["row"]])
    return "\n".join(" ".join(map(str, row)) for row in rows) + "\n"


def native_known(key, glyphs):
    proc = subprocess.run([str(EXE), str(lm("en")), str(lm("fi"))], check=True,
                          input=wire(glyphs, key, 0, 0, known=True),
                          capture_output=True, text=True, timeout=10)
    if proc.stdout == "illegal\n":
        return None
    header, flat = proc.stdout.splitlines()
    kind, covered, _ = header.split()
    assert kind == "decode"
    text = split(list(map(int, flat.split())), glyphs)
    assert int(covered) == sum(a < BLANK for row in text for a in row)
    return text


def known_off16():
    check()
    spec = files()["plant_specs"]["en0"]
    case = draw(Sheets(frame(), ()), spec, BOOKS / f'pg{spec["id"]}.txt',
                f"{LOOP_SEED}/intake-known", 11, check)
    observed = native_known(case["key"], case["glyphs"])
    assert observed == case["plain"]
    replay(case["key"], observed, case["glyphs"])
    assert support(case["key"]) == 11
    control = w4_control(case, derived("intake-w4-generator-check"), check)
    assert control["role"] == "W4"
    write(WORK / "intake_known.json", case)
    write(WORK / "intake_w4.json", control)
    return dict(width=11, replayed_characters=CELLS, replayed_bodies=9,
                source=case["source"], control_matched_counts=True,
                artifacts=[pin(WORK / name) for name in ("intake_known.json", "intake_w4.json")])


def old_search(tag):
    check()
    archive_input = archive_case(tag, "input").read_text().splitlines()
    header = archive_input[0].split()
    assert header[0] == "0"
    header[-1] = str(deadline())
    archive_input[0] = " ".join(header)
    path = OLD / f"{tag}.in"
    path.write_text("\n".join(archive_input) + "\n")
    with path.open() as stdin, (OLD / f"{tag}.out").open("x") as stdout, (OLD / f"{tag}.log").open("x") as stderr:
        subprocess.run([str(OLD / "co2000-v1"), str(lm(tag[:2]))], stdin=stdin,
                       stdout=stdout, stderr=stderr, check=True,
                       timeout=max(1, deadline() - awake() + 1))


def old_output(tag, path):
    lines = path.read_text().splitlines()
    kind, cpu, *counters = lines[1].split()
    label, coverage, score = lines[2].split()
    assert kind == "search" and label == "selected"
    answer = archive_case(tag)
    adv = answer["key"]["advance"]
    key = make_key(list(map(int, lines[3].split())), adv,
                   list(map(int, lines[4].split())), list(map(int, lines[5].split())))
    assert key["physical"] == answer["key"]["physical"] and legal(key)
    text = trace(key, answer["glyphs"])
    seen = sum(a < BLANK for row in text for a in row)
    assert seen == int(coverage)
    result = dict(tag=tag, cpu_s=float(cpu), coverage=seen, model_bits=float(score),
                  capped=counters[-1] == "1", selected_key_sha256=digest(key),
                  recovered_size=support(key), output=pin(path))
    if seen == CELLS:
        replay(key, text, answer["glyphs"])
        result.update(replayed_bodies=9, correct_chars=agreement(text, answer["plain"])[0])
    return result


def old_profile(path):
    previous = 0.
    for line in path.read_text().splitlines():
        label, epoch, _, cpu, _, covered, *_ = line.split()
        assert label == "epoch"
        if int(covered) == CELLS:
            return dict(first_exact_coverage_cpu_upper=float(cpu),
                        first_exact_coverage_cpu_lower=previous,
                        first_exact_coverage_epoch=int(epoch))
        previous = float(cpu)
    return {}


def stage0(replay_tag):
    check()
    meta = assets()
    known = (read(OUT / "INTAKE_KNOWN.json") or
             checkpoint("INTAKE_KNOWN", status="PASS", **known_off16()))
    original = old_output(replay_tag, archive_case(replay_tag, "output"))
    assert original["correct_chars"] >= MIN_CORRECT and original["replayed_bodies"] == 9
    output = OLD / f"{replay_tag}.out"
    if not output.exists():
        old_search(replay_tag)
    rebuilt = old_output(replay_tag, output)
    runs = [rebuilt]
    if rebuilt.get("correct_chars", 0) < MIN_CORRECT:
        # Second archived intake only, with the same old source, models, seed and 600 CPU cap.
        fallback = OLD / "fi1.out"
        if not fallback.exists():
            old_search("fi1")
        rebuilt = old_output("fi1", fallback)
        runs.append(rebuilt)
    assert rebuilt["correct_chars"] >= MIN_CORRECT and rebuilt["replayed_bodies"] == 9
    checkpoint("STAGE0", status="PASS", **meta, archive_witness=original,
               current_build_reruns=runs, known_off_size=known)


def brute_decode(key, glyphs):
    """Try all 27 symbols per cell on a physical deck; match in emitted glyph space."""
    sites, pull = physical(key)
    advance = key["advance"]
    result = []
    for body in glyphs:
        deck = key["physical"][:]
        line = []
        for glyph in body:
            choices = [a for a, site in enumerate(sites) if deck[site] == glyph]
            assert len(choices) <= 1
            a = choices[0] if choices else BLANK
            line.append(a)
            deck = ([deck[(p + advance) % N] for p in pull] if a == SPACE
                    else [deck[(p + advance) % N] for p in IDENTITY])
        result.append(line)
    return result


def toy_expected_legal(key):
    q = key["physical"]
    row = key["row"]
    sites = key["sites"]
    if set(q) != set(IDENTITY) or set(row) != set(IDENTITY) or len(set(sites)) != BLANK:
        return False
    if sum(a != b for a, b in enumerate(row)) not in range(2, 36):
        return False
    for first, second in product(range(BLANK), repeat=2):
        # Test every possible consecutive plaintext pair for duplicates on any deck.
        if (sites[second] + 1) % N == sites[first]:
            return False
        predecessor = row[sites[second]] if first == SPACE else sites[second]
        if (predecessor + 1) % N == sites[first]:
            return False
    return True


def toys():
    check()
    rows = []
    for i, size in enumerate((2, 3, 11, 15, 16, 17, 21, 35)):
        rng = Random(derived(f"toy/{i}"))
        for _ in range(1000):
            reset, moves, sites = separator_key(rng.getrandbits(64), rng.getrandbits(64), size)
            key = make_key(reset, rng.randrange(1, N), sites, moves[SPACE])
            if toy_expected_legal(key):
                break
        else:
            raise AssertionError("Known-key toy draw")
        plain = [[rng.randrange(SPACE), SPACE, rng.randrange(SPACE), SPACE, rng.randrange(SPACE)]
                 for _ in range(9)]
        glyphs = encrypt(key, plain)
        assert native_known(key, glyphs) == plain
        replay(key, plain, glyphs)
        active = [p for p in IDENTITY if key["row"][p] != p]
        fixed = [p for p in IDENTITY if key["row"][p] == p]
        uncertain = rng.sample(active, min(2, len(active))) + rng.sample(fixed, 2)
        binding = [key["row"][p] for p in uncertain]
        counts = Counter()
        for assignment in permutations(binding):
            row = key["row"][:]
            for p, target in zip(uncertain, assignment, strict=True):
                row[p] = target
            for defect in (False, True):
                trial = dict(key, row=row)
                if defect:
                    bank = key["sites"][:]
                    bank[0] = (bank[1] + 1) % N
                    trial["sites"] = bank
                expected = toy_expected_legal(trial)
                assert legal(trial) == expected
                decoded = native_known(trial, glyphs)
                assert (decoded is not None) == expected
                counts["candidates"] += 1
                if expected:
                    assert decoded == brute_decode(trial, glyphs)
                    counts["legal"] += 1
                    if all(a < BLANK for line in decoded for a in line):
                        assert encrypt(trial, decoded) == glyphs
                        counts["exact"] += 1
        assert counts["exact"] >= 1 and counts["legal"] < counts["candidates"]
        rows.append(dict(size=size, varied_slots=uncertain, **counts))
    return rows


def freeze():
    check()
    assert read(OUT / "STAGE0.json")["status"] == "PASS"
    checkpoint("STAGE1_START", status="RUNNING")
    build("dr2012_v1.cpp", EXE)
    checked = toys()
    checkpoint("STAGE1", status="PASS", toys=checked,
               candidates=sum(row["candidates"] for row in checked),
               legal=sum(row["legal"] for row in checked), exact=sum(row["exact"] for row in checked))
    archive_seal = read(ARCHIVE / "STAGE1_SEAL.json")["cases"]
    seed_plan = dict(
        root=LOOP_SEED, archive_workers={tag: archive_seal[tag]["seed"] for tag in ARCHIVED},
        derived_workers={label: {tag: derived(f"{label}/worker/{tag}") for tag in tags}
                         for label, tags in (
                             ("stage2", ["dev-en11", "dev-fi21", "fi2-W4", "en2-shuffle"]),
                             ("stage3", [f"{lang}{i}{suffix}"
                                         for lang, i, suffix in product(("en", "fi"), (1, 2),
                                                                          ("", "-W4", "-shuffle"))]))},
        plant_labels={stage: {tag: f"{LOOP_SEED}/{stage}/{tag}" for tag in tags}
                      for stage, tags in (("stage2", ("dev-en11", "dev-fi21")),
                                          ("stage3", ARCHIVED))},
        fresh_size_seeds={tag: derived(f"stage3/size/{tag}") for tag in ARCHIVED},
        control_seeds={stage: {tag: derived(f"{stage}/control/{tag}") for tag in tags}
                       for stage, tags in (("stage2", ("fi2-W4", "en2-shuffle")),
                                           ("stage3", [tag + suffix for tag in ARCHIVED
                                                       for suffix in ("-W4", "-shuffle")]))})
    stage0 = read(OUT / "STAGE0.json")
    checkpoint("FREEZE", status="FROZEN", reader="co2012-v1", step=2012, synthetic_only=True,
               solver_fields=["nine glyph bodies", "physical starting deck", "advance", "budget",
                              "awake deadline", "search seed", "both pinned language models"],
               withheld=["move size", "language identity", "readers", "plaintext", "source book"],
               source_pins=[pin(ROOT / "scripts" / name) for name in
                            ("dr2012_v1.cpp", "dr2012_run.py", "dr2012_model.py", "eh1991_run.py",
                             "ft1578_runtime.py")],
               executable=pin(EXE), inputs=stage0["source_pins"], books=files()["plant_specs"],
               models=stage0["models"], a27=stage0["a27_pins"], build=BUILD, seeds=seed_plan,
               toolchain=dict(python=sys.version.split()[0], numpy=np.__version__,
                              clang=subprocess.check_output(["clang++", "--version"], text=True).splitlines()[0]),
               framing=dict(lengths=LENGTHS, cells=CELLS, header_letters=0,
                            opening_pairs=frame()["opening_pairs"]),
               size_search_rationale="A fixed-16 compatibility rung preserves co2000 search effort, "
                                     "then equal per-size scouts seed size-changing chains by coverage.",
               search=dict(size_range=[MIN_SIZE, MAX_SIZE], compatibility_epochs=12,
                           compatibility_epoch_cpu_s=25, scout_cpu_s_per_size=2,
                           flexible_epoch_cpu_s=20, fresh_restart_cadence=4,
                           two_three_site_enumeration_cpu_cap=18,
                           model_schedule="Both English and Finnish, with fixed epoch schedules",
                           stop="Exact structural witness triggers 12x50000 naming proposals per "
                                "language or until CPU cap. Empty exact prelude bound stops keyless.",
                           selection="Highest n-gram score among emitted legal full witnesses. "
                                     "The n-gram score has no acceptance cutoff."),
               thresholds=dict(plant_correct_min=MIN_CORRECT, plant_exact_all_bodies=True,
                               plant_certification="Independent physical-array and coordinate replay "
                                                   "of both recovered and planted text under legal keys.",
                               stage2=dict(n=6, minimum_reads=4, require_true_size=True,
                                           max_legal_controls=0, cpu_s_per_case=900,
                                           books=["development en0 and fi0", "archived co2000 plants"],
                                           new_sizes={"dev-en11": 11, "dev-fi21": 21}),
                               stage3=dict(n=4, minimum_reads=3, cpu_s_per_case=1200,
                                           require_true_size=False, max_legal_readable_controls=0,
                                           books=["held-out en1 and fi1"],
                                           size_draw="Independent uniform integer 2 through 35, drawn once")),
               controls="Matched deck and advance, zero doubles, same opening tree and exact per-body "
                        "glyph histograms. W4 also shares bank, with count-constrained plaintext completion.",
               stage3_blinding="Evaluator holds answers in controller memory while workers run. Native "
                               "workers receive only wire packets and both model paths. All worker outputs "
                               "are hashed and sealed before answers are written and grading starts.",
               worker_limit=WORKERS, total_awake_s=12600)


def verify_freeze():
    path = OUT / "FREEZE.json"
    proc = subprocess.run(["git", "show", "HEAD:" + str(path.relative_to(ROOT))],
                          check=True, capture_output=True)
    assert path.read_bytes() == proc.stdout, "Freeze must be committed intact before the pilot"
    frozen = read(path)
    for spec in ([frozen["executable"], *frozen["source_pins"], *frozen["inputs"],
                  *frozen["models"].values()]):
        verify(spec)
    return frozen


def agreement(text, truth):
    differences = [[i, j, a, b] for i, (x, y) in enumerate(zip(text, truth, strict=True))
                   for j, (a, b) in enumerate(zip(x, y, strict=True)) if a != b]
    return CELLS - len(differences), differences


def unpack(output, advance):
    data = output.read_text().splitlines()
    header, n, *spaces = data[0].split()
    assert header == "spaces" and int(n) == len(spaces)
    search, coverage, exact = None, None, []
    i = 1
    while i < len(data):
        kind, *fields = data[i].split()
        if kind == "search":
            assert search is None
            cpu, n1, n2, n3, epochs, ne, cap = fields
            search = dict(cpu_s=float(cpu), proposals=int(n1), evaluations=int(n2),
                          accepted=int(n3), epochs=int(epochs), exact_evaluations=int(ne),
                          awake_cap=cap == "1", prelude_spaces=list(map(int, spaces)))
            i += 1
            continue
        if kind == "widths":
            assert search is not None and len(fields) == MAX_SIZE - MIN_SIZE + 1
            search["coverage_by_size"] = dict((size, int(n)) for size, n in
                                               enumerate(fields, MIN_SIZE) if int(n) >= 0)
            i += 1
            continue
        if kind == "exact":
            when, language, size = fields
            kind, *fields = data[i + 1].split()
            assert kind == "witness"
            i += 1
        elif kind != "coverage":
            raise ValueError(f"Unexpected native output: {kind}")
        count, score = fields
        reset, sites, row = [list(map(int, line.split())) for line in data[i + 1:i + 4]]
        candidate = dict(key=make_key(reset, advance, sites, row), coverage=int(count),
                         model_bits=float(score))
        if kind == "witness":
            candidate.update(cpu_s=float(when), language=int(language), size=int(size))
            exact.append(candidate)
        else:
            coverage = candidate
        i += 4
    assert search is not None and (not exact or search["exact_evaluations"] > 0)
    return search, exact, coverage


def run_workers(tasks):
    pending = iter(tasks)
    active = {}
    try:
        for _ in range(WORKERS):
            if not launch_next(pending, active):
                break
        while active:
            if awake() >= deadline() + 2:
                raise TimeoutError("Worker exceeded the measured awake deadline")
            for tag, (proc, err) in list(active.items()):
                result = proc.poll()
                if result is None:
                    continue
                del active[tag]
                if result:
                    raise RuntimeError(f"{tag} exited {result}: {err.read_text()[-1000:]}")
                print(f"{tag} finished", flush=True)
                if awake() < deadline():
                    launch_next(pending, active)
            if active:
                time.sleep(1)
    finally:
        for proc, _ in active.values():
            if proc.poll() is None:
                proc.terminate()
                try:
                    proc.wait(timeout=3)
                except subprocess.TimeoutExpired:
                    proc.kill()
                    proc.wait()


def launch_next(pending, active):
    task = next(pending, None)
    if task is None:
        return False
    tag, wire_path, stdout, err = task
    with wire_path.open() as incoming, stdout.open("x") as outgoing, err.open("x") as progress:
        proc = subprocess.Popen([str(EXE), str(lm("en")), str(lm("fi"))], stdin=incoming,
                                stdout=outgoing, stderr=progress, cwd=wire_path.parent)
    active[tag] = (proc, err)
    return True


def verify_witness(key, case):
    assert legal(key) and all(key[n] == case["key"][n] for n in ("physical", "advance"))
    text = trace(key, case["glyphs"])
    replay(key, text, case["glyphs"])
    return text


def grade(case, output, budget, require_size, checker, selected_path):
    stat, exact, best = unpack(output, case["key"]["advance"])
    stat.update(role=case["role"], power_capped=stat["cpu_s"] >= budget,
                max_coverage=best["coverage"] if best else 0,
                coverage_size=support(best["key"]) if best else None, saved_legal_keys=len(exact))
    if best:
        key = best["key"]
        assert legal(key) and all(key[n] == case["key"][n] for n in ("physical", "advance"))
        assert sum(a < BLANK for row in trace(key, case["glyphs"]) for a in row) == best["coverage"]
    is_plant = case["role"] == "plant"
    if is_plant:
        true_size = support(case["key"])
        replay(case["key"], case["plain"], case["glyphs"])
        stat.update(true_size=true_size, correct_chars=None, read=False)
    else:
        stat["readable_legal_key"] = False
    last_score, last_time = -float("inf"), 0
    for candidate in exact:
        assert candidate["coverage"] == CELLS and candidate["size"] == support(candidate["key"])
        assert last_time <= candidate["cpu_s"] <= budget and last_score < candidate["model_bits"]
        last_score, last_time = candidate["model_bits"], candidate["cpu_s"]
        text = verify_witness(candidate["key"], case)
        stat.setdefault("cpu_to_first_legal", last_time)
        if is_plant:
            correct, differences = agreement(text, case["plain"])
            size_ok = candidate["size"] == true_size
            qualifies = correct >= MIN_CORRECT and (size_ok or not require_size)
            if qualifies:
                stat.setdefault("cpu_to_read", last_time)
            stat.update(read=qualifies, correct_chars=correct, recovered_size=candidate["size"],
                        moved_site_count_agrees=size_ok, certified_differences=differences,
                        recovered_text_sha256=digest(text), selected_cpu_s=last_time,
                        selected_model_bits=last_score, replayed_bodies=9,
                        selected_key_sha256=digest(candidate["key"]))
        else:
            result = readability(checker, dict(kind="practice"), dict(plaintext=text))
            stat["readable_legal_key"] |= result["accepted"]
            stat.setdefault("a27_checks", []).append(result)
    if exact:
        write(selected_path, dict(key=exact[-1]["key"], plaintext=text))
        stat["selected"] = pin(selected_path)
    return stat


def generate(label, frozen):
    seeds = frozen["seeds"]
    dev = label == "stage2"
    prior = {tag: archive_case(tag) for tag in ARCHIVED}
    intake = read(WORK / "intake_known.json")
    spec = files()["plant_specs"]
    factory = make_factory(frame(), prior.values(), spec, BOOKS)
    source = spec["en0"]
    middle = corpus(BOOKS / f'pg{source["id"]}.txt', source["normalized_sha256"])
    factory.known_fragments.update(
        sha256(bytes(middle[o:o + factory.width])).hexdigest() for o in intake["source"]["offsets"]
    )
    if not dev:
        dev_answers = WORK / "stage2" / "evaluator"
        for tag, book in (("dev-en11", "en0"), ("dev-fi21", "fi0")):
            source = read(dev_answers / f"{tag}.json")["source"]
            spec_row = spec[book]
            mid = corpus(BOOKS / f'pg{spec_row["id"]}.txt', spec_row["normalized_sha256"])
            factory.known_fragments.update(sha256(bytes(mid[o:o + factory.width])).hexdigest()
                                           for o in source["offsets"])
    cases = prior if dev else {}
    for tag, plant_label in seeds["plant_labels"][label].items():
        check()
        if dev:
            size = frozen["thresholds"]["stage2"]["new_sizes"][tag]
            book = "en0" if tag == "dev-en11" else "fi0"
        else:
            size = Random(seeds["fresh_size_seeds"][tag]).randint(MIN_SIZE, MAX_SIZE)
            book = tag[:2] + "1"
        source = spec[book]
        cases[tag] = draw(factory, source, BOOKS / f'pg{source["id"]}.txt',
                          plant_label, size, check)
    for tag, rng_seed in seeds["control_seeds"][label].items():
        check()
        parent, kind = tag.split("-")
        if kind == "W4":
            cases[tag] = w4_control(cases[parent], rng_seed, check)
        else:
            cases[tag] = shuffle_control(cases[parent], rng_seed)
        print(f"{tag} matched control generated", flush=True)
    assert len({digest(case["glyphs"]) for case in cases.values()}) == len(cases)
    return cases


def trial(number):
    check()
    frozen = verify_freeze()
    dev = number == 2
    if not dev:
        assert read(OUT / "STAGE2.json")["status"] == "PASS"
    label = f"stage{number}"
    budget = frozen["thresholds"][label]["cpu_s_per_case"]
    folder = WORK / label
    solver = folder / "solver"
    evaluator = folder / "evaluator"
    solver.mkdir(parents=True)
    checkpoint(f"STAGE{number}_START", status="RUNNING", budget_cpu_s=budget,
               freeze_commit=subprocess.check_output(["git", "rev-parse", "HEAD"], text=True).strip())
    cases = generate(label, frozen)
    # Run plants first so the awake cap cannot leave the power check entirely unattempted.
    # Workers never receive case names, roles or answers.
    order = sorted(cases, key=lambda tag: (cases[tag]["role"] != "plant", tag in ARCHIVED, tag))
    task_list, pins = [], {}
    for index, tag in enumerate(order):
        case = cases[tag]
        seed = (frozen["seeds"]["archive_workers"][tag] if dev and tag in ARCHIVED
                else frozen["seeds"]["derived_workers"][label][tag])
        stem = f"case-{index:02d}"
        incoming = solver / f"{stem}.in"
        incoming.write_text(wire(case["glyphs"], case["key"], budget, seed))
        output, progress = solver / f"{stem}.out", solver / f"{stem}.log"
        task_list.append((tag, incoming, output, progress))
        pins[tag] = dict(input=pin(incoming), answer_sha256=digest(case),
                         glyph_sha256=digest(case["glyphs"]), search_seed=seed)
    checkpoint(f"STAGE{number}_PACKETS", status="SEALED_INPUTS", cases=pins)
    run_workers(task_list)
    for tag, _, output, progress in task_list:
        if output.exists():
            pins[tag].update(output=pin(output), progress=pin(progress))
    checkpoint(f"STAGE{number}_SEAL", status="OUTPUTS_SEALED_BEFORE_ANSWERS", cases=pins)
    evaluator.mkdir()
    rows = {}
    for tag, case in cases.items():
        assert digest(case) == pins[tag]["answer_sha256"]
        path = evaluator / f"{tag}.json"
        write(path, case)
        if "output" in pins[tag]:
            actual = verify(pins[tag]["output"])
            stat = grade(case, ROOT / actual["path"], budget, require_size=dev,
                         checker={"readability": frozen["a27"]},
                         selected_path=evaluator / f"{tag}-selected.json")
        else:
            stat = dict(role=case["role"], status="UNRUN")
        stat["answer"] = pin(path)
        if dev and tag in ARCHIVED:
            stat["co2000"] = old_profile(archive_case(tag, "progress"))
        if case["role"] != "plant":
            stat["matching"] = dict(zero_doubles=True, per_body_histogram=True, opening_tree=True,
                                    deck=True, advance=True)
            if case["role"] == "W4":
                stat["matching"].update(same_bank=True, generator_attempts=case["matching"]["attempts"],
                                        completion_nodes=case["matching"]["completion_nodes"])
        else:
            stat["source"] = case.get("source", case.get("draws"))
        rows[tag] = stat
    plants = [x for x in rows.values() if x["role"] == "plant"]
    controls = [x for x in rows.values() if x["role"] != "plant"]
    reads = sum(x.get("read", False) for x in plants)
    legal_controls = sum(bool(x.get("saved_legal_keys")) for x in controls)
    readable_controls = sum(x.get("readable_legal_key", False) for x in controls)
    complete = all("cpu_s" in row and (not row.get("awake_cap") or
                   row.get("power_capped") or not row.get("prelude_spaces")) for row in rows.values())
    passed = reads >= (4 if dev else 3) and (legal_controls if dev else readable_controls) == 0
    checkpoint(f"STAGE{number}", status=("PASS" if passed else "FAIL") if complete else "INCOMPLETE",
               plants=len(plants), reads=reads, controls=len(controls), legal_controls=legal_controls,
               readable_controls=readable_controls, cpu_s=sum(x.get("cpu_s", 0) for x in rows.values()),
               rows=rows)


def main():
    interruptible()
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=["assets", "known", "intake", "freeze", "pilot", "panel"])
    args = parser.parse_args()
    if args.stage == "assets":
        start = read(OUT / "START.json")
        write(OUT / "STAGE0_START.json", dict(status="RUNNING", utc=start["start_utc"], awake_s=0))
        checkpoint("ASSETS", status="PASS", **assets())
    elif args.stage == "known":
        checkpoint("INTAKE_KNOWN", status="PASS", **known_off16())
    elif args.stage == "intake":
        stage0("en2")
    elif args.stage == "freeze":
        freeze()
    else:
        trial(2 if args.stage == "pilot" else 3)


if __name__ == "__main__":
    main()
