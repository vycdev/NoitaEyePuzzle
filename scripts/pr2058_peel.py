"""Run the step 2058 supplied-move peel on practice sheets."""

import argparse
from hashlib import sha256
import os
from pathlib import Path
from random import Random
import subprocess
import sys
import time

from ft1578_runtime import ROOT, awake, environment, free_disk, pin, read, utc, verify, write

OUT = ROOT / "results/peelrepair_2058_20261129"
WORK = OUT / "generated"
BUILD = WORK / "build"
DEV = ROOT / "results/errlocal_2057_20261129"
BOOKS = ROOT / "results/deckerr_2055_20261129"
LM = [BOOKS / "generated" / f"{lang}.lm" for lang in ("en", "fi")]

sys.dont_write_bytecode = True
environment(WORK / "tmp")

from dh2050_build import FLAGS
from dr2012_model import CELLS, LENGTHS, MIN_CORRECT, N, SPACE, make_key, replay, shuffle_control, trace, w4_control
from pl1988_model import Sheets
from pr2058_frames import generate, infer
from sz1996_practice import digest

SEEDS = "step-2058/2026-11-29/pr2058-v1"
VERSION = "pr2058-v1"
TAGS = ("en1", "en2", "fi1", "fi2")
CAP = 600
WORKERS = 2
SWAPS = N * (N - 1) // 2
START = read(OUT / "START.json")


def seed(*parts):
    label = "/".join(map(str, (SEEDS, *parts)))
    return int.from_bytes(sha256(label.encode()).digest()[:8], "little")


def deadline():
    return START["start_awake"] + START["hard_awake_seconds"]


def check(end):
    if awake() >= end:
        raise TimeoutError("Step 2058 reached the stage's awake deadline")


def checkpoint(label, **fields):
    row = dict(utc=utc(), awake_s=round(awake() - START["start_awake"], 3), **fields)
    write(OUT / f"{label}.json", row)
    print(label, row.get("status"), row["awake_s"], flush=True)
    return row


def begin(stage, limit=None):
    end = min(deadline() - 120, awake() + limit) if limit is not None else deadline() - 120
    check(end)
    checkpoint(f"{stage}_START", status="RUNNING", deadline_awake=end, free_bytes=free_disk())
    return end


def inherited_inputs():
    historical = read(DEV / "RETAINED.json")
    manifest = {row["path"]: row for row in historical["files"] + historical["external_pins_retained_in_place"]}
    build_names = ("co2012-v1", "dh2050-v1", "ec2055-probe", "ec2055_probe.cpp",
                   "ew2057-reader", "ew2057_reader.cpp", "ew2057-toy")
    build_paths = [DEV / "generated/build" / name for name in build_names]
    dev_paths = [DEV / "generated/stage1/evaluator" / f"{tag}.json" for tag in TAGS]
    preflight = DEV / "generated/stage0/roundtrip-fi-size12.json"
    fragments = [DEV / f"generated/{stage}/fragments.json" for stage in ("stage0", "stage1")]
    paths = build_paths + LM + dev_paths + [preflight, *fragments]
    checked = [verify(manifest[str(path.relative_to(ROOT))]) for path in paths]
    specs = read(BOOKS / "PROTOCOL.json")["books"]
    old = read(BOOKS / "RETAINED.json")
    pinned = {row["path"]: row for group in old["groups"].values() for row in group}
    comparison = [BOOKS / "generated/stage1/evaluator" / f"{tag}.json" for tag in TAGS]
    checked += [verify(pinned[str(path.relative_to(ROOT))]) for path in comparison]
    checked += [verify(spec["raw"]) for spec in specs.values()]
    old_sources = read(DEV / "PROTOCOL.json")["sources"]
    checked += [verify(row) for row in old_sources if Path(row["path"]).suffix in {".hpp", ".cpp"}]
    return checked, specs, dev_paths, [*dev_paths, *comparison, preflight], fragments


