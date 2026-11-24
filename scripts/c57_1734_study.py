"""Freeze a single v6 rule and run the opened-practice comparisons."""
import os
from pathlib import Path
import sys

from c57_1732_audit import sealed
from c57_1732_trial import grade_sealed
from c57_1734_packets import cuts_for
from c57_1734_run import CLOSEOUT, GUARD, OUT, ROWS, TMP, WORK, bind, check_worker, initialize, launch
from ft1578_runtime import ROOT, awake, pin, read, verify, write
import hf1715_run as v2
from hl1712_run import grade_case
import l57_1729_panel as panel
import l57_1729_run as ladder
import rn1718_run as v3
import sp1710_fresh as frozen

RULE = OUT / "MENU_RULE_V6.json"
ARCHIVE = ("en1", "en0", "fi0", "en-shuffle", "fi-shuffle")
NO_KEY = {"PROVED_KEYLESS", "TIME_CAP"}


def code():
    return sorted(path for path in (ROOT / "scripts").glob("c57_1734_*.py")
                  if path.stem != "c57_1734_close")


def barrier():
    from c57_1732_run import HIST_OUT, OUT as V5_OUT

    stage = read(V5_OUT / "ENGINE_CUTOFFS.json")["en1"]
    diagnosis = read(HIST_OUT / "GRADE.json")["plants"]["en1"]["diagnosis"]
    missing = diagnosis["wrong_whole_rows_absent_from_menu"]
    runs = {}
    for version, value in stage.items():
        raw = read(ladder.file_of(value["raw"]))
        rounds = raw["rounds"]
        assert len(rounds) == 1 and rounds[0]["status"] == "UNSAT"
        current = raw["active_round"]
        runs[version] = dict(
            raw=value["raw"], build_seconds=raw["build_seconds"], added_clauses=(
                raw["restricted_cnf"]["clauses"]-raw["base_cnf"]["clauses"]),
            completed_core_rounds=len(rounds), pins_dropped=rounds[0]["pins_dropped"],
            next_round=current["number"], latest_snapshot_calls=current["calls"],
            latest_snapshot_conflicts=current["conflicts"],
            cutoff_by_missing_row={x: raw["cutoffs"][str(x)] for x in missing})
    return ladder.checkpoint("ENGINE_BARRIER", status="ARCHIVED_CORE_REPLAY", missing_rows=missing,
                             runs=runs, explanation="The first UNSAT core opened some gates from 2 to 8. "
                             "The next bounded query was still in progress at the cap, so no second core "
                             "was available to admit deeper choices.")


def freeze():
    stage1 = read(OUT / "STAGE1.json")
    assert stage1["status"] == "COMPLETE"
    if read(OUT / "STAGE2.json"):
        return
    trial = stage1["trials"]
    en_forced = trial["opened-en"]["forced"]["qualifying"]
    en_depth = trial["opened-en"]["depth32"]["qualifying"]
    improved = {
        "ordering": en_forced or (
            trial["opened-fi"]["forced"]["qualifying"] and
            trial["opened-fi"]["forced"]["correct"] > 1026),
        "depth": en_depth or (
            trial["opened-fi"]["depth32"]["qualifying"] and
            trial["opened-fi"]["depth32"]["correct"] > 1026),
    }
    end = min(ladder.begin(2, 540), ladder.hard_end()-CLOSEOUT)
    if not any(improved.values()):
        ladder.checkpoint("STAGE2", status="NO_EFFECT", improved=improved,
                          basis="Neither arm turned the archived engine miss into a read or improved "
                          "the archived Finnish read.")
        return
    variant = ("reset-suffix-interleave" if improved["ordering"] else "depth32")
    calibration = {}
    if not (OUT / "ENGINE_BARRIER.json").exists():
        barrier()
    if variant == "reset-suffix-interleave":
        for label in ("opened-en", "opened-fi"):
            name = f"CALIBRATION_{label.upper().replace('-', '_')}"
            destination = OUT / f"{name}.json"
            if not destination.is_file():
                timing = launch("calibrate", ("score", label, destination), label+"-reset-score", 100, end)
                check_worker(timing)
            calibration[label] = pin(destination)
    if not RULE.is_file():
        ladder.checkpoint("MENU_RULE_V6", status="FROZEN_BEFORE_FRESH_DRAWS", variant=variant,
                          stage1=pin(OUT / "STAGE1.json"), calibration=calibration, improved=improved,
                          frozen_v3=ladder.FREEZE_REV, code=[pin(p) for p in code()],
                          memory=pin(GUARD), order_library=pin(ROWS),
                          caps=bind(), fresh_840_cuts=cuts_for(840), optional_800_cuts=cuts_for(800),
                          solver_change=(
                              "Preserve the stock 128 count, incumbent, names, margins and search gates. "
                              "Rescore the union of v3 and v5 choices by the maximum number of supplied "
                              "reads supported by one root-legal reset, then by the number of physically "
                              "possible hidden reads before the first failed read in each message. "
                              "The reset for this score is the incumbent if root-legal and maximizing "
                              "supplied hits, or the matching solver's deterministic assignment. "
                              "Hold all other rows fixed. Up to four alternatives go into alternate "
                              "early slots. Each must beat the best old head score, or tie it on one of "
                              "v5's eight least-used supplied rows. Break remaining ties by v3-then-v5 "
                              "order and fill the remaining slots with the old rows. Score each shuffle "
                              "using its own suffix and its matched parent's supplied-prefix proposal."
                              if variant == "reset-suffix-interleave" else
                              "Start the exact whole-message engine at depth 32 with unchanged v3 menus, "
                              "branch phases, pins, gates, repair and shuffle search."),
                          assignment_control="A single root-legal reset must explain all supplied segments, "
                          "including repeated uses of the varied row. Each row is scored independently.",
                          pass_rule="Fresh EN, fresh FI and sealed EN1 each >=1007/1027 with legal "
                          "full re-encryption and certified residuals. EN0/FI0 must still read and all "
                          "shuffles must return without a key at full allocation.")
    sources = [WORK / ".gitignore", *code(), *(p for p in sorted(OUT.glob("*.json")) if p != RULE)]
    revision = panel.publish("Freeze 57-card v6 before the fresh 840-letter comparison", RULE, *sources)
    ladder.checkpoint("STAGE2", status="PUSHED", revision=revision, variant=variant, rule=pin(RULE))


