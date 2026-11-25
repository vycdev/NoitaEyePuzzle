"""Run the answer-free, footprint-bounded 720-letter symbolic-row study."""

import hashlib
import json
import os
from pathlib import Path
import shutil
import signal
import sys

from ft1578_runtime import GIB, ROOT, awake, environment, free_disk, interruptible, pin, read, utc, verify, write
from sy1785_worker import ASSETS, WORK

OUT = ROOT / "results/symrow_1785_20261125"
LANE1 = ROOT.with_name("NoitaEyePuzzle")
WORKERS = WORK / "workers"
PACKETS = WORK / "packets"
SOURCE_1773 = ROOT / "results/sealcrib720_1773_20261125"
ARCHIVES = {
    1739: ROOT / "results/sealed83_840_1739_20261124",
    1753: ROOT / "results/bracket83_1749_20261125",
    1773: SOURCE_1773,
}
MAIN = ("1753-en1", "1753-fi1", "1773-en0", "1773-en1")
CONTROLS = ("1753-en1-shuffle", "1773-en0-shuffle")
STRETCH = "1753-en0"
S_CAPS = {1: 360, 2: 120, 3: 120}
SHUFFLE = 17851753
CLOSEOUT = 180
WORK_CAP = 5 * GIB
MIN_CORRECT = 1007
V4W = ARCHIVES[1739] / "V4W_FREEZE.json"
SCRIPT = ROOT / "scripts" / "sy1785_worker.py"


def initialize():
    start_utc, start_awake, free = utc(), awake(), free_disk()
    start = OUT / "START.json"
    if start.exists():
        raise FileExistsError(f"Keep the existing study clock at {start}")
    for folder in (OUT, ASSETS, PACKETS, WORKERS):
        folder.mkdir(parents=True, exist_ok=True)
    (WORK / ".gitignore").write_text("*\n")
    write(start, dict(start_utc=start_utc, start_awake=start_awake, hard_awake_seconds=14400,
                      clock="CLOCK_UPTIME_RAW", free_bytes=free, workers=1, synthetic_only=True))


def end():
    start = read(OUT / "START.json")
    return start["start_awake"] + start["hard_awake_seconds"]


def checkpoint(name, **row):
    now = awake()
    if now >= end():
        raise TimeoutError("The four-hour awake limit elapsed")
    payload = dict(utc=utc(), awake_seconds=round(14400 - (end() - now), 3),
                   remaining_awake_seconds=round(end() - now, 3), **row)
    write(OUT / f"{name}.json", payload)
    print(name, row.get("status"), payload["awake_seconds"], flush=True)
    return payload


def at(spec):
    path = ROOT / spec["path"]
    if not path.exists():
        allowed = ("generated/bracket83_1749/", "generated/sealed83_840_1739/")
        assert spec["path"].startswith(allowed), spec
        path = LANE1 / spec["path"]
    verify(spec, path)
    return path


def launch(tag, phase, params, cap, hard=None):
    """Launch one worker and apply the same XNU pre-exec cap as v4w."""
    from sh1723_run import Worker, wait
    from sh1727_panel import footprint
    import ctypes
    from unittest.mock import patch
    import sh1723_run as frozen

    deadline = min(end() - CLOSEOUT, hard if hard is not None else end())
    if awake() >= deadline:
        raise TimeoutError(f"Awake limit before {tag}")
    free = free_disk()
    timing = str(cap)
    if cap is None:
        argv = [str(ASSETS / "proposal-footprint"), str(WORK_CAP), sys.executable, "-B",
                str(SCRIPT), str(WORK_CAP), phase, *map(str, params)]
    else:
        argv = [str(ASSETS / "sh1723_footprint"), str(WORK_CAP), timing, sys.executable, "-B",
                str(SCRIPT), str(WORK_CAP), phase, *map(str, params)]
    with patch.object(frozen, "SOLVER", WORKERS), patch.object(frozen, "command", return_value=argv):
        job = Worker(tag, phase, cap, params)
    usage = (ctypes.c_uint64 * 64)()
    peak = 0
    old_poll = job.poll

    def poll(stop=False):
        nonlocal peak
        peak = max(peak, footprint(job.child.pid, usage))
        return old_poll(stop)

    job.poll = poll
    row = wait(job, deadline)
    log = ROOT / row["log"]["path"]
    confirmed = f"FOOTPRINT_ACTIVE {WORK_CAP}\n" in log.read_text()
    if confirmed and row["status"] == "ERROR" and row["returncode"] == -signal.SIGKILL and peak >= .95 * WORK_CAP:
        row["status"] = "MEMORY_CAP"
    row.update(footprint_confirmed=confirmed, footprint_limit_bytes=WORK_CAP,
               peak_sampled_footprint_bytes=peak, free_bytes_before=free)
    if row["status"] == "ERROR" or not confirmed:
        raise RuntimeError(f"{tag}: {row['status']} in {log}\n{log.read_text()[-3000:]}")
    return row


