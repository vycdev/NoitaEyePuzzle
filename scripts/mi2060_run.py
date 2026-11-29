"""Run and seal the step-2060 synthetic move-inference experiment."""

import argparse
from datetime import datetime
from hashlib import sha256
from math import comb, factorial
from pathlib import Path
from random import Random
import subprocess
import sys
import time

from ft1578_runtime import ROOT, awake, environment, pin, read, utc, verify, write

OUT = ROOT / "results/moveinfer_2060_20261129"
WORK = OUT / "generated"
BUILD = WORK / "build"
HOLECOST = ROOT / "results/holecost_2054_20261129"
environment(WORK / "tmp")

from dh2050_run import (
    GEOMETRY, MODEL_PATHS, OLD, OUT as DECKHOLES, TAGS, Sheets, dependencies,
    partial_deck, remember_fragments, unpack, wire, word_legal,
)
from dr2012_model import (
    CELLS, N, SPACE, draw, legal, make_key, replay, shuffle_control, support,
    trace, w4_control,
)
from mi2060_infer import CONFLICTS, FULL_SCORE_CELLS, LOOKAHEAD, SOLVER, inverse
from mi2060_worker import INFERRER_CPU, MAX_CANDIDATES
from sz1996_practice import digest

environment(WORK / "tmp")
READER = BUILD / "dh2054-diagnostic"
SEED = "2026-11-29/noita-practice/step-2060/mi2060-v1/4df812cd"
DEV = {"en-dev12": 12, "fi-dev14": 14}
SCREEN_COUNT, SCREEN_CPU = 64, 1.75
REFINE_COUNT, REFINE_CPU = 12, 12
DEEP_COUNT = 3
PILOT_CPU, BASELINE_CPU = 600, 300
CLOSEOUT = 180


def anchor():
    start = read(OUT / "START.json")
    stagger = (datetime.fromisoformat(start["anchor_utc"]) -
               datetime.fromisoformat(start["start_utc"])).total_seconds()
    return start["anchor_awake"] - stagger


def deadline():
    return anchor() + 12600 - CLOSEOUT


def check():
    if awake() >= deadline():
        raise TimeoutError("Reached the measured awake deadline reserved for closeout")


def checkpoint(name, **data):
    row = dict(utc=utc(), awake_s=round(awake() - anchor(), 3), **data)
    write(OUT / f"{name}.json", row)
    print(name, row.get("status", ""), row["awake_s"], flush=True)
    return row


def derive(label):
    return int.from_bytes(sha256(f"{SEED}/{label}".encode()).digest()[:8], "big")


def basename(stage, name):
    folder = WORK / stage / name
    folder.mkdir(parents=True, exist_ok=True)
    return folder


def exact_witness(case, entry, deck, space, supplied=None):
    key = entry["key"]
    assert legal(key) and entry["width"] == support(key) and key["sites"][SPACE] == space
    assert all(a < 0 or a == b for a, b in zip(deck, key["physical"], strict=True))
    if supplied is not None:
        assert supplied == key["row"]
    plaintext = trace(key, case["glyphs"])
    replay(key, plaintext, case["glyphs"])
    return plaintext


def archive_en2():
    archive = read(HOLECOST / "STAGE1_SEAL.json")["cases"]["en2-h16"]
    case = old_plant("stage1", "en2")[0]
    recorded = read(HOLECOST / "STAGE1.json")["rows"]["en2-h16"]
    selected = read(ROOT / verify(recorded["selected"])["path"])
    for fixed_file in ("input", "output", "log"):
        verify(archive[fixed_file])
    new = WORK / "reproduce.out"
    stats, entries = unpack(new.read_text(), 1)
    assert entries and not stats["awake_cap"]
    deck = [int(x) for x in (WORK / "reproduce.in").read_text().splitlines()[1].split()]
    plaintext = exact_witness(case, entries[-1], deck, case["key"]["sites"][SPACE], case["key"]["row"])
    assert plaintext == case["plain"] == selected["plaintext"]
    assert entries[-1]["key"] == selected["key"]
    pinned = []
    for name, receipt, field in (
        ("dh2050-v1", DECKHOLES / "FREEZE.json", "builds"),
        ("dh2054-v1", HOLECOST / "FREEZE_REPAIR.json", "builds"),
        ("dh2054-diagnostic", HOLECOST / "STAGE1_START.json", "diagnostic_build"),
    ):
        archive_builds = read(receipt)[field]
        archived = next(p for p in archive_builds if p["path"].endswith("/" + name)) if isinstance(
            archive_builds, list) else archive_builds
        pinned.append(verify(archived, BUILD / name))
    return dict(original_cpu_s=recorded["cpu_s"], repeat_cpu_s=stats["cpu_s"], correct=CELLS,
                replayed_bodies=9, selected_key_equal=True, builds=pinned, output=pin(new),
                input=pin(WORK / "reproduce.in"), log=pin(WORK / "reproduce.log"))


