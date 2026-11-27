"""Run the frozen synthetic W4 baseline and the planted-prefix frontier split."""

from contextlib import contextmanager
from functools import partial
import json
import os
from pathlib import Path
import signal
import subprocess
import sys
from time import sleep
from unittest.mock import patch

import ff1926_intake as intake
import ff1926_run as reader
import sj1902_run as menus
from cd1917_intake import audit, matched, support
from ft1578_runtime import awake, free_disk, pin, read, verify, write
from pf1924_pilot import prefix_census
from pf1937_common import (FR, FREEZE, JM, LANE2, OUT, PREVIOUS, ROOT, WORK,
                           begin, checkpoint, deadline, folder, git, initialize)
from rc1879_moves import equivalent_row
from sf1934_run import tree_cpu
from sj1902_watchdog import sampled_cpu
from wr1784_rule import bans, row_legal

SCRIPT = Path(__file__).resolve()
FRONTIER = PREVIOUS / "fr1930_frontier"
FINISH = PREVIOUS / "cd1917_search"
FF = ROOT / "results/frontierfirst_1926_20261127/ff1926_FREEZE.json"
BUDGET = 1500
ORACLE_BUDGET = 300


def anchored_path(spec):
    from_current = ROOT / spec["path"]
    path = from_current if from_current.is_file() else LANE2 / spec["path"]
    verify(spec, path)
    return path


def menu_assets():
    archive = read(ROOT / JM / "jm1896_FREEZE.json")
    for spec in archive["code"]:
        verify(spec)
    assert list(menus.joint.prior.runner.STARTS) == archive["archived_proposer"]
    binaries = {}
    for name, spec in archive["assets"].items():
        path = anchored_path(spec)
        link = folder("assets") / name
        if not link.is_symlink():
            link.symlink_to(path)
        binaries[name] = verify(spec, link)
    saved = read(OUT / "MENU_ASSETS.json")
    if saved:
        assert binaries == saved["binaries"]
    else:
        checkpoint("MENU_ASSETS", "VERIFIED", freeze=pin(ROOT / JM / "jm1896_FREEZE.json"),
                   binaries=binaries, starts=archive["archived_proposer"])


def packet_spec(tag):
    return read(OUT / "DRAWS.json")["packets"][tag]


def dev_tags():
    return [tag for tag in read(OUT / "DRAWS.json")["answers"] if tag.startswith("D")]


def held_tags():
    return tuple(f"T{i}" for i in range(1, 5))


def opened(tag):
    assert tag in dev_tags() or any((OUT / f"{phase}_SEALED.json").exists()
                                   for phase in ("STAGE1_HELD", "STAGE4"))
    spec = read(OUT / "DRAWS.json")["answers"][tag]
    verify(spec)
    return read(ROOT / spec["path"])["key"]


def fresh_menus(tags, label):
    tags = [tag for tag in tags if not (OUT / f"MENU_{tag}.json").exists()]
    if not tags:
        return
    menu_assets()
    for tag in tags:
        begin(f"MENU_{tag}")
    prior = menus.joint.prior
    reserve = 4
    remaining = lambda: deadline() - awake() + reserve
    with (patch.multiple(menus, WORK=WORK, OUT=OUT, SCRIPT=SCRIPT, RESERVE=reserve),
          patch.object(menus.intake, "remaining", remaining),
          patch.object(prior.paired, "task_info", sampled_cpu),
          patch.dict(os.environ, PF1937_WORK=str(WORK))):
        menus.configure()
        entries = {}
        for tag in tags:
            spec = packet_spec(tag)
            for field in ("packet", "mask"):
                verify(spec[field])
            recorded = read(OUT / f"ROOT_{tag}.json")
            if recorded is None:
                try:
                    entry = prior.prepare(tag, spec)
                except AssertionError as error:
                    # An unproved preparation failure has no baseline verdict.
                    checkpoint(f"ROOT_{tag}", "NO_COMPLETE_ROOT", error=repr(error))
                    continue
                checkpoint(f"ROOT_{tag}", "EXPORTED", entry=entry)
            elif recorded["status"] != "EXPORTED":
                continue
            else:
                entry = recorded["entry"]
                for field in ("packet", "domains", "prefix", "evidence"):
                    verify(entry[field])
            entries[tag] = entry
        if not entries:
            return
        try:
            proposals = prior.paired.proposals(entries, label)
        except (AssertionError, TimeoutError, KeyError) as error:
            checkpoint(f"MENUS_{label}", "INTERRUPTED", error=repr(error))
            raise
        for tag, result in proposals.items():
            spec = packet_spec(tag)
            choice = None
            if result["status"] == "COMPLETE":
                choice = menus.joint.domains(tag, read(ROOT / spec["packet"]["path"]),
                                             read(ROOT / spec["mask"]["path"])["mask"], result)
            checkpoint(f"MENU_{tag}", result["status"], choices=choice,
                       proposal_cpu_seconds=result["cpu_seconds"], starts=result["completed"],
                       root_cpu_seconds=entries[tag]["root_timing"]["cpu_seconds"],
                       metrics=[{key: row[key] for key in ("index", "hits", "loss", "timing")}
                                for row in result["rows"]])