def build(end):
    source = (DEV / "generated/build/ew2057_reader.cpp").read_text()
    edits = {
        '#include <limits>': '#include <limits>\n#include <utility>',
        '#include "ew2057_probe.hpp"': '#include "ew2057_probe.hpp"\n#include "pr2058_peel.hpp"',
        '}  // namespace\n\nint main': '#include "pr2058_entry.hpp"\n}  // namespace\n\nint main',
        'Search(packet, key, seed, start, budget, deadline, true).run_supplied(key, rank_cpu);':
            '''int k = 0, beam = 0, limit = -1;
            std::cin >> k >> beam >> limit;
            if (!std::cin || key.advance != 1 || rank_cpu != 0 || !permutation(key.reset))
                throw std::runtime_error("peel packet");
            peel_packet(packet, key, seed, start, budget, deadline, k, beam, limit);''',
    }
    for old, new in edits.items():
        assert source.count(old) == 1, old
        source = source.replace(old, new)
    BUILD.mkdir(exist_ok=True)
    target = BUILD / "pr2058_peel.cpp"
    target.write_text(source)
    binaries = [BUILD / name for name in ("pr2058-peel", "pr2058-toy")]
    before = os.times()
    for src, binary in zip((target, ROOT / "scripts/pr2058_toy.cpp"), binaries, strict=True):
        check(end)
        subprocess.run([*FLAGS, str(src), "-o", str(binary)], check=True, timeout=min(60, end - awake()))
    after = os.times()
    return list(map(pin, (target, *binaries))), round(after.children_user + after.children_system -
                                                    before.children_user - before.children_system, 6)


def paired(deck, stage, name, errors):
    picks = Random(seed(stage, name, "wrong-positions")).sample(range(N), errors)
    pairs = list(zip(picks[::2], picks[1::2], strict=True))
    altered = deck[:]
    for a, b in pairs:
        altered[a], altered[b] = altered[b], altered[a]
    assert len(differences(deck, altered)) == errors
    return altered, pairs


def scramble(deck, stage, name, errors):
    rng = Random(seed(stage, name, "derangement"))
    positions = rng.sample(range(N), errors)
    shuffled = positions[:]
    while any(a == b for a, b in zip(positions, shuffled, strict=True)):
        rng.shuffle(shuffled)
    altered = deck[:]
    for a, b in zip(positions, shuffled, strict=True):
        altered[a] = deck[b]
    assert len(differences(deck, altered)) == errors
    return altered, list(zip(positions, shuffled, strict=True))


def differences(a, b):
    return [i for i, (left, right) in enumerate(zip(a, b, strict=True)) if left != right]


def wire(glyphs, deck, supplied, random_seed, end, k, beam, limit, truth=None):
    assert list(map(len, glyphs)) == LENGTHS and sorted(deck) == list(range(N))
    rows = [[2, 1, random_seed, CAP, end], deck]
    rows.extend([len(body), *body] for body in glyphs)
    rows.extend([[supplied["sites"][SPACE], 0], supplied["row"], [k, beam, limit]])
    if truth is not None:
        rows.append(truth)
    return "\n".join(" ".join(map(str, row)) for row in rows) + "\n"


def execute(directory, packets, end):
    """Run two single-threaded native workers, reaping only this panel's children."""
    free_disk()
    directory.mkdir(parents=True, exist_ok=True)
    captured = {}
    running = {}
    todo = iter(packets.items())
    try:
        while True:
            for name, (process, paths) in list(running.items()):
                pid, status, usage = os.wait4(process.pid, os.WNOHANG)
                if not pid:
                    continue
                process.returncode = os.waitstatus_to_exitcode(status)
                del running[name]
                captured[name] = dict(returncode=process.returncode, cpu_s=round(usage.ru_utime + usage.ru_stime, 6),
                                      **{tag: pin(path) for tag, path in paths.items()})
                print(f"{name}: {captured[name]['cpu_s']:.4f} CPU s, exit {process.returncode}", flush=True)
            while len(running) < WORKERS:
                item = next(todo, None)
                if item is None:
                    break
                check(end)
                name, packet = item
                paths = {tag: directory / f"{name}.{ext}" for tag, ext in
                         (("input", "in"), ("output", "out"), ("log", "log"))}
                paths["input"].write_text(packet)
                with paths["input"].open("rb") as stdin, paths["output"].open("wb") as stdout, \
                        paths["log"].open("wb") as stderr:
                    process = subprocess.Popen([str(BUILD / "pr2058-peel"), *map(str, LM)],
                                               stdin=stdin, stdout=stdout, stderr=stderr)
                running[name] = (process, paths)
            if not running:
                return captured
            check(end)
            time.sleep(min(0.1, end - awake()))
    finally:
        for process, _ in running.values():
            process.kill()
            process.wait()