def verify_rule():
    stage = read(OUT / "STAGE2.json")
    assert stage["status"] == "PUSHED"
    revision = panel.confirm(RULE)
    assert revision == stage["revision"]
    rule = read(RULE)
    for spec in (*rule["code"], rule["memory"], rule["order_library"]):
        verify(spec)
    return rule, revision


def revisions(tag, pair, selection, rule, end):
    variant = rule["variant"]
    output = ladder.output(f"{tag}.v6-selection")
    archived = read(output)
    if archived:
        verify(archived["proposal"])
        verify(archived["first"])
        return archived
    if variant == "depth32":
        dest = ladder.output(f"{tag}.v6-depth32.proposal")
        dest.hardlink_to(ladder.file_of(selection["proposal"]))
        selected = selection | dict(proposal=pin(dest))
    else:
        assert variant == "reset-suffix-interleave"
        src = ladder.output(f"{tag}.menu-input")
        paths = [ladder.output(f"{tag}.{suffix}") for suffix in (
            "v6-proposal", "v6-first", "v6-menu")]
        write(src, selection)
        timing = launch("order", ("revise", RULE, *pair, src, *paths), tag+"-v6-menu", 160, end)
        check_worker(timing)
        receipt = read(paths[-1])
        selected = selection | dict(proposal=receipt["proposal"], first=receipt["first"],
                                    menu=receipt | dict(timing=timing))
    write(output, selected)
    return selected


def proposal_cost(selection):
    smoothing = sum(trial["timing"]["cpu_seconds"] for trial in selection["scores"])
    return round(smoothing + sum(selection.get(field, {}).get("timing", {}).get("cpu_seconds", 0)
                                 for field in ("handoff", "name_step")), 3)


def search_cost(decision):
    selection = decision["selection"]
    engine = decision["primary"]["timing"]["cpu_seconds"]
    repair = decision.get("repair", {}).get("timing", {}).get("cpu_seconds", 0)
    order = selection.get("menu", {}).get("timing", {}).get("cpu_seconds", 0)
    return dict(engine=round(engine, 3), repair=round(repair, 3), order=round(order, 3),
                variant_only=round(engine+repair+order, 3))


def select(tag, pair, caps, end):
    path = ladder.output(tag + ".v3-selection")
    saved = read(path)
    if saved:
        return saved
    chosen = frozen.select(tag, pair, end)
    assert chosen["complete"] and chosen["proposal"] and len(chosen["scores"]) == 16
    assert all(item["timing"]["returncode"] == 0 or item["timing"]["watchdog"] == "time"
               for item in chosen["scores"]), chosen["scores"]
    assert all(item["timing"]["cap_awake_seconds"] == caps["proposal"] for item in chosen["scores"])
    chosen = v3.rename(tag, pair, v2.handoff(tag, pair, chosen, end), end)
    assert all(chosen[arm]["status"] != "ERROR" for arm in ("handoff", "name_step"))
    write(path, chosen)
    return chosen


