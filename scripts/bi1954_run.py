"""Run the opened synthetic Separator16 practice ladder for step 1954."""

from collections import deque
from contextlib import contextmanager
from math import ceil
from pathlib import Path
from time import sleep
import argparse
import subprocess

from ft1578_runtime import ROOT, awake, environment, free_disk, pin, read, utc, verify, write
from ra1941_practice import CASES, wire
from sh1950_run import COMPILE, DEV, KINDS, confirm

OUT = ROOT / "results/bankinfer_1954_20261127"
WORK = OUT / "generated"
HISTORY = ROOT / "results/sitehit_1950_20261127"
SOURCE = ROOT / "scripts/bi1954_v1.cpp"
BINARY = WORK / "bi1954-v1"
RUNG_CAPS = {"A1": 300, "A2": 600}
RUNG_SETTINGS = {
    "A1": "Unlabelled reader positions, space site and space move supplied",
    "A2": "Space site and space move supplied, with reader positions inferred",
    "B2": "Space move supplied, with a fixed portfolio over all space sites",
}


def clock():
    start = read(OUT / "START.json")
    now = awake()
    return dict(utc=utc(), awake_clock=now, elapsed_awake=now - start["start_awake"],
                free_bytes=free_disk())


def stage_deadline(stage, allowance):
    start = clock()
    overall = read(OUT / "START.json")["start_awake"] + 10800
    base = read(OUT / "START.json")["start_awake"] if stage == "STAGE0" else start["awake_clock"]
    end = min(overall - 120, base + allowance)
    if start["awake_clock"] >= end:
        raise TimeoutError(f"{stage} awake deadline reached")
    write(OUT / f"{stage}_START.json", dict(**start, deadline=end))
    return end


def paths_for(group, tag):
    base = WORK / group / tag
    base.mkdir(parents=True, exist_ok=True)
    return {name: base / filename for name, filename in (
        ("input", "input.json"), ("wire", "input.txt"), ("keys", "keys.jsonl"),
        ("receipt", "status.json"), ("progress", "progress.jsonl"), ("errors", "stderr.txt"),
    )}


def prepare(group, tag, case, ranks, bank=None):
    paths = paths_for(group, tag)
    write(paths["input"], case)
    wire(paths["wire"], case, ranks)
    if bank is not None:
        with paths["wire"].open("a") as stream:
            print(len(bank), *bank, file=stream)
    return paths


def compile_native(source, binary):
    subprocess.run([*COMPILE, str(source), "-o", str(binary)], cwd=ROOT, check=True, timeout=90)


def command(binary, paths, cap, deadline):
    return [str(binary), *(str(paths[k]) for k in ("wire", "keys", "receipt", "progress")),
            str(cap), repr(deadline), "0"]


def inputs():
    prior = read(HISTORY / "STAGE0.json")
    ranks = read(ROOT / verify(prior["rank_table"])["path"])
    return prior, ranks


def load_case(prior, label, kind):
    spec = prior["plants"][label]
    answer = read(ROOT / verify(spec["answer"])["path"])
    case = read(ROOT / verify(spec["packets"][kind])["path"])
    case["crib"] = [[None] * len(line) for line in case["ciphertext"]]
    case["separator_row"] = answer["separator_row"]
    return case, answer


def run_intake():
    end = stage_deadline("STAGE0", 1200)
    base_source = ROOT / "scripts/sh1950_v1.cpp"
    verify(read(HISTORY / "STAGE1.json")["source"], base_source)
    binary = WORK / "sh1950-v1"
    compile_native(base_source, binary)
    prior, ranks = inputs()
    old = read(HISTORY / "RUNG_A.json")["cases"]
    cases = {}
    for label, kind in (("EN1", "plant"), ("FI1", "plant"), ("EN1", "shuffle")):
        tag = f"{label}-{kind}"
        case, answer = load_case(prior, label, kind)
        case["sites"] = answer["sites"]
        paths = prepare("intake", tag, case, ranks[label[:2].lower()])
        expected = old[tag]
        for name in ("input", "wire"):
            verify(expected["pins"][name], paths[name])
        subprocess.run(command(binary, paths, 600, end), cwd=ROOT, check=True, timeout=60)
        status, keys = confirm(paths, case)
        verify(expected["pins"]["keys"], paths["keys"])
        for key in ("nodes", "status", "mechanical_keys", "labelled_keys", "tree_cells"):
            assert status[key] == expected["solver"][key], (tag, key, status[key])
        if kind == "plant":
            assert len(keys) == 1 and keys[0]["plaintext"] == answer["plaintext"]
        cases[tag] = dict(solver=status, files={k: pin(paths[k]) for k in ("input", "wire", "keys")})
    write(OUT / "STAGE0.json", dict(status="PASS", source=pin(base_source), binary=pin(binary),
                                    cases=cases, finish=clock()))