def inputs(tag):
    plant = tag.removesuffix("-shuffle")
    if plant in ("S1", "S2", "S3", "S4"):
        case = read(ROOT / FR / "FREEZE.json")["cases"][tag]
        paths = []
        for field in ("packet", "menu"):
            spec = case[field]
            local = PREVIOUS / Path(spec["path"]).name
            paths.append(local if local.is_file() else anchored_path(spec))
            verify(spec, paths[-1])
        return tuple(paths)
    if plant in ("FA-480", "FB-480"):
        case = read(FF)["cases"][plant]
        if plant == "FA-480":
            paths = tuple(PREVIOUS / Path(case[field]["path"]).name for field in ("packet", "menu"))
            for field, path in zip(("packet", "menu"), paths, strict=True):
                verify(case[field], path)
            return paths
        return tuple(anchored_path(case[field]) for field in ("packet", "menu"))
    packet = anchored_path(packet_spec(tag)["packet"])
    menu = read(OUT / f"MENU_{plant}.json")
    if not menu or not menu["choices"]:
        raise RuntimeError(f"No complete frozen 1902 Arm A move menu for {plant}")
    return packet, anchored_path(menu["choices"]["arms"]["A"]["input"])


@contextmanager
def reader_scope():
    with (patch.multiple(reader, ENGINE=FRONTIER, folder=folder, finish=partial(intake.finish, engine=FINISH)),
          patch.object(intake, "folder", folder)):
        yield


def opened_grade(packet, truth, key):
    assert audit(packet, truth)["forward"]
    replay = menus.validate_key(packet, key)
    certificate = reader.grade(packet, key, truth)
    assert replay["letters"] == certificate["letters"]
    return {k: certificate[k] for k in ("read", "messages", "letters", "correct_letters",
                                        "replay_equivalent_differences", "starting_slots_correct",
                                        "exact_moves")}


def cpu_by_stage(result):
    search = result.get("finish", {})
    frontier = search.get("frontier_search", {})
    finish = search.get("cd1917", result.get("cd1917", {}))
    return dict(prefix=sum(r["menu_cpu_seconds"] for r in result["rungs"]),
                backbone=result.get("backbone", {}).get("cpu_seconds", 0),
                frontier=result.get("profile", {}).get("cpu_seconds", 0) +
                frontier.get("solver_cpu_seconds", 0),
                finish=finish.get("solver_cpu_seconds", 0))


def terminal(result, key):
    if key is not None:
        return "legal replay"
    if "d" not in result:
        return "prefix capped" if result["status"] == "CAPPED" else "prefix keyless"
    if "profile" not in result:
        return "backbone"
    return "finish" if "cd1917" in result.get("finish", {}) else "frontier"


def squeeze(result):
    preserve = ("d", "dropped", "prefix_lengths", "active_rows", "menu_status", "menu_reason",
                "menu_cpu_seconds", "sat_calls", "width", "prefix_packet", "prefix_menu", "menu_decision",
                "release_events", "released", "attempts")
    return [dict((field, rung[field]) for field in preserve if field in rung)
            for rung in result["rungs"]]


