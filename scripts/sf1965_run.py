"""Run the opened Separator16 practice ladder with only the space move supplied."""

import argparse
from collections import deque
from contextlib import contextmanager
import gzip
import json
from math import ceil
from pathlib import Path
import subprocess
from time import sleep

from bc1958_run import (
    CONTROL_KINDS, DEV, OUT as PRIOR, PRACTICE, SITEHIT, alignment, command,
    compile_native, crib_cells, frozen_book_paths, load_case, postfork_shuffle,
    pushed_commit, wire, zero_ranks,
)
from ft1578_runtime import ROOT, awake, environment, free_disk, pin, read, utc, verify, write
from ra1941_practice import FRAME


OUT = ROOT / "results/spacefree_1965_20261127"
WORK = OUT / "generated"
SOURCE = ROOT / "scripts/sf1965_v1.cpp"
BINARY = WORK / "sf1965-v1"
LADDER = (24, 12, 9)
WORKERS = 2
CASE_CPU = 1200
CONTROL_CPU = 600
NEAR_CPU = 240
CLOSEOUT = 180


def clock():
    now = awake()
    return dict(utc=utc(), awake_clock=now, elapsed_awake=round(now - read(OUT / "START.json")["start_awake"], 3),
                free_bytes=free_disk())


def hard_end():
    start = read(OUT / "START.json")
    return start["start_awake"] + start["hard_awake_seconds"]


def begin(stage, allowance=None):
    path = OUT / f"{stage}_START.json"
    row = read(path)
    if row is None:
        row = clock()
        origin = read(OUT / "START.json")["start_awake"] if stage == "STAGE0" else row["awake_clock"]
        end = hard_end() - CLOSEOUT
        if allowance is not None:
            end = min(end, origin + allowance)
        row["deadline_awake"] = end
        write(path, row)
    free_disk()
    if awake() >= row["deadline_awake"]:
        raise TimeoutError(f"{stage} reached its measured awake deadline")
    return row["deadline_awake"]


def checkpoint(stage, **row):
    write(OUT / f"{stage}.json", dict(**row, checkpoint=clock()))
    print(f"{stage} {row.get('status')} at {clock()['elapsed_awake']} awake seconds", flush=True)


def baseline():
    end = begin("STAGE0", 900)
    source = ROOT / "scripts/bc1958_v1.cpp"
    verify(read(PRIOR / "STAGE1.json")["source"], source)
    binary = WORK / "bc1958-v1"
    compile_native(source, binary)
    rows = {}
    for group, tag in (("K12", "EN1"), ("K12", "FI1"), ("CONTROLS", "EN1-shuffle")):
        free_disk()
        frozen = read(PRIOR / f"{group}.json")["cases"][tag]
        folder = WORK / "intake" / tag
        folder.mkdir(parents=True, exist_ok=True)
        paths = {key: folder / name for key, name in (
            ("keys", "keys.jsonl"), ("receipt", "status.json"), ("progress", "progress.jsonl"))}
        for key in ("wire", "input"):
            paths[key] = ROOT / verify(frozen["pins"][key])["path"]
        subprocess.run(command(binary, paths, CONTROL_CPU, end), check=True, timeout=max(1, end - awake()))
        status = read(paths["receipt"])
        fields = ("nodes", "status", "mechanical_keys", "saved_witnesses")
        for key in fields:
            assert status[key] == frozen["solver"][key], (tag, key)
        verify(frozen["pins"]["keys"], paths["keys"])
        if status["mechanical_keys"]:
            with paths["keys"].open() as stream:
                replay(read(paths["input"]), json.loads(next(stream)), set())
        rows[tag] = dict(solver={key: status[key] for key in (*fields, "cpu_seconds")},
                         pins={key: pin(path) for key, path in paths.items()})
        print(tag, rows[tag]["solver"], flush=True)
    checkpoint("STAGE0", status="PASS", source=pin(source), binary=pin(binary), cases=rows)


def crib_case(case, answer, letters, k):
    assert len(letters) == len(case["ciphertext"]) and all(len(row) >= k for row in letters)
    return case | dict(
        crib=[plain[:k] + [None] * (len(cipher) - k)
              for cipher, plain in zip(case["ciphertext"], letters, strict=True)],
        sites=[-1] * case["a"], q=[-1] * case["n"], separator_row=answer["separator_row"],
    )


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


