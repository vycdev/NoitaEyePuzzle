"""Freeze, run and checkpoint the revealed synthetic deck-size ladder."""
from pathlib import Path
import signal
import sys

from dl1457_plants import CASES, PREFIXES, SIZES, check_keys, generate, load_case, seeds, tie_audit
from dl1457_replay import ARMS, PREVIOUS, WM, run_batch
from dl1457_packets import render, replay
from dl1457_runtime import (HARD, GRACE, OUT, WORK, begin, can_fit, checkpoint, committed,
                            elapsed, interrupt, iter_lines, load, native_path, pin, publish, verify)

CAP = 1200
MINIMUM = 1007
OPTIONAL_FLOOR = 40 * 60


def freeze_plan():
    start = load(OUT / "STAGE1.json")
    assert start["status"] == "PASS"
    return checkpoint(
        "PLAN", status="FROZEN_LOCAL", arm=start["passing_arm"], arms=ARMS, seeds=seeds(),
        budget_seconds=CAP, worker_slots=2, disk_floor_gib=6, watchdog_gib=4,
        known_prefixes=list(PREFIXES), cases=CASES, deck_sizes=SIZES,
        model="L1249; names unknown; readers floor(N*x/27) supplied; reset per message",
        rule="C1 selects frozen R2, else the frozen guarded R0. A plant must recover at least 1007/1027 and independently re-encrypt all nine messages under a legal key; the planted key also replays the same ciphertext. Null requires C1 abstention and zero readable certificates.",
        progression="Run 31 with its null. Climb on >=3/4 plants and a clean 31 null; stop at first failed plant size. Run the matched null at the highest passing primary size above 31. If 31 misses 3/4 under F1, retry its four plants once with F2. A passing F2 retry gets its matched null and ends the fallback. If Stage 1 already required F2, one 31 attempt is sufficient.",
        time_policy="Reserve full per-case caps, closeout reserve and the selected higher-rung null. Drop optional 43, 37, 35, then the F2 retry as needed. Start optional 43 only after the mandatory ladder, with at least 40 minutes remaining.",
        tie_fit="Ordinary least squares of binary tie count on N, pooled and separately for the two sources. Exclude the 43-card 90%-known reference from the fit.",
        grade_scope="Opened-text practice only. Stage 1 requires exact text on both 29-card replays. No actual puzzle input.",
        branch_rank="Report the last logged pre-pop rank at a cap or return; the eviction operation removes exact rank cap+1. Where a rank was not sampled at the exact cap, the log fields identify the last sample.",
        prior_gate=pin(OUT / "STAGE1.json"), source_change=pin(Path("scripts/dl1457_frontier.patch")),
        audit_change=pin(Path("scripts/dl1457_tie_range.patch")))



def baseline_diff():
    old = load(PREVIOUS / "BASELINE_SEAL.json")
    old_trace, = [item for item in old["output"] if item["path"].endswith(".expansions.jsonl")]
    verify(old_trace)
    wide_trace = native_path("replay_F1_29_en0", ".expansions.jsonl")
    fields = {"node", "depth", "letter", "cell", "inverse", "children", "priority", "decided", "subtree"}
    first_snapshot, first_branch = None, None
    for narrow, wide in zip(iter_lines(Path(old_trace["path"])), iter_lines(wide_trace)):
        changes = {key: [narrow[key], wide[key]] for key in narrow if narrow[key] != wide[key]}
        if changes and first_snapshot is None:
            first_snapshot = dict(node=narrow["node"], differences=changes)
        if fields & changes.keys():
            first_branch = dict(node=narrow["node"], differences=changes)
            break
    return checkpoint("BASELINE_DIFF", status="COMPLETE", first_snapshot=first_snapshot,
                      first_branch=first_branch, old=old_trace, fixed=pin(wide_trace))

def stage2():
    begin("STAGE2")
    plan = freeze_plan()
    baseline_diff()
    plants = generate()
    checks = check_keys(plants)
    audit = tie_audit(plants)
    checkpoint("STAGE2", status="PASS", physical_known_key_messages=144, wrong_legal_rows_rejected=4,
               historical_43=audit["reference"], inputs=pin(OUT / "PLANTS.json"),
               checks=pin(OUT / "KEY_CHECKS.json"), ties=pin(OUT / "TIES.json"))
    paths = sorted(Path("scripts").glob("dl1457_*")) + sorted(OUT.glob("*.json"))
    revision = publish("Freeze DECKLADDER2 state-count frontiers and synthetic ladder", paths)
    checkpoint("PUBLISHED_FREEZE", status="PUSHED", revision=revision, plan=pin(OUT / "PLAN.json"),
               stage2=pin(OUT / "STAGE2.json"), arm=plan["arm"])
    return revision


def run_size(n, arm, names=CASES):
    plants = load(OUT / "PLANTS.json")["sizes"][str(n)]
    jobs = [(f"ladder_{n}_{arm}_{name}", *load_case(plants[name])) for name in names]
    return run_batch(jobs, CAP, arm, MINIMUM)


