"""Freeze step 2061, run the fresh gate and report-only follow-up, or classify failures."""

import argparse
from collections import Counter
from pathlib import Path
import subprocess

from br2061_run import (CAP, EXT_CAP, HISTORY, MIN_CORRECT, N, OUT, PR, PR_PROTOCOL, PROGRAM, RUNGS,
                        SEEDS, SIZES, SPACE, SWAPS, TAGS, W4_ATTEMPTS, WORK, WORKERS,
                        ROOT, awake, begin, check, checkpoint, corruption, draw, factory, literal,
                        metrics, models, native_score, output_lines, panel, pin, plants, read, seed,
                        shuffle_control, solve, source_manifest, spec, stage_path, summary, verify,
                        w4_control, wire, write)

EXTENSION = (("scrambled", 32), ("scrambled", 48), ("paired", 64), ("random", N))
EXT_TAGS = ("en1", "fi1")
EXT_SIZES = (12, 14)
NULL_COUNTS = {"random": 2, "W4": 1, "shuffle": 1}


def git(*args):
    return subprocess.check_output(["git", *args], cwd=ROOT, text=True, timeout=45).strip()


def freeze(end):
    pilot = read(OUT / "PILOT.json")
    stage0 = read(OUT / "STAGE0.json")
    assert pilot["status"] == "PASS" and pilot["selected"] in ("L", "K")
    for r in [pilot["program"], *pilot["sources"]]:
        verify(r)
    inputs = [r["raw"] for r in PR_PROTOCOL["books"].values()]
    inputs += [r for r in PR_PROTOCOL["inputs"] if r["path"].endswith("/framing.json")]
    inputs += list(map(pin, models()))
    fragments = [PR / "generated/stage2/fragments.json", WORK / "pilot/fragments.json"]
    fragments.extend(HISTORY / f"generated/{stage}/fragments.json" for stage in ("stage1", "stage2", "stage3"))
    inputs += list(map(pin, (path for path in fragments if path.is_file())))
    inputs += [pin(OUT / f"{name}.json") for name in ("START", "STAGE0", "PILOT", "PILOT_INPUTS", "PILOT_SEAL")]
    inputs += stage0["build"]["rebuilt"] + stage0["build"]["escape_builds"]
    inputs += [pin(WORK / "build/nd2059_fixed_scorer.hpp")]
    check(end)
    checkpoint("FREEZE", status="FROZEN", program=pilot["program"], arm=pilot["selected"], top=pilot["top"],
               inputs=list(map(verify, inputs)), sources=source_manifest(), book_pins=PR_PROTOCOL["books"],
               seeds=dict(namespace=SEEDS, numeric="SHA-256 of namespace and slash-delimited labels; low "
                          "eight digest bytes interpreted little-endian. Deck kicks use mt19937_64.",
                          labels="Frozen in br2061_run.py and br2061_fresh.py; all new input draws after push."),
               descent="Pinned nd2059-v1 Arm A. Exact S at the supplied site, steepest single swaps, "
                       "replay-vote tie-break and at most 20 visited-checked sideways steps per plateau.",
               escape_after="A complete descent has no lower-scoring single swap.",
               L="Each unordered pair of distinct swaps and both orientations of every 3-cycle on "
                 "the top T conflict-voted positions. The lowest strictly lower score wins, with "
                 "lexicographically smallest deck for equal improvements. Resume Arm A.",
               K="Uniform 2, 3 or 4 swaps with independent pairs of distinct positions among the top T "
                 "conflict-voted positions. Descend fully with Arm A, accepting nonincreasing score. "
                 "Discard interrupted descents. Repeat to zero or budget.",
               fresh=dict(rungs=RUNGS, tags=TAGS, sizes=SIZES["stage2"], true_decks="One per fresh sheet",
                          controls={"random": ["scrambled-24-en1", "paired-48-fi1"],
                                    "W4": f"First successful parent in fresh draw order, at most {W4_ATTEMPTS} "
                                          "frozen attempts per parent",
                                    "shuffle": "Same W4 parent glyph histogram and openings, no adjacent doubles"},
                          cpu_s_per_run=CAP, workers=WORKERS, minimum_correct=MIN_CORRECT,
                          rule="At least 3 of 4 exact nine-body reads per rung under the 98% naming and "
                               "equivalence rule. Every true control reads with zero changes. All "
                               "negative controls yield zero legal replay keys.",
                          separation="Solver child cwd contains input and outputs, never evaluator files. "
                                     "Only glyphs, supplied move and site, candidate deck and seed enter stdin. "
                                     "Hash commitments precede launch. Seal every output before loading evaluator files."),
               extension=dict(rungs=EXTENSION, tags=EXT_TAGS, sizes=EXT_SIZES, cpu_s_per_run=EXT_CAP,
                              withheld="For two fresh 16-scramble sheets, run unchanged Arm A at all legal "
                                       "sites. Choose lowest S, then lowest site. Accept only a complete, "
                                       "exactly re-encrypting legal read. Report planted site and score ties."))