def stage0():
    check()
    from mi2060_toy import run
    toy_path = WORK / "toys.json"
    if not toy_path.is_file():
        write(toy_path, run())
    toys = read(toy_path)
    assert len(toys) == 11
    checkpoint("STAGE0", status="PASS", binder=archive_en2(), toys=toys,
               ledger=pin(OUT / "LEDGER.json"),
               totals={k: sum(row[k] for row in toys) for k in
                       ("moves", "physical_fills", "first_space_consistent", "full_consistent", "cuts")})


def reproduce():
    check()
    from dh2050_build import build
    from dh2054_build import build_successor, compile_reader, diagnostic
    checkpoint("STAGE0_START", status="RUNNING", ledger=pin(OUT / "LEDGER.json"))
    build(BUILD)
    build_successor(BUILD)
    compile_reader(BUILD, "dh2054-diagnostic", diagnostic((BUILD / "dh2050_v1.cpp").read_text()))
    recorded = read(HOLECOST / "STAGE1_SEAL.json")["cases"]["en2-h16"]
    incoming = WORK / "reproduce.in"
    lines = (ROOT / verify(recorded["input"])["path"]).read_text().splitlines()
    fields = lines[0].split()
    fields[-1] = str(deadline())
    lines[0] = " ".join(fields)
    incoming.write_text("\n".join(lines) + "\n")
    with incoming.open() as source, (WORK / "reproduce.out").open("w") as output, \
            (WORK / "reproduce.log").open("w") as log:
        subprocess.run([str(READER), *map(str, MODEL_PATHS)], stdin=source, stdout=output,
                       stderr=log, check=True, timeout=max(1, deadline() - awake()))
    stage0()


def old_plant(phase, tag):
    name = f"{tag}-h16"
    if phase == "stage1":
        rows = read(DECKHOLES / "STAGE1.json")["rows"]
        seal = read(DECKHOLES / "STAGE1_PLANTS_SEAL.json")["cases"][name]
        answer = rows[name]["answer"]
        mask = read(HOLECOST / "STAGE1_SEAL.json")["cases"][name]
    else:
        rows = read(HOLECOST / "STAGE2.json")["rows"]
        seal = read(HOLECOST / "STAGE2_PLANTS_SEAL.json")["cases"][name]
        answer = rows[name]["answer"]
        mask = seal
    verify(answer)
    case = read(ROOT / answer["path"])
    assert digest(case) == seal["answer_sha256"]
    verify(mask["input"])
    deck = list(map(int, (ROOT / mask["input"]["path"]).read_text().splitlines()[1].split()))
    assert [i for i, g in enumerate(deck) if g < 0] == sorted(mask["holes"])
    assert all(a < 0 or a == b for a, b in zip(deck, case["key"]["physical"], strict=True))
    return case, deck


def make_plan(stage, sizes):
    return {tag: dict(size=size, draw=f"{SEED}/{stage}/{tag}",
                      **{role: derive(f"{stage}/{tag}/{role}") for role in
                         ("holes", "wrong", "W4", "shuffle", "plant")})
            for tag, size in sizes.items()}


def create_sheets(plans, extra=()):
    arch = read(DECKHOLES / "FREEZE.json")
    factory = Sheets(read(ROOT / GEOMETRY)["geometry"]["frame"], ())
    exclusions = [read(OLD / "STAGE3.json")["rows"][tag]["source"] for tag in TAGS]
    for source in (DECKHOLES / "STAGE1.json", HOLECOST / "ABORTED_P2.json", HOLECOST / "STAGE2.json"):
        exclusions += read(source)["attempted_source_windows"]
    remember_fragments(factory, arch, exclusions + list(extra))
    plants, attempts = {}, []
    for tag, plan in plans.items():
        book = arch["books"][tag[:2]]
        verify(book["local"])
        for i in range(128):
            check()
            case = draw(factory, book["spec"], ROOT / book["local"]["path"],
                        f'{plan["draw"]}/word-legal/{i}', plan["size"], check)
            attempts.append(case["source"])
            if word_legal(case["plain"]):
                break
        else:
            raise RuntimeError(f"Step 2012 generator exhausted its frozen word-legal attempts for {tag}")
        key = case["key"]
        reset = [key["physical"][i * key["advance"] % N] for i in range(N)]
        case["key"] = make_key(reset, 1, key["sites"], key["row"])
        replay(case["key"], case["plain"], case["glyphs"])
        plants[tag] = case
    return plants, attempts