def solve(tag, label, end, budget, version):
    packet_path, menu_path = inputs(tag)
    packet, domains = read(packet_path), read(menu_path)
    if tag.endswith("-shuffle"):
        matched(read(inputs(tag.removesuffix("-shuffle"))[0]), packet)
    with reader_scope():
        if version == "ff1930-v2":
            result, key = reader.decode_case(packet, domains, label, budget, end)
        elif version == "pr1937-v1":
            from pf1937_release import decode_case

            result, key = decode_case(packet, domains, label, budget, end)
        else:
            raise ValueError(version)
    write(folder(label) / "trace.json", result)
    witness = None
    if key is not None:
        audit(packet, key)
        menus.validate_key(packet, key)
        witness_path = folder("witnesses") / f"{label}.json"
        write(witness_path, key)
        witness = pin(witness_path)
    checkpoint(label, result["status"], case=tag, version=version,
               packet=pin(packet_path), menu=pin(menu_path), budget=budget,
               solver_cpu_seconds=result["solver_cpu_seconds"], cpu=cpu_by_stage(result),
               stage=terminal(result, key), rungs=squeeze(result), witness=witness,
               trace=pin(folder(label) / "trace.json"))


def monitor_cases(jobs, end):
    """Supervise at most two single-threaded readers and reap each owned process tree."""
    queued = list(jobs)
    active = {}
    try:
        while queued or active:
            while queued and len(active) < 2 and awake() < end:
                tag, label, budget, version = queued.pop(0)
                if (OUT / f"{label}.json").exists():
                    continue
                try:
                    inputs(tag)
                except RuntimeError as error:
                    checkpoint(label, "MISSING_MENU", case=tag, stage="menu preparation",
                               error=str(error), solver_cpu_seconds=0, witness=None, rungs=[])
                    continue
                checkpoint(f"{label}_START", "RUNNING", case=tag, version=version,
                           budget=budget, free_bytes=free_disk())
                log = folder("reader_logs") / f"{label}.log"
                with log.open("a") as stream:
                    child = subprocess.Popen([sys.executable, "-B", SCRIPT, "solve", tag, label,
                                              str(end), str(budget), version], stdout=stream,
                                             stderr=subprocess.STDOUT, start_new_session=True)
                active[label] = [child, tag, budget, version, log, 0.0]
            for label, entry in list(active.items()):
                child, tag, budget, version, log, measured = entry
                if child.poll() is None:
                    measured = entry[5] = max(measured, tree_cpu(child.pid))
                    if measured < budget and awake() < end:
                        continue
                    try:
                        os.killpg(child.pid, signal.SIGKILL)
                    except ProcessLookupError:
                        pass
                    child.wait()
                    status = "CPU_WATCHDOG" if measured >= budget else "AWAKE_WATCHDOG"
                else:
                    status = "SOLVER_ERROR" if child.returncode else "NO_RECEIPT"
                if not (OUT / f"{label}.json").exists():
                    completed = []
                    for depth in (2, 4, 6):
                        decision = WORK / f"{label}_d{depth}/ff1926_prefix_decision.json"
                        if not decision.exists():
                            continue
                        detail = read(decision)
                        completed.append(dict(d=depth, status=detail["status"],
                                              menu_cpu_seconds=detail.get("solver_cpu_seconds", 0),
                                              decision=pin(decision)))
                    checkpoint(label, status, case=tag, version=version, budget=budget,
                               solver_cpu_seconds=measured, scope="last sampled owned process tree CPU",
                               stage=("prefix capped" if completed and all(
                                   row["status"] != "LEGAL_KEY" for row in completed) else "watchdog"),
                               rungs=completed, log=pin(log), returncode=child.returncode, witness=None)
                del active[label]
            if active:
                sleep(0.4)
            elif awake() >= end:
                break
    finally:
        for child, *_ in active.values():
            if child.poll() is None:
                try:
                    os.killpg(child.pid, signal.SIGKILL)
                except ProcessLookupError:
                    pass
            child.wait()