def replay(case, found, trajectories):
    """Check the complete key, then replay each distinct physical read path."""
    a, n = case["a"], case["n"]
    q, pull, sites = (tuple(found[field]) for field in ("q", "separator_row", "sites"))
    assert sorted(q) == sorted(pull) == list(range(n))
    assert sum(i != p for i, p in enumerate(pull)) == case["width"]
    bank = set(sites)
    assert len(sites) == len(bank) == a and all(0 <= p < n and (p + 1) % n not in bank for p in bank)
    for field, actual in (("sites", sites), ("q", q), ("separator_row", pull)):
        assert all(x < 0 or x == y for x, y in zip(case[field], actual, strict=True))
    # Encode each line as site bytes to share exact checks across unused-reader completions.
    paths = tuple(bytes(sites[x] for x in line) for line in found["plaintext"])
    space = sites[-1]
    for path, clues, glyphs in zip(paths, case["crib"], case["ciphertext"], strict=True):
        assert len(path) == len(clues) == len(glyphs)
        assert all(x is None or sites[x] == path[t] for t, x in enumerate(clues))
    identity = q, pull, space, paths
    if identity in trajectories:
        return
    for path, glyphs in zip(paths, case["ciphertext"], strict=True):
        # A run of ordinary letters only changes the cyclic offset of the deck.
        deck, offset = q, 0
        for site, glyph in zip(path, glyphs, strict=True):
            assert deck[(site + offset) % n] == glyph
            offset += 1
            if site == space:
                deck = tuple(deck[(p + offset) % n] for p in pull)
                offset = 0
    if len(trajectories) < 8192:
        trajectories.add(identity)


def grade(paths, case, answer, k, near=False):
    status = read(paths["receipt"])
    total = sum(map(len, case["ciphertext"]))
    distinct = crib_cells(case, k)
    assert status["crib_cells"] == distinct
    correct = raw_correct = residuals = renaming = first = None
    count = 0
    trajectories = set()
    near_min, near_max = total, 0
    with paths["keys"].open() as stream:
        for line in stream:
            found = json.loads(line)
            replay(case, found, trajectories)
            if first is None:
                first = found
            count += 1
            if near:
                value = agreement(case, found, answer)[0]
                near_min, near_max = min(near_min, value), max(near_max, value)
    assert status["mechanical_keys"] == status["saved_witnesses"] == count
    pins = {key: pin(path) for key, path in paths.items()}
    if first is not None:
        selected = paths["keys"].with_name("selected.json")
        write(selected, first)
        pins["selected"] = pin(selected)
    if answer is not None and first is not None:
        correct, raw_correct, residuals, renaming = agreement(case, first, answer)
    if pins["keys"]["bytes"] >= 4 * 1024**2:
        compressed = paths["keys"].with_suffix(".jsonl.gz")
        with paths["keys"].open("rb") as stream, compressed.open("wb") as output:
            with gzip.GzipFile(filename="", fileobj=output, mode="wb", compresslevel=1, mtime=0) as archive:
                while block := stream.read(1024**2):
                    archive.write(block)
        pins["compressed_keys"] = pin(compressed)
    return dict(solver=status, k=k, physical_crib_letters=k * len(case["ciphertext"]),
                distinct_crib_cells=distinct, total_letters=total,
                correct_up_to_uncribbed_naming=correct, raw_character_agreement=raw_correct,
                read=correct is not None and correct >= ceil(0.98 * total),
                aligned_residual_positions_replay_certified=residuals, selected_renaming=renaming,
                all_nine_reencrypted=count > 0, independently_replayed_representatives=count,
                independently_replayed_distinct_paths=len(trajectories),
                near_key_agreement_range=[near_min, near_max] if near and count else None,
                exact_mechanical_count=status["exhausted"],
                unique_plaintext_orbit=status["exact_text_count"] and status["distinct_text_orbits_counted"] == 1,
                pins=pins)


def agreement(case, found, answer):
    fixed = {x for row in case["crib"] for x in row if x is not None} | {case["a"] - 1}
    truth = answer["plaintext"]
    correct, renaming = alignment(found["plaintext"], truth, fixed, case["a"])
    raw_correct = sum(x == y for row, target in zip(found["plaintext"], truth, strict=True)
                      for x, y in zip(row, target, strict=True))
    relabelled = [None] * case["a"]
    for x, p in enumerate(found["sites"]):
        relabelled[renaming[x]] = p
    aligned = [[renaming[x] for x in line] for line in found["plaintext"]]
    replay(case, found | {"sites": relabelled, "plaintext": aligned}, set())
    residuals = [[m, t] for m, (line, target) in enumerate(zip(aligned, truth, strict=True))
                 for t, (x, y) in enumerate(zip(line, target, strict=True)) if x != y]
    assert sum(map(len, truth)) == correct + len(residuals)
    return correct, raw_correct, residuals, renaming


@contextmanager
def native_workers(tasks, end, cap):
    waiting, running = deque(tasks), {}

    def complete():
        while waiting or running:
            while waiting and len(running) < WORKERS and awake() < end:
                free_disk()
                task = waiting.popleft()
                tag, paths, *_ = task
                if paths["receipt"].exists() and read(paths["receipt"]):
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
                    if awake() >= end + 10:
                        raise TimeoutError("Owned native child exceeded the awake deadline")
                    continue
                task = running.pop(child)
                if code:
                    raise RuntimeError(f"{task[0]} solver exited {code}: {task[1]['errors'].read_text()}")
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