def job(stage, name, case, deck, space, seed, budget, role="plant", supplied=None, swaps=()):
    path = basename(stage, name)
    packet = path / "packet.json"
    write(packet, dict(deck=deck, glyphs=case["glyphs"], space=space, seed=seed,
                       max_width=read(OUT / "GATE_B.json")["max_width"] if supplied is None else 14))
    return dict(name=name, case=case, deck=deck, space=space, seed=seed,
                budget=budget, role=role, supplied=supplied, swaps=list(swaps), path=path,
                packet=packet, attempts=[], files=[packet], binder_cpu_s=0.0, inference_cpu_s=0.0)


def binder(j, rank, row, space, budget):
    check()
    path = j["path"] / f'bind-{len(j["attempts"]) + 1:03d}-r{rank:03d}'
    packet, out, log = (path.with_suffix(x) for x in (".in", ".out", ".log"))
    packet.write_text(wire(j["case"]["glyphs"], j["deck"], 1, budget, j["seed"], deadline(), 2) +
                      " ".join(map(str, [space, *row])) + "\n")
    yield [str(READER), *map(str, MODEL_PATHS)], packet, out, log
    stats, entries = unpack(out.read_text(), 1)
    j["files"].extend((packet, out, log))
    assert not stats["awake_cap"] and stats["cpu_s"] < budget + 0.1
    j["binder_cpu_s"] += stats["cpu_s"]
    row = dict(rank=rank, cpu_s=stats["cpu_s"], budget=budget, depth=stats["exact_replay_depth"],
               max_holes_bound=stats["max_holes_bound"], witnesses=len(entries),
               capped=stats["cpu_s"] >= budget, output=out, space=space, move=row)
    j["attempts"].append(row)
    return row


def compute(j):
    if j["supplied"] is not None:
        yield from binder(j, 0, j["supplied"], j["space"], j["budget"])
        return
    target, log = j["path"] / "ranked.json", j["path"] / "infer.log"
    process_request = [sys.executable, "-B", str(ROOT / "scripts/mi2060_worker.py"),
                       str(j["packet"]), str(target)]
    yield process_request, None, None, log
    j["files"].extend((target, log))
    data = read(target)
    candidates = list(enumerate(data["candidates"], start=1))
    j["inference_cpu_s"] = data["cpu_s"]
    print(j["name"], "ranked", len(candidates), "moves in", round(data["cpu_s"], 3), "CPU s", flush=True)

    def remaining():
        return j["budget"] - 1.0 - j["inference_cpu_s"] - j["binder_cpu_s"]

    def run_some(ranked, cap):
        tried = []
        for rank, candidate in ranked:
            limit = min(cap, remaining())
            if limit < 0.25:
                break
            trial = yield from binder(j, rank, candidate["row"], candidate["space"], limit)
            tried.append((rank, candidate, trial))
        return tried

    primary = yield from run_some(candidates[:SCREEN_COUNT], SCREEN_CPU)
    # A completed key or a deep exact prefix justifies a longer attempt.
    primary.sort(key=lambda x: (x[2]["witnesses"] > 0, x[2]["depth"], -x[0]), reverse=True)
    refine = yield from run_some([(r, c) for r, c, t in primary if t["capped"] or t["witnesses"]][:REFINE_COUNT],
                                 REFINE_CPU)
    if any(t["witnesses"] and not t["capped"] for _, _, t in refine):
        return
    refine.sort(key=lambda x: (x[2]["witnesses"] > 0, x[2]["depth"], -x[0]), reverse=True)
    deep = [(r, c) for r, c, t in refine if t["capped"] or t["witnesses"]][:DEEP_COUNT]
    for i, ranked in enumerate(deep):
        result = yield from run_some([ranked], remaining() / (len(deep) - i))
        if result and result[0][2]["witnesses"] and not result[0][2]["capped"]:
            return


