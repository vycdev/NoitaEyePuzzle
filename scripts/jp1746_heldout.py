"""Draw and compare fresh 760-letter practice sets after the pilot passes."""

import argparse
import os
from pathlib import Path
import secrets
from time import process_time
from unittest.mock import patch

from jp1746_checks import REPORT, geometry, record
from jp1746_model import physical
from jp1746_solver import BASE, RUN, awake, digest, read, solve_case, sync_write


OPENED = ("en0", "fi0", "en0-shuffle")
SEALED = ("en0", "fi0", "en0-shuffle", "en1", "fi1", "fi0-shuffle")
PUBLIC = Path("generated/rename57_1718/sources")
ALTERNATE_PUBLIC = Path("generated/hidden57_1712/sources")
V6_RULE = Path("results/top8_57_1734_20261124/MENU_RULE_V6.json")
V6 = RUN / "v6"
CAP_CPU = 1800


def draw(mode):
    """Generate only after the preceding receipt is in place."""
    import ch1704_native
    from c57_1734_packets import cuts_for
    from ds1484_packets import graph
    from ft1578_runtime import ROOT, environment, pin
    from h43_1607_packets import shuffle_checks
    from hl1712_packets import roots
    from nj1606_common import mask, protected_positions, replay, shuffle
    import px1695_packets as law
    from sp1710_run import ASSETS

    if mode == "opened":
        assert read(REPORT / "STAGE2.json")["status"] == "PASS"
    else:
        from jp1746_queue import PROTOCOL, published

        assert read(REPORT / "STAGE3A.json")["status"] == "PASS"
        frozen = read(PROTOCOL)
        assert frozen["status"] == "FROZEN_BEFORE_DRAWS"
        published(PROTOCOL)
    dst = RUN / mode
    environment((dst / "tmp").resolve())
    (dst / "solver").mkdir(exist_ok=True)
    (dst / "evaluator").mkdir(exist_ok=False)
    ch1704_native.NATIVE_LIBRARY = ASSETS / "sp1710_root.dylib"
    native = ch1704_native.NativeRoot(dst / "tmp" / "prefix")
    geo = read(law.GEOMETRY)
    branches = geometry()["edits"]
    protected = protected_positions()
    cuts = cuts_for(760)
    order = OPENED if mode == "opened" else SEALED
    plants = [label for label in order if not label.endswith("-shuffle")]
    inputs, commitments, sources = {}, {}, {}
    for label in plants:
        if mode == "opened":
            body = PUBLIC / f"{label}.txt"
        elif label.endswith("0"):
            body = PUBLIC / f"{label[:2]}1.txt"
        else:
            body = ALTERNATE_PUBLIC / f"{label}.txt"
        book = dict(id=body.name, body=pin(ROOT / body))
        if mode == "sealed":
            assert book["body"] == frozen["sources"][label]
        sources[label] = book["body"]
        seed = secrets.randbits(63)
        with patch.multiple(law, LABELS=tuple(plants), SEED=seed):
            full, key, drawn, provenance = law.source_and_packet(label, book, 57, geo, branches)
        packet = mask(full, cuts)
        assert replay(packet, key, "L1249")["messages"] == 9
        packet_file = dst / "solver" / f"{label}.packet.json"
        root_file = dst / "solver" / f"{label}.root.json"
        sync_write(packet_file, packet)
        roots(native, packet_file, root_file, key)
        inputs[label] = dict(packet=pin(packet_file), root=pin(root_file))
        answer = dst / "evaluator" / f"{label}.json"
        sync_write(answer, dict(key=key, seed=seed, drawn=drawn, provenance=provenance))
        commitments[label] = pin(answer)
        answer.chmod(0 if mode == "sealed" else 0o600)
        null_label = f"{label}-shuffle"
        if null_label in order:
            null, evidence = shuffle(packet, cuts, protected, drawn["seeds"]["shuffle"])
            changed = shuffle_checks(packet, null, cuts, protected, evidence)
            assert changed and graph(dict(packet, readers=packet["sites"])) == graph(
                dict(null, readers=null["sites"]))
            null_file = dst / "solver" / f"{null_label}.packet.json"
            sync_write(null_file, null)
            inputs[null_label] = dict(packet=pin(null_file), root=pin(root_file), changed=changed)
    if mode == "sealed":
        (dst / "evaluator").chmod(0)
    record("OPENED_INPUTS" if mode == "opened" else "SEALED_INPUTS",
           status="DRAWN_NO_SOLVER_RUNS", order=order, supplied=760, cuts=cuts,
           inputs=inputs, commitments=commitments, sources=sources)