def parse_peel(job):
    assert job["returncode"] == 0, (job, (ROOT / job["log"]["path"]).read_text())
    lines = iter((ROOT / verify(job["output"])["path"]).read_text().splitlines())
    marker, stop, start, depth, ranks, replays = next(lines).split()
    assert marker == "peel"
    stats = dict(stop=stop, initial_depth=int(start), final_depth=int(depth), rankings=int(ranks),
                 trial_replays=int(replays), cpu_s=job["cpu_s"], swaps=[])
    for line in lines:
        marker, *fields = line.split()
        if marker == "deck":
            deck = list(map(int, fields))
            break
        assert marker == "swap"
        a, b, after, rank = map(int, fields)
        stats["swaps"].append(dict(positions=[a, b], depth=after, rank=rank))
    else:
        raise ValueError("Missing final deck")
    assert sorted(deck) == list(range(N))
    return stats, deck, lines


def evaluate(task, job):
    stats, deck, lines = parse_peel(job)
    case, original, k, beam, limit = (task[key] for key in ("case", "deck", "k", "beam", "limit"))
    supplied = task["supplied"]
    assert job["answer_sha256"] == digest([case, original, supplied, task["corruption"]])
    glyphs, expected = case["glyphs"], case.get("plain")
    reconstructed = original[:]
    previous = stats["initial_depth"]
    assert len(stats["swaps"]) <= limit
    for row in stats["swaps"]:
        a, b = row["positions"]
        assert 0 <= a < b < N and row["depth"] > previous and 1 <= row["rank"] <= k
        previous = row["depth"]
        reconstructed[a], reconstructed[b] = reconstructed[b], reconstructed[a]
    assert deck == reconstructed and previous == stats["final_depth"]
    assert (stats["final_depth"] == CELLS) == (stats["stop"] == "complete")
    stats.update(accepted_swaps=len(stats["swaps"]), role=task["role"], errors=task["errors"], k=k, beam=beam,
                 accepted_swap_cap=limit, cpu_cap_s=CAP, witnesses=0, exact_text=False, qualifying_read=False,
                 correct_chars=None, legal_key=False, replayed_bodies=0, corruption=task["corruption"])
    if expected is not None:
        stats["wrong_left"] = len(differences(deck, case["key"]["physical"]))
    selected = None
    best_score = -float("inf")
    for line in lines:
        marker, *fields = line.split()
        if marker == "spaces":
            assert fields == ["1", str(supplied["sites"][SPACE])]
        elif marker == "search":
            stats["native_cpu_s"] = float(fields[0])
            stats["awake_cap"] = bool(int(fields[-1]))
        elif marker in {"exact", "coverage"}:
            if marker == "exact":
                witness, cells, score = next(lines).split()
                assert witness == "witness" and int(cells) == CELLS and float(score) > best_score
                best_score = float(score)
                assert float(fields[0]) <= CAP
            reset, sites, row = [list(map(int, next(lines).split())) for _ in range(3)]
            assert reset == deck and row == supplied["row"] and sites[SPACE] == supplied["sites"][SPACE]
            key = make_key(reset, 1, sites, row)
            text = trace(key, glyphs)
            replay(key, text, glyphs)
            if marker == "exact":
                stats["witnesses"] += 1
                selected = key, text
        else:
            raise ValueError(f"Unexpected native reader output {line}")
    if stats["final_depth"] == CELLS:
        assert selected is not None, "structural replay completed without a checked named key"
    if selected is not None:
        key, text = selected
        stats.update(legal_key=True, replayed_bodies=len(glyphs), selected_key_sha256=digest(key))
        if expected is not None:
            correct = sum(a == b for left, right in zip(text, expected, strict=True)
                          for a, b in zip(left, right, strict=True))
            stats.update(correct_chars=correct, exact_text=correct == CELLS,
                         qualifying_read=correct >= MIN_CORRECT,
                         equivalence_differences=CELLS - correct)
    return stats


