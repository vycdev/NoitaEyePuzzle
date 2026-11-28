"""Freeze and run the K24 synthetic support-membership pilot."""

import argparse
from collections import deque
import json
from random import Random
from statistics import median
import subprocess
from time import sleep

from bc1958_run import load_case
from cc1976_run import check_witness, explicit_clues
from ft1578_runtime import ROOT, awake, environment, pin, read, verify, write
from sb1982_opening import prefix_bridges
from sb1982_run import (BINARY, OUT, PREVIOUS, SOURCE, WORK, begin, case_paths, checkpoint,
                        check_launch, command, make_packet, native, prepare_branch, verify_archive)
from sf1965_run import agreement
from su1981_run import SH, move_support

DECKS = ("EN1", "FI1")
FREEZE = OUT / "PILOT_FREEZE.json"
PER_LADDER = 600
PER_PROFILE = 120
KEY_LIMIT = 1
WORKERS = 2


def plant(label, kind="plant"):
    return load_case(read(SH / "STAGE0.json"), label, kind)


def ladder_cases():
    for label in DECKS:
        original, answer = plant(label)
        support = move_support(answer["separator_row"])
        outside = sorted(set(range(original["n"])) - set(support))
        packet, truth = make_packet(original["ciphertext"], answer["plaintext"],
                                    original["n"], original["a"], 16, 24, "pattern")
        bridges = prefix_bridges(packet)
        for k in (1, 2):
            rng = Random(f"sb1982-v1/{label}/full/{k}")
            draws = set()
            while len(draws) < 10:
                inside = tuple(sorted(set(support) - set(rng.sample(support, k)) |
                                      set(rng.sample(outside, k))))
                if inside in draws:
                    continue
                draws.add(inside)
                yield (f"{label}-wrong{k}-{len(draws):02}", packet | {
                    "support_in": list(inside),
                    "support_out": sorted(set(range(packet["n"])) - set(inside)),
                }, truth, bridges, PER_PROFILE, f"wrong{k}")
        rng = Random(f"sb1982-v1/{label}/partial-wrong")
        bad_eight = sorted(rng.sample(support, 7) + rng.sample(outside, 1))
        yield (f"{label}-partial-wrong", packet | {"support_in": bad_eight},
               truth, bridges, PER_PROFILE, "partial-wrong")
        for s in (12, 8, 4):
            rng = Random(f"sb1982-v1/{label}/s{s}")
            inside = sorted(rng.sample(support, s))
            yield (f"{label}-s{s}", packet | {"support_in": inside}, truth, bridges,
                   PER_LADDER, f"s{s}")


def committed(path, end):
    relative = str(path.relative_to(ROOT))
    commit = native(["git", "log", "-1", "--format=%H", "--", relative], end,
                    stdout=subprocess.PIPE, text=True).stdout.strip()
    assert commit, f"Commit and push {relative} before execution"
    native(["git", "diff", "--exit-code", commit, "--", relative], end)
    native(["git", "fetch", "origin", "main"], min(end, awake() + 90))
    native(["git", "merge-base", "--is-ancestor", commit, "FETCH_HEAD"], end)
    return commit


def case_definition(folder, case):
    tag, packet, _, bridges, cap, arm = case
    paths = prepare_branch(folder / tag, packet, bridges)
    return dict(tag=tag, arm=arm, cap=cap, support_in=packet["support_in"],
                support_out=packet["support_out"],
                pins={key: pin(paths[key]) for key in ("wire", "input")})


