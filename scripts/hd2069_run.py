"""Preregister, run and seal the development, fresh and withheld-site panels."""

import argparse
from hashlib import sha256
import os
from pathlib import Path
from random import Random
import shutil
from statistics import median
import subprocess
import time

from br2061_grade import grade, output_lines
from dr2012_model import CELLS, MIN_CORRECT, encrypt, make_key, replay, shuffle_control, w4_control
from ft1578_runtime import environment, interruptible
from hd2069_common import (BR, BUILD, FULL, GATE_CAP, HORIZONS, ND, N, OUT, PILOT_CAP, PR,
                           ROOT, SEEDS, SITE_CAP, SPACE, TAGS, TOP, WORK, awake, begin, check,
                           checked_json, checkpoint, free_disk, git, models, path_in_work, pin,
                           random_deck, read, seed, source_files, task, verify, wire, write)
from hd2069_stage0 import Fixed, library, physical_score
from pl1988_model import Sheets
from pr2058_frames import generate
from sz1996_practice import digest
from ws1993_cases import separator_key

GATE_SIZES = (11, 14, 10, 13)
SITE_SHEETS = (("en1", 12), ("fi1", 14))
W4_FAILURE = "W4 exact-count control generator ran out of its fixed completion attempts"
PROTOCOL = read(PR / "PROTOCOL.json")


def used_inputs():
    framing = next(p for p in PROTOCOL["inputs"] if p["path"].endswith("/framing.json"))
    fragments = [BR / "generated/pilot/fragments.json", PR / "generated/stage2/fragments.json",
                 *(ND / f"generated/{stage}/fragments.json" for stage in ("stage1", "stage2", "stage3")),
                 BR / "generated/stage2/fragments.json", BR / "generated/stage3/fragments.json"]
    return framing, [pin(p) for p in fragments if p.is_file()]


def source_pool():
    framing, previous = used_inputs()
    frame = checked_json(framing)
    known = set(frame["known_fragments"])
    for spec in previous:
        known.update(checked_json(spec))
    own = WORK / "stage2/fragments.json"
    if own.is_file():
        known.update(read(own))
    return Sheets(frame["frame"], known)


def draw(pool, stage, tag, size, end):
    book = PROTOCOL["books"][tag]
    verify(book["raw"])
    case = generate(pool, book, ROOT, f"{SEEDS}/{stage}/{tag}", size, lambda: check(end))
    key = case["key"]
    assert all(a != b for row in case["glyphs"] for a, b in zip(row, row[1:]))
    assert sum(a != b for a, b in enumerate(key["row"])) == size
    assert replay(key, case["plain"], case["glyphs"])
    assert physical_score(case["glyphs"], key["physical"], key["row"], key["sites"][SPACE],
                          SPACE + 1, FULL) == 0
    return case


def matched_start(case, labels, role):
    deck = random_deck(*labels)
    return [task(case, arm, labels, role, deck) for arm in ("H", "K")]


def run_panel(stage, tasks, cap, end):
    """Stage private-to-grading answers separately and seal every native output."""
    answers = path_in_work(stage.lower(), "answers")
    folder = path_in_work(stage.lower(), "solver")
    commitments = {}
    for name, row in tasks.items():
        ans, inp = answers / f"{name}.json", folder / f"{name}.in"
        write(ans, row)
        inp.write_text(wire(row, cap, end))
        commitments[name] = dict(answer=pin(ans), input=pin(inp), answer_sha256=digest(row),
                                 arm=row["arm"], role=row["role"])
    checkpoint(stage + "_INPUTS", status="COMMITTED_BEFORE_RUN", jobs=commitments)
    pending = iter(commitments.items())
    paths = list(map(str, models()))
    jobs, omitted, active = {}, [], {}
    try:
        while True:
            for name, (proc, entry, output, log, free) in tuple(active.items()):
                pid, status, usage = os.wait4(proc.pid, os.WNOHANG)
                if pid:
                    proc.returncode = os.waitstatus_to_exitcode(status)
                    del active[name]
                    jobs[name] = dict(returncode=proc.returncode, cpu_s=usage.ru_utime + usage.ru_stime,
                                      input=entry["input"], output=pin(output), log=pin(log),
                                      answer_sha256=entry["answer_sha256"], free_before=free)
                    print(stage, name, round(jobs[name]["cpu_s"], 3), flush=True)
            while len(active) < 2:
                item = next(pending, None)
                if item is None:
                    break
                name, entry = item
                if end - awake() < 2:
                    omitted.append(name)
                    continue
                binary = "hd2069-v1" if entry["arm"] == "H" else "br2061-v1"
                inp = ROOT / verify(entry["input"])["path"]
                output, log = folder / f"{name}.out", folder / f"{name}.log"
                free = free_disk()
                with inp.open("rb") as stdin, output.open("wb") as stdout, log.open("wb") as stderr:
                    proc = subprocess.Popen([str(BUILD / binary), *paths], stdin=stdin,
                                            stdout=stdout, stderr=stderr, cwd=folder)
                active[name] = proc, entry, output, log, free
            if not active:
                break
            if awake() >= end + 5:
                raise TimeoutError("native workers exceeded their measured awake deadline")
            time.sleep(0.4)
    finally:
        for proc, *_ in active.values():
            proc.kill()
            proc.wait()
    checkpoint(stage + "_SEAL", status="SEALED_BEFORE_GRADING", jobs=jobs, omitted=omitted)
    graded = path_in_work(stage.lower(), "graded")
    rows = {}
    for name, job in sorted(jobs.items()):
        row = checked_json(commitments[name]["answer"])
        rows[name] = grade_row(row, job, graded, name, cap)
    return rows, omitted