def drive(jobs):
    waiting = iter(jobs)
    active = {}

    def launch(generator, current):
        for _ in range(len(jobs) + 1):
            check()
            request = next(generator, None)
            if request is None:
                current["finished"] = True
                print(current["name"], "finished", round(current["binder_cpu_s"], 3),
                      "binder CPU s", flush=True)
                current = next(waiting, None)
                if current is None:
                    return
                generator = compute(current)
                continue
            args, incoming, output, log = request
            with (incoming or Path("/dev/null")).open() as source, \
                    (output or Path("/dev/null")).open("w") as dest, log.open("w") as err:
                process = subprocess.Popen(args, stdin=source, stdout=dest, stderr=err, cwd=WORK)
            active[process] = (generator, current, log)
            return

    try:
        for _ in range(2):
            current = next(waiting, None)
            if current is not None:
                launch(compute(current), current)
        while active:
            check()
            time.sleep(0.2)
            for process, (generator, current, log) in list(active.items()):
                status = process.poll()
                if status is None:
                    continue
                del active[process]
                if status != 0:
                    raise RuntimeError(f'{current["name"]} exited {status}: {log.read_text()[-1000:]}')
                launch(generator, current)
    finally:
        for process in active:
            process.terminate()
            try:
                process.wait(timeout=2)
            except subprocess.TimeoutExpired:
                process.kill()
                process.wait()


def sealed(stage, jobs):
    assert all(j.get("finished") for j in jobs)
    return checkpoint(f"{stage}_SEAL", status="SEALED_BEFORE_GRADING",
                      cases={j["name"]: dict(answer_sha256=digest(j["case"]),
                                             files=[pin(path) for path in j["files"]]) for j in jobs})


def proffered_bank(case, row, space):
    """Check a candidate against the planted text with the reset held fixed."""
    if space != case["key"]["sites"][SPACE]:
        return False
    sites = {SPACE: space}
    reset = case["key"]["physical"]
    for glyphs, text in zip(case["glyphs"], case["plain"], strict=True):
        deck = reset
        for glyph, letter in zip(glyphs, text, strict=True):
            if letter in sites:
                if deck[sites[letter]] != glyph:
                    return False
            else:
                sites[letter] = deck.index(glyph)
            deck = deck[1:] + deck[:1]
            if letter == SPACE:
                deck = [deck[p] for p in row]
    used = set(sites.values())
    forbidden = inverse(row)[(space - 1) % N]
    if (len(used) != len(sites) or forbidden in used
            or any((p + 1) % N in used for p in used)):
        return False
    # Cut the cycle at the required space site. Greedily fill each available
    # interval to complete any unnamed, unused reader positions.
    extras = []
    for offset in range(1, N):
        p = (space + offset) % N
        if len(used) == 27:
            break
        if p != forbidden and all(q % N not in used for q in (p - 1, p, p + 1)):
            used.add(p)
            extras.append(p)
    if len(used) != 27:
        return False
    sites.update(zip(sorted(set(range(27)) - sites.keys()), extras, strict=True))
    key = make_key(reset, 1, [sites[i] for i in range(27)], row)
    if not legal(key):
        return False
    replay(key, case["plain"], case["glyphs"])
    return True


def visibility(case, masked, lookahead):
    """Count exact-width first-space alternatives with the planted reset and bank fixed."""
    key, glyphs = case["key"], case["glyphs"]
    push, space = inverse(key["row"]), key["sites"][SPACE]
    seen, post_origins, known_origins = {(space - 1) % N}, set(), set()
    position = inverse(key["physical"])
    clocks = []
    for body, plain in zip(glyphs, case["plain"], strict=True):
        if SPACE not in plain:
            continue
        f = plain.index(SPACE)
        clocks.append(f)
        for u in range(f + 1, min(f + 1 + lookahead, len(body))):
            origin = position[body[u]]
            slot = (origin - f - 1) % N
            seen.add(slot)
            post_origins.add(slot)
            if masked[origin] >= 0:
                known_origins.add(slot)
            if plain[u] == SPACE:
                break
    free_sources = set(range(N)) - seen
    free_targets = set(range(N)) - {push[p] for p in seen}
    forced = len(free_sources - free_targets)
    available = len(free_sources & free_targets)
    visible_moved = sum(p != push[p] for p in seen)
    k = support(key) - visible_moved - forced
    count = comb(available, k) * sum((-1)**i * comb(k, i) * factorial(forced + k - i)
                                     for i in range(k + 1))
    assert count >= 1
    return dict(first_space_clocks=clocks, distinct_clocks=len(set(clocks)), sources=len(post_origins),
                sources_with_supplied_glyph=len(known_origins),
                visible_moved=visible_moved, forced_unused_sources=forced, same_size_completions=count)