def frozen():
    file = OUT / "FREEZE.json"
    path = str(file.relative_to(ROOT))
    revision = git("log", "-1", "--format=%H", "--", path)
    assert revision and git("show", f"{revision}:{path}") == file.read_text().rstrip()
    git("merge-base", "--is-ancestor", revision, "refs/remotes/origin/main")
    receipt = read(file)
    for field in ("inputs", "sources"):
        for row in receipt[field]:
            verify(row)
    verify(receipt["program"])
    return receipt, revision


def negative_controls(tasks, cases, arm, end):
    for name in ("scrambled-24-en1", "paired-48-fi1"):
        case = cases[name]
        label = f"stage2/{name}/random"
        deck = corruption(case["key"]["physical"], label, "random", N)
        tasks[f"{name}-random"] = spec(case, arm, label, "random", N, deck)
    misses = []
    for name, parent in cases.items():
        for attempt in range(W4_ATTEMPTS):
            try:
                control = w4_control(parent, seed("stage2", name, "W4", attempt), lambda: check(end))
            except RuntimeError as exc:
                if str(exc) != "W4 exact-count control generator ran out of its fixed completion attempts":
                    raise
                misses.append([name, attempt])
                continue
            shuffled = shuffle_control(parent, seed("stage2", name, "shuffle"))
            for role, glyph_control in (("W4", control), ("shuffle", shuffled)):
                tasks[f"{name}-{role}"] = spec(glyph_control, arm, f"stage2/{name}/{role}", role, 0,
                                                supplied=parent["key"])
            return name, misses
    raise RuntimeError("All frozen W4 control draws exhausted their exact-count completion attempts")


def fresh(end):
    receipt, revision = frozen()
    arm, top = receipt["arm"], receipt["top"]
    pool = factory([WORK / "pilot/fragments.json"])
    tasks = {}
    cases = plants(pool, "stage2", tasks, (arm,), end)
    for name, case in cases.items():
        tasks[f"{name}-true"] = spec(case, arm, f"stage2/{name}/true", "true", 0)
    parent, misses = negative_controls(tasks, cases, arm, end)
    stage_path("stage2", "answers")
    write(WORK / "stage2/fragments.json", sorted(pool.known_fragments))
    rows, omitted = panel("STAGE2", tasks, end, CAP, top,
                          dict(freeze_commit=revision, planted_zero_checks=len(cases),
                               W4_parent=parent, W4_attempt_misses=misses))
    controls = {role: summary(row for row in rows.values() if row["role"] == role)
                for role in ("true", *NULL_COUNTS)}
    counts = metrics(rows.values())
    true_pass = controls["true"]["reads"] == len(cases) and all(
        row["moves"] == 0 for row in rows.values() if row["role"] == "true")
    null_pass = all(controls[role]["n"] == n and controls[role]["legal"] == 0
                    for role, n in NULL_COUNTS.items())
    complete = not omitted and len(rows) == len(tasks) and all(row["full_run"] for row in rows.values())
    passed = complete and true_pass and null_pass and all(group["reads"] >= 3 for group in counts.values())
    checkpoint("STAGE2", status="PASS" if passed else "P6_FAIL" if complete else "AWAKE_CAP",
               arm=arm, top=top, freeze_commit=revision, counts=counts, controls=controls,
               true_pass=true_pass, null_pass=null_pass, rows=rows, omitted=omitted,
               cpu_s=summary(rows.values())["cpu_s"], planted_zero_checks=len(cases),
               seal=pin(OUT / "STAGE2_SEAL.json"))


