"""Freeze and run the sequential WIDEMASK43 practice ladder."""
from pathlib import Path
import signal
import sys

from wm1439_exact import BINARY, FG, native_path
from wm1439_grade import MINIMUM, grade, rules_pin
from wm1439_packets import (DOMAINS, FRACTIONS, NULL_SEED, PLANTS, mask, render,
                            shuffle_suffix, source, write_tracker)
from wm1439_runtime import (CLOSE_RESERVE, HARD, OUT, STAGE0, WORK, checkpoint, child,
                            elapsed, git, interrupt, load, pin, publish, verify)

FREEZE = OUT / "RUN_FREEZE.json"
DECODE_SECONDS = 1800
NULL_SECONDS = 900
GRACE = 5
CODE = sorted(Path("scripts").glob("wm1439_*"))


def freeze():
    if FREEZE.exists():
        return load(FREEZE)
    assert elapsed() < STAGE0 and load(OUT / "STAGE0.json")["status"] == "PASS"
    items, null_meta = {}, {}
    for case in PLANTS:
        packet, truth, _ = source(case)
        tracker = write_tracker(case, truth)
        for fraction in FRACTIONS:
            masked, sizes = mask(packet, truth, fraction)
            tag = f"{case}_{fraction}"
            inp = render(tag, masked, DECODE_SECONDS, int(case), tracker=tracker)
            items[tag] = dict(input=pin(inp), tracker=pin(tracker), fraction=fraction,
                              language=packet["language"], stage_seconds=DECODE_SECONDS,
                              known=sum(sizes), known_by_message=sizes)
            if case == PLANTS[0]:
                null, attempts = shuffle_suffix(masked, sizes)
                name = f"null_{fraction}"
                inp = render(name, null, NULL_SECONDS, NULL_SEED)
                items[name] = dict(input=pin(inp), fraction=fraction,
                                   language=packet["language"], stage_seconds=NULL_SECONDS,
                                   known=sum(sizes), known_by_message=sizes)
                null_meta[fraction] = dict(seed=NULL_SEED, shuffle_attempts_by_message=attempts)
    return checkpoint(
        "RUN_FREEZE", status="FROZEN", solver=pin(BINARY), sources=[pin(p) for p in CODE],
        fg1412_freeze=pin(FG / "RUN_FREEZE.json"),
        baseline_domain_runs=[pin(DOMAINS / f"RUN_panel_{lang}.json") for lang in ("en", "fi")],
        exactness=pin(OUT / "STAGE0.json"), workers=1, rss_limit_bytes=4 << 30, disk_floor_bytes=6 << 30,
        inputs=items, nulls=null_meta, success_min_correct=MINIMUM,
        beam_width=20000, beam_limit_bytes=256 << 20, order="frequent",
        search_flags=[], supplied_names=False, advance=1,
        readers="Frozen floor(n*x/27) spacing for 43 cards.",
        seal_order="Practice answers are revealed and tracker is observation only. Pin output before grading.",
        order_rule="90% EN then FI then 90% null. Stop if both have zero certificates and both true branches were pruned. Otherwise 75% EN then FI; try 7/16 only after a passing 75% C1 return. Run a null at the lowest fraction reached. Keep full case budgets and reserve the matching null.",
        success_rule="At least one 90% C1 return at 1007/1027 or greater with both legal keys independently replaying all nine messages, and an abstaining 90% null with zero texts at the floor.",
        clean_null_rule="Evaluable within-budget endpoint, no R2 or C1 pick and zero certificates at the readability floor.",
        full_budget_feasibility="Full 90%, 75%, 7/16 and two nulls maximum 12600 solver seconds. The hard 10800 awake limit takes precedence.",
        memory_layout="64-bit masks and compact ordered catalogue; frozen frontier byte formula applied to the larger state.",
        selection=rules_pin())


def push_freeze():
    protocol = freeze()
    receipt = OUT / "PUBLICATION.json"
    if receipt.exists():
        return protocol
    if git("show", f"origin/main:{FREEZE}", check=False).stdout == FREEZE.read_text():
        commit = git("log", "-1", "--format=%H", "origin/main", "--", FREEZE).stdout.strip()
    else:
        paths = [*CODE, OUT / "START.json", OUT / "STAGE0_START.json", OUT / "STAGE0.json", FREEZE]
        paths.extend(sorted(OUT.glob("CHECK_*.json")))
        commit = publish("Freeze WIDEMASK43 practice panel and widened 1393 build", paths)
    git("merge-base", "--is-ancestor", commit, "origin/main")
    assert git("show", f"{commit}:{FREEZE}").stdout == FREEZE.read_text()
    assert elapsed() < STAGE0, "Stage 0 exceeded 50 minutes before publication"
    checkpoint("PUBLICATION", status="PUSHED", commit=commit, freeze=pin(FREEZE))
    return protocol


def can_run(seconds, reserve=0):
    return HARD - CLOSE_RESERVE - elapsed() >= seconds + GRACE + reserve


def suffix(tag, fraction, null):
    case = PLANTS[0] if null else tag.rsplit("_", 1)[0]
    packet, truth, _ = source(case)
    masked, sizes = mask(packet, truth, fraction)
    if null:
        masked, _ = shuffle_suffix(masked, sizes)
        truth = None
    return masked, truth


def branch_status(observation, null):
    if null:
        return None
    for name in ("returned", "pruned", "queued", "active"):
        depth = observation.get(f"truth_{name}_depth", -1)
        if depth >= 0:
            return dict(status=name, depth=depth)
    return dict(status="unobserved", depth=None)