def task(case, role, errors, k, beam, deck=None, corruption=(), supplied=None):
    return dict(case=case, role=role, errors=errors, k=k, beam=beam, limit=3 * errors + 4,
                deck=case["key"]["physical"] if deck is None else deck, corruption=corruption,
                supplied=case["key"] if supplied is None else supplied)


def panel(stage, tasks, end):
    directory = WORK / stage.lower()
    packets = {}
    answers = {}
    for name, spec in tasks.items():
        case, deck, supplied = (spec[key] for key in ("case", "deck", "supplied"))
        label = name if stage == "STAGE0" else case.get("source", {}).get("label", name)
        packets[name] = wire(case["glyphs"], deck, supplied, seed(stage, label, "reader"), end,
                             spec["k"], spec["beam"], spec["limit"])
        answers[name] = digest([case, deck, supplied, spec["corruption"]])
    jobs = execute(directory / "solver", packets, end)
    for name, job in jobs.items():
        job["answer_sha256"] = answers[name]
    checkpoint(f"{stage}_SEAL", status="SEALED_BEFORE_GRADING", jobs=jobs)
    # Native workers received only their wire packets. Write grader files only after sealing.
    evaluator = directory / "evaluator"
    evaluator.mkdir(exist_ok=True)
    rows = {}
    for name, spec in tasks.items():
        write(evaluator / f"{name}.json", spec)
        rows[name] = evaluate(spec, jobs[name])
    return rows


def stage0():
    end = begin("STAGE0")
    inputs, books, dev, samples, fragments = inherited_inputs()
    builds, build_cpu = build(end)
    before = os.times()
    output = subprocess.check_output([str(BUILD / "pr2058-toy")], text=True, timeout=min(60, end - awake()))
    after = os.times()
    toy_cpu = after.children_user + after.children_system - before.children_user - before.children_system
    toy = [dict(zip(("cards", "paths", "accepted", "complete", "literal_replays"),
                    map(int, line.split()), strict=True)) for line in output.splitlines()]
    assert [row["cards"] for row in toy] == [13, 17] and sum(row["paths"] for row in toy) >= 50
    case = read(dev[0])
    deck, pairs = paired(case["key"]["physical"], "preflight", "en1", 2)
    rows = panel("STAGE0", {"true": task(case, "true", 0, 4, 1),
                            "single": task(case, "paired", 2, 4, 1, deck, pairs)}, end)
    assert rows["true"]["exact_text"] and rows["true"]["accepted_swaps"] == 0
    assert rows["single"]["exact_text"] and rows["single"]["accepted_swaps"] == 1
    assert rows["single"]["wrong_left"] == 0 and rows["single"]["swaps"][0]["positions"] == sorted(pairs[0])
    frame, known, info = infer([read(path) for path in samples], {spec["id"]: spec for spec in books.values()}, ROOT)
    for path in fragments:
        known.update(read(path))
    write(WORK / "framing.json", dict(frame=frame, known_fragments=sorted(known)))
    checkpoint("STAGE0", status="PASS", inputs=inputs, builds=builds, build_cpu_s=build_cpu,
               toy_cpu_s=round(toy_cpu, 6), toy=toy, checks=rows, framing=info,
               frame_pin=pin(WORK / "framing.json"), books=books)