def replay_origins(glyphs, deck, move, site, horizon):
    """Track which reset positions were physically read in each prefix."""
    positions, signatures = set(), [[] for _ in deck]
    for b, row in enumerate(glyphs):
        origin = list(range(N))
        for t, glyph in enumerate(row[:horizon]):
            p = next(p for p, u in enumerate(origin) if deck[u] == glyph)
            positions.add(origin[p])
            signatures[glyph].append((b, t, p))
            origin = origin[1:] + origin[:1]
            if p == site:
                origin = [origin[src] for src in move]
    return positions, signatures


def observed_accuracy(glyphs, deck, truth, move, site, horizon):
    true_slots, true_reads = replay_origins(glyphs, truth, move, site, horizon)
    found_slots, found_reads = replay_origins(glyphs, deck, move, site, horizon)

    def counts(slots):
        identical = sum(deck[p] == truth[p] for p in slots)
        equivalent = sum(deck[p] != truth[p] and bool(true_reads[deck[p]])
                         and true_reads[deck[p]] == found_reads[deck[p]]
                         for p in slots)
        return dict(positions=len(slots), literal=identical, equivalent_only=equivalent,
                    correct=identical + equivalent)

    return dict(planted_touched=counts(true_slots), candidate_touched=counts(found_slots))


def wrong(deck, truth):
    return sum(a != b for a, b in zip(deck, truth, strict=True))


def grade_row(task_row, job, directory, name, cap):
    lines = output_lines(job)
    case, move, site = (task_row[k] for k in ("case", "move", "site"))
    truth = case["key"]["physical"] if case.get("plain") is not None else None
    glyphs = case["glyphs"]
    hops, states, handoff, handoff_wrong, prefix_cpu = [], {}, None, None, 0.0
    if task_row["arm"] == "H":
        index = 0
        for line in lines:
            record, *fields = line.split()
            if record == "horizon":
                horizon, initial, score, stop, sweeps, quiet, kicks, cpu, *entries = fields
                horizon, initial, score, sweeps, quiet, kicks = map(int, (horizon, initial, score, sweeps, quiet, kicks))
                assert horizon == HORIZONS[len(hops)]
                deck = list(map(int, entries))
                assert sorted(deck) == list(range(N))
                previous = states[hops[-1]["horizon"]] if hops else task_row["deck"]
                assert initial == physical_score(glyphs, previous, move, site, SPACE + 1, horizon)
                assert score == physical_score(glyphs, deck, move, site, SPACE + 1, horizon)
                assert score <= initial
                states[horizon] = deck
                counts = (observed_accuracy(glyphs, deck, truth, move, site, horizon)
                          if truth is not None and score == 0 and horizon in (24, 48) else None)
                hops.append(dict(horizon=horizon, initial_score=initial, score=score, stop=stop,
                                 sweeps=sweeps, quiet_sweeps=quiet, kicks=kicks, cpu_s=float(cpu),
                                 wrong=wrong(deck, truth) if truth is not None else None, zero_accuracy=counts))
                index += 1
            elif record == "handoff":
                prefix_cpu = float(fields[0])
                handoff = list(map(int, fields[1:]))
                assert handoff == (states[hops[-1]["horizon"]] if hops else task_row["deck"])
                handoff_wrong = wrong(handoff, truth) if truth is not None else None
                index += 1
                break
            else:
                raise ValueError(f"Unexpected prefix output {record}")
        assert handoff is not None
        filtered = directory / f"{name}.basin"
        filtered.write_text("\n".join(lines[index:]) + "\n")
        grade_job = job | {"output": pin(filtered)}
        # The full-message reader starts from the handed-off deck.
        baseline_task = task_row | {"deck": handoff}
        grade_job["answer_sha256"] = digest(baseline_task)
    else:
        grade_job, baseline_task = job, task_row
    row, deck, certificate = grade(baseline_task, grade_job)
    total_cpu = job["cpu_s"]
    row["cpu_split"]["overhead"] = max(0.0, row["cpu_split"]["overhead"] - prefix_cpu)
    row["cpu_split"]["curriculum"] = prefix_cpu
    row["full_run"] = not row["capped"] or total_cpu >= cap - 0.05
    row["prefix"] = hops
    row["handoff_wrong"] = handoff_wrong
    if truth is not None:
        row["initial_wrong"] = wrong(task_row["deck"], truth)
    write(directory / f"{name}.json", dict(horizons=states, handoff=handoff,
                                         final_deck=deck, certificate=certificate))
    return row


