"""Run and grade the opened Separator16 crib ladder for step 1958."""

import argparse
from collections import deque
from contextlib import contextmanager
from math import ceil
from pathlib import Path
import shutil
import subprocess
from time import sleep

from bi1954_run import command, compile_native, inputs, load_case
from ft1578_runtime import ROOT, awake, environment, free_disk, pin, read, utc, verify, write
from ra1941_practice import FRAME, prefix_lengths, shuffle_match, supply_positions, wire, witness
from sh1950_run import confirm

OUT = ROOT / "results/bankcrib_1958_20261127"
WORK = OUT / "generated"
SOURCE = ROOT / "scripts/bc1958_v1.cpp"
BINARY = WORK / "bc1958-v1"
BASE = ROOT / "results/bankinfer_1954_20261127"
SITEHIT = ROOT / "results/sitehit_1950_20261127"
PRACTICE = ROOT / "results/recoverafter_1941_20261127"
RECIPE = ROOT.parent / "NoitaEyePuzzle-lane3/results/eyesupply_1884_20261127/RECIPE.json"
DEV = ("EN1", "FI1")
LADDER = (48, 24, 12, 6)
CAP = 600
WORKERS = 2
CONTROL_KINDS = ("W4", "L1249", "shuffle", "wrong")
RULE = "Supply the exact first k letters of every message, including spaces."


def clock():
    start = read(OUT / "START.json")
    now = awake()
    return dict(utc=utc(), awake_clock=now, elapsed_awake=round(now - (start["start_awake"] - 25), 3),
                free_bytes=free_disk())


def overall_end():
    start = read(OUT / "START.json")
    # Count from the first UTC clock reading, before the monotonic record.
    return start["start_awake"] + start["hard_awake_seconds"] - 25


def stage(name, allowance=None):
    now = clock()
    base = read(OUT / "START.json")["start_awake"] - 25 if name == "STAGE0" else now["awake_clock"]
    end = min(overall_end() - 120, base + allowance) if allowance else overall_end() - 120
    if now["awake_clock"] >= end:
        raise TimeoutError(f"{name} awake limit reached")
    write(OUT / f"{name}_START.json", dict(**now, deadline=end))
    return end


def prepare(group, tag, case, ranks, bank=None):
    folder = WORK / group / tag
    folder.mkdir(parents=True, exist_ok=True)
    paths = {key: folder / filename for key, filename in (
        ("input", "input.json"), ("wire", "input.txt"), ("keys", "keys.jsonl"),
        ("receipt", "status.json"), ("progress", "progress.jsonl"), ("errors", "stderr.txt"),
    )}
    write(paths["input"], case)
    wire(paths["wire"], case, ranks)
    if bank is not None:
        with paths["wire"].open("a") as stream:
            print(len(bank), *bank, file=stream)
    return paths


def baseline():
    end = stage("STAGE0", 20 * 60)
    source = ROOT / "scripts/bi1954_v1.cpp"
    verify(read(BASE / "STAGE1.json")["source"], source)
    binary = WORK / "bi1954-v1"
    compile_native(source, binary)
    prior, _ = inputs()
    expected = read(BASE / "A1.json")["cases"]
    cases = {}
    for label, kind in (("EN1", "plant"), ("FI1", "plant"), ("EN1", "shuffle")):
        tag = f"{label}-{kind}"
        case, answer = load_case(prior, label, kind)
        case["sites"] = [-1] * (case["a"] - 1) + [answer["sites"][-1]]
        bank = sorted(answer["sites"])
        paths = prepare("intake", tag, case, zero_ranks(case), bank)
        for name in ("input", "wire"):
            verify(expected[tag]["pins"][name], paths[name])
        subprocess.run(command(binary, paths, 300, end), cwd=ROOT, check=True, timeout=60)
        status, keys = confirm(paths, case)
        verify(expected[tag]["pins"]["keys"], paths["keys"])
        for name in ("nodes", "status", "mechanical_keys"):
            assert status[name] == expected[tag]["solver"][name], (tag, name)
        cases[tag] = dict(cpu_seconds=status["cpu_seconds"], nodes=status["nodes"],
                          keys=len(keys), key_digest=pin(paths["keys"])["sha256"])
    write(OUT / "STAGE0.json", dict(status="PASS", source=pin(source), binary=pin(binary),
                                    cases=cases, checkpoint=clock(), first_wire_check=(
        "Stopped before launch on a packet digest mismatch. Restored the A1 wire's "
        "explicit space-site field and neutral rank table, then matched all pins.")))
    print("Stage 0 reproduced exact input and key digests, outcomes and nodes", flush=True)