def classify(end):
    pilot = read(OUT / "PILOT.json")
    fresh_receipt = read(OUT / "STAGE2.json")
    assert (fresh_receipt or pilot)["status"] != "PASS"
    top = pilot["top"]
    rows, tests = {}, {}
    panels = [("pilot", pilot)]
    if fresh_receipt is not None:
        panels.append(("stage2", fresh_receipt))
    for stage, receipt in panels:
        for name, row in receipt.get("rows", {}).items():
            if row["role"] in NULL_COUNTS:
                failed = row["legal_key"]
            elif row["role"] == "true":
                failed = not row["exact_read"] or row["moves"] != 0
            else:
                failed = not row["exact_read"]
            if not failed:
                continue
            label = f"{stage}-{name}"
            task = read(WORK / stage / f"answers/{name}.json")
            deck = read(WORK / stage / f"graded/{name}.json")["final_deck"]
            case, move, site = (task[k] for k in ("case", "move", "site"))
            truth_score = None
            if case.get("plain") is not None:
                truth = case["key"]["physical"]
                truth_score = literal(case["glyphs"], truth, move, site)[0]
                assert truth_score == native_score(case["glyphs"], truth, move, site) == 0
            rows[label] = dict(truth_score=truth_score, score=row["final_score"],
                               wrong_left=row.get("wrong_left"), cpu_s=row["cpu_s"],
                               cpu_split=row["cpu_split"], capped=row["capped"])
            tests[label] = wire(task | dict(arm="D", deck=deck), end, top, 15)
    jobs, omitted = solve(stage_path("stage2b", "solver"), tests, end)
    for name, job in jobs.items():
        marker, score, minimum, downhill, count = output_lines(job)[0].split()
        score, minimum, downhill, count = map(int, (score, minimum, downhill, count))
        row = rows[name]
        assert marker == "diag" and score == row["score"] and count == SWAPS
        truth = row["truth_score"]
        if truth is None:
            category = "false legal key"
        elif row["wrong_left"] == 0:
            category = "naming or true-control failure"
        elif score <= truth:
            category = "score wall"
        elif downhill == 0:
            category = "search wall"
        else:
            category = "lower single swap remains"
        row.update(category=category, downhill_swaps=downhill, best_neighbor=minimum, audit_cpu_s=job["cpu_s"])
    for name in omitted:
        rows[name]["category"] = "awake cap before neighbor audit"
    breakdown = Counter()
    for row in rows.values():
        breakdown.update(row["cpu_split"])
    checkpoint("STAGE2B", status="COMPLETE" if not omitted else "AWAKE_CAP",
               source="pilot and P6" if fresh_receipt is not None else "pilot",
               categories=dict(Counter(row["category"] for row in rows.values())), rows=rows, audit_jobs=jobs,
               audit_cpu_s=sum(job["cpu_s"] for job in jobs.values()), failed_run_cpu_split=dict(breakdown))