def grade(j, seal):
    case, attempts, cup = j["case"], j["attempts"], j["path"]
    assert seal["answer_sha256"] == digest(case)
    output_pins = {p["path"]: p for p in seal["files"]}
    entries = []
    for p in j["files"]:
        verify(output_pins[str(p.relative_to(ROOT))])
    for attempt in attempts:
        _, found = unpack(attempt["output"].read_text(), 1)
        for entry in found:
            plain = exact_witness(case, entry, j["deck"], attempt["space"], attempt["move"])
            entries.append((entry["score"], -attempt["rank"], entry, plain))
    record = dict(role=j["role"], legal=bool(entries), exact=False, replayed_bodies=0,
                  inferrer_cpu_s=j["inference_cpu_s"], binder_cpu_s=j["binder_cpu_s"],
                  budget_cpu_s=j["budget"], holes=[p for p, g in enumerate(j["deck"]) if g < 0],
                  wrong_swaps=j["swaps"], attempts=[{k: v for k, v in a.items() if k not in
                                                     ("move", "output")} for a in attempts])
    record["cpu_s"] = record["inferrer_cpu_s"] + record["binder_cpu_s"]
    if entries:
        _, _, chosen, plain = max(entries, key=lambda x: x[:2])
        write(cup / "selected.json", dict(key=chosen["key"], plaintext=plain))
        record.update(replayed_bodies=9, selected=pin(cup / "selected.json"))
        if j["role"] == "plant":
            record["correct"] = sum(a == b for row, other in zip(case["plain"], plain, strict=True)
                                    for a, b in zip(row, other, strict=True))
            record["exact"] = record["correct"] == CELLS
    if j["role"] == "plant":
        record.update(planted_size=support(case["key"]),
                      first_read_evidence=visibility(case, j["deck"], 1),
                      first_word_evidence=visibility(case, j["deck"], LOOKAHEAD))
    if j["supplied"] is None:
        data = read(cup / "ranked.json")
        candidates = data.pop("candidates")
        record.update(candidate_count=len(candidates), inferrer=data)
        if j["role"] == "plant":
            equiv = {(ent["key"]["sites"][SPACE], tuple(ent["key"]["row"]))
                     for _, _, ent, plain in entries if plain == case["plain"]}
            true_rank, equivalent_rank = None, None
            for rank, proposal in enumerate(candidates, start=1):
                row, space = proposal["row"], proposal["space"]
                if row == case["key"]["row"] and space == case["key"]["sites"][SPACE]:
                    true_rank = rank
                if equivalent_rank is None and ((space, tuple(row)) in equiv
                                                or proffered_bank(case, row, space)):
                    equivalent_rank = rank
            record.update(true_rank=true_rank, replay_equivalent_rank=equivalent_rank)
            correct_ranks = {rank for rank in (true_rank, equivalent_rank) if rank is not None}
            attempts_at_rank = [a for a in attempts if a["rank"] in correct_ranks]
            record["diagnosis"] = (
                "exact read" if record["exact"] else
                "absent from list" if not correct_ranks else
                "listed, binder rank not reached" if not attempts_at_rank else
                "bound to legal key without exact read" if any(a["witnesses"] for a in attempts_at_rank) else
                "binder reached rank without a complete binding"
            )
    if j["role"] in ("plant", "wrong"):
        write(cup / "answer.json", case)
        record["answer"] = pin(cup / "answer.json")
    return record


def finish(stage, jobs, source_attempts=()):
    seal = sealed(stage, jobs)
    rows = {j["name"]: grade(j, seal["cases"][j["name"]]) for j in jobs}
    return dict(rows=rows, attempted_source_windows=list(source_attempts),
                inferrer_cpu_s=sum(r["inferrer_cpu_s"] for r in rows.values()),
                binder_cpu_s=sum(r["binder_cpu_s"] for r in rows.values()))


def gate_b():
    assert read(OUT / "STAGE0.json")["status"] == "PASS"
    check()
    plans = make_plan("gate_b", DEV)
    checkpoint("GATE_B_START", status="RUNNING", plans=plans)
    plants, attempts = create_sheets(plans)
    jobs = [job("gate_b", tag, case, partial_deck(case, plans[tag], 16)[0],
                case["key"]["sites"][SPACE], plans[tag]["plant"], BASELINE_CPU,
                supplied=case["key"]["row"]) for tag, case in plants.items()]
    drive(jobs)
    data = finish("GATE_B", jobs, attempts)
    success = all(row["exact"] for row in data["rows"].values())
    checkpoint("GATE_B", status="PASS" if success else "FAIL", max_width=14 if success else 11, **data)