def baseline_audit(case):
    key = opened(case)
    packet_path, menu_path = inputs(case)
    packet, menu = read(packet_path), read(menu_path)
    decision = read(OUT / f"BASE_{case}.json")
    observed = bans(packet["crib"], packet["ciphertext"], packet["a"])
    arm_b = read(WORK / f"inputs/jm1896_{case}.menu-B.json")

    def membership(domains):
        missing = [row for row, candidates in enumerate(domains) if key["T"][row] not in candidates]
        critical = [row for row in missing if not any(
            equivalent_row(packet, key, row, candidate, observed[row]) for candidate in domains[row])]
        return dict(missing=missing, single_row_replay_misses=critical)

    held = dict(packet["moves"])
    assert all(row_legal(move, x, packet["sites"], packet["n"], observed[x])
               for x, move in enumerate(key["T"]))
    rungs = []
    order, _ = reader.rank_rows(packet)
    for d in reader.D_LADDER:
        dropped = order[:d]
        _, _, active, lengths = reader.truncate(packet, menu, dropped)
        census = prefix_census(packet, key, dropped, lengths)
        withheld = [[m, t, letter]
                    for m, text in enumerate(key["plaintext"])
                    for t, letter in enumerate(text[:lengths[m]]) if packet["crib"][m][t] is None]
        rungs.append(dict(d=d, active=active, dropped=dropped, withheld_cells=withheld, **census))
    grade = None
    if decision["witness"]:
        grade = opened_grade(packet, key, read(ROOT / decision["witness"]["path"]))
        if decision["solver_cpu_seconds"] > decision["budget"]:
            grade.update(read=False, over_budget=True)
    return dict(case=case, stage=decision["stage"], status=decision["status"], supply=packet_spec(case)["supply"],
                solver_cpu_seconds=decision["solver_cpu_seconds"], grade=grade, rungs=rungs,
                arm_a=membership(menu), proposal_union=membership(arm_b),
                fixed_rows=sorted(held))


def baseline():
    end = begin("STAGE1")
    checkpoint("BASELINE_DESIGN", "RECORDED_BEFORE_SOLVES", design=pin(OUT / "DESIGN.json"),
               inputs=pin(OUT / "DRAWS.json"), budget_cpu_seconds=BUDGET)
    tags = dev_tags()
    assert len(tags) in (3, 4)
    fresh_menus(tags, "development")
    monitor_cases([(tag, f"BASE_{tag}", BUDGET, "ff1930-v2") for tag in tags], end)
    results = {}
    for tag in tags:
        decision = read(OUT / f"BASE_{tag}.json")
        if decision and decision["status"] != "MISSING_MENU":
            audit_row = baseline_audit(tag)
            results[tag] = checkpoint(f"AUDIT_{tag}", "CHECKED", **{
                k: v for k, v in audit_row.items() if k != "status"}, solver_status=audit_row["status"])
        else:
            results[tag] = decision
    reads = sum(bool(row and row.get("grade") and row["grade"]["read"]) for row in results.values())
    prefix_failures = [tag for tag, row in results.items() if row and row["stage"].startswith("prefix ")]
    return checkpoint("STAGE1", "COMPLETE" if all(row and row["status"] == "CHECKED"
                                                 for row in results.values()) else "PARTIAL",
                      reads=reads, decks=len(tags), prefix_failures=prefix_failures,
                      audited=[pin(OUT / f"AUDIT_{tag}.json") for tag in tags if results[tag]
                               and results[tag]["status"] == "CHECKED"],
                      solver_cpu_seconds=sum(row["solver_cpu_seconds"] for row in results.values() if row))


def replay_planted_boundaries(packet, key, fixed, cap_lengths):
    """Replay the supplied prefix state to the first unbound transition of each body."""
    n, sites = packet["n"], packet["sites"]
    rows = []
    for m, (text, glyphs) in enumerate(zip(key["plaintext"], packet["ciphertext"], strict=True)):
        deck = key["q"][:]
        for t, (letter, glyph) in enumerate(zip(text, glyphs, strict=True)):
            assert deck[sites[letter]] == glyph
            if letter not in fixed:
                rows.append(dict(message=m, tick=t, row=letter, prefix_limit=cap_lengths[m],
                                 deck=deck, glyph=glyph, withheld=packet["crib"][m][t] is None))
                break
            deck = [deck[(source + 1) % n] for source in fixed[letter]]
        else:
            rows.append(dict(message=m, tick=len(text), row=None, prefix_limit=cap_lengths[m], deck=deck))
    return rows


