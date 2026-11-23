"""Checkpoint and supervise the opened and sealed 43-card puzzle panels."""

from dataclasses import dataclass
import os
from pathlib import Path
import shutil
import subprocess
import sys
import time

from ft1578_runtime import (Child, GIB, ROOT, awake, environment, free_disk, interruptible,
                            pin, read, utc, verify, write)

WORK = ROOT / "generated/hiddenengine43_1699"
OUT = ROOT / "results/hiddenengine43_1699_20261123"
TMP = WORK / "tmp"
ASSETS = WORK / "assets"
SOURCE = ROOT / "scripts"
OLD1694 = ROOT / "results/wholetext57_1694_20261123/FREEZE.json"
LANE3 = ROOT.with_name(ROOT.name + "-lane3")
OLD1691 = LANE3 / "results/smoothseed43_1691_20261123/STAGE0.json"
STOCK = ROOT / "results/split43_1665_20261123/FREEZE.json"
LABELS = ("LJ-EN", "EN-76681", "FI-1665")
RUNGS = (960, 999, 1027)
CLOSEOUT = 240
PROPOSAL_CAP = 600
CORE_CAP = 1800
SHUFFLE_CAP = 900
P8_CAP = 900
MIN_CORRECT = 1007
MIN_SEALED_LEFT = 6000


def setup():
    environment(TMP)
    interruptible()
    for name in ("assets", "inputs", "evaluator", "runs", "sources"):
        (WORK / name).mkdir(exist_ok=True)


def hard_end():
    start = read(OUT / "START.json")
    return start["start_awake"] + start["hard_awake_seconds"]


def stamp(name, **row):
    now = awake()
    remaining = hard_end() - now
    result = dict(utc=utc(), awake_seconds=round(read(OUT / "START.json")["hard_awake_seconds"] -
                                                remaining, 3),
                  remaining_awake_seconds=round(remaining, 3), **row)
    write(OUT / f"{name}.json", result)
    print(name, row.get("status", ""), result["awake_seconds"], flush=True)
    return result


def boundary(name):
    end = hard_end() - CLOSEOUT
    if awake() >= end:
        raise TimeoutError(f"Closeout reserve reached before {name}")
    stamp(f"{name}_START", status="RUNNING", free_bytes=free_disk(), deadline_awake=end)
    return end


def committed(path):
    relative = path.relative_to(ROOT)
    assert subprocess.check_output(["git", "show", f"HEAD:{relative}"]) == path.read_bytes()
    return subprocess.check_output(["git", "log", "-1", "--format=%H", "--", str(relative)], text=True).strip()


def seal(paths, message):
    subprocess.run(["git", "add", "--", *map(str, paths)], check=True)
    subprocess.run([sys.executable, "-B", str(SOURCE / "check_artifact_budget.py")], check=True)
    subprocess.run(["git", "commit", "-m", message], check=True)
    return committed(paths[-1])


@dataclass
class Job:
    label: str
    cap: float
    args: object
    entry: str = "he1699_engine.py"


def supervise(jobs, end):
    """Run at most two single-threaded children with one owner and a hard stop."""
    pending = iter(jobs)
    active = []
    try:
        for _ in range(2):
            task = next(pending, None)
            if task:
                active.append((task, None))
        while active:
            for index in range(len(active) - 1, -1, -1):
                task, proc = active[index]
                if proc is None and end - awake() < 3:
                    report = dict(watchdog="stage_deadline", awake_seconds=0, cpu_seconds=0,
                                  cap_awake_seconds=0, reaped=True, returncode=None)
                else:
                    if proc is None:
                        proc = Child(task.entry, task.args,
                                     TMP / f"{task.label}-{int(awake()*1000)}.log",
                                     min(task.cap, end - awake()))
                        active[index] = task, proc
                    report = proc.poll("threads" if proc.peak_threads > 1 else None)
                if report is not None:
                    if proc is not None:
                        report["log"] = pin(proc.log)
                    report["label"] = task.label
                    write(TMP / f"{task.label}.timing.json", report)
                    print(task.label, report["returncode"], report["watchdog"],
                          round(report["awake_seconds"], 2), flush=True)
                    yield task.label, report
                    replacement = next(pending, None)
                    if replacement:
                        active[index] = replacement, None
                    else:
                        active.pop(index)
            if active:
                time.sleep(.25)
    finally:
        for _, proc in active:
            if proc is not None and proc.result is None:
                proc.poll("interrupted")


def required(timing):
    if timing["returncode"] != 0 or timing["watchdog"] is not None:
        raise RuntimeError(f"Child {timing['label']} failed: {timing}")


def target(tag):
    return WORK / "inputs" / f"{tag}.packet.json", WORK / "inputs" / f"{tag}.root.json"