def sum_cpu(rows):
    return round(sum(row["cpu_s"] for row in rows.values()), 6)


def arm_counts(rows):
    return dict(n=len(rows), reads=sum(row["qualifying_read"] for row in rows.values()),
                exact=sum(row["exact_text"] for row in rows.values()), legal_keys=sum(row["legal_key"] for row in rows.values()),
                cpu_s=sum_cpu(rows))


def stage1():
    end = begin("STAGE1", 1800)
    assert read(OUT / "STAGE0.json")["status"] == "PASS"
    cases = {tag: read(DEV / "generated/stage1/evaluator" / f"{tag}.json") for tag in TAGS}
    settings = ((4, 1), (16, 1), (16, 3))
    tasks = {}
    for k, beam in settings:
        for e in (4, 8):
            for tag, case in cases.items():
                deck, pairs = paired(case["key"]["physical"], "pilot", f"{tag}-e{e}", e)
                tasks[f"k{k}b{beam}-{tag}-e{e}"] = task(case, "paired", e, k, beam, deck, pairs)
    rows = panel("STAGE1", tasks, end)
    counts = {f"k{k}b{beam}": {e: arm_counts({name: row for name, row in rows.items()
                                            if (row["k"], row["beam"], row["errors"]) == (k, beam, e)})
                               for e in (4, 8)} for k, beam in settings}
    chosen = min(settings, key=lambda item: (-sum(count["exact"] for count in counts[f"k{item[0]}b{item[1]}"].values()),
                                             item[1], item[0]))
    passed = sum(arm["exact"] for arm in counts[f"k{chosen[0]}b{chosen[1]}"].values()) >= 3
    checkpoint("STAGE1", status="PASS" if passed else "PILOT_FAIL", counts=counts, rows=rows,
               chosen=dict(k=chosen[0], beam=chosen[1]) if passed else None, cpu_s=sum_cpu(rows),
               choice_rule="Most exact reads, then narrower beam, then smaller K. Require 3 of 8 exact.")