def name_alignment(found, planted, a):
    """Find a single best ordinary-letter bijection across every message."""
    from scipy.optimize import linear_sum_assignment
    matrix = [[0] * (a - 1) for _ in range(a - 1)]
    both_spaces = 0
    for line, target in zip(found, planted, strict=True):
        for x, y in zip(line, target, strict=True):
            if x < a - 1 and y < a - 1:
                matrix[x][y] += 1
            elif x == y:
                both_spaces += 1
    rows, columns = linear_sum_assignment(matrix, maximize=True)
    mapping = list(range(a))
    for r, c in zip(rows, columns, strict=True):
        mapping[r] = int(c)
    agreement = both_spaces + sum(matrix[r][c] for r, c in zip(rows, columns, strict=True))
    return agreement, mapping


@contextmanager
def run_cases(tasks, cap, deadline):
    active = {}
    waiting = deque(tasks)

    def completed():
        while waiting or active:
            while waiting and len(active) < 2:
                if clock()["awake_clock"] >= deadline:
                    waiting.clear()
                    break
                task = waiting.popleft()
                tag, _, paths, *_ = task
                with paths["errors"].open("w") as errors:
                    child = subprocess.Popen(command(BINARY, paths, cap, deadline),
                                             cwd=ROOT, stderr=errors)
                active[child] = task
            finished = [(child, code) for child in active if (code := child.poll()) is not None]
            for child, code in finished:
                task = active.pop(child)
                if code:
                    raise RuntimeError(f"{task[0]} native exit {code}: "
                                       f"{task[2]['errors'].read_text().strip()}")
                yield task
            if active and not finished:
                sleep(0.2)

    try:
        yield completed()
    finally:
        for child in active:
            if child.poll() is None:
                child.terminate()
        for child in active:
            try:
                child.wait(timeout=5)
            except subprocess.TimeoutExpired:
                child.kill()
                child.wait()


def grade(paths, case, answer, bank, cap, compact):
    status, keys = confirm(paths, case)
    assert status["mechanical_keys"] == len(keys)
    if bank is not None:
        assert all(set(key["sites"]) == set(bank) for key in keys)
    total = sum(map(len, case["ciphertext"]))
    scores = [] if answer is None else [
        name_alignment(key["plaintext"], answer["plaintext"], case["a"])[0] for key in keys
    ]
    picked = scores[0] if scores else None
    if compact:
        status = {k: status[k] for k in ("status", "cap_reason", "exhausted", "cpu_seconds",
                  "first_key_cpu_seconds", "nodes", "mechanical_keys", "peak_bound_read_sites")}
    return dict(solver=status, cpu_cap_seconds=cap, read=picked is not None and
                picked >= ceil(0.98 * total), selected_correct_up_to_naming=picked,
                selected_residuals_replay_certified=None if picked is None else total - picked,
                exact_up_to_naming_keys=scores.count(total),
                replay_equivalent_keys=len(keys) if answer is not None else None,
                other_named_orbits=len(scores) - scores.count(total),
                independently_replayed_witnesses=len(keys),
                pins={k: pin(paths[k]) for k in ("input", "wire", "keys", "receipt")})


def freeze_b2():
    assert read(OUT / "A2.json")["status"] == "PASS", "B2 requires A2 to pass"
    assert not (OUT / "B2_FREEZE.json").exists()
    checkpoint = clock()
    a2 = read(OUT / "A2.json")
    solve_times = {label: a2["cases"][f"{label}-plant"]["solver"]["first_key_cpu_seconds"]
                   for label in DEV}
    write(OUT / "B2_FREEZE.json", dict(
        files=[pin(p) for p in (OUT / "A2.json", SOURCE, BINARY, Path(__file__))],
        checkpoint=checkpoint, first_key_cpu_seconds=solve_times,
        cap_cpu_seconds=min(30, max(5, 5 * max(solve_times.values()))),
        branch_order=list(range(83)), cases=list(a2["cases"]), workers=2,
        selection="First legal witness in solver order, graded by best one-to-one ordinary renaming",
        pass_rule="Both true branches read, every wrong-branch key replays the original ciphertext, "
                  "and no null branch finds a legal key",
    ))


def b2_freeze_pushed():
    location = str((OUT / "B2_FREEZE.json").relative_to(ROOT))
    commit = subprocess.check_output(["git", "log", "-1", "--format=%H", "--", location],
                                     cwd=ROOT, text=True).strip()
    assert commit, "Commit and push B2_FREEZE.json before running B2"
    subprocess.run(["git", "diff", "--exit-code", commit, "--", location],
                   check=True, cwd=ROOT)
    subprocess.run(["git", "fetch", "origin", "main"], cwd=ROOT, check=True, timeout=60)
    subprocess.run(["git", "merge-base", "--is-ancestor", commit, "FETCH_HEAD"],
                   check=True, cwd=ROOT)
    return commit