def pilot():
    check()
    baseline = read(OUT / "GATE_B.json")
    checkpoint("STAGE1_START", status="RUNNING", gate_b=baseline["status"],
               budget_cpu_s=PILOT_CPU, required_exact_retained=5,
               excluded_dev=[] if baseline["status"] == "PASS" else list(DEV))
    jobs = []
    for phase, label in (("stage1", "diagnostic"), ("stage2", "p2")):
        for tag in TAGS:
            case, masked = old_plant(phase, tag)
            ident = label + "-" + tag
            jobs.append(job("pilot", ident, case, masked, case["key"]["sites"][SPACE],
                            derive("pilot/" + ident), PILOT_CPU))
    if baseline["status"] == "PASS":
        plans = make_plan("gate_b", DEV)
        for tag, result in baseline["rows"].items():
            case = read(ROOT / verify(result["answer"])["path"])
            masked = partial_deck(case, plans[tag], 16)[0]
            jobs.append(job("pilot", tag, case, masked, case["key"]["sites"][SPACE],
                            derive("pilot/" + tag), PILOT_CPU))
    drive(jobs)
    data = finish("STAGE1", jobs)
    passed = sum(r["exact"] for tag, r in data["rows"].items() if tag not in DEV)
    checkpoint("STAGE1", status="PASS" if passed >= 5 else "FAIL", retained_exact=passed, **data)


def freeze():
    check()
    pilot_data = read(OUT / "STAGE1.json")
    baseline = read(OUT / "GATE_B.json")
    sizes = dict(zip(TAGS, (6, 9, 11, 14 if baseline["status"] == "PASS" else 10), strict=True))
    file_paths = sorted((ROOT / "scripts").glob("mi2060_*.py"))
    file_paths += dependencies() + [ROOT / "scripts/dh2054_build.py",
                                   ROOT / "scripts/dh2050_reader.patch",
                                   ROOT / "scripts/dh2050_replay.hpp",
                                   ROOT / "scripts/dh2050_search.hpp",
                                   ROOT / "scripts/dr2012_v1.cpp"]
    inputs = [ROOT / GEOMETRY, DECKHOLES / "FREEZE.json", DECKHOLES / "STAGE1.json",
              HOLECOST / "STAGE2.json", HOLECOST / "ABORTED_P2.json", OLD / "STAGE3.json",
              OUT / "GATE_B.json", OUT / "STAGE1.json", *MODEL_PATHS]
    books = read(DECKHOLES / "FREEZE.json")["books"]
    for book in books.values():
        verify(book["local"])
    from pysat import __version__
    checkpoint("FREEZE", status="FROZEN_P5_PENDING" if pilot_data["status"] == "PASS" else
               "FROZEN_P5_CLOSED", sources=[pin(p) for p in sorted(set(file_paths))],
               builds=[pin(READER)], inputs=[pin(p) for p in inputs], books=books,
               seed_root=SEED, plans=make_plan("p5", sizes), pysat=__version__,
               width_search=[2, baseline["max_width"]], zero_known_letters=True,
               first_word_lookahead=LOOKAHEAD, agenda="interleaved exact support sizes",
               sat_solver=SOLVER, sat_conflicts_per_call=CONFLICTS,
               suffix_score_cells=FULL_SCORE_CELLS, inferrer_cpu_s=INFERRER_CPU,
               max_candidates=MAX_CANDIDATES,
               probe_settings=[dict(count=SCREEN_COUNT, cpu_s=SCREEN_CPU),
                               dict(count=REFINE_COUNT, cpu_s=REFINE_CPU), dict(count=DEEP_COUNT)],
               rank="Distinct prefix nodes, shallowest body depth, total body depth, SHA-256 tie",
               selection="Maximum reported language score among legal binder witnesses; lowest move rank breaks ties",
               gate={"exact_reads_required": 3, "controls_must_be_keyless": True, "budget_cpu_s": PILOT_CPU,
                     "holes": 16, "site_supplied": True},
               control_sources="W4 first viable parent in tag order, shuffle FI1, wrong-card EN2 and FI2",
               stage3={"unknown_site_h": 16, "unknown_site_cpu_s": 1200,
                       "known_site_h": [24, 32], "known_site_cpu_s": 600},
               awake_limit_s=12600, workers=2)


def verified_freeze():
    file = OUT / "FREEZE.json"
    assert file.read_bytes() == subprocess.check_output(
        ["git", "show", f"origin/main:{file.relative_to(ROOT)}"], cwd=ROOT)
    data = read(file)
    assert data["status"] == "FROZEN_P5_PENDING"
    for item in data["sources"] + data["inputs"] + data["builds"]:
        verify(item)
    return data