def answer_path(tag):
    return WORK / "evaluator" / f"{tag}.json"


def export_job(tag, lang):
    from cl1466_engine import load_case
    from cs1464_engine import prefix_packet

    packet, _ = target(tag)
    case = load_case(packet)
    case.lm = str(ASSETS / f"lm_{lang}.bin")
    case.source_model = str(ASSETS / f"S_{lang}.bin")
    native_input = TMP / f"{tag}.prefix"
    native_output = TMP / f"{tag}.export.json"
    prefix_packet(case, native_input, 90)
    return Job(f"export-{tag}", 100, ("exec", ASSETS / "root_export", native_input, native_output, "root"))


def store_root(tag, answer, timing):
    from cl1466_engine import load_case
    from dt1568_prepare import audit_root
    from h43_1607_packets import DOMAIN_FIELDS
    from sp1665_search import prefix_case

    required(timing)
    path, root = target(tag)
    raw = read(TMP / f"{tag}.export.json")
    reduced = {k: raw[k] for k in DOMAIN_FIELDS}
    checks = audit_root(reduced, prefix_case(load_case(path)), answer)
    write(root, reduced)
    return checks | dict(timing=timing)


def input_info(tag, tag_lang):
    packet, root = target(tag)
    return dict(packet=pin(packet), root=pin(root), language=tag_lang)


def seed_inputs():
    archive = read(OLD1691)
    long_english = read(OLD1694)["inputs"]["units"]["43-en-full"]
    pilot = archive["english_builder"]
    history_file = ROOT / "results/decktext83_1568_20261121/STAGE0.json"
    historical = read(history_file)["plants"]
    records = (
        ("LJ-EN", ROOT, long_english, historical["43-en"]["seeds"]["shuffle"], "en"),
        ("EN-76681", LANE3, archive["inputs"]["43-pilot-en-960"] |
         {"answer": pilot["answer_commitments"]["43-pilot-en-960"]},
         pilot["controls"]["43-pilot-en-960"]["draw"]["seeds"]["shuffle"], "en"),
        ("FI-1665", LANE3, archive["inputs"]["43-fi-960"], historical["43-fi"]["seeds"]["shuffle"], "fi"),
    )
    staged = {}
    for label, repo, spec, seed, lang in records:
        pinned = {k: verify(spec[k], repo / spec[k]["path"]) for k in ("packet", "root", "answer")}
        packet, answer = (read(ROOT / pinned[k]["path"]) for k in ("packet", "answer"))
        response = answer_path(label)
        write(response, {k: answer[k] for k in ("q", "T", "plaintext")})
        response.chmod(0o600)
        staged[label] = dict(files=pinned, answer=pin(response), original=packet, truth=answer,
                             seed=seed, language=lang)
    return staged, pin(history_file)


def shuffle_pair(plant, cuts, protected, seed):
    from itertools import permutations
    from h43_1607_packets import shuffle_checks
    from nj1606_common import shuffle

    eligible = [[i for i in range(cut, len(row)) if (m, i) not in protected]
                for m, (cut, row) in enumerate(zip(cuts, plant["ciphertext"], strict=True))]
    if not any(eligible):
        return None, dict(status="NO_HIDDEN_CELLS", seed=seed, changed=0)

    def mutable(row, positions):
        # At 999 the suffixes have at most four cells. Prove when retaining a
        # ciphertext permutation and the adjacent-card rule forces identity.
        before = tuple(row[i] for i in positions)
        for ordering in set(permutations(before)):
            if ordering != before:
                trial = row[:]
                for i, card in zip(positions, ordering, strict=True):
                    trial[i] = card
                if all(a != b for a, b in zip(trial, trial[1:])):
                    return True
        return False

    frozen = [m for m, (row, positions) in enumerate(zip(plant["ciphertext"], eligible, strict=True))
              if len(positions) <= 4 and not mutable(row, positions)]
    if not frozen:
        null, evidence = shuffle(plant, cuts, protected, seed)
        return null, dict(status="EXACT_1696_RECIPE", seed=seed, messages=evidence,
                          changed=shuffle_checks(plant, null, cuts, protected, evidence))
    assert sum(cuts) == 999
    indexes = [m for m in range(len(cuts)) if m not in frozen]
    assert indexes
    # Use the same seed and exact generator for the feasible messages, with
    # the original order and each original message's protected positions.
    from nj1606_common import shuffler
    pack = [plant["ciphertext"][m] for m in indexes]
    effective = [[-1 if x is None else x for x in plant["crib"][m]] for m in indexes]
    guarded = {(j, i) for j, m in enumerate(indexes) for b, i in protected if b == m}
    changed, evidence = shuffler()(pack, effective, guarded, seed)
    null = dict(plant, ciphertext=plant["ciphertext"][:])
    rows = [dict(eligible=len(pos), changed=0, attempts=0) for pos in eligible]
    for m, body, item in zip(indexes, changed, evidence, strict=True):
        null["ciphertext"][m] = body
        rows[m] = item
    return null, dict(status="UNSHUFFLABLE_MESSAGES_RETAINED", seed=seed, messages=rows,
                      unchanged_messages=frozen, changed=sum(item["changed"] for item in rows))