def solve(tag, pair, selected, caps, end):
    path = ladder.output(f"{tag}.decision")
    local = read(path)
    if local is None:
        local = v2.primary_and_repair(tag, pair, selected, caps, end)
        assert local["primary"]["timing"]["cap_awake_seconds"] == caps["engine"]
        assert all(local[k]["status"] != "ERROR" for k in ("primary", "repair") if k in local), local
        write(path, local)
    return local, pin(path)


def null(tag, pair, null_pair, selected, caps, end):
    out = ladder.output(f"{tag}-shuffle.decision")
    case = read(out)
    if case is None:
        case = v2.matched_shuffle(tag, {tag: pair, tag+"-shuffle": null_pair},
                                  selected, caps["shuffle"], end)
        write(out, case)
    return dict(status=case["status"], cpu_seconds=round(case["timing"]["cpu_seconds"], 3),
                cap_awake_seconds=case["timing"]["cap_awake_seconds"], raw=case["raw"],
                local=pin(out), exact_replay=case.get("independent_replay"))


def opened_rung(supplied, rule, caps, end, variants, progress):
    intake_path = WORK / f"opened-{supplied}-intake.json"
    if not intake_path.is_file():
        check_worker(launch("draw", ("generate", "opened", supplied, intake_path),
                            f"opened-{supplied}-generate", 140, end))
    intake = read(intake_path)
    ladder.checkpoint(f"OPENED_{supplied}_INPUTS", status="DRAWN_AFTER_RULE_PUSH",
                      inputs=intake["inputs"], answer_commitments=intake["commitments"],
                      cuts=intake["cuts"], sources=intake["sources"])
    pairs = {tag: ladder.pair_of(record) for tag, record in intake["inputs"].items()}
    results = progress.setdefault("opened", {})
    for lang in ("en", "fi"):
        tag = f"opened-57-{lang}0-{supplied}"
        pair = pairs[tag]
        os.environ["C57_1734_EVALUATORS"] = str(WORK / f"opened-{supplied}/evaluator")
        selected = select(tag, pair, caps, end)
        shared = proposal_cost(selected)
        result = results.setdefault(lang, dict(shared_proposal_cpu_seconds=shared, variants={}))
        cases = {}
        for arm in variants:
            name = f"{tag}-{arm}"
            proposal = selected if arm == "v3" else revisions(tag, pair, selected, rule, end)
            decision, local = solve(name, pair, proposal, caps, end)
            cases[arm] = (decision, local)
        os.environ.pop("C57_1734_EVALUATORS", None)
        answer = read(ladder.file_of(intake["commitments"][tag]))
        for arm, (decision, local) in cases.items():
            result["variants"][arm] = dict(
                grade=grade_case(decision, read(pair[0]), answer), timing=search_cost(decision),
                primary=decision["primary"]["status"], repair=decision.get("repair", {}).get("status", "UNRUN"),
                local=local)
        ladder.checkpoint(f"OPENED_{supplied}_PROGRESS", status="RUNNING", **progress)
    tag = f"opened-57-en0-{supplied}"
    selected = read(ladder.output(tag + ".v3-selection"))
    results["shuffle"] = {}
    for arm in variants:
        name = f"{tag}-{arm}"
        proposal = selected if arm == "v3" else revisions(
            tag+"-shuffle", pairs[tag+"-shuffle"], selected, rule, end)
        results["shuffle"][arm] = null(name, pairs[tag], pairs[tag+"-shuffle"], proposal, caps, end)
        ladder.checkpoint(f"OPENED_{supplied}_PROGRESS", status="RUNNING", **progress)
    return results


def archived_840(rule, caps, end, progress):
    from c57_1732_run import HIST

    results, pairs = progress.setdefault("archive", {}), {}
    selected, original_selection = {}, {}
    sealed_vault = HIST / "sealed-840-evaluator"
    mode_before = sealed_vault.stat().st_mode & 0o777
    assert mode_before == 0
    for label in ARCHIVE:
        intake, tag, case = sealed(label)
        pairs[label] = pair = ladder.pair_of(intake["inputs"][tag])
        os.environ["C57_1734_EVALUATORS"] = str(sealed_vault)
        if label.endswith("-shuffle"):
            parent = label[:2]+"0"
            revised = revisions(tag, pair, original_selection[parent], rule, end)
            results[label] = null(tag.removesuffix("-shuffle")+"-v6", pairs[parent], pair,
                                  revised, caps, end)
        else:
            original = original_selection[label] = read(ladder.file_of(case["local_decision"]))["selection"]
            selected[label] = revisions(tag, pair, original, rule, end)
            decision, local = solve(tag+"-v6", pair, selected[label], caps, end)
            # The step 1732 evaluator uses the published corrections of earlier reads
            # where available. The historical EN1 answer remains inaccessible here.
            os.environ.pop("C57_1734_EVALUATORS", None)
            grade = grade_sealed({label: decision})[label]
            results[label] = dict(grade=grade, timing=search_cost(decision), local=local)
        os.environ.pop("C57_1734_EVALUATORS", None)
        assert sealed_vault.stat().st_mode & 0o777 == mode_before
        ladder.checkpoint("ARCHIVE_840_PROGRESS", status="RUNNING", **progress)
    return results


