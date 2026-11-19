"""Freeze, run, and grade the opened synthetic READSAT practice comparison."""
from importlib.metadata import version
import json
import os
import signal
from pathlib import Path
import subprocess
import sys

from rs1455_common import (ANSWERS, ASSETS, CASES, LIMIT, OPENED, OUT, PYTHON, REPLANTS, ROOT,
                           STOCK, WORK, checked, checkpoint, child, guard, setup)
from sc1409_replay_io import parse, pin, read, text_hash, write
from sc1409_replay_sat import awake

SOLVE = ROOT / "scripts/rs1455_solve.py"
PILOT = ("en0_free", "random_en0_free", "en0_clamped")
PILOT_CAP = 600
PANEL_CAPS = (1200, 2400)
PANEL_DROP = ("shuffled", *REPLANTS, "fi0", "fi1")
SCRIPTS = ("common", "pins", "model", "solve", "checks", "run")


def git(*args):
    return subprocess.check_output(["git", *args], cwd=ROOT, timeout=20).strip()


def environment():
    os.environ["PYTHONPATH"] = os.pathsep.join((str(STOCK), str(ROOT / "scripts")))


def freeze():
    checkpoint("FREEZE_START")
    checks = read(OUT / "STAGE1.json")
    assert checks["status"] == "PASS"
    files = [ROOT / f"scripts/rs1455_{stem}.py" for stem in SCRIPTS]
    files += [OUT / name for name in ("START.json", "STAGE0.json", "STAGE0_ADAPTER.json", "STAGE1.json",
                                  "PLAN.md", "REPRODUCE.md")]
    checkpoint("PROTOCOL", status="FROZEN_BEFORE_PILOT",
               purpose="Opened synthetic puzzle practice, L1249, 29 cards and 27 letters, 449 of 1027 known.",
               cases=CASES, sources=list(map(pin, files)), package_versions={k: version(k) for k in ("python-sat", "numpy")},
               model=dict(clamped="Unchanged CLAUSEGUIDE adaptive plain B with regenerated clamped root masks",
                          free="Sparse prefix transport, same 448-link stock suffix policy then thin links. Anchor reader 0 at site 0, normalized +1, and retain unobserved letter labels. Use distinct readers and exact hole landing for every move.",
                          suffix="First unknown emissions built initially. Later complete key projections are physically replayed, then refine first bad emission per message and block accepted texts with deferred match literals.",
                          prop="No optional PROP clauses. Reset sharing, row-zero shift and emissions follow directly from exact prefix transport. Hole landing and injective readers are part of the key law.",
                          search="Frozen CaDiCaL 3.0 seed 1409 and stock phase policy, 240 conflicts per chunk, no language-guided phases, restarts as in frozen plain B/P."),
               pilot=dict(arms=PILOT, cap=PILOT_CAP, order="Two free arms concurrently, followed by en0 clamped",
                          gate="Either free arm has a legal certificate, fixes at least 14 of 27 readers, or reaches 0.25 of the supplied conflict rate while its count of permanently fixed readers grows from the last snapshot at or before 540 s through the 600 s cutoff.",
                          rate="Backend conflicts per charged awake solver-child second, including construction. Also report search-only rate after initial root snapshot. A zero supplied conflict count does not qualify the ratio limb."),
               panel=dict(cases=CASES, cutoffs=PANEL_CAPS, drop_order=PANEL_DROP,
                          continue_after_drops="If more reductions are needed to retain all 1200 s cells, drop 2400 s null, then en1, then en0.",
                          rule="C1 R2 else guarded R0, unchanged 1394 tables and guard. At a common available cutoff at least 3 of 4 opened plants must give 1007 of 1027 correct and exact replay of both legal keys on all nine messages. Null and SHUFFLED must both abstain.",
                          control="Pinned 1454 SHUFFLED packet. It shuffles glyphs across the full length of each message and retains the crib labels and per-message glyph histograms, with no immediate doubles. The fresh null instead preserves all crib ciphertext."),
               watchdog=dict(max_workers=2, rss_bytes=4 << 30, launch_floor=6 << 30, hard_seconds=LIMIT),
               read_scope="Named local copies only. No eyes, private fixture, sealed-ungraded data, or other job trees.")