def freeze():
    end = begin("FREEZE")
    pilot = read(OUT / "STAGE1.json")
    assert pilot["status"] == "PASS" and not (OUT / "PROTOCOL.json").exists()
    preflight = read(OUT / "STAGE0.json")
    imports = {Path(module.__file__).resolve() for module in sys.modules.values()
               if getattr(module, "__file__", None)}
    sources = [path for path in imports if path.parent == ROOT / "scripts"]
    sources += [ROOT / "scripts" / name for name in ("pr2058_peel.py", "pr2058_peel.hpp",
                                                     "pr2058_entry.hpp", "pr2058_toy.cpp", "eg1279_generator.py")]
    check(end)
    checkpoint("PROTOCOL", status="FROZEN", step=2058, setting=pilot["chosen"], version=VERSION,
               seeds=SEEDS, max_cpu_s_per_packet=CAP, workers=WORKERS, hard_awake_s=9000,
               accepted_swap_limit="3e + 4 per path. Use e=83 for full random decks and e=0 for true, W4 and shuffle.",
               inputs=preflight["inputs"] + [preflight["frame_pin"]], builds=preflight["builds"],
               sources=list(map(pin, sorted(set(sources)))), books=preflight["books"],
               setup="Only the starting deck, glyphs, unit advance, supplied space site and supplied move. Zero known letters.",
               replay="Nine independent reset decks. Scan chronological interleaved cells from zero. "
                      "The first incompatible required reader ends a replay.",
               ranking="Step 2057 conflict and rescue position scores. Sort pairs by summed endpoint scores, "
                       "then lexicographically by position. A rescue vote requires a deepest improvement of at least two cells.",
               selection="Fully replay the top K at every live state. Retain only strictly later breaks. "
                         "Choose the deepest next state, with lexicographic swap paths breaking ties. "
                         "For width 3, keep up to three distinct decks per layer under the same ordering.",
               reader="Unchanged supplied-move 2057 naming entry point on the selected complete deck; "
                      "the 600 CPU s covers peel and naming together.",
               framing=dict(cards=N, lengths=LENGTHS, cells=CELLS, zero_doubles=True,
                            generator="2055 public-book draw, inherited five splits and inferred copy components "
                                      "verified by reproducing all nine retained source projections. "
                                      "Fresh, nonduplicate book fragments and the original word-rule rejection."),
               fresh=dict(sheets=dict(zip(TAGS, (10, 12, 12, 14), strict=True)), paired_errors=[4, 8],
                          random=["en1", "fi1"], paired_24=["en2", "fi2"], shuffle="fi1",
                          W4="Step 2050 exact-count synthetic W4 null on the first successful parent in en1,en2,fi1,fi2. "
                             "The peel sees its glyphs, the parent's practice deck and the parent's space move and site.",
                          draws="Labels SEEDS/stage2/<tag>/word-legal/<attempt>. K and beam fixed before generation.",
                          null_stop="If all four W4 parents exhaust the standard draw bound, keep the available runs and fail P3.",
                          random_law="Uniform random permutation of all 83 glyphs, independent of practice deck.",
                          shuffle_law="Independently reshuffle fi1 with the inherited exact counts, openings and no doubles."),
               gate="At least 3/4 qualifying reads at each e=4 and e=8. All four true decks must recover 1,027 "
                    "characters with zero swaps. Both random decks, W4 and shuffle must yield no legal key. "
                    "The two e=24 samples are descriptive. Pass opens only the synthetic heavier rungs.",
               equivalence="At least 1007 of 1027 correct. Certify every difference together by reproducing every "
                           "glyph under the selected legal key, in both physical and coordinate implementations.",
               seals="Commit and push this protocol before drawing. Pass no evaluator data to the native workers. "
                     "Hash the packet and every output before answer grading; write grader files only after sealing.",
               diagnostic="Report final wrong-position ranks and replay depth of every swap restoring one or both "
                          "wrong cards. Run only after pilot or gate failure, without modifying solver results.",
               stage3=dict(paired=[16, 24, 32], scramble=[8, 16], sheets_per_arm=2, sizes=[12, 14],
                           tags=["en1", "fi2"], scramble_law="Uniform random positions and a uniform derangement.",
                           draws="Fresh and disjoint across arms with labels SEEDS/stage3/<arm>/<tag>. "
                                 "Report only, using the frozen reader and stopping rules."))


def git(*args):
    return subprocess.check_output(["git", *args], text=True, timeout=60).strip()


def frozen():
    file = OUT / "PROTOCOL.json"
    relative = str(file.relative_to(ROOT))
    revision = git("log", "-1", "--format=%H", "--", relative)
    assert revision and git("show", f"{revision}:{relative}") == file.read_text().rstrip()
    git("merge-base", "--is-ancestor", revision, "refs/remotes/origin/main")
    protocol = read(file)
    for row in protocol["inputs"] + protocol["builds"] + protocol["sources"]:
        verify(row)
    return protocol, revision


def source_factory(protocol, extra=()):
    frame = read(ROOT / next(item["path"] for item in protocol["inputs"]
                             if item["path"].endswith("/framing.json")))
    return Sheets(frame["frame"], [*frame["known_fragments"], *extra])