def freeze(end):
    assert not FREEZE.exists()
    toys = read(OUT / "TOYS.json")
    assert toys["status"] == "PASS" and toys["comparisons"] == 48
    verify(toys["binary"])
    verify(toys["source"])
    intake = verify_archive()
    source_names = ("sb1982_run.py", "sb1982_toys.py", "sb1982_pilot.py", "sb1982_opening.py",
                    "ss1981_score.py", "su1981_run.py", "su1981_toys.py", "sf1965_run.py",
                    "cc1976_run.py", "bc1958_run.py", "ft1578_runtime.py", "jl1966_cases.py")
    sources = [pin(ROOT / "scripts" / name) for name in source_names]
    cases = []
    for case in ladder_cases():
        check_launch(end)
        cases.append(case_definition(WORK / "pilot", case))
    dependencies = [pin(OUT / f"{name}.json") for name in ("STAGE0", "TOYS")]
    write(FREEZE, dict(
        solver="sb1982-v1", k=24, crib="equality pattern and spaces, first 24 cells per message",
        source=pin(SOURCE), binary=pin(BINARY), sources=sources,
        input_pins=intake["synthetic_inputs"], prior_protocol=pin(PREVIOUS / "FREEZE.json"),
        validation=dependencies, cases=cases, workers=WORKERS, key_limit=KEY_LIMIT,
        stage_awake_seconds=4500, hard_awake_seconds=10800, launch_floor_bytes=6 << 30,
        construction=("For each deck, sample ten distinct full supports per replacement distance 1 and 2. "
                      "For the eight-member refutation probe supply seven true in-cards and one outside "
                      "card, with no supplied out-cards. Draw each ladder rung independently and "
                      "uniformly from the true support. Seed strings are in the runner."),
        constraints=("Out cards are fixed and exactly 16 cards move. Preserve the step 1981 arrow, "
                     "path, reset and reader propagation. Ordinary-run relative reader domains use "
                     "exact step 1981 ranker geometry. Within a selected pair of components, combine "
                     "all one-space equalities and inequalities, check partial bijections and touch "
                     "counts, and propagate required or excluded membership and common-arrow targets. "
                     "Select every same-component group and every group with at least one equal glyph. "
                     "The statistical log odds only guide order."),
        search=("Probe each legal space site, visit narrower remaining support bounds first, then "
                "smaller reset domains, larger supplied-card score and ascending site. For each "
                "unresolved card, prefer larger exact support-demand weight, then larger relative "
                "score, more path touches and smaller relative site. Branch in before out. "
                "Descendants of a contradictory node are pruned. No learned clauses are shared "
                "between nodes. Resume the original arrow and suffix search when membership is fixed. "
                "When sampling one witness with no supplied coordinates use space zero as a rotation gauge."),
        grading=("Select the first exact mechanical witness. Hash all terminal outputs before "
                 "grading, then independently re-encrypt every witness and score a single bijective "
                 "renaming anchored by the crib and space. No early reranking on the answers."),
        gate=("Run all six ladder cases. Stage 2 requires at least one exact 1027/1027 "
              "independently re-encrypting read at s=8. A keyless result requires exhaustion; "
              "CPU or awake caps leave feasibility unresolved. No Eye run or owner-gate credit."),
    ))
    print(f"Froze {len(cases)} K24 pilot cases", flush=True)


def supervise(folder, cases, end):
    """Launch at most two owned native searches and always reap them."""
    pending = deque(cases)
    active = {}
    outcomes = {}
    try:
        while pending or active:
            while pending and len(active) < WORKERS and awake() < end - 3:
                case = pending.popleft()
                tag = case["tag"]
                paths = case_paths(folder / tag)
                for spec in case["pins"].values():
                    verify(spec)
                if paths["receipt"].exists() and read(paths["receipt"]) is not None:
                    outcomes[tag] = {"paths": paths, "cpu_cap": case["cap"]}
                    continue
                check_launch(end)
                with paths["errors"].open("w") as errors:
                    child = subprocess.Popen(command(BINARY, paths, case["cap"], end - 2,
                                                     KEY_LIMIT), cwd=ROOT, stderr=errors)
                active[tag] = child, paths, case["cap"]
            if not active:
                break
            for tag, (child, paths, cap) in list(active.items()):
                exit_code = child.poll()
                if exit_code is not None:
                    status = read(paths["receipt"]) if exit_code == 0 else None
                    error = None if status else f"Native exit {exit_code}"
                    outcomes[tag] = {"paths": paths, "cpu_cap": cap, "error": error}
                    del active[tag]
            if awake() >= end:
                break
            if active:
                sleep(min(1, max(0, end - awake())))
    finally:
        for tag, (child, paths, cap) in active.items():
            if child.poll() is None:
                child.kill()
            child.wait()
            outcomes[tag] = {"paths": paths, "cpu_cap": cap, "error": "Awake deadline"}
    for case in pending:
        outcomes[case["tag"]] = {"error": "Awake deadline before launch", "cpu_cap": case["cap"]}
    return outcomes


def grade_branch(paths, truth):
    packet = read(paths["input"])
    status = read(paths["receipt"])
    best, count = None, 0
    for line in paths["keys"].read_text().splitlines():
        key = json.loads(line)
        touched = set(move_support(key["separator_row"]))
        assert len(touched) == packet["width"]
        assert set(packet["support_in"]) <= touched and not set(packet["support_out"]) & touched
        check_witness(packet, key, set())
        count += 1
        if truth is not None:
            n_correct, _, _, renaming = agreement(explicit_clues(packet), key, truth)
            best = dict(correct=n_correct, reencrypted_messages=len(packet["ciphertext"]),
                        renaming=renaming)
    assert count == status["mechanical_keys"] == status["saved_witnesses"]
    total = sum(map(len, packet["ciphertext"]))
    keys = ("status", "cap_reason", "cpu_seconds", "awake_seconds", "nodes", "membership_nodes",
            "space_probes", "conflicts", "bridge_conflicts", "peak_learned_move_arrows",
            "decision_counts", "phase_cpu_seconds", "exhausted")
    stats = {name: status[name] for name in keys}
    return dict(**stats, mechanical_keys=count, total_characters=total, best=best,
                read=best is not None and best["correct"] == total,
                nodes_per_cpu_second=status["nodes"] / status["cpu_seconds"])