def install_assets():
    receipt = read(SOURCE_1773 / "STAGE0.json")
    copies = {}
    for name, row in receipt["assets"].items():
        source = at(row["actual"])
        assert row["byte_identical"]
        shutil.copy2(source, ASSETS / name)
        copies[name] = verify(row["original"], ASSETS / name)
    return copies


def archive(step, label):
    folder = ARCHIVES[step]
    decision = read(folder / f"DECISION_{label}.json")
    specs = decision.get("inputs", decision)
    summary = read(at(decision["proposal_summary"]))
    if label.endswith("-shuffle") and summary.get("selection") is None:
        raise ValueError(f"No recorded selection for {step} {label}")
    choice = summary["selection"]
    return dict(packet=at(specs["packet"]), root=at(specs["root"]),
                proposal=at(choice["proposal"]), soft=at(choice["soft"]), decision=decision,
                selection=choice)


def stable(value, excluded):
    if isinstance(value, dict):
        return {k: stable(v, excluded) for k, v in value.items() if k not in excluded}
    if isinstance(value, list):
        return [stable(v, excluded) for v in value]
    return value


def as_bytes(data):
    return (json.dumps(data, indent=2, sort_keys=True, allow_nan=False) + "\n").encode()


def baseline_metadata(entry):
    from fp1737_checks import pre_read
    from ss1686_moves import prefix_hits

    frozen = entry["decision"]
    packet, guess = read(entry["packet"]), read(entry["proposal"])
    checked = dict(selected_start=entry["selection"]["index"], supplied_replay=prefix_hits(packet, guess),
                   pre_read=pre_read(packet, guess), read_cpu_budget=read(V4W)["reader"]["cpu_seconds"])
    assert all(frozen[k] == v for k, v in checked.items())
    return checked


def baseline():
    """S=0 dispatches to the unchanged reader and verifies its archived decision."""
    from nj1606_common import replay
    from sc1409_replay_io import text_hash

    entry = archive(1739, "en0")
    frozen = entry["decision"]
    trial = frozen["trials"]["repair"]
    assert set(frozen["trials"]) == {"repair"} and trial["timing"]["cap_cpu_seconds"] == 360
    output = WORKERS / "1739-en0.S0.repair.json"
    timing = launch("1739-en0.S0", "repair",
                    [entry[k] for k in ("packet", "root", "proposal", "soft")]
                    + [output, min(end() - CLOSEOUT, awake() + 720), os.getpid()], 360)
    expected = read(at(trial["output"]))
    observed = read(output)
    assert timing["status"] == "FINISHED" and observed["status"] == trial["status"] == "LEGAL_KEY"
    telemetry = {"awake_seconds", "query_seconds", "peak_rss_bytes", "rss_bytes",
                 "build_seconds", "elapsed", "cpu_seconds", "finished_awake"}
    exp = as_bytes(stable(expected, telemetry))
    got = as_bytes(stable(observed, telemetry))
    if got != exp:
        from fp1737_compare import first_difference

        raise AssertionError(f"S=0 replay differs at {first_difference(json.loads(exp), json.loads(got))}")
    key = observed["key"]
    witness = WORKERS / "1739-en0.S0.witness.json"
    write(witness, key)
    assert witness.read_bytes() == at(frozen["witness"]).read_bytes()
    physical = replay(read(entry["packet"]), key, "L1249") | {"text_sha256": text_hash(key["plaintext"])}
    assert physical == frozen["replay"]
    # The published decision joins the same archive inputs with the fresh
    # physical verdict. Trial artifacts and runtime counters are verified above.
    clock_metadata = {"utc", "awake_seconds", "remaining_awake_seconds", "cpu_seconds"}
    unchanged_metadata = {k: v for k, v in frozen.items() if k not in
                          clock_metadata | {"status", "replay", "trials", "witness"}}
    recomputed = baseline_metadata(entry)
    replay_decision = unchanged_metadata | dict(status="CERTIFIED", replay=physical,
        trials={"repair": {"status": observed["status"]}},
        witness={"sha256": pin(witness)["sha256"], "bytes": pin(witness)["bytes"]}) | recomputed
    expected_decision = unchanged_metadata | dict(status=frozen["status"], replay=frozen["replay"],
        trials={"repair": {"status": trial["status"]}},
        witness={k: frozen["witness"][k] for k in ("sha256", "bytes")})
    assert as_bytes(replay_decision) == as_bytes(expected_decision)
    return dict(byte_identical_decision=True, byte_identical_witness=True,
                normalized_repair_sha256=hashlib.sha256(got).hexdigest(),
                normalized_decision_sha256=hashlib.sha256(as_bytes(replay_decision)).hexdigest(),
                excluded_clock_and_resource_fields=sorted(telemetry | clock_metadata),
                relocated_trial_artifacts_compared_by_content=True, timing=timing)


