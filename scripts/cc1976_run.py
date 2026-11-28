"""Freeze, dispatch and independently grade the Separator16 opening-crib study."""

from argparse import ArgumentParser
from collections import deque
from contextlib import contextmanager
import gzip
from hashlib import sha256
import json
from math import ceil
from random import Random
import subprocess
from time import sleep

from bc1958_run import (
    DEV, PRACTICE, SITEHIT, command, compile_native, crib_cells, frozen_book_paths,
    load_case, postfork_shuffle, pushed_commit, wire, zero_ranks,
)
from ft1578_runtime import ROOT, awake, environment, free_disk, pin, read, utc, verify, write
from ra1941_practice import FRAME
from sf1965_run import agreement, replay, frozen_prior

OUT = ROOT / "results/cribcontent_1976_20261128"
WORK = OUT / "generated"
SOURCE = ROOT / "scripts/cc1976_v1.cpp"
BINARY = WORK / "cc1976-v1"
PREVIOUS = ROOT / "results/spacefree_1965_20261127"
ORDINARY = -2
LADDER = (24, 18, 12)
CASE_CPU, CONTROL_CPU, NEAR_CPU = 1200, 600, 240
CLOSEOUT_SECONDS = 180
HALF_SEED = 19761128
KINDS = ("W4", "L1249", "shuffle", "wrong")


def clock():
    now = awake()
    return dict(utc=utc(), awake_clock=now, elapsed_awake=round(now - read(OUT / "START.json")["start_awake"], 3),
                free_bytes=free_disk())


def hard_end():
    started = read(OUT / "START.json")
    return started["start_awake"] + started["hard_awake_seconds"]


def begin(stage, limit=None):
    path = OUT / f"{stage}_START.json"
    start = read(path)
    if start is None:
        start = clock()
        start["deadline_awake"] = hard_end() - CLOSEOUT_SECONDS
        if limit is not None:
            start["deadline_awake"] = min(start["deadline_awake"], start["awake_clock"] + limit)
        write(path, start)
    free_disk()
    if awake() >= start["deadline_awake"]:
        raise TimeoutError(f"{stage} awake deadline reached")
    return start["deadline_awake"]


def checkpoint(stage, **data):
    write(OUT / f"{stage}.json", dict(**data, checkpoint=clock()))
    print(f"{utc()} {stage} {data['status']}", flush=True)


def baseline():
    end = min(hard_end(), read(OUT / "START.json")["start_awake"] + 900)
    assert awake() < end
    free_disk()
    expected = read(PREVIOUS / "K12.json")["cases"]["EN1"]
    source = ROOT / "scripts/sf1965_v1.cpp"
    verify(read(PREVIOUS / "STAGE1.json")["source"], source)
    binary = WORK / "sf1965-v1"
    compile_native(source, binary)
    paths = {key: ROOT / verify(expected["pins"][key])["path"] for key in ("input", "wire")}
    paths.update({key: WORK / f"intake-{key}" for key in ("keys", "receipt", "progress")})
    subprocess.run(command(binary, paths, CASE_CPU, end), check=True, timeout=end - awake())
    status = read(paths["receipt"])
    assert status["nodes"] == 56 and status["exhausted"] and status["mechanical_keys"] == 1
    verify(expected["pins"]["keys"], paths["keys"])
    assert pin(paths["keys"])["sha256"] == "ef520137292afb7e5ee8d75acb647b4567082affce4ee778ca183327f44ebaae"
    replay(read(paths["input"]), json.loads(paths["keys"].read_text()), set())
    checkpoint("STAGE0", status="PASS", nodes=56, cpu_seconds=status["cpu_seconds"],
               source=pin(source), binary=pin(binary), files={key: pin(path) for key, path in paths.items()})


def seeded_rng(label, purpose):
    return Random(int.from_bytes(sha256(f"{HALF_SEED}/{label}/{purpose}".encode()).digest(), "big"))