def stage0():
    from cl1466_engine import load_case
    from ds1484_packets import graph
    from nj1606_common import CUTS_960, check_packet, mask, protected_positions, replay
    from nj1606_prepare import cuts_for

    end = boundary("STAGE0")
    records, history = seed_inputs()
    assets = {}
    for spec in read(OLD1691)["inherited"]:
        if spec["path"].startswith("generated/smoothseed43_1691/assets/"):
            source = LANE3 / spec["path"]
            dest = ASSETS / source.name
            verify(spec, source)
            shutil.copy2(source, dest)
            assets[source.name] = verify(spec, dest)
    assert set(assets) == {"S_en.bin", "S_fi.bin", "lm_en.bin", "lm_fi.bin", "root_export",
                           "native_round", "deadline.dylib"}
    schedules = []
    checks, shuffles, panel = {}, {}, {}
    tags = {}
    protected = protected_positions()
    assert len(protected) == 185
    for label in ("EN-76681", "FI-1665"):
        assert tuple(sum(x is not None for x in row)
                     for row in records[label]["original"]["crib"]) == CUTS_960
    cuts = {960: CUTS_960, 999: cuts_for(999), 1027: cuts_for(1027)}
    for n in RUNGS:
        for label, info in records.items():
            tag = f"{label}-{n}"
            tags[tag] = label
            full = dict(info["original"], crib=info["truth"]["plaintext"], lm="-", source_model="-")
            check_packet(full, 43)
            plant = mask(full, cuts[n])
            check_packet(plant, 43)
            checks[tag] = dict(physical=replay(plant, info["truth"], "L1249"))
            path, _ = target(tag)
            write(path, plant)
            schedules.append(export_job(tag, info["language"]))
            null, info_shuffle = shuffle_pair(plant, cuts[n], protected, info["seed"])
            shuffles[tag] = info_shuffle
            if null:
                check_packet(null, 43)
                null_path, _ = target(tag + "-shuffle")
                write(null_path, null)
                assert graph(load_case(path).packet()) == graph(load_case(null_path).packet())

    binary = ASSETS / "rank.dylib"
    tiny = TMP / "tiny.json"
    jobs = [Job("compile", 100, ("exec", "clang++", "-O3", "-std=c++17", "-dynamiclib",
                                  SOURCE / "wt1694_rank.cpp", "-o", binary)),
            Job("tiny", 180, ("tiny", tiny)), *schedules]
    for name, timing in supervise(jobs, end):
        required(timing)
        if name == "tiny":
            checks["tiny"] = read(tiny) | dict(timing=timing)
        elif name == "compile":
            checks["compile"] = timing
            assets["rank.dylib"] = pin(binary)
        else:
            tag = name.removeprefix("export-")
            info = records[tags[tag]]
            checks[tag]["root"] = store_root(tag, info["truth"], timing)
            panel[tag] = input_info(tag, info["language"])
            if shuffles[tag]["changed"]:
                _, root = target(tag)
                _, null_root = target(tag + "-shuffle")
                shutil.copyfile(root, null_root)
                panel[tag + "-shuffle"] = input_info(tag + "-shuffle", info["language"])

    jobs = [Job(f"known-{tag}", 240, ("known", TMP / f"{tag}.known.json", *target(tag),
                                      answer_path(label))) for tag, label in tags.items()]
    for name, timing in supervise(jobs, end):
        required(timing)
        tag = name.removeprefix("known-")
        control = read(TMP / f"{tag}.known.json")
        assert control["status"] == "PASS" and control["hidden"] == 1027 - int(tag.rsplit("-", 1)[1])
        checks[tag]["known_formula"] = control | dict(timing=timing)
    assert checks["tiny"]["status"] == "PASS" and len(checks["tiny"]["cases"]) >= 3
    stamp("STAGE0", status="PASS", cuts=cuts, checks=checks, shuffles=shuffles, inputs=panel,
          archives={tag: {k: row[k] for k in ("files", "answer", "seed", "language")}
                    for tag, row in records.items()}, assets=assets, shuffle_seed_history=history,
          final_free_bytes=free_disk())


def main():
    setup()
    if sys.argv[1] == "stage0":
        try:
            stage0()
        except Exception as error:
            stamp("STAGE0", status="FAILED", error=repr(error))
            raise
    else:
        from he1699_panel import run
        run(sys.argv[1])


if __name__ == "__main__":
    main()
