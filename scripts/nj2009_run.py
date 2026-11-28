"""Freeze, run and grade the paired zero-double Separator16 practice ladder."""
import argparse
from statistics import median
import subprocess

from ft1578_runtime import ROOT, awake, environment, interruptible, pin, read, verify, write
from jl1966_cases import pattern
from nj2009_draw import book_plan, make_packet, synthetic_draws
from nj2009_evaluator import grade
from nj2009_intake import FRESH, LANE1, OLD, archive_packet
from nj2009_likelihood import measure
from nj2009_runtime import OUT, WORK, checkpoint, run_jobs, stage

FREEZE = OUT / "FREEZE.json"
STEPS = ("intake", "freeze", "pilot", "dev", "fresh")
DEV = ("EN0", "FI0", "EN1", "FI1")
FRESH_TAGS = tuple(f"{lang}{i}" for i in range(1, 5) for lang in ("EN", "FI"))
CONTROL_TAGS = tuple(f"{tag}-{kind}" for tag in DEV[:2] for kind in ("W4", "shuffle"))
ARCHIVE_TAGS = ("1966-EN1", "1966-FI1", "1999-EN1", "1999-FI1")


def freeze():
    stage("STAGE1_LIKELIHOOD")
    intake = read(OUT / "STAGE0.json")
    assert intake["status"] == read(OUT / "ORACLE.json")["status"] == "PASS"
    assert read(OUT / "STAGE0_CNF.json")["status"] == "PASS"
    baseline = read(FRESH / "FREEZE.json")
    books = book_plan()
    plan = dict(step=2009, version="nj2009-v1", baseline="jc1966-v2 (step 1999 seed 0)",
                source_recipe="Step 1966 P tree, middle half of normalized prose, 9 resets, 1027 cells",
                bank="Uniform ordered cyclically non-adjacent bank; uniform support 16 and "
                     "uniform derangement on that support, rejected only if N fails",
                freeze_inputs={p.name: pin(p) for p in (
                    OUT / "START.json", OUT / "STAGE0.json", OUT / "MODEL.md",
                    OUT / "ORACLE.json", OLD / "PRACTICE_PACKETS.json",
                    OLD / "K36_v2.json", FRESH / "FRESH_PACKETS.json", FRESH / "FRESH_DRAWS.json")},
                versions={k: baseline[k] for k in ("python", "scipy", "python_sat", "compiler", "backend")},
                build=intake["build"], frame=baseline["frame"], books=books,
                source=[*baseline["source"], *map(pin, sorted((ROOT / "scripts").glob("nj2009_*.py")))],
                monte_carlo=dict(seed="nj2009/mc/v1", draws_per_book=400,
                                 arms=["unrestricted", "separated", "N"], seed_pairing="same text/reset"),
                draws={
                    phase: {tag: dict(book=f"{phase}-{tag}", seed=f"nj2009/{phase}/v1/{tag}",
                                      controls=phase == "dev" and tag in DEV[:2]) for tag in names}
                    for phase, names in (("dev", DEV), ("fresh", FRESH_TAGS))
                },
                toy_seeds=list(range(20090100, 20090116)),
                known_letters=0, known_key_components=0, workers=2,
                minimum_launch_disk_gib=6, awake_cap_seconds=12600,
                runtime="One CaDiCaL worker thread per process, kernel ITIMER_PROF, wait4 CPU",
                controls="One per language W4 and glyph shuffle. W4 matches plaintext, reset and "
                         "bank and conditions moves on zero doubles. Shuffle preserves the opening "
                         "tree, counts, 120 locked trie cells and zero doubles. Controls need exact UNSAT.",
                comparison="Four archive packets at 30: 1966 EN1/FI1 and 1999 EN1/FI1. "
                           "Baseline A only, 300 CPU s, outside the gate.",
                grade="Seal all outputs before scoring. At least 98% correct under one crib-anchored "
                      "renaming and exact nine-message independent re-encryption. A cap is never a read.",
                pilot=dict(k=30, cpu_seconds=300, gate="B reads more, or B reads as many as A "
                           "and median A_CPU/B_CPU across shared reads is >=1.5"),
                dev=dict(k=24, cpu_seconds=900, fallback_k=30, fallback_cpu_seconds=900,
                         gate="B >=3/4 and four B controls exact keyless; if failed and time remains, "
                         "B at 30 on missed sheets is informational"),
                fresh=dict(k=24, cpu_seconds=900, gate="B >=3/4 EN and >=3/4 FI; synthetic only"))
    likelihood = measure(plan)
    write(OUT / "LIKELIHOOD.json", likelihood)
    plan["likelihood"] = pin(OUT / "LIKELIHOOD.json")
    assert not FREEZE.exists()
    write(FREEZE, plan)
    checkpoint("STAGE1", "FROZEN", protocol=pin(FREEZE), likelihood=plan["likelihood"],
               oracle=plan["freeze_inputs"]["ORACLE.json"])