def held_out():
    if read(OUT / "STAGE2.json")["status"] == "NO_EFFECT":
        ladder.checkpoint("STAGE3", status="SKIPPED_NO_EFFECT")
        return
    end = min(ladder.begin(3, ladder.HARD), ladder.hard_end()-CLOSEOUT)
    rule, revision = verify_rule()
    caps = bind()
    assert caps == rule["caps"]
    progress = {}
    trial = opened_rung(840, rule, caps, end, ("v3", "v6"), progress)
    archive = archived_840(rule, caps, end, progress)
    qualifying = all(trial[lang]["variants"]["v6"]["grade"]["qualifying"] for lang in ("en", "fi"))
    regressions = all(archive[label]["grade"]["qualifying"] for label in ("en0", "fi0"))
    no_keys = all(control["status"] in NO_KEY for control in (
        *trial["shuffle"].values(), archive["en-shuffle"], archive["fi-shuffle"]))
    passed = qualifying and regressions and no_keys and archive["en1"]["grade"]["qualifying"]
    ladder.checkpoint("STAGE3", status="PASS" if passed else "MISS", revision=revision,
                      fresh_both_qualify=qualifying, archive_regressions_qualify=regressions,
                      shuffles_yielded_no_key=no_keys, **progress)


def optional():
    path = OUT / "STAGE3.json"
    earlier = read(path)
    if earlier["status"] not in {"PASS", "MISS"}:
        ladder.checkpoint("STAGE_800", status="UNRUN", reason="An opened v6 comparison was unavailable")
        return
    end = min(ladder.begin("_800", ladder.HARD), ladder.hard_end()-CLOSEOUT)
    rule, revision = verify_rule()
    caps = bind()
    available = end - awake()
    historical = sum(earlier["opened"][lang]["shared_proposal_cpu_seconds"] for lang in ("en", "fi"))
    estimate = 1.15*historical + 2*(caps["engine"]+caps["repair"]+40) + caps["shuffle"] + 160
    if available < estimate:
        ladder.checkpoint("STAGE_800", status="TIME_LIMIT", available_seconds=round(available, 3),
                          estimated_seconds=round(estimate, 3),
                          reason="Insufficient measured awake time for two fresh cases and the full shuffle")
        return
    progress = {}
    try:
        results = opened_rung(800, rule, caps, end, ("v6",), progress)
    except TimeoutError as exc:
        ladder.checkpoint("STAGE_800", status="TIME_LIMIT", reason=str(exc), **progress)
        return
    both = all(results[lang]["variants"]["v6"]["grade"]["qualifying"] for lang in ("en", "fi"))
    null_status = results["shuffle"]["v6"]["status"]
    ladder.checkpoint("STAGE_800", status="TWO_READS" if both else "MISS",
                      shuffle_yielded_no_key=null_status in NO_KEY, **progress)
    if not both or null_status not in NO_KEY:
        return
    sealed_rule = OUT / "SEALED_800_FREEZE.json"
    ladder.checkpoint("SEALED_800_FREEZE", status="FROZEN_BEFORE_DRAWS", rule=pin(RULE), revision=revision,
                      cards=57, supplied=800, cuts=cuts_for(800), caps=caps, workers=1,
                      plants_by_language=dict(en=2, fi=2), matched_shuffles=2,
                      opened_evidence=pin(OUT / "STAGE_800.json"),
                      success="At least three of the four plants score 1007/1027 or better with "
                      "certified equivalence, and neither full-budget shuffle yields a key.",
                      ordering=["en0", "fi0", "en-shuffle", "fi-shuffle", "en1", "fi1"])
    protocol = panel.publish("Freeze v6 for a future sealed 800-letter panel", sealed_rule,
                             OUT / "STAGE_800.json")
    intake_path = WORK / "sealed-800-intake.json"
    check_worker(launch("draw", ("generate", "sealed", 800, intake_path),
                        "sealed-800-generate", 160, end))
    intake = read(intake_path)
    commits = OUT / "SEALED_800_INPUTS.json"
    ladder.checkpoint("SEALED_800_INPUTS", status="COMMITTED_WITHOUT_SOLVER_RUNS",
                      protocol_commit=protocol, solver_runs=0, **intake)
    panel.publish("Seal four 800-letter v6 plants and two matched shuffles", commits)


if __name__ == "__main__":
    initialize()
    action, = sys.argv[1:]
    {"freeze": freeze, "held-out": held_out, "optional": optional}[action]()