def zero_ranks(case):
    a = case["a"]
    return [[0] * a] * (a + 1)**2


def frozen_book_paths():
    return [SITEHIT / "generated" / f"pg{spec['id']}.txt"
            for spec in read(PRACTICE / "PRACTICE_FREEZE.json")["book_pins"].values()]


def freeze():
    assert read(OUT / "STAGE1.json")["status"] == "PASS"
    assert not (OUT / "FREEZE.json").exists()
    stage("STAGE2")
    historical = read(SITEHIT / "STAGE0.json")
    recipe = read(RECIPE)["crib"]
    known = {label: historical["plants"][label] for label in DEV}
    practice_paths = [ROOT / item["path"] for label in DEV for item in (
        known[label]["answer"], *known[label]["packets"].values())]
    sources = [
        SOURCE, Path(__file__).resolve(), ROOT / "scripts/bc1958_toys.py",
        ROOT / "scripts/bc1958_fresh.py", ROOT / "scripts/bi1954_run.py",
        ROOT / "scripts/sh1950_run.py", ROOT / "scripts/ft1578_runtime.py",
        ROOT / "scripts/ra1941_practice.py", ROOT / "scripts/ra1941_model.py",
        ROOT / "scripts/cz1760_packets.py", ROOT / "scripts/eg1279_generator.py",
        ROOT / FRAME, PRACTICE / "PRACTICE_FREEZE.json", SITEHIT / "STAGE0.json",
        BASE / "A1.json", OUT / "STAGE1.json",
    ]
    files = [pin(path) for path in [*sources, *practice_paths, *frozen_book_paths()]]
    write(OUT / "FREEZE.json", dict(
        schema="bc1958-v1", files=files, executable=pin(BINARY), checkpoint=clock(),
        law="Separator16", supplied=["space site", "space move"], withheld=["reader bank", "reset"],
        ladder=LADDER, cpu_cap_seconds=CAP, workers=WORKERS, key_limit=0,
        crib=RULE, count="Unique ciphertext prefixes through the kth position across nine messages.",
        recipe=dict(pin=pin(RECIPE), consulted_field="crib.rule", background=recipe["rule"]),
        rank_scores="Neutral zero table, as in bi1954-v1",
        selection="First legal representative in native order. Grade by maximum agreement under "
                  "one bijection across all messages, fixing the space and every crib name. "
                  "Independently replay all emitted keys and the renamed selected key.",
        read_rule="At least 98% correct with the allowed renaming; every residual is certified "
                  "by exact replay. Report all found mechanical representatives and plaintext "
                  "orbits modulo renaming outside the crib; cap counts are lower bounds.",
        ladder_rule="Both plants must read to descend; stop at the first failed rung. "
                    "Proceed to controls only if a shared reading rung was reached.",
        controls=dict(kinds=CONTROL_KINDS, per_plant=True,
                      rule="All eight must exhaust with zero legal keys. A cap is inconclusive.",
                      shuffle="Use the pinned step 1954 shuffle when it preserves the whole crib. "
                              "Otherwise replay the step 1941 shuffle with the original seed and "
                              "the union of its original 120 cells and the per-message crib."),
        fresh=dict(labels=["EN1", "EN2", "FI1", "FI2"], count=4, pass_at=3,
                   rule="Draw independent 64-bit source, bank, move and shuffle seeds for each "
                        "case after the freeze is pushed and controls pass. Push seeds before "
                        "generation. Reuse the four public books and step 1941 generator and "
                        "match one post-fork shuffle per plant, preserving each whole crib. "
                        "Three of four reads count as an opened feasibility pass only. "
                        "Report all nulls and any caps separately."),
        no_eye_run=True,
    ))


def pushed_commit(path):
    relative = str(path.relative_to(ROOT))
    commit = subprocess.check_output(["git", "log", "-1", "--format=%H", "--", relative],
                                     cwd=ROOT, text=True).strip()
    assert commit, f"Commit and push {relative} first"
    subprocess.run(["git", "diff", "--exit-code", commit, "--", relative], cwd=ROOT, check=True)
    subprocess.run(["git", "fetch", "origin", "main"], cwd=ROOT, check=True, timeout=90)
    subprocess.run(["git", "merge-base", "--is-ancestor", commit, "FETCH_HEAD"], cwd=ROOT, check=True)
    return commit