def published():
    rel = str((OUT / "PROTOCOL.json").relative_to(ROOT))
    frozen = (OUT / "PROTOCOL.json").read_bytes()
    if git("show", f"origin/main:{rel}") != frozen.strip():
        raise RuntimeError("The exact local protocol is absent from origin/main")
    protocol = read(OUT / "PROTOCOL.json")
    for item in protocol["sources"]:
        checked(Path(item["path"]), item)
    for item in read(OUT / "STAGE0.json")["assets"]:
        checked(Path(item["path"]), item)
    start = read(OUT / "STAGE0.json")
    for spec in start["inputs"].values():
        for item in spec.values():
            checked(Path(item["path"]), item)
    for item in start["sources"]:
        checked(Path(item["path"]), item)
    clamped_root = read(OUT / "STAGE1.json")["clamped"]["opened_root"]["output"]
    checked(WORK / "en0.root.json", clamped_root)
    return git("log", "-1", "--format=%h", "origin/main", "--", rel).decode()


def launch(tag, case, mode, cap):
    folder = WORK / "runs" / tag
    folder.mkdir(parents=True, exist_ok=True)
    output = folder / "native.json"
    assert not output.exists() and not output.with_suffix(".trace.jsonl").exists()
    now = awake()
    active = guard.start_child([PYTHON, "-B", SOLVE, "solve", mode,
                                WORK / f"runtime/{case}.txt", WORK / "en0.root.json", output,
                                str(now + cap - 1.5), str(now)], folder, cap)
    return output, active


def trace_rows(native):
    trace = native.with_suffix(".trace.jsonl")
    if not trace.exists():
        return []
    rows = []
    for line in trace.read_text().splitlines(keepends=True):
        if line.endswith("\n"):
            rows.append(json.loads(line))
    return rows


def cover(trace, cutoff):
    events = [e for e in trace if e["seconds"] <= cutoff]
    return events[-1] if events else {}


def grade(case, native, cutoff):
    from lr1434_score import Model, select
    from rs1455_solve import checked_physical

    packet = parse(WORK / f"runtime/{case}.txt")
    answer = ANSWERS / f"{case}.json"
    truth = read(answer) if answer.exists() else None
    truth_text = truth["plaintext"] if truth else None
    truth_readers = truth.get("readers", packet.readers) if truth else None
    if truth:
        checked_physical(packet.packet(), truth, truth_text, packet.names, packet.moves)
    raw = read(native) if native.exists() else {}
    records = [entry for entry in raw.get("certificates", []) if entry["seconds"] <= cutoff]

    def grade_layout(witness):
        layout = witness.get("readers", packet.readers)
        return dict(layout=layout, true_layout=truth_readers,
                    exact_readers=(sum(a == b for a, b in zip(layout, truth_readers, strict=True))
                                   if truth_readers is not None else None))

    additions = []
    for entry in records:
        witness = entry["witness"]
        text = witness["plaintext"]
        checked_physical(packet.packet(), witness, text, packet.names, packet.moves)
        assert text_hash(text) == entry["text_sha256"]
        differences = ([i for i, (a, b) in enumerate(zip(
            (x for row in text for x in row), (x for row in truth_text for x in row), strict=True))
                        if a != b] if truth_text is not None else None)
        additions.append(dict(correct=1027-len(differences) if differences is not None else None,
                              residual_positions=differences, equivalent=differences is not None,
                              exact_messages=9, seconds=entry["seconds"],
                              text_sha256=entry["text_sha256"], **grade_layout(witness)))
    thresholds = read(ASSETS / "GUARD_THRESHOLDS.json")["cutoffs"]["worst_message"]
    indices, scores = select(Model(packet), records, thresholds)
    selected = indices["C1"]
    best = max((r for r in additions if r["correct"] is not None),
               key=lambda r: r["correct"], default=None)
    return dict(cutoff=cutoff, certificates=len(records), exact_replayed=len(records), best=best,
                c1="abstain" if selected is None else "R2" if indices["R2"] is not None else "guarded R0",
                selected=additions[selected] | {"language_score": scores[selected]} if selected is not None else None,
                raw_fourgram_floor=sum(s["old4"] >= -2.46 for s in scores), truth_layout=truth_readers,
                success=selected is not None and additions[selected]["equivalent"]
                and additions[selected]["correct"] >= 1007)