def p5():
    check()
    frozen = verified_freeze()
    plans = frozen["plans"]
    checkpoint("STAGE2_START", status="RUNNING", gate="P5", freeze=pin(OUT / "FREEZE.json"))
    plants, attempts = create_sheets(plans, read(OUT / "GATE_B.json")["attempted_source_windows"])

    def make(tag, case, role="plant"):
        masked, _, swaps = partial_deck(case, plans[tag], 16, wrong=role == "wrong")
        space = plants[tag]["key"]["sites"][SPACE]
        return job("p5", tag if role == "plant" else role + "-" + tag, case, masked, space,
                   plans[tag][role], PILOT_CPU, role, swaps=swaps)

    jobs = [make(tag, case) for tag, case in plants.items()]
    for tag, case in plants.items():
        try:
            control = w4_control(case, plans[tag]["W4"], check)
        except RuntimeError as exc:
            if str(exc) != "W4 exact-count control generator ran out of its fixed completion attempts":
                raise
        else:
            jobs.append(make(tag, control, "W4"))
            break
    else:
        raise RuntimeError("All fixed W4 control parents reached their generation cap")
    jobs.append(make("fi1", shuffle_control(plants["fi1"], plans["fi1"]["shuffle"]), "shuffle"))
    jobs.extend(make(tag, plants[tag], "wrong") for tag in ("en2", "fi2"))
    assert len(jobs) == 8
    drive(jobs)
    data = finish("STAGE2", jobs, attempts)
    exact = sum(data["rows"][tag]["exact"] for tag in TAGS)
    legal_controls = sum(row["legal"] for tag, row in data["rows"].items() if tag not in TAGS)
    checkpoint("STAGE2", status="PASS" if exact >= 3 and not legal_controls else "FAIL",
               exact=exact, legal_controls=legal_controls, **data)


def stage3():
    check()
    frozen = verified_freeze()
    scored = read(OUT / "STAGE2.json")
    assert scored["status"] == "PASS"
    checkpoint("STAGE3_START", status="RUNNING", gate="REPORT_ONLY")
    plans = frozen["plans"]
    plants = {tag: read(ROOT / verify(scored["rows"][tag]["answer"])["path"]) for tag in TAGS}
    rung_rows = {}
    for h, site_given, budget in ((16, False, 1200), (24, True, 600), (32, True, 600)):
        check()
        name = f"h{h}" if site_given else "h16-hidden-site"
        jobs = [job("stage3", name + "-" + tag, case, partial_deck(case, plans[tag], h)[0],
                    case["key"]["sites"][SPACE] if site_given else None,
                    derive(f"stage3/{name}/{tag}"), budget) for tag, case in plants.items()]
        drive(jobs)
        rung_rows[name] = finish("STAGE3_" + name.upper(), jobs)
        checkpoint("STAGE3_" + name.upper(), status="COMPLETE", **rung_rows[name])
    counts = {name: sum(row["exact"] for row in data["rows"].values())
              for name, data in rung_rows.items()}
    checkpoint("STAGE3", status="COMPLETE", exact_by_rung=counts,
               largest_h=max(h for h in (16, 24, 32) if h == 16 or counts[f"h{h}"] >= 3))