def pushed_plan():
    plan = read(FREEZE)
    path = str(FREEZE.relative_to(ROOT))
    published = subprocess.check_output(["git", "show", f"origin/main:{path}"], timeout=30)
    assert published == FREEZE.read_bytes()
    revision = subprocess.check_output(
        ["git", "log", "-1", "--format=%H", "origin/main", "--", path], timeout=30).decode().strip()
    for spec in [*plan["source"], *plan["freeze_inputs"].values(), *plan["build"].values(),
                 plan["frame"], plan["likelihood"], *(b["raw"] for b in plan["books"].values())]:
        if isinstance(spec, dict):
            verify(spec)
    return plan, revision


def archive_inputs(k):
    old_bundle = read(OLD / "PRACTICE_PACKETS.json")
    new_bundle = read(FRESH / "FRESH_PACKETS.json")
    packets = {}
    for tag in ARCHIVE_TAGS:
        edition, source = tag.split("-")
        old = archive_packet(old_bundle, source, 36) if edition == "1966" else new_bundle[source]
        crib, _ = pattern([line[:k] for line in old["pattern"]], old["reader_count"] - 1)
        packets[tag] = old | {"pattern": crib}
    return packets


def archive_answers():
    old = read(OLD / "K36_v2.json")["cases"]
    fresh = read(FRESH / "FRESH_DRAWS.json")["draws"]
    answers = {}
    for tag in ARCHIVE_TAGS:
        edition, source = tag.split("-")
        spec = old[source]["witnesses"] if edition == "1966" else fresh[source]["answer"]
        path = LANE1 / spec["path"]
        verify(spec, path)
        data = read(path)
        answers[tag] = data[0] if edition == "1966" else data
    return answers


def case_jobs(label, packets, arms, cap):
    jobs = {}
    for tag, run_arms in arms.items():
        for arm in run_arms:
            folder = WORK / label / arm / tag
            folder.mkdir(parents=True)
            path = folder / "input.json"
            write(path, packets[tag])
            jobs[f"{arm}/{tag}"] = (path, arm, cap)
    return jobs


def seal(label, jobs, deadline, revision):
    results = run_jobs(jobs, deadline)
    checkpoint(label + "_SEALED", "SEALED", freeze_commit=revision, cases=results)
    return results


def evaluated(label, results, answers):
    scores = grade(results, answers, save_directory=WORK / "evaluator" / label)
    merged = {tag: row | scores.get(tag, {}) for tag, row in results.items()}
    if any(row["status"] == "ERROR" for row in merged.values()):
        checkpoint(label, "WORKER_ERROR", cases=merged)
        raise RuntimeError("Unexpected worker error. Inspect the sealed stage receipt.")
    return merged


def pilot(plan, revision):
    deadline = stage("STAGE2")
    packets, answers, draws = synthetic_draws(plan, "dev")
    write(OUT / "DEV_PACKETS.json", packets)
    checkpoint("DEV_DRAWS", "DRAWN", freeze_commit=revision, draws=draws,
               packets=pin(OUT / "DEV_PACKETS.json"))
    arms = {tag: "AB" for tag in DEV} | {tag: "B" for tag in CONTROL_TAGS}
    arms.update({tag: "A" for tag in ARCHIVE_TAGS})
    jobs = case_jobs("pilot30", packets | archive_inputs(30), arms, plan["pilot"]["cpu_seconds"])
    results = seal("STAGE2", jobs, deadline, revision)
    scored = evaluated("STAGE2", results, answers | archive_answers())
    counts = {arm: sum(scored[f"{arm}/{tag}"]["read"] for tag in DEV) for arm in "AB"}
    shared = [tag for tag in DEV if all(scored[f"{arm}/{tag}"]["read"] for arm in "AB")]
    speedup = median(scored[f"A/{tag}"]["process"]["process_cpu_seconds"] /
                     scored[f"B/{tag}"]["process"]["process_cpu_seconds"]
                     for tag in shared) if shared else None
    passed = counts["B"] > counts["A"] or (
        counts["B"] == counts["A"] and speedup is not None and speedup >= 1.5)
    checkpoint("STAGE2", "PASS" if passed else "STOP", freeze_commit=revision,
               cases=scored, reads=counts, shared=shared, median_paired_speedup=speedup,
               archive_reads=sum(scored[f"A/{tag}"]["read"] for tag in ARCHIVE_TAGS))
    return passed