def check_freeze():
    plan = read(OUT / "FREEZE.json")
    assert plan["ladder"] == list(LADDER) and plan["cpu_cap_seconds"] == CAP
    for spec in plan["files"]:
        verify(spec)
    if not BINARY.exists():
        compile_native(SOURCE, BINARY)
    verify(plan["executable"], BINARY)
    return pushed_commit(OUT / "FREEZE.json")


def crib_case(case, answer, letters, k):
    assert len(case["ciphertext"]) == len(letters)
    assert all(len(row) >= k for row in letters)
    case["crib"] = [plain[:k] + [None] * (len(cipher) - k)
                    for cipher, plain in zip(case["ciphertext"], letters, strict=True)]
    case["sites"] = [-1] * (case["a"] - 1) + [answer["sites"][-1]]
    case["separator_row"] = answer["separator_row"]
    return case


def crib_cells(case, k):
    return len({tuple(row[:i]) for row in case["ciphertext"] for i in range(1, k + 1)})


def alignment(found, truth, fixed, a):
    from scipy.optimize import linear_sum_assignment

    free = sorted(set(range(a)) - fixed)
    index = {x: i for i, x in enumerate(free)}
    counts = [[0] * len(free) for _ in free]
    correct = 0
    for line, target in zip(found, truth, strict=True):
        for x, y in zip(line, target, strict=True):
            if x in index and y in index:
                counts[index[x]][index[y]] += 1
            elif x == y:
                correct += 1
    mapping = list(range(a))
    if free:
        rows, cols = linear_sum_assignment(counts, maximize=True)
        for i, j in zip(rows, cols, strict=True):
            mapping[free[i]] = free[j]
            correct += counts[i][j]
    return correct, mapping


def grade(paths, case, answer, k):
    status, keys = confirm(paths, case)
    assert status["mechanical_keys"] == len(keys)
    distinct = crib_cells(case, k)
    assert status["crib_cells"] == distinct
    total = sum(map(len, case["ciphertext"]))
    correct, residuals, renaming = None, None, None
    if answer is not None and keys:
        fixed = {x for line in case["crib"] for x in line if x is not None} | {case["a"] - 1}
        selected = keys[0]
        correct, renaming = alignment(selected["plaintext"], answer["plaintext"], fixed, case["a"])
        relabelled = [None] * case["a"]
        for x, site in enumerate(selected["sites"]):
            relabelled[renaming[x]] = site
        aligned = selected | {"sites": relabelled,
                              "plaintext": [[renaming[x] for x in line]
                                            for line in selected["plaintext"]]}
        assert witness(case, aligned) == total
        residuals = [[m, t] for m, (line, target) in
                     enumerate(zip(aligned["plaintext"], answer["plaintext"], strict=True))
                     for t, (x, y) in enumerate(zip(line, target, strict=True)) if x != y]
        assert correct + len(residuals) == total
    return dict(
        solver=status, k=k, physical_crib_letters=k * len(case["ciphertext"]),
        distinct_crib_cells=distinct, total_letters=total, correct_up_to_uncribbed_naming=correct,
        read=correct is not None and correct >= ceil(0.98 * total),
        aligned_residual_positions_replay_certified=residuals, selected_renaming=renaming,
        independently_replayed_representatives=len(keys),
        exact_mechanical_count=status["exhausted"],
        unique_plaintext_orbit=status["exact_text_count"] and status["distinct_text_orbits_counted"] == 1,
        pins={key: pin(path) for key, path in paths.items()},
    )


@contextmanager
def native_workers(tasks, end):
    waiting, running = deque(tasks), {}

    def complete():
        while waiting or running:
            while waiting and len(running) < WORKERS:
                if awake() >= end:
                    raise TimeoutError("Awake deadline reached before dispatch")
                free_disk()
                task = waiting.popleft()
                tag, paths, *_ = task
                if paths["receipt"].exists():
                    yield task
                    continue
                with paths["errors"].open("w") as errors:
                    child = subprocess.Popen(command(BINARY, paths, CAP, end),
                                             cwd=ROOT, stderr=errors)
                running[child] = task
            for child in list(running):
                code = child.poll()
                if code is None:
                    continue
                task = running.pop(child)
                if code:
                    raise RuntimeError(f"{task[0]} solver exit {code}: "
                                       f"{task[1]['errors'].read_text().strip()}")
                yield task
            if running:
                sleep(1)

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