def run_batch(group, tasks, k, end, freeze_commit, cap, near=False):
    path = OUT / f"{group}.json"
    result = read(path) or dict(status="IN_PROGRESS", k=k, freeze_commit=freeze_commit, cpu_cap=cap, cases={})
    if result["status"] == "COMPLETE":
        return result
    rows = result["cases"]
    native = [(tag, prepare(group, tag, case), case, answer)
              for tag, case, answer in tasks if tag not in rows]
    write(path, result)
    with native_workers(native, end, cap) as completed:
        for tag, paths, case, answer in completed:
            rows[tag] = grade(paths, case, answer, k, near=near)
            write(path, result)
            if "compressed_keys" in rows[tag]["pins"]:
                paths["keys"].unlink()
            status = rows[tag]["solver"]
            print(f"{utc()} {group} {tag}: {status['status']}, {status['cpu_seconds']:.3f} CPU s, "
                  f"{status['nodes']} nodes, {status['mechanical_keys']} keys, "
                  f"{status['candidate_space_sites_left']} candidate space sites left", flush=True)
    missing = [tag for tag, _, _ in tasks if tag not in rows]
    stopped = any(row["solver"]["cap_reason"] == "AWAKE" for row in rows.values())
    result.update(status="AWAKE_LIMIT" if missing or stopped else "COMPLETE",
                  unstarted=missing, checkpoint=clock())
    write(path, result)
    return result


def frozen_prior():
    return read(SITEHIT / "STAGE0.json")


def freeze():
    assert read(OUT / "STAGE1.json")["status"] == "PASS"
    assert not (OUT / "FREEZE.json").exists()
    files = [SOURCE, Path(__file__), *(ROOT / f"scripts/{name}.py" for name in (
        "sf1965_toys", "sf1965_fresh", "sf1965_near", "bc1958_run", "bc1958_toys",
        "bi1954_run", "sh1950_run", "ft1578_runtime", "ra1941_practice", "ra1941_model",
        "cz1760_packets", "eg1279_generator", "cd1917_intake", "fm1577_common", "nj1775_run",
        "nj1775_model", "ra1941_intake")),
        SITEHIT / "STAGE0.json", PRACTICE / "PRACTICE_FREEZE.json", OUT / "STAGE1.json",
        PRIOR / "K12.json", PRIOR / "CONTROLS.json", PRIOR / "CONTROL_RULE.json",
        *frozen_book_paths()]
    files.append(ROOT / FRAME)
    for label in DEV:
        data = frozen_prior()["plants"][label]
        files.extend(ROOT / item["path"] for item in (data["answer"], *data["packets"].values()))
    write(OUT / "FREEZE.json", dict(
        schema="sf1965-v1", files=[pin(path) for path in files], executable=pin(BINARY),
        checkpoint=clock(), law="Separator16", supplied=["space move"],
        withheld=["reader set", "space site", "reset"], workers=WORKERS, key_limit=0,
        encoding="(a) One reader variable for space lets known space positions constrain "
                 "its domain jointly with the reset and other readers before DFS.",
        propagation="Run a fixed point with the space domain. For a nonsingleton space domain, "
                    "use its union on a space read and require inequality only for a singleton. "
                    "Branch in ascending space-site order once propagation stalls.",
        ladder=LADDER, cpu_case_seconds=CASE_CPU,
        ladder_rule="Try K24 on both. Stop the study at pilot if neither reads. Otherwise try K12 "
                    "on both. Try K09 only if both K12 read. Use the shortest shared reading "
                    "rung, or the shortest rung with any read if there is no shared rung.",
        crib="Exact first k symbols per message, including spaces.",
        cells="Distinct ciphertext prefixes through position k, inclusive of the kth symbol.",
        rank_scores="Neutral zero ranks.",
        read_rule="Select first legal representative. Require at least 98 percent agreement with "
                  "the plant under one bijection of uncribbed ordinary letters shared over "
                  "all nine messages and witness replay certifying every residual. Replay every "
                  "emitted key. Report exact counts when exhausted and lower bounds when capped.",
        candidate_space_sites_left="Union of sites in witnesses and sites still unresolved at stop. "
                                   "Report separate root, witnessed and unresolved counts.",
        controls=dict(kinds=CONTROL_KINDS, each=2, cpu_seconds=CONTROL_CPU,
                      rule="All eight must run to exhaustion or the 600 CPU-second cap with "
                           "no legal key. Report CPU caps as capped. An awake-stopped case "
                           "cannot qualify. Reuse 1958 packets and shuffle preservation rule."),
        fresh=dict(plants=4, english=2, finnish=2, cpu_seconds=CASE_CPU,
                   matched_shuffles=4, shuffle_cpu_seconds=CONTROL_CPU,
                   pass_rule="Only after control pass. Push fresh 64-bit seeds before generation. "
                             "Three reads out of four are an opened feasibility pass. "
                             "Report matched shuffle outcomes separately."),
        near_miss=dict(cpu_seconds=NEAR_CPU, per_deck=10, remaining_awake_threshold=3000,
                       reduced_per_deck=5, generator="scripts/sf1965_near.py",
                       rule="Three boundary, three one-letter, two two-edit, two fork swaps on "
                            "each development deck. At under 50 awake minutes at stage start, "
                            "take one boundary, one one-letter, two two-edit and one swap. "
                            "Every legal key is a false read. Report aligned agreement and replay."),
        no_eye_run=True,
    ))