class BaselineBudget(Exception):
    pass


def bind_baseline():
    """Route the archived unmodified v6 pipeline into this task's workspace."""
    import c57_1734_run as runtime
    import c57_1734_study as study
    from ft1578_runtime import ROOT, Child, environment, task_info
    import l57_1729_run as ladder

    work = ROOT / V6
    for name in ("runs", "tmp"):
        (work / name).mkdir(parents=True, exist_ok=True)
    environment(work / "tmp")
    ladder.WORK, ladder.OUT, ladder.TMP, ladder.RUNS = work, ROOT / REPORT, work / "tmp", work / "runs"
    ladder.hard_end = lambda: read(REPORT / "START.json")["awake_deadline"]
    runtime.WORK, runtime.TMP = work, work / "tmp"
    costs = []

    class MeteredChild(Child):
        def __init__(self, entry, args, log, cap):
            used = sum(r["cpu_seconds"] for r in costs)
            if used >= CAP_CPU:
                raise BaselineBudget("1,800 CPU seconds")
            self.remaining_cpu = CAP_CPU - used
            super().__init__("jp1746_v6_worker.py", args, log, cap)

        def poll(self, stop=None):
            if self.result is None and stop is None:
                _rss, consumed, _threads = task_info(self.proc.pid)
                if consumed is not None and consumed >= self.remaining_cpu:
                    stop = "time"
            pending = self.result is None
            result = super().poll(stop)
            if result and pending:
                costs.append(result.copy())
            return result

    runtime.Child = MeteredChild
    caps = runtime.bind()
    rule = read(V6_RULE)
    from ft1578_runtime import verify

    for spec in (*rule["code"], rule["memory"], rule["order_library"]):
        verify(spec)
    assert caps == rule["caps"] and rule["variant"] == "reset-suffix-interleave"
    return study, rule, caps, ladder, costs


def compare_v6(label, case_pair, parent, end):
    from ft1578_runtime import ROOT
    from hl1712_run import witness

    study, rule, caps, ladder, costs = bind_baseline()
    tag = f"opened-57-{label}-760"
    plan_root = V6 / "runs" / f"{tag}.v6-state.json"
    if plan_root.is_file():
        return read(plan_root)
    base = None
    selected = None
    try:
        if parent:
            base = read(parent["v3"])
        else:
            base = study.select(tag, case_pair, caps, end)
        selected = study.revisions(tag, case_pair, base, rule, end)
        if parent:
            result = study.null(parent["tag"], tuple(map(Path, parent["pair"])), case_pair, selected, caps, end)
            raw = read(ROOT / result["raw"]["path"]) if result.get("raw") else {}
            key = raw.get("key")
            route = "shuffle" if key else None
            status = result["status"]
        else:
            result, _ = study.solve(tag, case_pair, selected, caps, end)
            route, key = witness(result)
            status = "LEGAL_KEY" if key else result.get("repair", result["primary"])["status"]
    except BaselineBudget:
        key, route, status = None, None, "CPU_CAP"
    out = dict(tag=tag, status=status, route=route, key=key, pair=list(map(str, case_pair)),
               v3=str(ladder.output(tag + ".v3-selection")) if base else None,
               proposal=selected["proposal"]["path"] if selected else base["proposal"]["path"] if base else None,
               cpu_seconds=round(sum(x["cpu_seconds"] for x in costs), 3), worker_calls=len(costs))
    sync_write(plan_root, out)
    return out


def pair(intake, label):
    from ft1578_runtime import ROOT, verify

    return tuple(ROOT / verify(intake["inputs"][label][field])["path"]
                 for field in ("packet", "root"))


def grade_opened(packet, answer, key):
    from nj1606_common import grade

    if key is None:
        return None
    metrics = grade(packet, answer, key, "L1249")
    keys = ("correct", "total", "messages", "ciphertext_equivalent", "text_sha256")
    return {field: metrics[field] for field in keys} | dict(
        qualifies=metrics["correct"] >= 1007, residual_count=len(metrics["residuals"]))