def preregister():
    base = read(OUT / "STAGE0.json")
    assert base["status"] == "PASS"
    checkpoint("PILOT_PLAN", status="PREREGISTERED", stages=HORIZONS, full=FULL,
               scoring="Fixed separator and move, shared bank, truncate each body independently. "
                       "Use the same prefix for conflict rank and single-swap tie-breaking.",
               selector="One uniform deck per run. Use the most recent accepted prefix deck and frozen K at full horizon.",
               floor="Zero or at least 96 completed kick-descent sweeps without strict improvement. "
                     "Check the floor between finished kick descents. Reset the count on a strict improvement.",
               cap="600 process CPU seconds total. Prefixes get at most a third. If that cap is reached, "
                   "hand off the current deck and record the last horizon. Ranking and naming count against the cap.",
               sweep="3,403 single swaps. Use frozen br2061 K kick sizes 2–4, top 24, and at most 20 sideways moves.",
               matched="Run unmodified br2061-v1 K with identical initial deck and kick seed for each pair.",
               seeds=dict(namespace=SEEDS, method="First eight SHA-256 bytes, little-endian, slash-separated labels.",
                          pilot=[[tag, i, seed("pilot", tag, i, "deck"), seed("pilot", tag, i, "reader")]
                                 for tag in TAGS for i in (1, 2)]),
               decision="Require at least 4/8 curriculum handoffs at <=32 wrong positions or an exact read. "
                        "Compare final exact-read counts first, final <=32-wrong counts second, then the median "
                        "paired reduction in final wrong positions; require a strict improvement. No retry or tuning.",
               comparison_fields=["exact_read", "final <=32 wrong", "median paired wrong-card reduction"],
               wall="Report each horizon's wrong-card range and median. The wall is the first horizon with "
                    "the best median among all horizons completed by every run.",
               zero_accuracy="At 24 and 48 grade only zero scores. Count literal slot agreement plus distinct replacement "
                             "cards whose observed physical read sites match every occurrence of that glyph in both "
                             "replays. Record denominators for planted-touched and candidate-touched reset positions.",
               exact=f"All {CELLS} glyphs re-encrypt under a legal key and at least {MIN_CORRECT} "
                     "planted characters agree. Also report strictly identical named text.",
               stage0=pin(OUT / "STAGE0.json"), sources=list(map(pin, source_files())))


def summarize(rows):
    return dict(n=len(rows), reads=sum(r["exact_read"] for r in rows),
                identical=sum(r["exact_text"] for r in rows), legal=sum(r["legal_key"] for r in rows),
                named=sum(bool(r["named_witnesses"]) for r in rows),
                cpu_s=round(sum(r["cpu_s"] for r in rows), 6))