def stage2b():
    check()
    from mi2060_toy import physical_required
    pilot_data = read(OUT / "STAGE1.json")
    fresh = read(OUT / "STAGE2.json")
    scored = pilot_data if pilot_data["status"] == "FAIL" else fresh
    assert scored["status"] == "FAIL"
    unread = {}
    for tag, row in scored["rows"].items():
        if row["role"] != "plant" or row["exact"]:
            continue
        first, word = row["first_read_evidence"], row["first_word_evidence"]
        answer = read(ROOT / verify(row["answer"])["path"])
        phase = "pilot" if scored is pilot_data else "p5"
        ranked = read(WORK / phase / tag / "ranked.json")["candidates"]
        same_size = [c for c in ranked if c["size"] == row["planted_size"]]
        key = answer["key"]
        true_pull = key["row"]
        bank = set(key["sites"])
        s = key["sites"][SPACE]
        equivalent = min((rank for rank, candidate in enumerate(ranked, start=1)
                          if proffered_bank(answer, candidate["row"], candidate["space"])),
                         default=None)
        old_equivalent = row["replay_equivalent_rank"]
        ranks = [rank for rank in (row["true_rank"], old_equivalent, equivalent) if rank is not None]
        best_equivalent = min((rank for rank in (old_equivalent, equivalent) if rank is not None),
                              default=None)
        relevant = [a for a in row["attempts"] if a["rank"] in ranks]
        diagnosis = ("absent from list" if not ranks else
                     "listed, binder rank not reached" if not relevant else
                     "bound to legal key without exact read" if any(a["witnesses"] for a in relevant) else
                     "binder reached rank without a complete binding")
        same_size_given_deck_and_bank = 0
        for candidate in same_size:
            move = inverse(candidate["row"])
            if (candidate["space"] == s and move[(s - 1) % N] not in bank
                    and physical_required(key["physical"], answer["glyphs"], s,
                                          move, LOOKAHEAD) <= bank):
                same_size_given_deck_and_bank += 1
        true_edges = {(d, src) for d, src in enumerate(true_pull) if d != src}
        matches = [sum(c["row"][d] == src for d, src in true_edges) for c in same_size]
        unread[tag] = {k: row[k] for k in ("diagnosis", "true_rank", "replay_equivalent_rank",
                                            "planted_size", "candidate_count", "legal")}
        unread[tag].update(diagnosis=diagnosis, replay_equivalent_rank=best_equivalent,
                           initial_replay_equivalent_rank=old_equivalent,
                           first_read=first, first_word=word, same_size_sampled=len(same_size),
                           same_size_sampled_compatible_under_planted_deck_and_bank=same_size_given_deck_and_bank,
                           most_true_moved_edges_in_same_size_candidate=max(matches, default=0),
                           best_strict_binder_depth=max((a["depth"] for a in row["attempts"]), default=0),
                           missing_evidence=(
            "Reader membership after the first space does not distinguish unobserved move edges"
            if word["same_size_completions"] > 1 else
            "The hole assignments and reader sites are still unlabelled; the first-word observations "
            "only fix the planted move's completion when the observed destinations are supplied"))
    checkpoint("STAGE2B", status="COMPLETE", failed_stage="pilot" if scored is pilot_data else "P5",
               unread=unread)


def ledger(name="LEDGER"):
    if name == "LEDGER":
        check()
    ledger_path = ROOT / "notes/IDEAS.md"
    existing = ledger_path.read_text()
    additions, folded = [], []
    subprocess.run(["git", "fetch", "origin", "main"], cwd=ROOT, check=True)
    upstream = subprocess.check_output(
        ["git", "ls-tree", "-r", "--name-only", "origin/main", "notes/pending"], cwd=ROOT, text=True
    ).splitlines()
    tracked_pending = {str(p.relative_to(ROOT)) for p in (ROOT / "notes/pending").glob("*_IDEAS_ROWS.md")}
    for relative in sorted(set(upstream) | tracked_pending):
        if not relative.endswith("_IDEAS_ROWS.md"):
            continue
        path = ROOT / relative
        if path.is_file():
            folded.append(pin(path))
            body = path.read_text()
            path.unlink()
        else:
            body = subprocess.check_output(["git", "show", "origin/main:" + relative],
                                           cwd=ROOT, text=True)
            folded.append(dict(path=relative, bytes=len(body.encode()),
                               sha256=sha256(body.encode()).hexdigest()))
        marker = f'<!-- Folded in step 2060 · {relative} · {folded[-1]["sha256"]} -->'
        if marker not in existing:
            additions.append(marker + "\n\n" + body.strip().replace("](../", "]("))
    if additions:
        ledger_path.write_text(existing.rstrip() + "\n\n" + "\n\n".join(additions) + "\n")
    prior = read(OUT / f"{name}.json") or {}
    pins = {r["sha256"]: r for r in prior.get("folded", []) + folded}
    checkpoint(name, status="CHECKED", folded=list(pins.values()),
               origin_head=subprocess.check_output(["git", "rev-parse", "origin/main"], text=True).strip(),
               checked=["notes/IDEAS.md", "data/research-map.json", "research-map.html"],
               repeat=False, nearest=[
                   "1956 withheld move entries with a complete starting deck and labelled reader sites.",
                   "2050 searched blind with hole masks using language and exact replay within the reader.",
                   "2054 tested the first-space prefix for a move already proposed by the reader.",
               ])


def ledger_closeout():
    ledger("LEDGER_CLOSEOUT")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("ledger", "ledger_closeout", "reproduce", "stage0", "gate_b",
                                          "pilot", "freeze", "p5", "stage2b", "stage3"))
    action = parser.parse_args().action
    globals()[action]()