def opened():
    assert read(REPORT / "STAGE2.json")["status"] == "PASS"
    start = read(REPORT / "START.json")
    end = start["awake_deadline"] - 240
    if awake() >= end:
        raise TimeoutError("Hard limit minus closeout reserve")
    prior = REPORT / "STAGE3A_START.json"
    if not prior.exists():
        record("STAGE3A_START", status="RUNNING", deadline_awake=end, workers=1, supplied=760,
               case_order=OPENED, joint_cpu_budget=CAP_CPU, v6_cpu_budget=CAP_CPU,
               v6_rule_sha256=digest(V6_RULE),
               shared_proposal="Frozen v6 proposal used solely to sort unrestricted joint search")
    if not (REPORT / "OPENED_INPUTS.json").exists():
        draw("opened")
    intake = read(REPORT / "OPENED_INPUTS.json")
    g = geometry()
    cases = {}
    previous = read(REPORT / "STAGE3A_PROGRESS.json") if (REPORT / "STAGE3A_PROGRESS.json").exists() else {}
    cases.update(previous.get("cases", {}))
    for label in OPENED:
        if label in cases:
            continue
        if awake() >= end:
            break
        p, r = pair(intake, label)
        parent = read(V6 / "runs" / "opened-57-en0-760.v6-state.json") if label.endswith("-shuffle") else None
        compare_started = awake()
        try:
            v6 = compare_v6(label, (p, r), parent, end)
        except TimeoutError as exc:
            v6 = dict(status="AWAKE_CAP", key=None, proposal=None, cpu_seconds=None, reason=str(exc))
        except (AssertionError, ValueError, RuntimeError, FileNotFoundError) as exc:
            # Preserve the diagnosed local failure and run the independent joint arm.
            import traceback

            trace = RUN / f"opened-{label}-v6-error.txt"
            trace.write_text(traceback.format_exc())
            v6 = dict(status="ERROR", key=None, proposal=None, cpu_seconds=None,
                      reason=str(exc), error_trace=str(trace))
        report = {k: v for k, v in v6.items() if k in (
            "status", "route", "cpu_seconds", "worker_calls", "reason", "error_trace")}
        report["awake_seconds"] = round(awake() - compare_started, 3)
        packet = read(p)
        answer = None
        if not label.endswith("-shuffle"):
            answer_path = RUN / "opened" / "evaluator" / f"{label}.json"
            assert digest(answer_path) == intake["commitments"][label]["sha256"]
            answer = read(answer_path)["key"]
            report["grade"] = grade_opened(packet, answer, v6["key"])
        record("STAGE3A_PROGRESS", cases=cases, active=label, active_v6=report)
        output = BASE / "opened" / label
        job = dict(label=label, packet=str(p), root=str(r), proposal=v6["proposal"])
        state = None
        if awake() < end:
            state = solve_case(job, output, g, resume=(output / "PROGRESS.json").exists(),
                               cpu_budget=CAP_CPU, wall=end)
        joint = dict(status="AWAKE_CAP") if state is None else {
            field: state.get(field) for field in ("status", "cpu_seconds", "awake_seconds",
                                                  "closed_mass", "flag_count", "fixed_rows",
                                                  "counters", "completed_queries", "reason")}
        witness = output / "witness_0.json"
        if witness.exists() and answer:
            joint["grade"] = grade_opened(packet, answer, read(witness)["key"])
            joint["witness_sha256"] = digest(witness)
        cases[label] = dict(v6=report, joint=joint)
        record("STAGE3A_PROGRESS", cases=cases)
    passed = all((cases.get(label, {}).get("joint", {}).get("grade") or {}).get("qualifies")
                 for label in OPENED[:2]) and cases.get(OPENED[2], {}).get("joint", {}).get("status") in (
                     "PROVED_KEYLESS", "CAPPED")
    complete = set(cases) == set(OPENED) and all(
        case["joint"]["status"] != "AWAKE_CAP" and case["v6"]["status"] not in {"AWAKE_CAP", "ERROR"}
        for case in cases.values())
    record("STAGE3A", status="PASS" if passed and complete else "FAIL" if complete else "INCOMPLETE",
           cases=cases, complete=complete, pass_both_plants=passed)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=["opened", "draw-sealed"])
    action = parser.parse_args().stage
    {"opened": opened, "draw-sealed": lambda: draw("sealed")}[action]()