def extension(end):
    receipt, revision = frozen()
    assert read(OUT / "STAGE2.json")["status"] == "PASS"
    arm, top = receipt["arm"], receipt["top"]
    pool = factory([WORK / f"{stage}/fragments.json" for stage in ("pilot", "stage2")])
    results, site_results, omissions, stage_cpu = {}, {}, {}, 0.0
    for role, errors in EXTENSION:
        label = f"{role}-{errors}"
        if end - awake() < EXT_CAP * len(EXT_TAGS) / WORKERS + 30:
            omissions[label] = "One full-budget batch no longer fits the awake time remaining"
            continue
        group = f"STAGE3_{role.upper()}_{errors}"
        checkpoint(f"{group}_START", status="RUNNING", deadline_awake=end)
        tasks = {}
        for tag, size in zip(EXT_TAGS, EXT_SIZES, strict=True):
            name = f"{label}-{tag}"
            case = draw(pool, "extension", name, tag, size, end)
            deck = corruption(case["key"]["physical"], f"extension/{name}", role, errors)
            tasks[name] = spec(case, arm, f"extension/{name}", role, errors, deck)
        rows, omitted = panel(group, tasks, end, EXT_CAP, top)
        counts = summary(rows.values())
        stage_cpu += counts["cpu_s"]
        results[label] = checkpoint(group, status="COMPLETE" if not omitted and all(
            row["full_run"] for row in rows.values()) else "AWAKE_CAP", counts=counts, rows=rows, omitted=omitted)
    for tag, size in zip(EXT_TAGS, EXT_SIZES, strict=True):
        if end - awake() < 180:
            omissions[f"site-{tag}"] = "Less than 180 awake seconds remained for the all-site sweep"
            continue
        group = f"STAGE3_SITE_{tag.upper()}"
        checkpoint(f"{group}_START", status="RUNNING", deadline_awake=end)
        case = draw(pool, "site", tag, tag, size, end)
        key = case["key"]
        deck = corruption(key["physical"], f"site/{tag}", "scrambled", 16)
        sites = [p for p in range(N) if key["row"][p] != (p - 1) % N]
        tasks = {f"site-{p:02}": spec(case, "A", f"site/{tag}", "site", 16, deck, site=p) for p in sites}
        rows, omitted = panel(group, tasks, end, EXT_CAP, top)
        counts = summary(rows.values())
        stage_cpu += counts["cpu_s"]
        complete = len(rows) == len(sites) and not omitted and all(row["full_run"] for row in rows.values())
        selected = min(rows, key=lambda name: (rows[name]["final_score"], name)) if complete else None
        chosen = rows.get(selected)
        winners = [int(name.split("-")[1]) for name, row in sorted(rows.items())
                   if chosen and row["final_score"] == chosen["final_score"]]
        winner = int(selected.split("-")[1]) if selected else None
        truth = key["sites"][SPACE]
        site_results[tag] = checkpoint(group, status="COMPLETE" if complete else "AWAKE_CAP",
                                       candidates=len(sites), excluded_sites=sorted(set(range(N)) - set(sites)),
                                       true_site=truth, winner=winner, ties=winners, true_site_won=winner == truth,
                                       score=chosen["final_score"] if chosen else None,
                                       accepted=bool(chosen and chosen["legal_key"] and chosen["named_witnesses"]),
                                       exact_read=bool(chosen and chosen["exact_read"]), cpu_s=counts["cpu_s"],
                                       scores={name: row["final_score"] for name, row in rows.items()})
    stage_path("stage3", "sheets")
    write(WORK / "stage3/fragments.json", sorted(pool.known_fragments))
    checkpoint("STAGE3", status="REPORT_ONLY", rungs=results, site_withheld=site_results, omissions=omissions,
               cpu_s=round(stage_cpu, 6), arm=arm, freeze_commit=revision)


def retention(end):
    check(end)
    # Restrict both enumeration and cleanup to this step's ignored directory.
    # Everything in it is a reproduction input or receipt, save temporary caches.
    cache = WORK / "tmp"
    scratch = [path for path in cache.rglob("*") if path.is_file()]
    removed = 0
    if sum(path.stat().st_size for path in scratch) > (1 << 30):
        for path in scratch:
            removed += path.stat().st_size
            path.unlink()
    files = [pin(p) for p in sorted(WORK.rglob("*")) if p.is_file() and cache not in p.parents]
    checkpoint("RETAINED", status="COMPLETE", bytes=sum(r["bytes"] for r in files), files=files,
               removed_scratch_bytes=removed, scratch_kept_bytes=sum(p.stat().st_size for p in scratch if p.exists()),
               reason="Build hashes, evaluator sheets, solver packets and final-deck outputs permit replay by later steps.",
               reproduce="python -B scripts/br2061_run.py stage0 && python -B scripts/br2061_run.py pilot. "
                         "Fresh stages use python -B scripts/br2061_fresh.py stage2 with the pushed freeze. "
                         "The pinned archived sources, books and language tables are in STAGE0 and FREEZE.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("freeze", "stage2", "stage2b", "stage3", "retained"))
    args = parser.parse_args()
    action = {"freeze": freeze, "stage2": fresh, "stage2b": classify, "stage3": extension,
              "retained": retention}[args.stage]
    stage = args.stage.upper()
    reserve = 60 if args.stage in ("stage2b", "retained") else 180
    end = begin(stage, reserve=reserve)
    try:
        action(end)
    except Exception as exc:
        checkpoint(stage, status="INTERRUPTED" if isinstance(exc, TimeoutError) else "ERROR", detail=str(exc))
        raise


if __name__ == "__main__":
    main()