def run_group(stage, folder, cases, truths, end, freeze_commit):
    results = supervise(folder, cases, end)
    sealed = {tag: {name: pin(path) for name, path in row.get("paths", {}).items()
                   if path.exists() and name in ("keys", "receipt", "errors")}
              for tag, row in results.items()}
    checkpoint(stage + "_SEAL", status="SEALED", freeze_commit=freeze_commit, outputs=sealed)
    rows = {}
    for case in cases:
        tag = case["tag"]
        result = results[tag]
        for spec in sealed[tag].values():
            verify(spec)
        base = dict(arm=case["arm"], cpu_cap=result["cpu_cap"],
                    supplied_in=len(case["support_in"]), supplied_out=len(case["support_out"]))
        if result.get("error"):
            rows[tag] = base | dict(status="INCOMPLETE", error=result["error"], read=False)
        else:
            rows[tag] = base | grade_branch(result["paths"], truths[tag])
        print(tag, rows[tag]["status"], rows[tag].get("cpu_seconds"), rows[tag].get("nodes"),
              f"read={rows[tag]['read']}", flush=True)
    return rows


def range_summary(values):
    return dict(min=values[0], median=median(values), max=values[-1]) if values else None


def profile_summary(rows):
    summary = {}
    for deck in DECKS:
        for arm in ("wrong1", "wrong2", "partial-wrong"):
            subset = [row for tag, row in rows.items()
                      if tag.startswith(deck + "-") and row["arm"] == arm]
            sorted_cpu = sorted(row["cpu_seconds"] for row in subset if "cpu_seconds" in row)
            sorted_nodes = sorted(row["nodes"] for row in subset if "nodes" in row)
            summary[f"{deck}-{arm}"] = dict(
                evaluated=len(sorted_cpu), cpu_seconds=range_summary(sorted_cpu), nodes=range_summary(sorted_nodes),
                keyless=sum(row["status"] == "KEYLESS" for row in subset),
                capped=sum(row["status"] == "CAPPED" for row in subset),
                reads=sum(row["read"] for row in subset),
                other=sum(row["status"] not in ("KEYLESS", "CAPPED") for row in subset))
    return summary


def pilot(end):
    commit = committed(FREEZE, end)
    plan = read(FREEZE)
    for spec in [plan["source"], plan["binary"], plan["prior_protocol"], *plan["sources"],
                 *plan["validation"], *plan["input_pins"]]:
        verify(spec)
    folder = WORK / "pilot"
    # Reconstruct the answers in the controller only. Native workers receive
    # the already pinned wires and cannot see the reference text.
    truths = {tag: truth for tag, _, truth, _, _, _ in ladder_cases()}
    profile = [case for case in plan["cases"] if not case["arm"].startswith("s")]
    profile_rows = run_group("PROFILE", folder, profile, truths, end, commit)
    checkpoint("PROFILE", status="DONE", freeze_commit=commit,
               summary=profile_summary(profile_rows), cases=profile_rows)
    ladder = [case for case in plan["cases"] if case["arm"].startswith("s")]
    ladder.sort(key=lambda case: (-len(case["support_in"]), case["tag"]))
    rows = run_group("LADDER", folder, ladder, truths, end, commit)
    qualified = [tag for tag, row in rows.items() if row["arm"] == "s8" and row["read"]]
    deepest = {deck: min((row["supplied_in"] for tag, row in rows.items()
                          if tag.startswith(deck + "-") and row["read"]), default=None)
               for deck in DECKS}
    incomplete = [tag for tag, row in rows.items()
                  if row["status"] == "INCOMPLETE" or row.get("cap_reason") == "AWAKE"]
    checkpoint("STAGE1", status="PASS" if qualified else "TIME_LIMIT" if incomplete else "GATED",
               freeze_commit=commit, exact_s8_reads=qualified, deepest_s=deepest,
               incomplete=incomplete, cases=rows)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("freeze", "run"))
    args = parser.parse_args()
    environment(WORK / "cache")
    end = begin("STAGE1", 4500)
    if args.action == "freeze":
        freeze(end)
    else:
        pilot(end)


if __name__ == "__main__":
    main()