def pilot(end):
    plan = read(OUT / "PILOT_PLAN.json")
    assert plan["status"] == "PREREGISTERED"
    for spec in plan["sources"]:
        verify(spec)
    base = checked_json(plan["stage0"])
    for spec in [*base["builds"]["build"], *base["builds"]["verified"]]:
        verify(spec)
    tasks = {}
    for tag in TAGS:
        case = checked_json(base["dev"]["sheets"][tag]["sheet"])
        for i in (1, 2):
            for row in matched_start(case, ("pilot", tag, i), "dev"):
                tasks[f"{tag}-{i}-{row['arm']}"] = row
    rows, omitted = run_panel("PILOT", tasks, PILOT_CAP, end)
    arms = {arm: [r for r in rows.values() if r["arm"] == arm] for arm in ("H", "K")}
    threshold = sum(r["handoff_wrong"] <= 32 or r["exact_read"] for r in arms["H"])
    complete = not omitted and len(rows) == len(tasks) and all(r["full_run"] for r in rows.values())
    beats = False
    paired = None
    summaries = {a: summarize(group) | dict(near_final=sum(r["wrong_left"] <= 32 for r in group))
                 for a, group in arms.items()}
    if complete:
        paired = [rows[f"{tag}-{i}-K"]["wrong_left"] - rows[f"{tag}-{i}-H"]["wrong_left"]
                  for tag in TAGS for i in (1, 2)]
        left, right = ([summaries[arm][k] for k in ("reads", "near_final")] for arm in ("H", "K"))
        beats = left + [median(paired)] > right + [0]
    by_horizon = {}
    for horizon in HORIZONS:
        values = [hop for row in arms["H"] for hop in row["prefix"] if hop["horizon"] == horizon]
        counts = [hop["wrong"] for hop in values]
        if counts:
            by_horizon[horizon] = dict(n=len(counts), min=min(counts), median=median(counts), max=max(counts),
                                       zeros=sum(hop["score"] == 0 for hop in values),
                                       wrong=counts, scores=[hop["score"] for hop in values])
    common = [(r["median"], h) for h, r in by_horizon.items() if r["n"] == 8]
    wall = min(common)[1] if common else None
    status = "PASS" if complete and threshold >= 4 and beats else "FAIL" if complete else "AWAKE_CAP"
    checkpoint("PILOT", status=status, complete=complete, threshold_hits=threshold, beats_baseline=beats,
               paired_wrong_reduction=paired, arms=summaries, horizons=by_horizon, first_best_median_horizon=wall,
               rows=rows, omitted=omitted, cpu_s=summarize(list(rows.values()))["cpu_s"])


def freeze():
    pilot_receipt = read(OUT / "PILOT.json")
    assert pilot_receipt["status"] == "PASS"
    base = read(OUT / "STAGE0.json")
    framing, fragments = used_inputs()
    checkpoint("FREEZE", status="FROZEN", version="hd2069-v1", baseline="br2061-v1 (00432cfdf), arm K",
               sources=list(map(pin, source_files())) + base["builds"]["earlier_sources"],
               build=base["builds"]["build"] + base["builds"]["verified"],
               inputs=[framing, *fragments, *map(pin, models()), *(spec["raw"] for spec in PROTOCOL["books"].values())],
               pilot_plan=pin(OUT / "PILOT_PLAN.json"), pilot=pin(OUT / "PILOT.json"),
               starts=dict(namespace=SEEDS, labels=["stage2/<tag>", "stage2/W4/<parent>/<attempt>",
                                                    "stage2/shuffle/<parent>", "stage2/random-key/<parent>"],
                           plant_seeds=[[tag, seed("stage2", tag, "deck"), seed("stage2", tag, "reader")]
                                        for tag in TAGS]),
               gate=dict(tags=TAGS, move_sizes=GATE_SIZES, cpu_s=GATE_CAP, known_letters=0,
                         supply="Only space move and space site. Uniform random starting deck.",
                         pass_rule="At least 3 of 4 exact nine-body reads under the 98% naming and "
                                   "ciphertext-equivalence rule. All three keyless controls complete and "
                                   "yield no legal key or named read. Baseline is a matched positive comparison.",
                         minimum_correct=MIN_CORRECT,
                         controls="W4 (first successful parent in tag order, four attempts per parent), matched "
                                  "per-body histogram and opening-mask shuffle on that parent, independent random "
                                  "legal key generating the same plaintext with parent move and site supplied. "
                                  "Four frozen br2061 K comparators share the plant starts and seeds.",
                         output="Hash every output before grading. Launch plants first, negative controls next, "
                                "then matched full-score baseline runs. Awake deadline applies to all.",
                         horizon_plan=HORIZONS),
               site=dict(report_only=True, caps_cpu_s={"two_sheets": 10.7, "three_sheets": 7.1},
                         full_panel_cpu_s=SITE_CAP, sheets=SITE_SHEETS,
                         curriculum_if_p13_passes=("en2", 13)))