def run_batch(group, tasks, k, end, freeze_commit):
    path = OUT / f"{group}.json"
    result = read(path) or dict(status="IN_PROGRESS", k=k, freeze_commit=freeze_commit, cases={})
    if result["status"] == "COMPLETE":
        return result
    rows = result["cases"]
    native = []
    for tag, case, answer in tasks:
        if tag not in rows:
            paths = prepare(group, tag, case, zero_ranks(case))
            native.append((tag, paths, case, answer))
    write(path, result)
    with native_workers(native, end) as completed:
        for tag, paths, case, answer in completed:
            rows[tag] = grade(paths, case, answer, k)
            write(path, result)
            status = rows[tag]["solver"]
            print(f"{utc()} {group} {tag}: {status['status']}, "
                  f"{status['cpu_seconds']:.3f} CPU s, {status['nodes']} nodes, "
                  f"{status['mechanical_keys']} keys, {status['peak_bound_read_sites']} bound sites",
                  flush=True)
    result.update(status="COMPLETE", checkpoint=clock())
    write(path, result)
    return result


def ladder():
    commit = check_freeze()
    end = read(OUT / "STAGE2_START.json")["deadline"]
    prior = read(SITEHIT / "STAGE0.json")
    lowest, tried = None, []
    for k in LADDER:
        tasks = []
        for label in DEV:
            case, answer = load_case(prior, label, "plant")
            tasks.append((label, crib_case(case, answer, answer["plaintext"], k), answer))
        rung = run_batch(f"K{k:02}", tasks, k, end, commit)
        passed = all(row["read"] for row in rung["cases"].values())
        tried.append(dict(k=k, reads_both=passed))
        if not passed:
            break
        lowest = k
    write(OUT / "STAGE2.json", dict(lowest_reading_k=lowest, rungs=tried, status="COMPLETE",
                                    freeze_commit=commit, checkpoint=clock()))


def postfork_shuffle(case, k, seed, preserve_1941=False):
    cipher = case["ciphertext"]
    fixed = {(m, t) for m in range(len(cipher)) for t in range(k)}
    if preserve_1941:
        fixed.update(supply_positions(cipher)[:120])
    return shuffle_match(cipher, sorted(fixed), prefix_lengths(cipher), seed)


def controls():
    commit = check_freeze()
    end = stage("STAGE3")
    lowest = read(OUT / "STAGE2.json")["lowest_reading_k"]
    if lowest is None:
        write(OUT / "STAGE3.json", dict(status="GATED", reason="No shared reading rung",
                                       checkpoint=clock()))
        return
    k = lowest
    prior = read(SITEHIT / "STAGE0.json")
    plants = {label: load_case(prior, label, "plant") for label in DEV}
    tasks, shuffle_info = [], {}
    for kind in CONTROL_KINDS:
        for label, (plant, answer) in plants.items():
            tag = f"{label}-{kind}"
            other = next(x for x in DEV if x != label)
            if kind == "wrong":
                case, text = plant.copy(), plants[other][1]["plaintext"]
            else:
                case, _ = load_case(prior, label, kind)
                text = answer["plaintext"]
            if kind == "shuffle":
                retained = all(a[:k] == b[:k] for a, b in
                               zip(case["ciphertext"], plant["ciphertext"], strict=True))
                seed = prior["plants"][label]["seeds"]["shuffle"]
                if retained:
                    attempts = prior["plants"][label]["shuffle_attempts"]
                else:
                    case["ciphertext"], attempts = postfork_shuffle(plant, k, seed, preserve_1941=True)
                shuffle_info[tag] = dict(historical_packet=retained, seed=seed, attempts=attempts)
            tasks.append((tag, crib_case(case, answer, text, k), None))
    batch = run_batch("CONTROLS", tasks, k, end, commit)
    rows = batch["cases"]
    passed = all(row["solver"]["exhausted"] and not row["solver"]["mechanical_keys"]
                 for row in rows.values())
    write(OUT / "STAGE3.json", dict(status="PASS" if passed else "FAIL", k=k, cases=len(rows),
                                    shuffles=shuffle_info, checkpoint=clock()))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["baseline", "freeze", "ladder", "controls"])
    args = parser.parse_args()
    environment(WORK / "tmp")
    {"baseline": baseline, "freeze": freeze, "ladder": ladder, "controls": controls}[args.action]()


if __name__ == "__main__":
    main()