def run_case(tag, protocol):
    receipt = OUT / f"CASE_{tag}.json"
    if receipt.exists():
        return load(receipt)
    item = protocol["inputs"][tag]
    budget = item["stage_seconds"]
    null = tag.startswith("null_")
    files = [verify(item["input"]), verify(protocol["solver"])]
    if not null:
        files.append(verify(item["tracker"]))
    packet_path = files[0]["path"]
    timing = child(tag, [BINARY, packet_path, native_path(tag)], budget, grace=GRACE)
    row = load(native_path(tag)) if native_path(tag).is_file() else {}
    trace = native_path(tag, ".observation.json")
    planted = branch_status(load(trace) if trace.is_file() else {}, null)
    evaluable = (timing["watchdog"] is None and timing["returncode"] == 0
                 and row.get("status") in ("CAPPED", "ALL", "UNSAT", "BEAM_EXHAUSTED"))
    output_pins = [pin(path) for suffix in ("", ".certificates.jsonl", ".texts.jsonl",
                                            ".expansions.jsonl", ".observation.json", ".letters.json")
                   if (path := native_path(tag, suffix)).is_file()]
    checkpoint(f"SEAL_{tag}", status="SEALED", input=files[0], output_pins=output_pins,
               child=timing)
    scores = {}
    if evaluable:
        masked, truth = suffix(tag, item["fraction"], null)
        scores = grade(tag, masked, truth, budget, row, protocol["selection"])
    selected = scores.get("C1")
    passed = bool(selected and selected["correct"] is not None and selected["correct"] >= MINIMUM)
    clean = bool(null and evaluable and scores["R2"] is None and selected is None and not scores["readable"])
    if passed or clean:
        limit = None
    elif null:
        limit = timing["watchdog"] or ("selection" if evaluable else "child error")
    elif planted["status"] == "pruned":
        limit = "width"
    elif timing["watchdog"]:
        limit = timing["watchdog"]
    elif not evaluable:
        limit = "child error"
    elif scores["retained_at_98"] or selected:
        limit = "selection" if scores["retained_at_98"] else "time" if row["status"] == "CAPPED" else "search"
    else:
        limit = "time" if row["status"] == "CAPPED" else "search"
    fields = ("elapsed_seconds", "nodes", "beam_pruned", "frontier_cap", "frontier_peak",
              "certified_completions", "distinct_texts", "root_seconds", "maximum_depth")
    return checkpoint(f"CASE_{tag}", status=row.get("status", "NO_OUTPUT"), tag=tag,
                      known=item["known"], budget=budget, fraction=item["fraction"],
                      peak_rss_bytes=timing["peak_rss_bytes"],
                      free_bytes_before=timing["free_bytes_before"], watchdog=timing["watchdog"],
                      eval_ok=evaluable, planted=planted, failure_link=limit,
                      passes=passed, clean_null=clean, child_seconds=timing["elapsed_seconds"],
                      **{field: row.get(field) for field in fields}, **scores)


def run():
    protocol = push_freeze()
    for spec in protocol["sources"]:
        verify(spec)
    for sig in (signal.SIGINT, signal.SIGTERM):
        signal.signal(sig, interrupt)
    checkpoint("STAGE1_START", status="RUNNING")
    panel = [run_case(f"{case}_90", protocol) for case in PLANTS]
    null90 = run_case("null_90", protocol)
    width = all(row["eval_ok"] and not row["certified_completions"] and
                row["planted"]["status"] == "pruned" for row in panel)
    checkpoint("STAGE1", status="WIDTH_WALL" if width else "COMPLETE",
               cases=[row["tag"] for row in panel], null=null90["tag"], null_clean=null90["clean_null"],
               success=any(row["passes"] for row in panel) and null90["clean_null"],
               width_wall=width)
    if width:
        checkpoint("STAGE2", status="WITHHELD_WIDTH_WALL", fractions=[], omitted=["75", "716"])
        return
    checkpoint("STAGE2_START", status="RUNNING")
    reached, halt = [], None
    for fraction in ("75", "716"):
        rows = []
        for case in PLANTS:
            tag = f"{case}_{fraction}"
            if not (OUT / f"CASE_{tag}.json").exists() and not can_run(
                    DECODE_SECONDS, reserve=NULL_SECONDS + GRACE + 15):
                halt = f"Hard awake limit cannot fit another {DECODE_SECONDS}s plant plus the {NULL_SECONDS}s null."
                break
            rows.append(run_case(tag, protocol))
        if rows:
            reached.append(dict(fraction=fraction, cases=[row["tag"] for row in rows],
                                pass_count=sum(row["passes"] for row in rows)))
            checkpoint(f"RUNG_{fraction}", status="COMPLETE" if len(rows) == 2 else "TIME_LIMIT",
                       **reached[-1])
        if halt or not any(row["passes"] for row in rows):
            if halt is None:
                halt = f"Both plants failed at {fraction}."
            break
    lowest = run_case(f"null_{reached[-1]['fraction']}", protocol) if reached else null90
    checkpoint("STAGE2", status="COMPLETE" if all(len(row["cases"]) == 2 for row in reached) and
               reached and not (halt or "").startswith("Hard awake") else "TIME_LIMIT",
               fractions=reached, stop=halt, null=lowest["tag"], null_clean=lowest["clean_null"])


if __name__ == "__main__":
    if sys.argv[1:] == ["freeze"]:
        push_freeze()
    else:
        run()