def rung(n, arm, with_null=False):
    rows = run_size(n, arm, (*CASES, "null") if with_null else CASES)
    results = [row for row in rows if not row["tag"].endswith("_null")]
    control = rows[-1] if with_null else None
    return checkpoint(f"RUNG_{n}_{arm}", status="COMPLETE", n=n, arm=arm,
                      passing=sum(row["passed"] for row in results),
                      case_tags=[row["tag"] for row in results],
                      null_tag=control["tag"] if control else None,
                      null_clean=control["null_clean"] if control else None)


def wide43(arm):
    tag = "wide43_90_en0"
    wm = load(WM / "RUN_FREEZE.json")["inputs"]["1315001_90"]
    old_input = Path(verify(wm["input"])["path"])
    old_tracker = verify(wm["tracker"])
    history = load(Path("results/domain43_1424_20261118/STAGE0.json"))["inputs"]["1315001"]
    packet, truth = (load(verify(history[key])["path"]) for key in ("packet", "answer"))
    sizes = wm["known_by_message"]
    assert sum(sizes) == 920
    packet["crib"] = [text[:k] + [None]*(len(text)-k) for text, k in zip(truth["plaintext"], sizes, strict=True)]
    assert len(replay(packet, truth)) == 1027
    tokens = old_input.read_text().split()
    seed = int(tokens[5])
    control = render("wide43_baseline_framing", packet, CAP, seed, tracker=old_tracker["path"])
    tokens[3] = str(CAP)
    assert control.read_text().split() == tokens
    row, = run_batch([(tag, packet, truth, seed)], CAP, arm, MINIMUM)
    baseline = load(WM / "CASE_1315001_90.json")
    return checkpoint("WIDE43", status="COMPLETE", case_tag=row["tag"], known=920,
                      prior={field: baseline[field] for field in
                             ("budget", "nodes", "frontier_cap", "frontier_peak", "beam_pruned", "planted", "certified_completions")},
                      historical_input=pin(old_input), historical_tracker=old_tracker)


def stage3():
    begin("STAGE3")
    freeze = load(OUT / "PUBLISHED_FREEZE.json")
    assert freeze["status"] == "PUSHED"
    plan = committed(freeze["revision"], OUT / "PLAN.json")
    committed(freeze["revision"], OUT / "PLANTS.json")
    committed(freeze["revision"], OUT / "STAGE2.json")
    for item in load(OUT / "STAGE0.json")["builds"] + load(OUT / "STAGE0.json")["fg1412_assets"]:
        verify(item)
    arm = plan["arm"]
    primary, fallback, missed, stopped = [], None, [], None
    for n in SIZES:
        # 31 runs five cases. Higher rungs run four plus a contingency for
        # the last passing size's null, deferred until the stopping point.
        if not can_fit(3*(CAP+GRACE) + 90):
            missed = list(SIZES[SIZES.index(n):])
            stopped = "insufficient awake time for full rung and matched-null reserve"
            break
        row = rung(n, arm, with_null=n == 31)
        primary.append(row)
        if row["passing"] < 3:
            stopped = "first rung below three passing plants"
            break
        if n == 31 and not row["null_clean"]:
            stopped = "31-card null vetoed the ladder"
            break
    primary_passes = [row for row in primary if row["passing"] >= 3]
    best = primary_passes[-1] if primary_passes else None
    if best and best["n"] > 31:
        null, = run_size(best["n"], arm, ("null",))
        best = dict(best, null_tag=null["tag"], null_clean=null["null_clean"])
    if primary and primary[0]["passing"] < 3 and arm == "F1":
        if can_fit(3*(CAP+GRACE) + 90):
            fallback = rung(31, "F2")
            if fallback["passing"] >= 3:
                null, = run_size(31, "F2", ("null",))
                best = dict(fallback, null_tag=null["tag"], null_clean=null["null_clean"])
        else:
            stopped = f"{stopped}; F2 retry omitted for awake limit"
    result = checkpoint("LADDER", status="COMPLETE", primary=primary, fallback=fallback, best=best,
                        untested_for_time=missed, stop_reason=stopped)
    optional = None
    if HARD - elapsed() >= OPTIONAL_FLOOR and can_fit(CAP+GRACE+90):
        optional = wide43(arm)
    else:
        checkpoint("WIDE43", status="SKIPPED", reason="less than 40 minutes of awake time remained")
    return checkpoint("STAGE3", status="COMPLETE", ladder=pin(OUT / "LADDER.json"),
                      optional_43=None if optional is None else optional["case_tag"], largest=result["best"])


if __name__ == "__main__":
    for sig in (signal.SIGINT, signal.SIGTERM):
        signal.signal(sig, interrupt)
    action, = sys.argv[1:]
    if action not in ("stage2", "stage3"):
        raise SystemExit(f"Unknown action {action}")
    try:
        (stage2 if action == "stage2" else stage3)()
    except Exception as exc:
        checkpoint(action.upper() + "_ERROR", status="ERROR", error=repr(exc))
        raise