def oracle_one(case, end):
    label = f"ORACLE_{case}"
    existing = read(OUT / f"{label}.json")
    if existing:
        return existing
    begin(label)
    packet_path, _ = inputs(case)
    packet, key = read(packet_path), opened(case)
    audit(packet, key)
    rung = read(OUT / f"AUDIT_{case}.json")["rungs"][0]
    free = set(rung["dropped"])
    used = set(rung["rows_applied_before_last_read"])
    fixed = {x: key["T"][x] for x in sorted(used - free)}
    fixed.update(dict(packet["moves"]))
    free = sorted(set(range(packet["a"])) - fixed.keys())
    boundaries = replay_planted_boundaries(packet, key, fixed, rung["lengths"])
    path = folder(label) / "planted_boundaries.json"
    write(path, boundaries)
    policy = reader.modes(packet, fixed)
    with reader_scope():
        front, candidates = reader.native("first", packet, key["q"], policy, label, ORACLE_BUDGET, end)
        if not candidates:
            finish, witnesses, stage = None, [], "frontier"
        else:
            audit(packet, candidates[0])
            handed = [(0, support(candidates[0]["T"][x])) if mode == -1 else (mode, value)
                      for x, (mode, value) in enumerate(policy)]
            finish, witnesses = reader.finish(packet, key["q"], handed, label + "_finish",
                                              ORACLE_BUDGET, end)
            stage = "finish"
    witness = grade = None
    if witnesses:
        grade = opened_grade(packet, key, witnesses[0])
        file = folder("witnesses") / f"{label}.json"
        write(file, witnesses[0])
        witness = pin(file)
        stage = "legal replay"
    raw = folder(label) / "oracle_result.json"
    write(raw, dict(frontier=front, finish=finish))
    brief = {k: v for k, v in front.items() if k in ("status", "solver_cpu_seconds", "move_tests",
              "nodes", "max_depth", "initially_fixed", "deepest_path", "keys", "first_anchors")}
    return checkpoint(label, "READ" if grade and grade["read"] else (finish or front)["status"],
                      case=case, free_rows=free, fixed_rows=sorted(fixed),
                      boundary_ticks=[[row["message"], row["tick"], row["row"]] for row in boundaries],
                      boundaries=pin(path), stage=stage, budget_cpu_seconds_per_phase=ORACLE_BUDGET,
                      frontier=brief, finish_cpu_seconds=finish["solver_cpu_seconds"] if finish else 0,
                      raw=pin(raw), grade=grade, witness=witness)