def check_freeze():
    plan = read(OUT / "FREEZE.json")
    assert plan["ladder"] == list(LADDER) and plan["cpu_case_seconds"] == CASE_CPU
    for item in plan["files"]:
        verify(item)
    if not BINARY.exists():
        compile_native(SOURCE, BINARY)
    verify(plan["executable"], BINARY)
    return pushed_commit(OUT / "FREEZE.json")


def ladder():
    commit = check_freeze()
    end = begin("STAGE2")
    prior = frozen_prior()
    shared, any_read, tried = [], [], []
    for k in LADDER:
        tasks = []
        for label in DEV:
            case, answer = load_case(prior, label, "plant")
            tasks.append((label, crib_case(case, answer, answer["plaintext"], k), answer))
        rung = run_batch(f"K{k:02}", tasks, k, end, commit, CASE_CPU)
        reads = [tag for tag, row in rung["cases"].items() if row["read"]]
        tried.append(dict(k=k, reads=reads, completion=rung["status"]))
        if reads:
            any_read.append(k)
        if len(reads) == len(DEV):
            shared.append(k)
        if rung["status"] != "COMPLETE" or (k == 24 and not reads) or (k == 12 and len(reads) < 2):
            break
    lowest = min(shared or any_read, default=None)
    checkpoint("STAGE2", status="COMPLETE" if rung["status"] == "COMPLETE" else "AWAKE_LIMIT",
               lowest_reading_k=lowest, shared=bool(shared), rungs=tried, freeze_commit=commit)


def controls():
    commit = check_freeze()
    end = begin("STAGE3")
    k = read(OUT / "STAGE2.json")["lowest_reading_k"]
    if k is None:
        checkpoint("STAGE3", status="GATED", reason="Neither K24 pilot read")
        return
    prior = frozen_prior()
    plants = {label: load_case(prior, label, "plant") for label in DEV}
    tasks, shuffles = [], {}
    for kind in CONTROL_KINDS:
        for label, (plant, answer) in plants.items():
            tag = f"{label}-{kind}"
            other = next(x for x in DEV if x != label)
            if kind == "wrong":
                case, letters = plant, plants[other][1]["plaintext"]
            else:
                case, _ = load_case(prior, label, kind)
                letters = answer["plaintext"]
            if kind == "shuffle":
                retained = all(a[:k] == b[:k] for a, b in zip(case["ciphertext"], plant["ciphertext"], strict=True))
                seed = prior["plants"][label]["seeds"]["shuffle"]
                if retained:
                    attempts = prior["plants"][label]["shuffle_attempts"]
                else:
                    case["ciphertext"], attempts = postfork_shuffle(plant, k, seed, preserve_1941=True)
                shuffles[tag] = dict(historical_packet=retained, seed=seed, attempts=attempts)
            tasks.append((tag, crib_case(case, answer, letters, k), None))
    batch = run_batch("CONTROLS", tasks, k, end, commit, CONTROL_CPU)
    rows = [row["solver"] for row in batch["cases"].values()]
    passed = len(rows) == len(tasks) and all(not row["mechanical_keys"] and
                                           (row["exhausted"] or row["cap_reason"] == "CPU") for row in rows)
    checkpoint("STAGE3", status="PASS" if passed else "FAIL", k=k, shuffles=shuffles,
               exhaustions=sum(row["status"] == "KEYLESS" for row in rows),
               caps=sum(row["status"] == "CAPPED" for row in rows),
               keyed=sum(bool(row["mechanical_keys"]) for row in rows), unstarted=batch["unstarted"])


def main():
    actions = dict(baseline=baseline, freeze=freeze, ladder=ladder, controls=controls)
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=actions)
    args = parser.parse_args()
    environment(WORK / "tmp")
    actions[args.action]()


if __name__ == "__main__":
    main()