def dev(plan, revision):
    deadline = stage("STAGE3")
    pilot_packets, answers, draws = synthetic_draws(plan, "dev")
    assert pilot_packets == read(OUT / "DEV_PACKETS.json")
    assert draws == read(OUT / "DEV_DRAWS.json")["draws"]
    k = plan["dev"]["k"]
    packets = {tag: make_packet(packet["ciphertext"], answers[tag.split("-")[0]]["plaintext"], k)
               for tag, packet in pilot_packets.items()}
    write(OUT / "DEV24_PACKETS.json", packets)
    arms = {tag: "AB" for tag in DEV} | {tag: "B" for tag in CONTROL_TAGS}
    jobs = case_jobs("dev24", packets, arms, plan["dev"]["cpu_seconds"])
    results = seal("STAGE3", jobs, deadline, revision)
    scored = evaluated("STAGE3", results, answers)
    counts = {arm: sum(scored[f"{arm}/{tag}"]["read"] for tag in DEV) for arm in "AB"}
    keyless = sum(scored[f"B/{tag}"]["status"] == "KEYLESS" for tag in CONTROL_TAGS)
    passed = counts["B"] >= 3 and keyless == 4
    misses = [tag for tag in DEV if not scored[f"B/{tag}"]["read"]]
    checkpoint("STAGE3", "PASS" if passed else "STOP", freeze_commit=revision,
               cases=scored, reads=counts, controls_keyless=keyless, b_misses=misses)
    if not passed and misses and awake() < deadline:
        deadline = stage("STAGE3_FALLBACK30")
        budget = plan["dev"]["fallback_cpu_seconds"]
        assert plan["dev"]["fallback_k"] == plan["pilot"]["k"]
        jobs = case_jobs("fallback30", pilot_packets, {tag: "B" for tag in misses}, budget)
        results = seal("STAGE3_FALLBACK30", jobs, deadline, revision)
        scored = evaluated("STAGE3_FALLBACK30", results, answers)
        checkpoint("STAGE3_FALLBACK30", "DIAGNOSTIC", freeze_commit=revision, cases=scored)
    return passed


def fresh(plan, revision):
    deadline = stage("STAGE4")
    packets, answers, draws = synthetic_draws(plan, "fresh")
    write(OUT / "FRESH_PACKETS.json", packets)
    checkpoint("FRESH_DRAWS", "DRAWN", freeze_commit=revision, draws=draws,
               packets=pin(OUT / "FRESH_PACKETS.json"))
    jobs = case_jobs("fresh24", packets, {tag: "B" for tag in FRESH_TAGS}, plan["fresh"]["cpu_seconds"])
    results = seal("STAGE4", jobs, deadline, revision)
    scored = evaluated("STAGE4", results, answers)
    counts = {lang: sum(scored[f"B/{tag}"]["read"] for tag in FRESH_TAGS if tag.startswith(lang))
              for lang in ("EN", "FI")}
    checkpoint("STAGE4", "PASS" if min(counts.values()) >= 3 else "STOP", freeze_commit=revision,
               cases=scored, reads=counts)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=STEPS)
    args = parser.parse_args()
    environment(WORK)
    interruptible()
    if args.action == "intake":
        from nj2009_intake import intake

        intake()
    elif args.action == "freeze":
        freeze()
    else:
        plan, revision = pushed_plan()
        if args.action == "pilot":
            pilot(plan, revision)
        elif args.action == "dev":
            assert read(OUT / "STAGE2.json")["status"] == "PASS"
            dev(plan, revision)
        elif args.action == "fresh":
            assert read(OUT / "STAGE3.json")["status"] == "PASS"
            fresh(plan, revision)


if __name__ == "__main__":
    main()