def stage2():
    end = begin("STAGE2")
    protocol, revision = frozen()
    check(end)
    factory = source_factory(protocol)
    plan = protocol["fresh"]
    k, beam = (protocol["setting"][field] for field in ("k", "beam"))
    cases = {tag: generate(factory, protocol["books"][tag], ROOT, f"{SEEDS}/stage2/{tag}", plan["sheets"][tag],
                           lambda: check(end)) for tag in TAGS}
    tasks = {}
    for tag, case in cases.items():
        truth = case["key"]["physical"]
        tasks[f"{tag}-true"] = task(case, "true", 0, k, beam)
        for e in [*plan["paired_errors"], *([24] if tag in plan["paired_24"] else [])]:
            deck, pairs = paired(truth, "stage2", f"{tag}-e{e}", e)
            tasks[f"{tag}-e{e}"] = task(case, "paired", e, k, beam, deck, pairs)
        if tag in plan["random"]:
            deck = Random(seed("stage2", tag, "random-deck")).sample(range(N), N)
            tasks[f"{tag}-random"] = task(case, "random", N, k, beam, deck)
    misses = []
    for tag, parent in cases.items():
        try:
            control = w4_control(parent, seed("stage2", tag, "w4"), lambda: check(end))
        except RuntimeError as exc:
            if str(exc) != "W4 exact-count control generator ran out of its fixed completion attempts":
                raise
            misses.append(tag)
        else:
            tasks[f"{tag}-W4"] = task(control, "W4", 0, k, beam, supplied=parent["key"])
            break
    tag = plan["shuffle"]
    parent = cases[tag]
    control = shuffle_control(parent, seed("stage2", tag, "shuffle"))
    tasks[f"{tag}-shuffle"] = task(control, "shuffle", 0, k, beam, supplied=parent["key"])
    rows = panel("STAGE2", tasks, end)
    write(WORK / "stage2/fragments.json", sorted(factory.known_fragments))
    arms = {str(e): arm_counts({name: row for name, row in rows.items()
                               if (row["role"], row["errors"]) == ("paired", e)}) for e in (4, 8, 24)}
    controls = {role: arm_counts({name: row for name, row in rows.items() if row["role"] == role})
                for role in ("true", "random", "W4", "shuffle")}
    positive = controls["true"]["exact"] == 4 and all(row["accepted_swaps"] == 0
                                                     for row in rows.values() if row["role"] == "true")
    nulls = all(controls[role]["n"] == n and controls[role]["legal_keys"] == 0
                for role, n in (("random", 2), ("W4", 1), ("shuffle", 1)))
    passed = positive and nulls and all(arms[str(e)]["reads"] >= 3 for e in (4, 8))
    checkpoint("STAGE2", status="PASS" if passed else "P3_FAIL", freeze_commit=revision,
               true_deck_gate=positive, null_gate=nulls, W4_generator_misses=misses, arms=arms,
               controls=controls, rows=rows, cpu_s=sum_cpu(rows))


def stage2b():
    end = begin("STAGE2B", 1800)
    pilot = read(OUT / "STAGE1.json")
    fresh = read(OUT / "STAGE2.json")
    if pilot["status"] == "PILOT_FAIL":
        panel_name, result, read_field = "STAGE1", pilot, "exact_text"
    else:
        assert fresh and fresh["status"] == "P3_FAIL"
        panel_name, result, read_field = "STAGE2", fresh, "qualifying_read"
    dir_from = WORK / panel_name.lower()
    sealed = read(OUT / f"{panel_name}_SEAL.json")["jobs"]
    packets, final = {}, {}
    for name, row in result["rows"].items():
        if row["role"] in {"true", "paired"}:
            failed = not row[read_field] or row["role"] == "true" and (row["accepted_swaps"] or not row["exact_text"])
        else:
            # A null reaching a key failed its control. There is no true null text to recover.
            failed = row["legal_key"]
        if not failed:
            continue
        spec = read(dir_from / "evaluator" / f"{name}.json")
        assert sealed[name]["answer_sha256"] == digest([spec[key] for key in ("case", "deck", "supplied", "corruption")])
        _, current, _ = parse_peel(sealed[name])
        truth = spec["case"]["key"]["physical"]
        final[name] = (current, truth)
        packets[name] = wire(spec["case"]["glyphs"], current, spec["supplied"], 0, end, 0, 1, 0, truth)
    jobs = execute(WORK / "stage2b", packets, end)
    rows = {}
    for name, job in jobs.items():
        assert job["returncode"] == 0
        header, *lines = (ROOT / verify(job["output"])["path"]).read_text().splitlines()
        marker, *values = header.split()
        assert marker == "diagnostic"
        depth, best_vote, origin, *order = map(int, values)
        assert sorted(order) == list(range(N)) and depth == result["rows"][name]["final_depth"]
        cut = result["rows"][name]["k"]
        current, truth = final[name]
        wrong = differences(current, truth)
        fixes = []
        for line in lines:
            marker, *values = line.split()
            assert marker == "fix"
            a, b, restored, new_depth, rank = map(int, values)
            assert a in wrong and b in wrong and restored == (current[a] == truth[b]) + (current[b] == truth[a])
            fixes.append(dict(positions=[a, b], cards_restored=restored, depth=new_depth, pair_rank=rank,
                              improves=new_depth > depth, in_top_k=rank <= cut))
        other = {tuple(sorted((g, h))) for g in wrong for h in wrong if current[g] == truth[h]}
        assert {tuple(row["positions"]) for row in fixes} == other
        improves = [row for row in fixes if row["improves"]]
        rows[name] = dict(depth=depth, observer_rescue_depth=best_vote, conflict_origin=origin,
                          top_k=cut, accepted_swaps=result["rows"][name]["accepted_swaps"],
                          wrong_positions=[dict(position=p, rank=order.index(p) + 1) for p in wrong],
                          fixing_swaps=fixes, any_fix_improves=bool(improves),
                          any_pair_fix_improves=any(row["cards_restored"] == 2 for row in improves),
                          any_fix_inside_top_k_improves=any(row["in_top_k"] for row in improves),
                          cpu_s=job["cpu_s"])
    checkpoint("STAGE2B", status="COMPLETE", panel=panel_name, rows=rows, jobs=jobs, cpu_s=sum_cpu(rows))