def gate_controls(pool_cases, end):
    misses = []
    for tag, parent in pool_cases.items():
        for i in range(4):
            try:
                w4 = w4_control(parent, seed("stage2", "W4", tag, i), lambda: check(end))
            except RuntimeError as exc:
                if str(exc) != W4_FAILURE:
                    raise
                misses.append([tag, i])
                continue
            shuffled = shuffle_control(parent, seed("stage2", "shuffle", tag))
            source_key = parent["key"]
            for attempt in range(128):
                check(end)
                deck, moves, sites = separator_key(seed("stage2", "random-key", tag, "bank", attempt),
                                                   seed("stage2", "random-key", tag, "row", attempt),
                                                   GATE_SIZES[TAGS.index(tag)])
                key = make_key(deck, 1, sites, moves[-1])
                if any((key["row"][p] + 1) % N == sites[SPACE] for p in sites):
                    continue
                glyphs = encrypt(key, parent["plain"])
                assert all(a != b for body in glyphs for a, b in zip(body, body[1:]))
                replay(key, parent["plain"], glyphs)
                random_key = dict(role="random-key", glyphs=glyphs, key=source_key,
                                  generation_key=key, generation_attempt=attempt)
                break
            else:
                raise RuntimeError("Random-key control generator exhausted its fixed legal-key draws")
            controls = {}
            labels = ("stage2", "W4", tag, i)
            for role, case in (("W4", w4), ("shuffle", shuffled), ("random-key", random_key)):
                row_labels = labels if role == "W4" else ("stage2", role, tag)
                controls[role] = task(case, "H", row_labels, role, random_deck(*row_labels), supplied=source_key)
            return controls, tag, misses
    raise RuntimeError("All frozen W4 control attempts were exhausted")


def fresh(end):
    plan_path = OUT / "FREEZE.json"
    revision = git("log", "-1", "--format=%H", "--", str(plan_path.relative_to(ROOT)))
    assert revision and git("show", f"{revision}:{plan_path.relative_to(ROOT)}") == plan_path.read_text().rstrip()
    git("merge-base", "--is-ancestor", revision, "refs/remotes/origin/main")
    plan = read(plan_path)
    for spec in [*plan["sources"], *plan["build"], *plan["inputs"], plan["pilot_plan"], plan["pilot"]]:
        verify(spec)
    pool = source_pool()
    plants, baselines, cases = {}, {}, {}
    for tag, size in zip(TAGS, GATE_SIZES, strict=True):
        case = cases[tag] = draw(pool, "stage2", tag, size, end)
        plants[tag + "-H"], baselines[tag + "-K"] = matched_start(case, ("stage2", tag), "fresh")
    controls, parent, misses = gate_controls(cases, end)
    write(path_in_work("stage2") / "fragments.json", sorted(pool.known_fragments))
    checkpoint("STAGE2_DRAW", status="PREPARED", freeze_commit=revision, W4_parent=parent, W4_misses=misses)
    rows, omitted = run_panel("STAGE2", plants | controls | baselines, GATE_CAP, end)
    groups = {group: summarize([r for name, r in rows.items() if name in tasks])
              for group, tasks in (("plants", plants), ("controls", controls), ("baseline", baselines))}
    gate_complete = all(name in rows and rows[name]["full_run"] for name in plants | controls)
    baseline_complete = all(name in rows and rows[name]["full_run"] for name in baselines)
    passed = gate_complete and groups["plants"]["reads"] >= 3 and not groups["controls"]["legal"]
    checkpoint("STAGE2", status="PASS" if passed else "P13_FAIL" if gate_complete else "AWAKE_CAP",
               groups=groups, rows=rows, cpu_s=summarize(list(rows.values()))["cpu_s"],
               omitted=omitted, baseline_complete=baseline_complete, freeze_commit=revision)