def stage0():
    checkpoint("STAGE0_START", status="RUNNING", free_bytes=free_disk())
    assets = install_assets()
    for spec in read(V4W)["code"]:
        at(spec)
    out = WORKERS / "stage0-checks.json"
    timing = launch("stage0-checks", "checks", [out], 220)
    if timing["status"] != "FINISHED" or read(out)["status"] != "PASS":
        raise RuntimeError(f"Stage 0 checks failed: {timing}")
    result = baseline()
    checkpoint("STAGE0", status="PASS", checks=read(out), checks_timing=timing,
               s0=result, frozen=pin(V4W), assets=assets,
               double_prune=dict(present=True, active_ranker="scripts/fp1737_rank.cpp",
                    lines=[24, 25, 26, 56, 66, 69, 78, 82, 86],
                    rule="Reject if the just-read glyph moves to any reader site. The candidate packet's letter-pair occurrences are not consulted."))


def layout_audit():
    checked = read(OUT / "STAGE0.json")
    assert checked["status"] == "PASS"
    output = WORKERS / "stage0-layout-audit.json"
    timing = launch("stage0-layout-audit", "layouts", [output], 120)
    audit = read(output)
    assert timing["status"] == "FINISHED" and audit["status"] == "PASS"
    layouts = {(row["cards"], tuple(row["readers"]))
               for row in checked["checks"]["tiny"] + audit["tiny"]}
    assert len(layouts) >= 20
    checkpoint("STAGE0_LAYOUT_AUDIT", status="PASS", unique_deck_layouts=len(layouts), audit=audit, timing=timing)


def open600(steps):
    for tag in steps:
        first, label = tag.split("-", 1)
        yield tag, archive(int(first), label)


def new_shuffle(packet, seed):
    from collections import Counter
    from cs1767_packets import prefix_lengths
    from nj1606_common import protected_positions, shuffler
    from s83_1739_work import replace

    cuts = prefix_lengths(packet)
    protected = protected_positions()
    assert len(protected) == 185
    raw = shuffler()
    rule = replace(raw, (("        source = [row[t] for t in eligible]\n",
                          "        if not eligible:\n"
                          "            output.append(row[:])\n"
                          "            receipt.append(dict(eligible=0, changed=0, attempts=0))\n"
                          "            continue\n"
                          "        source = [row[t] for t in eligible]\n"),))
    effective = [[-1 if x is None else x for x in body] for body in packet["crib"]]
    ciphertext, evidence = rule(packet["ciphertext"], effective, protected, seed)
    changed = 0
    for m, (before, after, cut) in enumerate(zip(packet["ciphertext"], ciphertext, cuts, strict=True)):
        assert Counter(before) == Counter(after)
        assert all(a != b for a, b in zip(after, after[1:]))
        for i, (x, y) in enumerate(zip(before, after, strict=True)):
            if x != y:
                assert i >= cut and (m, i) not in protected
                changed += 1
    assert changed
    return packet | {"ciphertext": ciphertext}, dict(seed=seed, changed=changed, evidence=evidence,
                                                       protected_prefixes=cuts, protected_background=len(protected))