def stage3():
    end = begin("STAGE3")
    protocol, revision = frozen()
    assert read(OUT / "STAGE2.json")["status"] == "PASS"
    plan = protocol["stage3"]
    k, beam = (protocol["setting"][field] for field in ("k", "beam"))
    factory = source_factory(protocol, read(WORK / "stage2/fragments.json"))
    tasks = {}
    for role, corruption in (("paired", paired), ("scramble", scramble)):
        for e in plan[role]:
            arm = f"{role}-{e}"
            for tag, size in zip(plan["tags"], plan["sizes"], strict=True):
                label = f"{SEEDS}/stage3/{arm}/{tag}"
                case = generate(factory, protocol["books"][tag], ROOT, label, size, lambda: check(end))
                deck, swaps = corruption(case["key"]["physical"], "stage3", f"{arm}/{tag}", e)
                tasks[f"{arm}-{tag}"] = task(case, role, e, k, beam, deck, swaps)
    rows = panel("STAGE3", tasks, end)
    write(WORK / "stage3/fragments.json", sorted(factory.known_fragments))
    counts = {f"{role}-{e}": arm_counts({name: row for name, row in rows.items()
                                        if (row["role"], row["errors"]) == (role, e)})
              for role in ("paired", "scramble") for e in plan[role]}
    checkpoint("STAGE3", status="COMPLETE", freeze_commit=revision, arms=counts, rows=rows, cpu_s=sum_cpu(rows))


def retain():
    check(deadline())
    files = sorted(path for path in WORK.rglob("*") if path.is_file())
    pins = list(map(pin, files))
    total = sum(item["bytes"] for item in pins)
    checkpoint("RETAINED", status="RETAINED", files=pins, bytes=total,
               dependencies=read(OUT / "STAGE0.json")["inputs"], cleanup_floor_bytes=1 << 30,
               regeneration="Run scripts/pr2058_peel.py with Python 3.12 and -B. Re-run stage0, stage1 and, "
                            "if the pilot failed, stage2b. For an open P3, verify the pushed protocol and run "
                            "stage2 followed by stage3 on a pass or stage2b on a failure. "
                            "The original run's absolute awake deadlines and output times are machine-specific.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("stage0", "stage1", "freeze", "stage2", "stage2b", "stage3", "retain"))
    globals()[parser.parse_args().stage]()


if __name__ == "__main__":
    main()