def half_names(plaintext, k, a, label):
    seen = sorted({x for row in plaintext for x in row[:k] if x < a - 1})
    return sorted(seeded_rng(label, "half").sample(seen, len(seen) // 2))


def make_crib(plaintext, k, a, mode, label):
    if mode not in ("full", "space", "half"):
        raise ValueError(f"Unrecognized crib mode: {mode}")
    fixed = half_names(plaintext, k, a, label) if mode == "half" else []
    return [[x if mode == "full" or x == a - 1 or x in fixed else ORDINARY
             for x in row[:k]] + [None] * max(0, len(row) - k)
            for row in plaintext]


def crib_case(case, answer, k, mode, label, plaintext=None):
    lines = answer["plaintext"] if plaintext is None else plaintext
    assert list(map(len, lines)) == list(map(len, case["ciphertext"]))
    return case | dict(crib=make_crib(lines, k, case["a"], mode, label),
                       q=[-1] * case["n"], sites=[-1] * case["a"],
                       separator_row=answer["separator_row"])


def prepare(group, tag, case):
    folder = WORK / group / tag
    folder.mkdir(parents=True, exist_ok=True)
    paths = {key: folder / filename for key, filename in (
        ("input", "input.json"), ("wire", "input.txt"), ("keys", "keys.jsonl"),
        ("receipt", "status.json"), ("progress", "progress.jsonl"), ("errors", "stderr.txt"),
    )}
    write(paths["input"], case)
    wire(paths["wire"], case, zero_ranks(case))
    return paths


def explicit_clues(case):
    return case | {"crib": [[None if x == ORDINARY else x for x in row] for row in case["crib"]]}


def check_witness(case, key, trajectories, explicit=None):
    space = case["a"] - 1
    for clues, plaintext in zip(case["crib"], key["plaintext"], strict=True):
        assert all(x != ORDINARY or y != space for x, y in zip(clues, plaintext, strict=True))
    replay(explicit if explicit is not None else explicit_clues(case), key, trajectories)


def pattern(case, key):
    fixed = {x for row in case["crib"] for x in row if x is not None and x >= 0} | {case["a"] - 1}
    free = {}
    a = case["a"]
    return bytes(x if x in fixed else a + free.setdefault(x, len(free))
                 for row in key["plaintext"] for x in row)


def grade(paths, case, answer, k, near=False):
    status = read(paths["receipt"])
    distinct = crib_cells(case, k)
    assert status["crib_cells"] == distinct
    total = sum(map(len, case["ciphertext"]))
    first = None
    patterns, trajectories = set(), set()
    explicit = explicit_clues(case)
    high = 0
    count = 0
    raw_bytes = paths["keys"].stat().st_size
    compressed = paths["keys"].with_suffix(".jsonl.gz") if raw_bytes >= 4 * 1024**2 else None

    def visit(stream, archive=None):
        nonlocal first, high, count
        for line in stream:
            if archive is not None:
                archive.write(line)
            key = json.loads(line)
            check_witness(case, key, trajectories, explicit)
            if first is None:
                first = key
            patterns.add(pattern(case, key))
            count += 1
            if near:
                high = max(high, agreement(explicit, key, answer)[0])

    with paths["keys"].open("rb") as stream:
        if compressed is None:
            visit(stream)
        else:
            with compressed.open("wb") as output:
                with gzip.GzipFile(filename="", fileobj=output, mode="wb", compresslevel=1, mtime=0) as archive:
                    visit(stream, archive)
    assert status["mechanical_keys"] == status["saved_witnesses"] == count
    assert status["distinct_text_orbits_counted"] <= len(patterns)
    pins = {key: pin(path) for key, path in paths.items()}
    if first is not None:
        selected = paths["keys"].with_name("selected.json")
        write(selected, first)
        pins["selected"] = pin(selected)
    if compressed is not None:
        pins["compressed_keys"] = pin(compressed)
    correct = raw = residuals = renaming = None
    if first is not None and answer is not None:
        correct, raw, residuals, renaming = agreement(explicit, first, answer)
        # Renaming fixes space. The independent replay in agreement certifies
        # the aligned text (including every differing position) under a legal key.
    return dict(
        solver=status, k=k, distinct_crib_cells=distinct, total_letters=total,
        correct_after_renaming=correct, raw_agreement=raw, renaming=renaming,
        aligned_residuals_replay_certified=residuals,
        read=correct is not None and correct >= ceil(0.98 * total),
        replay_classes_observed=len(patterns), replay_class_count_exact=status["exhausted"],
        independently_replayed_keys=count, all_nine_reencrypted=count > 0,
        max_aligned_agreement_among_near_keys=high if near and count else None, pins=pins,
    )


@contextmanager
def workers(tasks, end):
    pending, running = deque(tasks), {}

    def complete():
        next_disk_check = 0
        while pending or running:
            if awake() >= next_disk_check:
                free_disk()
                next_disk_check = awake() + 5
            while pending and len(running) < 2 and awake() < end:
                free_disk()
                task = pending.popleft()
                _, paths, _, _, cap = task
                if read(paths["receipt"]) is not None and paths["keys"].exists():
                    yield task
                    continue
                with paths["errors"].open("w") as errors:
                    child = subprocess.Popen(command(BINARY, paths, cap, end), cwd=ROOT, stderr=errors)
                running[child] = task
            if not running:
                break
            for child in list(running):
                code = child.poll()
                if code is None:
                    if awake() >= end + 8:
                        raise TimeoutError("An owned solver exceeded its deadline")
                    continue
                task = running.pop(child)
                if code:
                    raise RuntimeError(f"{task[0]} failed: {task[1]['errors'].read_text()}")
                yield task
            if running:
                sleep(0.5)

    try:
        yield complete()
    finally:
        for child in running:
            if child.poll() is None:
                child.terminate()
            try:
                child.wait(timeout=5)
            except subprocess.TimeoutExpired:
                child.kill()
                child.wait()


def run_batch(group, tasks, k, end, commit, near=False):
    path = OUT / f"{group}.json"
    result = read(path) or dict(status="IN_PROGRESS", k=k, freeze_commit=commit, cases={})
    cases = result["cases"]
    if result["status"] == "COMPLETE":
        return result
    pending = [(tag, prepare(group, tag, case), case, answer, cap)
               for tag, case, answer, cap in tasks if tag not in cases]
    write(path, result)
    with workers(pending, end) as completed:
        for tag, paths, case, answer, _ in completed:
            row = cases[tag] = grade(paths, case, answer, k, near)
            write(path, result)
            if "compressed_keys" in row["pins"]:
                paths["keys"].unlink()
            status = row["solver"]
            print(f"{utc()} {group} {tag}: {status['status']}, {status['cpu_seconds']:.3f} CPU s, "
                  f"{status['nodes']} nodes, {status['mechanical_keys']} keys, "
                  f"{row['replay_classes_observed']} replay classes, read={row['read']}", flush=True)
    missing = [tag for tag, *_ in tasks if tag not in cases]
    stopped = any(row["solver"]["cap_reason"] == "AWAKE" for row in cases.values())
    result.update(status="AWAKE_LIMIT" if missing or stopped else "COMPLETE",
                  unstarted=missing, checkpoint=clock())
    write(path, result)
    return result


def freeze():
    assert read(OUT / "STAGE0.json")["status"] == "PASS"
    assert read(OUT / "STAGE1.json")["status"] == "PASS"
    assert not (OUT / "FREEZE.json").exists()
    files = [ROOT / "scripts" / name for name in (
        "cc1976_v1.cpp", "cc1976_run.py", "cc1976_toys.py", "cc1976_followup.py",
        "sf1965_v1.cpp", "sf1965_run.py", "sf1965_toys.py",
        "bc1958_run.py", "bi1954_run.py", "sh1950_run.py", "ft1578_runtime.py",
        "ra1941_practice.py", "ra1941_model.py", "ra1941_intake.py", "ra1941_sources.py",
        "cz1760_packets.py", "eg1279_generator.py", "cd1917_intake.py",
        "fm1577_common.py", "nj1775_run.py", "nj1775_model.py",
    )]
    files += [ROOT / FRAME, SITEHIT / "STAGE0.json", PRACTICE / "PRACTICE_FREEZE.json",
              OUT / "STAGE0.json", OUT / "STAGE1.json", *frozen_book_paths()]
    prior = frozen_prior()
    for label in DEV:
        plant = prior["plants"][label]
        files += [ROOT / item["path"] for item in (
            plant["answer"], *(plant["packets"][role] for role in ("plant", "W4", "L1249", "shuffle")),
        )]
    write(OUT / "FREEZE.json", dict(
        model="Separator16", solver="cc1976-v1", supplied=["space move"],
        withheld=["reader set", "space site", "reset"], synthetic_only=True,
        files=[pin(path) for path in files], executable=pin(BINARY), checkpoint=clock(),
        workers=2, key_limit=0, ranks="All zero", ladder=list(LADDER), cpu_seconds=CASE_CPU,
        crib=dict(tree="Merge repeated ciphertext prefixes as in step 1965",
                  full="All opening equality classes and space; class labels are arbitrary.",
                  space="Exact opening space positions; every other opening cell allows any ordinary letter.",
                  half=f"Space plus all occurrences of floor(half) of the observed ordinary classes, "
                       f"sampled by the uniform Python sampler with the SHA-256 seed namespace {HALF_SEED}. "
                       f"Undisclosed cells allow any ordinary letter.",
                  beyond="No crib constraint beyond k."),
        ladder_rule="C-space at K24, K18 and K12. Descend only when both decks read on the preceding "
                    "rung. If both K24 pilots fail to read, test C-half at K24 for anatomy only. "
                    "Follow-up uses the lowest C-space rung with a read, even if only one deck read there.",
        pass_rule="Select the first legal key with no language scores. Independently replay all witnesses "
                  "and use one best ordinary-letter bijection across all nine messages, fixing space and "
                  "any supplied equality names. A read requires at least 98 percent agreement and legal "
                  "same-ciphertext replay certifying every residual. Count plaintext patterns under that "
                  "bijection; report lower bounds for capped searches.",
        controls=dict(kinds=KINDS, each=2, cpu_seconds=CONTROL_CPU,
                      rule="Eight completed runs with zero legal keys within budget. A CPU cap with zero "
                           "keys counts toward the within-budget result and remains unresolved. An awake "
                           "stop or any legal key fails the control pass.",
                      shuffle="Historical shuffle if it preserves the crib, else use the historical seed "
                              "and preserve the K-prefix and step 1941's 120 original cells.",
                      wrong="Move one space by one cell in every full body. Prefer shifts inside the "
                            "crib, then across its boundary, then outside for bodies that have no "
                            "possible shift touching their K cells. Record which bodies change "
                            "within the crib. Prefer seed-ordered edits compatible with the shared tree."),
        fresh=dict(english=2, finnish=2, plant_cpu_seconds=CASE_CPU, shuffle_cpu_seconds=CONTROL_CPU,
                   rule="After controls pass, push post-freeze seeds before drawing four plants with the "
                        "corrected step 1941 generator. Three of four reads pass the opened feasibility "
                        "check. Run and report one matched post-fork shuffle per plant."),
        near=dict(cpu_seconds=NEAR_CPU, per_deck=5, remaining_awake_seconds=1800,
                  edits=["one shift", "two shifts", "one added", "one removed", "one post-fork pair swap"],
                  rule="Use seed order and preserve shared-tree consistency. Report every legal witness "
                       "as a false read and include CPU caps in throughput."),
        launch_floor_bytes=6 * 1024**3, closeout_reserve_seconds=CLOSEOUT_SECONDS,
    ))


def check_freeze():
    plan = read(OUT / "FREEZE.json")
    assert plan["ladder"] == list(LADDER) and plan["cpu_seconds"] == CASE_CPU
    for item in plan["files"]:
        verify(item)
    verify(plan["executable"])
    return pushed_commit(OUT / "FREEZE.json")


def ladder():
    end = begin("STAGE2")
    commit = check_freeze()
    plants = {label: load_case(frozen_prior(), label, "plant") for label in DEV}
    rungs, lowest = [], None
    for k in LADDER:
        tasks = [(label, crib_case(case, answer, k, "space", label), answer, CASE_CPU)
                 for label, (case, answer) in plants.items()]
        result = run_batch(f"K{k:02}", tasks, k, end, commit)
        reads = [tag for tag, row in result["cases"].items() if row["read"]]
        rungs.append(dict(k=k, read=reads, status=result["status"]))
        if reads:
            lowest = k
        if result["status"] != "COMPLETE" or len(reads) < len(DEV):
            break
    anatomy = None
    if rungs[0]["status"] == "COMPLETE" and not rungs[0]["read"]:
        free_disk()
        if awake() < end:
            tasks = [(label, crib_case(case, answer, 24, "half", label), answer, CASE_CPU)
                     for label, (case, answer) in plants.items()]
            result = run_batch("HALF24", tasks, 24, end, commit)
            anatomy = dict(status=result["status"],
                           read=[tag for tag, row in result["cases"].items() if row["read"]],
                           disclosed_names={label: half_names(answer["plaintext"], 24, case["a"], label)
                                            for label, (case, answer) in plants.items()})
        else:
            anatomy = dict(status="AWAKE_LIMIT")
    stopped = any(rung["status"] != "COMPLETE" for rung in rungs)
    stopped |= anatomy is not None and anatomy["status"] != "COMPLETE"
    checkpoint("STAGE2", status="AWAKE_LIMIT" if stopped else "COMPLETE", rungs=rungs,
               lowest_reading_k=lowest, half=anatomy, freeze_commit=commit)


def main():
    actions = dict(baseline=baseline, freeze=freeze, ladder=ladder)
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=actions)
    stage = parser.parse_args().stage
    environment(WORK / "tmp")
    actions[stage]()


if __name__ == "__main__":
    main()