def summarize(case, output, timing, cuts):
    trace = trace_rows(output)
    raw = read(output) if output.exists() else {}
    seals = [pin(path) for path in (output, output.with_suffix(".trace.jsonl")) if path.exists()]
    write(output.with_suffix(".seal.json"), seals)
    metric = []
    for cutoff in cuts:
        event = cover(trace, cutoff)
        stats = event.get("searching", {})
        conflicts = stats.get("conflicts", 0)
        first = trace[0]["seconds"] if trace else None
        duration = min(cutoff, timing["awake_seconds"])
        observed = min(cutoff, event.get("seconds", 0))
        cause = timing["watchdog"] or raw.get("status", "NO_SNAPSHOT")
        if timing["returncode"] and not timing["watchdog"]:
            cause = "CHILD_ERROR"
        candidate = grade(case, output, cutoff)
        truth = candidate["truth_layout"]
        fixed = event.get("fixed_readers", {})
        forces = [e["forced_prefix"] for e in trace if e["seconds"] <= cutoff and e["forced_prefix"]]
        deepest = [max(per_message) for per_message in zip(*forces, strict=True)]
        candidate.update(cause=cause, conflicts=conflicts, conflict_rate=conflicts / duration,
                         search_conflict_rate=(conflicts / (observed-first)
                                               if first is not None and observed > first else None),
                         sat=stats, fixed_readers=fixed,
                         fixed_reader_count=event.get("fixed_reader_count", 0),
                         fixed_matching_truth=(sum(truth[int(x)] == site for x, site in fixed.items())
                                               if truth is not None else None),
                         fixed_count_at_90pct=cover(trace, .9 * cutoff).get("fixed_reader_count", 0),
                         max_forced_hidden=max((e["forced_hidden"] for e in trace
                                                if e["seconds"] <= cutoff), default=0),
                         forced_prefix_by_message=event.get("forced_prefix", []),
                         deepest_fixed_prefix_by_message=deepest,
                         complete_proposals=event.get("models", 0),
                         rejected_proposals=event.get("rejected", 0),
                         snapshot_at=event.get("seconds"), cnf=event.get("cnf"),
                         initial_cnf=raw.get("initial_cnf"),
                         peak_rss_bytes=max(timing["sampled_peak_rss"], raw.get("peak_rss_bytes", 0)))
        metric.append(candidate)
    return dict(case=case, child=timing, seals=seals, cutoffs=metric)


def batch(jobs):
    arrivals = {}
    try:
        for tag, case, mode, cap, cuts in jobs:
            arrivals[tag] = (case, cuts, *launch(tag, case, mode, cap))
    except BaseException:
        for _, _, _, active in arrivals.values():
            process = active[0]
            if process.poll() is None:
                try:
                    os.killpg(process.pid, signal.SIGKILL)
                except ProcessLookupError:
                    pass
            process.wait()
        raise
    receipts = guard.wait_children([row[-1] for row in arrivals.values()])
    result = {}
    for tag, (case, cuts, output, _) in arrivals.items():
        directory = output.parent / "grade"
        directory.mkdir()
        target = directory / "receipt.json"
        graded = child([PYTHON, "-B", __file__, "grade", case, output, target, *map(str, cuts)],
                       directory, 100)
        result[tag] = read(target) | {"grade_child": graded}
        assert result[tag]["child"] == receipts[output.parent]
    return result