def scramble(truth, tag):
    rng = Random(seed("site", tag, "scrambled-24"))
    slots = rng.sample(range(N), 24)
    perm = slots[:]
    while any(a == b for a, b in zip(slots, perm, strict=True)):
        rng.shuffle(perm)
    deck = truth[:]
    for a, b in zip(slots, perm, strict=True):
        deck[a] = truth[b]
    assert wrong(deck, truth) == 24
    return deck


def sites(end):
    fresh_result = read(OUT / "STAGE2.json")
    passed = bool(fresh_result and fresh_result["status"] == "PASS")
    pool = source_pool()
    panel = [(tag, size, "K") for tag, size in SITE_SHEETS]
    if passed:
        panel += [("en2", 13, "H")]
    cap = 7.1 if passed else 10.7
    assert cap * N * len(panel) < SITE_CAP
    tasks, exclusions, truths = {}, {}, {}
    for tag, size, arm in panel:
        case = draw(pool, "site", tag, size, end)
        key = case["key"]
        deck = scramble(key["physical"], tag) if arm == "K" else random_deck("site", tag)
        truths[tag] = key["sites"][SPACE]
        exclusions[tag] = [s for s in range(N) if key["row"][s] == (s - 1) % N]
        for site in range(N):
            if site not in exclusions[tag]:
                tasks[f"{tag}-{site:02}"] = task(case, arm, ("site", tag, site), "site", deck,
                                                 site=site, errors=24 if arm == "K" else N)
    write(path_in_work("stage3") / "fragments.json", sorted(pool.known_fragments))
    rows, omitted = run_panel("STAGE3", tasks, cap, end)
    results = {}
    for tag, _, arm in panel:
        slate = {int(name.split("-")[1]): r for name, r in rows.items() if name.startswith(tag + "-")}
        complete = len(slate) + len(exclusions[tag]) == N and all(r["full_run"] for r in slate.values())
        zeros = [p for p, r in slate.items() if r["final_score"] == 0]
        best = min(slate, key=lambda s: (slate[s]["final_score"], s)) if slate else None
        found = slate.get(truths[tag])
        results[tag] = dict(arm=arm, complete=complete, tested=len(slate), illegal_candidates=exclusions[tag],
                            planted_site=truths[tag], zero_sites=zeros, unique_planted_zero=complete and zeros == [truths[tag]],
                            winner=best, winner_score=slate[best]["final_score"] if slate else None,
                            planted_score=found["final_score"] if found else None,
                            exact_read=bool(found and found["exact_read"]), correct_chars=found["correct_chars"] if found else None,
                            wrong_left=found["wrong_left"] if found else None,
                            scores={p: r["final_score"] for p, r in slate.items()},
                            cpu_s=summarize(list(slate.values()))["cpu_s"])
    total = summarize(list(rows.values()))["cpu_s"]
    assert total <= SITE_CAP
    checkpoint("STAGE3", status="REPORT_ONLY" if all(r["complete"] for r in results.values()) else "AWAKE_CAP",
               sheets=results, omitted=omitted, cpu_s=total, cap_per_site=cap)


def retention():
    cache = WORK / "tmp"
    files = [p for p in sorted(WORK.rglob("*")) if p.is_file()]
    size = sum(p.stat().st_size for p in files)
    cleanup = 0
    if size > 1 << 30:
        for path in files:
            if cache in path.parents:
                cleanup += path.stat().st_size
                path.unlink()
    kept = [pin(p) for p in files if p.is_file() and cache not in p.parents]
    checkpoint("RETAINED", status="COMPLETE", files=kept, bytes=sum(p["bytes"] for p in kept),
               scratch_removed_bytes=cleanup, purpose="Verified builds, solver inputs and sealed outputs, "
               "graded horizon, handoff and final decks, synthetic sheets and readable witnesses where available.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("plan", "pilot", "freeze", "stage2", "stage3", "retained"))
    args = parser.parse_args()
    environment(path_in_work("tmp"))
    interruptible()
    stage = args.stage.upper()
    end = begin(stage, reserve=60 if stage in ("STAGE3", "RETAINED") else 90)
    actions = {"plan": preregister, "pilot": lambda: pilot(end), "freeze": freeze,
               "stage2": lambda: fresh(end), "stage3": lambda: sites(end), "retained": retention}
    try:
        actions[args.stage]()
    except Exception as exc:
        checkpoint(stage + "_ERROR", status="ERROR", detail=repr(exc))
        raise


if __name__ == "__main__":
    main()