def export_packet(tag, packet):
    from s83_1739_work import proposal_inputs, proposal_signature

    path = PACKETS / f"{tag}.packet.json"
    root = PACKETS / f"{tag}.root.json"
    timing = None
    if path.exists():
        assert read(path) == packet
    else:
        write(path, packet)
    if not root.exists():
        timing = launch(tag + "-root", "root", (path, root), 110)
        assert timing["status"] == "FINISHED"
    assert read(root)["root_complete"]
    prefix = proposal_inputs((path, root), PACKETS / f"{tag}.prefix.packet.json")
    return dict(packet=path, root=root, prefix=prefix[0], signature=proposal_signature(prefix), root_timing=timing)


def seed_selection(tag, entry):
    target = WORKERS / f"{tag}.selection.json"
    timing = launch(tag + "-select", "select", [entry[k] for k in ("packet", "proposal", "soft")] + [target], 30)
    assert timing["status"] == "FINISHED"
    return target, timing


def decision(tag, entry, selection, s, cap, *, full_budget=False):
    destination = WORKERS / f"{tag}.S{s}.json"
    # The development ladder shares one strict 600-second limit per packet.
    # The fresh trial uses the full independently assigned profile timer.
    timer = cap if full_budget else cap - 2
    target = cap if full_budget else cap - 3
    timing = launch(destination.stem, "symbolic",
                    [entry[k] for k in ("packet", "root", "proposal", "soft")]
                    + [selection, destination, s, target, end() - CLOSEOUT], timer)
    raw = read(destination) or {}
    status = raw.get("status", "ERROR") if timing["status"] == "FINISHED" else timing["status"]
    if status in {"ARM_CPU_CAP", "CPU_CAP"}:
        status = "TIME_CAP"
    if status == "ERROR" or status == "SEARCHING":
        raise RuntimeError(f"No terminal reader result for {tag} S={s}: {status}")
    return dict(status=status, cpu_seconds=timing["cpu_seconds"], timing=timing,
                selected=read(selection)["order"][:s],
                attempts=raw.get("attempts", []), output=pin(destination) if destination.exists() else None)


def get_truth(tag):
    step, name = tag.split("-", 1)
    if step == "1753":
        result = read(ARCHIVES[1753] / "SESSION2_DIAGNOSTICS.json")["misses"][name]["true_row_reader"]
    else:
        result = read(SOURCE_1773 / "DIAGNOSTICS.json")["cases"][name]["true_rows"]
    assert result["correct"] == 1027
    spec = result["witness"]
    return read(at(spec)), spec


def grade(tag, entry, row, *, control=False, truth=None):
    from nj1606_common import grade as compare, replay

    packet = read(entry["packet"])
    key = read(at(row["output"])).get("key") if row["status"] == "LEGAL_KEY" else None
    if control:
        if key is not None:
            replay(packet, key, "L1249")
        return dict(has_key=key is not None, keyless_within_budget=key is None
                    and row["status"] in {"TIME_CAP", "RESTRICTED_UNSAT"})
    answer, _ = get_truth(tag) if truth is None else (truth, None)
    if key is None:
        return dict(qualifies=False, correct=None, reencrypted_messages=0)
    result = compare(packet, answer, key, "L1249")
    return dict(qualifies=result["correct"] >= MIN_CORRECT and result["messages"] == 9,
                correct=result["correct"], total=result["total"], residuals=result["residuals"],
                ciphertext_equivalent=result["ciphertext_equivalent"], reencrypted_messages=result["messages"])