def oracle_split(stage1):
    end = begin("STAGE2")
    tags = stage1["prefix_failures"]
    results = {tag: oracle_one(tag, end) for tag in tags}
    reads = sum(row["status"] == "READ" for row in results.values())
    gate = reads >= max(1, (len(tags) + 1) // 2)
    return checkpoint("STAGE2", "PASS" if gate else "GATE_FAILED", reads=reads,
                      tested=len(results), required=max(1, (len(tags) + 1) // 2),
                      solver_cpu_seconds=sum(row["frontier"]["solver_cpu_seconds"] +
                                             row["finish_cpu_seconds"] for row in results.values()),
                      results=results)


def development():
    end = begin("STAGE3")
    assert read(OUT / "STAGE2.json")["status"] == "PASS"
    assert read(OUT / "TOYS.json")["status"] == "PASS"
    tags = dev_tags()
    monitor_cases([(tag, f"DEV_{tag}", BUDGET, "pr1937-v1") for tag in tags], end)
    rows = {}
    for tag in tags:
        decision = read(OUT / f"DEV_{tag}.json")
        if decision is None:
            rows[tag] = dict(status="NOT_RUN", grade=None, solver_cpu_seconds=0)
            continue
        key = read(ROOT / decision["witness"]["path"]) if decision["witness"] else None
        grade = opened_grade(read(inputs(tag)[0]), opened(tag), key) if key else None
        if grade and decision["solver_cpu_seconds"] > BUDGET:
            grade["read"] = False
        rows[tag] = dict(status=decision["status"], grade=grade,
                         solver_cpu_seconds=decision["solver_cpu_seconds"])
    checkpoint("STAGE3", "DEVELOPMENT_COMPLETE", results=rows,
               reads=sum(bool(row.get("grade") and row["grade"]["read"]) for row in rows.values()),
               solver_cpu_seconds=sum(row["solver_cpu_seconds"] for row in rows.values()))


def held_out(version, regressions, stage):
    end = begin(stage)
    tags = held_tags()
    fresh_menus(tags, "heldout")
    cases = [*tags, *(f"{tag}-shuffle" for tag in tags), *regressions]
    monitor_cases([(tag, f"HELD_{tag}", BUDGET, version) for tag in cases], end)
    decisions = {tag: read(OUT / f"HELD_{tag}.json") for tag in cases}
    checkpoint(f"{stage}_SEALED", "COMPLETE" if all(decisions.values()) else "PARTIAL",
               version=version, decisions={tag: pin(OUT / f"HELD_{tag}.json")
                                           for tag, decision in decisions.items() if decision})
    results = {}
    for tag, decision in decisions.items():
        if decision is None or not decision.get("witness"):
            results[tag] = dict(read=False, status=decision["status"] if decision else "NOT_RUN")
            continue
        packet, key = read(inputs(tag)[0]), read(ROOT / decision["witness"]["path"])
        if tag.endswith("-shuffle"):
            results[tag] = dict(read=False, status="LEGAL_SHUFFLE_KEY", replay=menus.validate_key(packet, key))
        else:
            truth = opened(tag) if tag in tags else read(anchored_path(reader.answer_spec(tag)))
            results[tag] = opened_grade(packet, truth, key) | dict(status=decision["status"])
            if decision["solver_cpu_seconds"] > BUDGET:
                results[tag]["read"] = False
    reads = sum(results[tag]["read"] for tag in tags)
    proof_statuses = {"PROVED_KEYLESS"}
    if version == "ff1930-v2":
        proof_statuses.update(("KEYLESS_PREFIX_LADDER", "KEYLESS_AT_FRONTIER"))
    controls = sum(results[f"{tag}-shuffle"]["status"] in proof_statuses for tag in tags)
    menu_controls = sum(results[f"{tag}-shuffle"]["status"] == "MENU_KEYLESS" for tag in tags)
    gate = reads >= 3 and controls == 4 and all(results[tag]["read"] for tag in regressions)
    return checkpoint(stage, "PASS" if gate else "FAILED", version=version,
                      reads=reads, keyless_shuffles=controls,
                      menu_keyless_shuffles=menu_controls, results=results,
                      solver_cpu_seconds=sum(row["solver_cpu_seconds"] for row in decisions.values() if row))


def historical_check():
    if deadline() - awake() < 1350:
        checkpoint("S_CHECK", "INSUFFICIENT_AWAKE_ALLOWANCE")
        return
    end = begin("S_CHECK")
    tags = ("S1", "S2", "S3", "S4")
    monitor_cases([(tag, f"OLD_{tag}", 600, "pr1937-v1") for tag in tags], end)
    answers = {}
    for tag in tags:
        decision = read(OUT / f"OLD_{tag}.json")
        if decision is None:
            answers[tag] = dict(status="NOT_RUN", legal_key=None)
            continue
        answers[tag] = dict(status=decision["status"], legal_key=bool(decision["witness"]),
                            solver_cpu_seconds=decision["solver_cpu_seconds"],
                            witness=decision["witness"])
    checkpoint("S_CHECK", "COMPLETED", cases=answers,
               solver_cpu_seconds=sum(row.get("solver_cpu_seconds", 0) for row in answers.values()))


def main(action):
    if action == "worker":
        import cp1876_pilot as ties

        ties.WORK = Path(os.environ["PF1937_WORK"])
        ties.worker(*sys.argv[2:])
        return
    initialize()
    if action == "solve":
        tag, label, end, cap, version = sys.argv[2:]
        solve(tag, label, float(end), float(cap), version)
        return
    if action == "baseline":
        stage1 = read(OUT / "STAGE1.json") or baseline()
        if stage1["status"] != "COMPLETE":
            return
        if stage1["reads"] >= 3:
            held_out("ff1930-v2", (), "STAGE1_HELD")
        else:
            oracle_split(stage1)
        return
    if action == "development":
        development()
        return
    if action == "heldout":
        assert read(OUT / "STAGE2.json")["status"] == "PASS"
        freeze = OUT / "RELEASE_FREEZE.json"
        plan = read(freeze)
        assert freeze.read_bytes() == git("show", f"origin/main:{freeze.relative_to(ROOT)}")
        specs = [*plan["code"], *plan["downstream"], *plan["frozen_downstream_binaries"].values()]
        specs.extend(plan[field] for field in ("binary", "draws", "toy_receipt", "design",
                                              "development", "menu_assets"))
        for spec in specs:
            verify(spec)
        held_out("pr1937-v1", ("FA-480", "FB-480"), "STAGE4")
        historical_check()
        return
    raise ValueError(action)


if __name__ == "__main__":
    main(sys.argv[1])