def pilot():
    published_commit = published()
    checkpoint("STAGE2_START", published_freeze=published_commit)
    arms = batch([(name, case, "readers_free", PILOT_CAP, (PILOT_CAP,))
                  for name, case in zip(PILOT[:2], ("en0", "random_en0"), strict=True)])
    checkpoint("STAGE2_FREE", arms=arms)
    arms.update(batch([(PILOT[2], "en0", "readers_clamped", PILOT_CAP, (PILOT_CAP,))]))
    supplied = arms[PILOT[2]]["cutoffs"][0]
    gates = {}
    for name in PILOT[:2]:
        row = arms[name]["cutoffs"][0]
        rate_ratio = (row["conflict_rate"] / supplied["conflict_rate"]
                      if supplied["conflict_rate"] else None)
        growing = row["fixed_reader_count"] > row["fixed_count_at_90pct"]
        gates[name] = dict(relative_rate=rate_ratio, growing=growing,
                           advance=bool(row["certificates"] or row["fixed_reader_count"] >= 14
                                        or (rate_ratio is not None and rate_ratio >= .25 and growing)))
    checkpoint("STAGE2", status="COMPLETE", arms=arms, gates=gates,
               advance=any(x["advance"] for x in gates.values()))


def panel():
    gate = read(OUT / "STAGE2.json")
    checkpoint("STAGE3_START", pilot_advance=gate["advance"])
    if not gate["advance"]:
        checkpoint("STAGE3", status="SKIPPED_PILOT_GATE", arms={}, advance=False)
        return
    caps = {case: PANEL_CAPS[-1] for case in CASES}
    order = tuple(zip(CASES[::2], CASES[1::2], strict=True))

    def required():
        return sum(max(caps[a], caps[b]) for a, b in order) + 480

    for to_drop in (*PANEL_DROP, "null_en0", "en1", "en0"):
        if required() <= LIMIT - guard.elapsed():
            break
        caps[to_drop] = PANEL_CAPS[0]
    arms = {}
    for left, right in order:
        remaining = LIMIT - guard.elapsed() - 300
        jobs = [(f"panel_{case}", case, "readers_free", caps[case],
                 tuple(cutoff for cutoff in PANEL_CAPS if cutoff <= caps[case]))
                for case in (left, right) if caps[case] <= remaining]
        if jobs:
            arms.update(batch(jobs))
        checkpoint("STAGE3_PROGRESS", arms=arms, planned_caps=caps)
    evaluations = {}
    for cutoff in PANEL_CAPS:
        rows = {row["case"]: cell for row in arms.values() for cell in row["cutoffs"]
                if cell["cutoff"] == cutoff}
        passes = [case for case in OPENED if case in rows and rows[case]["success"]]
        controls = all(case in rows and rows[case]["c1"] == "abstain"
                       and rows[case]["cause"] not in {"CHILD_ERROR", "RSS_4_GiB"}
                       for case in ("null_en0", "shuffled"))
        evaluations[cutoff] = dict(plants_passed=passes, controls_clean=controls,
                                   advance=len(passes) >= 3 and controls)
    checkpoint("STAGE3", status="COMPLETE" if len(arms) == len(CASES) else "TIME_LIMIT",
               arms=arms, evaluations=evaluations,
               advance=any(row["advance"] for row in evaluations.values()))


def main():
    setup()
    environment()
    if sys.argv[1] == "grade":
        case, raw, receipt, *cuts = sys.argv[2:]
        raw = Path(raw)
        write(receipt, summarize(case, raw, read(raw.parent / "child.json"), tuple(map(int, cuts))))
    else:
        {"freeze": freeze, "pilot": pilot, "panel": panel}[sys.argv[1]]()


if __name__ == "__main__":
    main()