def stage1():
    assert read(OUT / "STAGE0.json")["status"] == "PASS"
    if not (OUT / "STAGE1_START.json").exists():
        checkpoint("STAGE1_START", status="RUNNING", main=MAIN, controls=CONTROLS, stretch=STRETCH,
                   cap_by_s=S_CAPS, max_reader_cpu_per_case=600, min_correct=MIN_CORRECT,
                   symbolic_rule="Zero distinct constrained updates first, then failure-path repair score, hidden proposal uses, constrained count, saved menu margin and letter index.",
                   answers="Only after both shuffle decisions and all four plant decisions for an S. Oracle row comparison follows the entire ladder.")
    cases = dict(open600((*MAIN, STRETCH)))
    new, audit = new_shuffle(read(cases[MAIN[0]]["packet"]), SHUFFLE)
    exported = export_packet(CONTROLS[0], new)
    original = cases[MAIN[0]]
    assert read(exported["root"]) == read(original["root"])
    cases[CONTROLS[0]] = original | exported
    cases[CONTROLS[1]] = archive(1773, "en-shuffle")
    matched = cases[MAIN[2]]
    assert pin(cases[CONTROLS[1]]["proposal"])["sha256"] == pin(matched["proposal"])["sha256"]
    selected = {}
    for tag, entry in cases.items():
        receipt = {k: pin(entry[k]) for k in ("packet", "root", "proposal", "soft")}
        previous = read(OUT / f"SELECT_{tag}.json")
        if previous:
            selected[tag] = WORKERS / f"{tag}.selection.json"
            assert previous["inputs"] == receipt
            assert all(previous[k] == v for k, v in read(selected[tag]).items())
        else:
            selected[tag], timing = seed_selection(tag, entry)
            print("SELECTION", tag, read(selected[tag])["order"][:3], flush=True)
            checkpoint("SELECT_" + tag, status="PICKED_WITHOUT_ANSWERS", inputs=receipt, timing=timing,
                       **read(selected[tag]))
    all_trials, passed, false_read = {}, None, None
    for s, cap in S_CAPS.items():
        rows = {}
        for tag in (*CONTROLS, *MAIN, STRETCH):
            label = f"D{s}_{tag}"
            row = read(OUT / f"{label}.json")
            if row is None:
                row = decision(tag, cases[tag], selected[tag], s, cap)
                checkpoint(label, **row)
            rows[tag] = row
            if tag in CONTROLS:
                row["grade"] = grade(tag, cases[tag], row, control=True)
                if row["grade"]["has_key"]:
                    false_read = tag
                    break
        if not false_read:
            for tag in (*MAIN, STRETCH):
                rows[tag]["grade"] = grade(tag, cases[tag], rows[tag])
        all_trials[s] = rows
        qualifiers = sum(rows.get(tag, {}).get("grade", {}).get("qualifies", False) for tag in MAIN)
        clean = sum(rows.get(tag, {}).get("grade", {}).get("keyless_within_budget", False) for tag in CONTROLS)
        checkpoint(f"DEVELOP_S{s}", status="FALSE_READ" if false_read else "COMPLETE",
                   cases=rows, main_qualified=qualifiers, shuffles_keyless=clean)
        if false_read:
            break
        if qualifiers >= 3 and clean == 2:
            passed = s
            break

    oracle = {}
    if not false_read:
        for tag in (*MAIN, STRETCH):
            entry = cases[tag]
            truth, spec = get_truth(tag)
            from nj1606_common import replay

            replay(read(entry["packet"]), truth, "L1249")
            menus = read(entry["proposal"])["rankings"]
            used = {x for body in truth["plaintext"] for x in body[:-1]}
            ranks = {x: menus[x].index(truth["T"][x]) + 1 if truth["T"][x] in menus[x] else None
                     for x in sorted(used)}
            absent = sorted(x for x, rank in ranks.items() if rank is None)
            order = read(selected[tag])["order"]
            oracle[tag] = dict(absent=absent, absent_order_rank={x: order.index(x)+1 for x in absent},
                               nonfirst={x: rank for x, rank in ranks.items() if rank != 1},
                               exact_reference=spec, chosen={s: order[:s] for s in all_trials},
                               uncovered={s: sorted(set(absent) - set(order[:s])) for s in all_trials})
    checkpoint("STAGE1", status="FALSE_READ" if false_read else "PASS" if passed else "DID_NOT_PASS",
               selected_s=passed, false_read=false_read, oracle=oracle, shuffle1753=audit,
               reader_cpu_seconds=sum(row["cpu_seconds"] for trial in all_trials.values() for row in trial.values()),
               trial_s=list(all_trials), main=MAIN, controls=CONTROLS, stretch=STRETCH)
    return passed


def main():
    environment(WORK / "tmp")
    interruptible()
    mode = sys.argv[1]
    if mode == "init":
        initialize()
    elif mode == "stage0":
        try:
            stage0()
        except Exception as error:
            checkpoint("STAGE0", status="FAIL", error=repr(error))
            raise
    elif mode == "stage1":
        stage1()
    elif mode == "layouts":
        layout_audit()
    else:
        raise ValueError(mode)


if __name__ == "__main__":
    main()