def b2_summary(cases, site_by_label):
    summary = {}
    for tag, true_site in site_by_label.items():
        rows = {int(site): row for site, row in cases[tag].items()}
        wrong = [row for site, row in rows.items() if site != true_site and
                 row["solver"]["mechanical_keys"]]
        summary[tag] = dict(
            branches_finished=len(rows), true_site=true_site,
            true_branch_read=true_site in rows and rows[true_site]["read"],
            legal_branches=sum(r["solver"]["mechanical_keys"] > 0 for r in rows.values()),
            wrong_or_null_legal_branches=len(wrong),
            wrong_branch_keys=sum(r["solver"]["mechanical_keys"] for r in wrong),
            wrong_branch_replay_equivalent_keys=sum(r["replay_equivalent_keys"] or 0 for r in wrong),
            wrong_branch_other_named_orbits=sum(r["other_named_orbits"] for r in wrong),
            keyless_exhaustions=sum(r["solver"]["status"] == "KEYLESS" for r in rows.values()),
            caps=sum(r["solver"]["status"] == "CAPPED" for r in rows.values()),
            awake_limited=sum(r["solver"]["cap_reason"] == "AWAKE" for r in rows.values()),
        )
    return summary


def run_rung(rung):
    end = stage_deadline(rung, 10800)
    validation = read(OUT / "STAGE1.json")
    assert validation["status"] == "PASS"
    verify(validation["binary"], BINARY)
    verify(validation["source"], SOURCE)
    if rung == "A2":
        assert read(OUT / "A1.json")["status"] in ("PASS", "FAIL")
    b2 = rung == "B2"
    if b2:
        freeze = read(OUT / "B2_FREEZE.json")
        assert read(OUT / "A2.json")["status"] == "PASS" and freeze
        frozen_commit = b2_freeze_pushed()
        for spec in freeze["files"]:
            verify(spec)
        cap = freeze["cap_cpu_seconds"]
    else:
        cap = RUNG_CAPS[rung]

    prior = read(HISTORY / "STAGE0.json")
    cases, tasks, true_sites = {}, [], {}
    for branch in freeze["branch_order"] if b2 else (None,):
        for kind in KINDS:
            for label in DEV:
                tag = f"{label}-{kind}"
                case, answer = load_case(prior, label, kind)
                space = answer["sites"][-1] if branch is None else branch
                case["sites"] = [-1] * (case["a"] - 1) + [space]
                bank = sorted(answer["sites"]) if rung == "A1" else None
                task_tag = f"{tag}/{branch:02}" if b2 else tag
                ranks = [[0] * case["a"]] * (case["a"] + 1)**2
                paths = prepare(rung, task_tag, case, ranks, bank)
                tasks.append((tag, branch, paths, case, answer if kind == "plant" else None, bank))
                true_sites[tag] = answer["sites"][-1] if kind == "plant" else None
                if b2:
                    cases.setdefault(tag, {})

    receipt = dict(status="IN_PROGRESS", supplied=RUNG_SETTINGS[rung], letters_supplied=0,
                   cap_cpu_seconds=cap, start=read(OUT / f"{rung}_START.json"))
    if b2:
        receipt["freeze_commit"] = frozen_commit
    else:
        receipt["cases"] = cases
    result_path = OUT / f"{rung}.json"
    write(result_path, receipt)
    with run_cases(tasks, cap, end) as completed:
        for tag, branch, paths, case, answer, bank in completed:
            row = grade(paths, case, answer, bank, cap, b2)
            if b2:
                cases[tag][str(branch)] = row
                write(OUT / f"B2_{tag}.json", cases[tag])
            else:
                cases[tag] = row
                write(result_path, receipt)
            status = row["solver"]
            print(f"{utc()} {rung} {tag} {'' if branch is None else branch}: "
                  f"{status['status']}, {status['cpu_seconds']:.3f} CPU s, "
                  f"{status['nodes']} nodes, {status['mechanical_keys']} keys", flush=True)

    if b2:
        summaries = b2_summary(cases, true_sites)
        receipt["branch_counts"] = summaries
        receipt["branch_receipts"] = {
            tag: pin(OUT / f"B2_{tag}.json") for tag, rows in cases.items() if rows
        }
        passed = all(
            (row["true_branch_read"] and row["wrong_branch_keys"] ==
             row["wrong_branch_replay_equivalent_keys"]) if true_sites[tag] is not None else
            not row["legal_branches"] for tag, row in summaries.items()
        )
        complete = all(s["branches_finished"] == len(freeze["branch_order"]) and
                       not s["awake_limited"] for s in summaries.values())
    else:
        complete = len(cases) == len(tasks) and not any(
            row["solver"]["cap_reason"] == "AWAKE" for row in cases.values())
        passed = complete and all(cases[f"{label}-plant"]["read"] for label in DEV) and not any(
            row["solver"]["mechanical_keys"] for tag, row in cases.items() if not tag.endswith("-plant"))
    receipt.update(status=("PASS" if passed else "FAIL") if complete else "AWAKE_LIMIT",
                   finish=clock())
    write(result_path, receipt)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("intake", "validate", "A1", "A2", "freeze-B2", "B2"))
    stage = parser.parse_args().stage
    environment(WORK)
    try:
        if stage == "intake":
            run_intake()
        elif stage == "validate":
            from bi1954_toys import run_validation
            run_validation()
        elif stage == "freeze-B2":
            freeze_b2()
        else:
            run_rung(stage)
    except Exception as exc:
        write(OUT / f"{stage}_STOP.json", dict(error=repr(exc), finish=clock()))
        raise


if __name__ == "__main__":
    main()
