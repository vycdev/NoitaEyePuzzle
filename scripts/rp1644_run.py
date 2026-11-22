"""Freeze and run the Noita short-return phase test with one worker."""

from collections import Counter
from contextlib import contextmanager
from datetime import UTC, datetime
from hashlib import sha256
from pathlib import Path
import json
import re
import resource
import shutil
import signal
import sys
import time

import pysat

from ct1616_experiment import FRAMING
from ct1616_proof import canonical, digest, require
from fm1612_practice import encode_arm, material
from rp1644_checks import physical, precheck, project
from rp1644_positions import PROOF_BYTES, solve, verify
from rp1644_windows import PrefixReplay, returns, select
from tr1611_packets import CUTOFF, LANGUAGES, N, NAMES, READERS, books, check_geometry, shuffle


OUT = Path("results/returnphase83_1644_20261122")
WORK = Path("generated/returnphase83_1644")
PREVIOUS = Path("results/edgetouchlimit_1643_20261122/FREEZE.json")
PUBLIC = Path("results/compacttouch83_1616_20261122/EYE_PROOF.json")
FACTS = Path("notes/EYE_FACTS.md")
ARMS = ("W4", "C0nd", "PURE", "SHUFFLE")
WIDTH = 4
SEEDS = {"PILOT": 1644000000, "CONFIRM": 1644100000}
GROUPS = {"PILOT": 4, "CONFIRM": 8}
MINIMUM = {"PILOT": 3, "CONFIRM": 6}
PACKET_SECONDS = 12
PRECHECK_SECONDS = 150
PUBLIC_SECONDS = 120
SOLVE_LIMIT = 1500
HARD = 7200
DISK_FLOOR = 6 * 2**30


def now():
    return time.clock_gettime(time.CLOCK_UPTIME_RAW)


def read(path):
    return json.loads(path.read_bytes())


def pin(path):
    path = Path(path)
    body = path.read_bytes()
    return dict(path=str(path), bytes=len(body), sha256=sha256(body).hexdigest())


def stamp():
    return dict(utc=datetime.now(UTC).isoformat(), awake_seconds=round(
        now() - read(OUT / "START.json")["awake_origin_seconds"], 6),
        disk_free_bytes=shutil.disk_usage(WORK).free)


def write(name, content):
    target = OUT / (name + ".json")
    staging = WORK / (name + ".partial")
    payload = canonical(content) + b"\n"
    require(len(payload) <= 2**20, "Receipt exceeds results blob cap")
    require(not target.exists(), f"Refusing to overwrite receipt {target}")
    staging.write_bytes(payload)
    staging.replace(target)


def elapsed(start, cpu):
    return dict(awake_seconds=round(now() - start, 6),
                worker_cpu_seconds=round(time.process_time() - cpu, 6))


@contextmanager
def bounded(seconds, label):
    deadline = now() + seconds

    def check():
        if now() >= deadline:
            raise TimeoutError(label)

    def alarm(_signal, _frame):
        raise TimeoutError(label)

    previous = signal.signal(signal.SIGALRM, alarm)
    signal.setitimer(signal.ITIMER_REAL, seconds)
    try:
        yield check
        check()
    finally:
        signal.setitimer(signal.ITIMER_REAL, 0)
        signal.signal(signal.SIGALRM, previous)


def check_stage(label, reserved):
    current = stamp()
    require(current["disk_free_bytes"] >= DISK_FLOOR, "Insufficient free disk")
    require(current["awake_seconds"] + reserved < HARD, f"{label} would exceed the awake cap")
    return current


def freeze():
    previous = read(PREVIOUS)
    require(previous["framing"] == FRAMING, "Step 1643 framing mismatch")
    for old in [*previous["dependencies"], *previous["code"]]:
        require(pin(old["path"]) == old, f"Predecessor input mismatch: {old['path']}")
    new_code = [pin(f"scripts/rp1644_{part}.py") for part in ("positions", "windows", "checks", "run")]
    solve_budget = (PRECHECK_SECONDS + PUBLIC_SECONDS
                    + sum(GROUPS.values()) * len(ARMS) * len(LANGUAGES) * PACKET_SECONDS)
    require(solve_budget <= SOLVE_LIMIT, "Aggregate solver budget exceeds 25 minutes")
    write("FREEZE", dict(
        **stamp(), predecessor=pin(PREVIOUS), code=new_code, pysat_version=pysat.__version__,
        predecessor_dependencies=previous["dependencies"] + previous["code"],
        precheck=pin(OUT / "PRECHECK.json"), framing=FRAMING, seeds=SEEDS, group_sizes=GROUPS,
        minimum_unrestricted=MINIMUM, arms=ARMS,
        recipes="Step 1643 material, W4/C0nd/PURE generators and W4 suffix shuffle, same seed offsets",
        selector=dict(max_edges=64, max_glyphs=8, max_windows=3, short_cutoff=CUTOFF,
                      seed="Maximum distinct unexplained incompatible return glyphs crossing an edge; "
                           "use phase-compatible paths if no incompatible paths remain. Break edge ties by "
                           "first encounter, seed path by shortest then first encounter.",
                      growth="Add a whole connected path within bounds, preferring incompatibility, "
                             "overlap and fewer new edges, then first encounter of second/first sightings.",
                      coverage="All short pairs whose paths and glyphs are jointly in any selected window."),
        encoding="One-hot phases, collision exclusions, shifted-bank observation constraints, and "
                 "per-edge shared guards with a sequential at-most-four counter. Uncapped omits guards.",
        solver="Deterministic forward first-fit witness, then one Glucose4 solve with bounded batches "
               "of conflicts and propagations. No plant key hints.",
        verifier="Tuple prefixes, literal single-edge completion, 1643 endpoint assignment, and RUP "
                 "on the reconstructed CNF using Minisat22 propagation only, retaining checked additions.",
        coverage_rule="At least one W4 window in every group; all selected W4 and PURE windows checked SAT "
                      "under cap four; full independent physical replay for every plant.",
        success_rule="One window with checked uncapped SAT, cap-four UNSAT, and step 1643 SAT is a "
                     "contradiction. Require the frozen threshold separately in each language. "
                     "Caps and unverified proofs cannot count. Stop on a failed proof or mismatch.",
        public=dict(path=str(PUBLIC), field="ciphertext", attempt_count=1,
                    guard="Both synthetic stages passed; no letters, key rows or card renaming searched."),
        budget=dict(packet_seconds=PACKET_SECONDS, public_seconds=PUBLIC_SECONDS,
                    precheck_seconds=PRECHECK_SECONDS, maximum_solver_seconds=solve_budget,
                    proof_json_bytes_per_window=PROOF_BYTES, hard_awake_seconds=HARD, workers=1),
    ))


def check_frozen():
    frozen = read(OUT / "FREEZE.json")
    for entry in [frozen["predecessor"], frozen["precheck"],
                  *frozen["code"], *frozen["predecessor_dependencies"]]:
        require(pin(entry["path"]) == entry, f"Frozen input changed: {entry['path']}")
    require(frozen["pysat_version"] == pysat.__version__, "Frozen solver version changed")


def tested_window(replay, window, paths, check, plant):
    check()
    problem = replay.problem(window)
    baseline = replay.baseline(window, paths)
    projection = None
    if plant is not None:
        states, width = plant
        _, projection = project(problem, replay, states, width, check)
    results = dict(window=window, baseline=baseline, physical_projection=projection)
    for arm, cap in (("uncapped", None), ("capped", WIDTH)):
        result = solve(problem, cap, check)
        checked = verify(problem, cap, result, check)
        check()
        if projection is not None and (arm == "uncapped" or width is not None):
            require(result["status"] != "UNSAT", "Verified projection conflicts with a refutation")
        results[arm] = dict(**result, checked=checked)
    results["qualifying"] = (results["uncapped"]["status"] == "SAT"
                             and results["capped"]["status"] == "UNSAT" and baseline["status"] == "SAT")
    return results


def evaluate(cipher, receipt, check, plant=None):
    receipt["ciphertext_sha256"] = digest(cipher)
    incoming, paths = returns(cipher, N, READERS, CUTOFF)
    windows, coverage = select(incoming, paths)
    receipt.update(coverage=coverage, selected=windows)
    replay = PrefixReplay(cipher, N, READERS, CUTOFF)
    require(replay.raw_count == coverage["incompatible"], "Independent short-return count mismatch")
    physical_state = None
    if plant is not None:
        text, reset, pulls, width = plant
        states, info = physical(cipher, text, reset, pulls, READERS, check)
        require(info["max_outdegree"] == 3 and (width is None or info["peak_width"] == width),
                "Matched plant geometry or width mismatch")
        receipt["physical"] = info
        physical_state = states, width
    for window in windows:
        receipt["windows"].append(tested_window(replay, window, paths, check, physical_state))
    return replay


def packet(arm, text, reset, seed, w4, stage_deadline):
    start, cpu = now(), time.process_time()
    record = dict(windows=[], status="COMPLETE")
    produced = None
    try:
        with bounded(min(PACKET_SECONDS, stage_deadline - start), "inclusive packet cap") as check:
            if arm == "SHUFFLE":
                require(w4 is not None, "No matched width-four ciphertext for the suffix shuffle")
                cipher, attempts = shuffle(w4, seed)
                plant = None
            else:
                cipher, pulls, attempts = encode_arm(text, reset, seed, arm)
                plant = (text, reset, pulls, {"W4": 4, "PURE": 0, "C0nd": None}[arm])
            produced = cipher
            record["generator_attempts"] = attempts
            evaluate(cipher, record, check, plant)
    except TimeoutError as exc:
        record.update(status="UNRESOLVED", reason=str(exc))
    else:
        if any(w[a]["status"] == "UNKNOWN" for w in record["windows"] for a in ("uncapped", "capped")):
            record.update(status="UNRESOLVED", reason="window solve or proof size cap")
    record["timing"] = elapsed(start, cpu)
    record["contradiction"] = any(w["qualifying"] for w in record["windows"])
    return record, produced


def panel(stage, start, stage_deadline):
    check_frozen()
    corpora = books()
    rows, seen = [], set()
    if stage == "CONFIRM":
        pilot = read(OUT / "PILOT.json")
        require(pilot["gate"], "Pilot gate is closed")
        seen.update(row["text_sha256"] for row in pilot["groups"])

    for language in LANGUAGES:
        for index in range(GROUPS[stage]):
            require(now() < stage_deadline, "Panel exhausted its measured awake allowance")
            source, text, reset = material(corpora, language, index, SEEDS[stage])
            text_hash = digest(text)
            require(text_hash not in seen, "Repeated source text in matched cohorts")
            seen.add(text_hash)
            row = dict(**source, text_sha256=text_hash, reset_sha256=digest(reset), arms={})
            w4 = None
            for arm in ARMS:
                result, cipher = packet(arm, text, reset, source["seed"], w4, stage_deadline)
                if arm == "W4":
                    w4 = cipher
                row["arms"][arm] = result
            rows.append(row)

    summary = {}
    for language in LANGUAGES:
        subset = [r for r in rows if r["language"] == language]
        counts = {}
        for arm in ARMS:
            packets = [r["arms"][arm] for r in subset]
            windows = [w for p in packets for w in p["windows"]]
            counts[arm] = dict(
                packets=len(packets), eligible=sum(bool(p.get("selected")) for p in packets),
                unresolved=sum(p["status"] == "UNRESOLVED" for p in packets),
                timed_out=sum(p.get("reason") == "inclusive packet cap" for p in packets),
                replays=sum("physical" in p for p in packets),
                emissions=sum(p.get("physical", {}).get("emissions", 0) for p in packets),
                contradictions=sum(p["contradiction"] for p in packets),
                selected_windows=sum(len(p.get("selected", [])) for p in packets),
                evaluated_windows=len(windows), feasible_windows=sum(w["capped"]["status"] == "SAT" for w in windows),
                window_outcomes=dict(Counter("/".join(w[a]["status"] for a in ("uncapped", "capped"))
                                             for w in windows)),
                coverage={k: sum(p.get("coverage", {}).get(k, 0) for p in packets)
                          for k in ("returns", "covered_returns", "omitted_returns", "incompatible",
                                    "covered_incompatible", "omitted_incompatible",
                                    "total_edges", "selected_distinct_edges")},
                max_packet_awake_seconds=max(p["timing"]["awake_seconds"] for p in packets),
            )
            write(f"{stage}_{language.upper()}_{arm}", packets)
        summary[language] = counts
    gate = all(
        counts["C0nd"]["contradictions"] >= MINIMUM[stage]
        and counts["W4"]["eligible"] == GROUPS[stage]
        and all(counts[arm]["replays"] == GROUPS[stage] for arm in ("W4", "PURE", "C0nd"))
        and all(counts[arm]["unresolved"] == 0
                and counts[arm]["feasible_windows"] == counts[arm]["selected_windows"]
                for arm in ("W4", "PURE"))
        for counts in summary.values()
    )
    return dict(start=start, finish=stamp(), gate=gate, summary=summary,
                groups=[{k: v for k, v in row.items() if k != "arms"} for row in rows])


def public():
    check_frozen()
    require(all(read(OUT / (stage + ".json"))["gate"] for stage in ("PILOT", "CONFIRM")),
            "Public test gate is closed")
    write("EYE_ATTEMPT", dict(**stamp(), input=str(PUBLIC)))
    receipt = dict(windows=[], status="COMPLETE")
    handoff = None
    try:
        with bounded(PUBLIC_SECONDS, "inclusive public cap") as check:
            packet = read(PUBLIC)
            cipher = packet["ciphertext"]
            require(packet["framing"] == FRAMING and digest(cipher) == packet["ciphertext_sha256"],
                    "Public glyph packet identification mismatch")
            check_geometry(cipher)
            replay = evaluate(cipher, receipt, check)
            for result in receipt["windows"]:
                if result["qualifying"]:
                    handoff = dict(
                        recipients=["lane 1", "lane 2"], framing=FRAMING, input=str(PUBLIC),
                        assumptions=["common reset and deterministic prefix states", "fixed floor readers",
                                     "+1 advance", "at most four nonfixed phases per update"],
                        result=result, addresses=replay.addresses(result["window"], NAMES),
                        replay="Use replay_handoff() in scripts/rp1644_run.py",
                    )
                    check()
                    break
    except TimeoutError as exc:
        receipt.update(status="UNRESOLVED", reason=str(exc))
        handoff = None
    else:
        if any(w[a]["status"] == "UNKNOWN" for w in receipt["windows"] for a in ("uncapped", "capped")):
            receipt.update(status="UNRESOLVED", reason="window solve or proof size cap")
    receipt["qualifying"] = handoff is not None
    if handoff is not None:
        write("HANDOFF", handoff)
    return receipt


def replay_handoff():
    handoff = read(OUT / "HANDOFF.json")
    check_frozen()
    with bounded(PUBLIC_SECONDS, "handoff replay cap") as check:
        cipher = read(PUBLIC)["ciphertext"]
        incoming, paths = returns(cipher, N, READERS, CUTOFF)
        windows, _ = select(incoming, paths)
        result = handoff["result"]
        window = result["window"]
        require(window in windows, "Handoff window not selected")
        replay = PrefixReplay(cipher, N, READERS, CUTOFF)
        require(handoff["addresses"] == replay.addresses(window, NAMES), "Handoff addresses changed")
        problem = replay.problem(window)
        baseline = replay.baseline(window, paths)
        require(canonical(baseline) == canonical(result["baseline"]), "Handoff path baseline changed")
        require(result["uncapped"]["status"] == "SAT" and result["capped"]["status"] == "UNSAT",
                "Handoff does not separate the position arms")
        for arm, cap in (("uncapped", None), ("capped", WIDTH)):
            require(result[arm]["checked"] == verify(problem, cap, result[arm], check),
                    "Handoff certificate replay differs")
    return True


def append_fact():
    handoff = read(OUT / "HANDOFF.json")
    counts = read(OUT / "CONFIRM.json")["summary"]
    detail = ", ".join(f"{counts[l]['C0nd']['contradictions']}/8 {l.upper()}" for l in LANGUAGES)
    existing = FACTS.read_text()
    number = 1 + max(map(int, re.findall(r"^([0-9]+)\. \*\*", existing, re.MULTILINE)))
    window = handoff["result"]["window"]
    with FACTS.open("a") as handle:
        handle.write(
            f"\n{number}. **RETURNPHASE83, step 1644.** One frozen {len(window['edges'])}-edge "
            f"window tracking {len(window['glyphs'])} glyphs admits verified uncapped positions and "
            f"a feasible step 1643 path assignment, with a checked refutation at support four. "
            f"This implies a wider update conditional on fixed floor readers, +1 advance, and the "
            f"common-reset deterministic prefix model. The unrestricted confirmation gave {detail}. "
            f"[Report](RETURNPHASE83_20261122.md) · "
            f"[Guarded proof and addresses](../results/returnphase83_1644_20261122/HANDOFF.json)\n"
        )
    return number


def main():
    origin, cpu = now(), time.process_time()
    where = "PRECHECK"
    status = "ERROR"
    try:
        # This PySAT build retains one native proof handle per Glucose instance
        # until exit. Raise this worker's soft limit for the finite toy oracle.
        soft, hard = resource.getrlimit(resource.RLIMIT_NOFILE)
        if soft < 2048:
            resource.setrlimit(resource.RLIMIT_NOFILE, (2048, hard))
        start = check_stage(where, PRECHECK_SECONDS)
        tick, worker_cpu = now(), time.process_time()
        with bounded(PRECHECK_SECONDS, "precheck cap") as check:
            record = precheck(check)
        write(where, dict(status="PASS", start=start, finish=stamp(), timing=elapsed(tick, worker_cpu),
                          **record))
        print(where, "PASS", flush=True)

        where = "FREEZE"
        check_stage(where, 0)
        freeze()
        print(where, "PASS", flush=True)

        for where in ("PILOT", "CONFIRM"):
            reserve = GROUPS[where] * len(LANGUAGES) * len(ARMS) * PACKET_SECONDS + 10
            start = check_stage(where, reserve)
            tick, worker_cpu = now(), time.process_time()
            result = panel(where, start, tick + reserve)
            write(where, dict(status="PASS" if result["gate"] else "STOP",
                              timing=elapsed(tick, worker_cpu), **result))
            print(where, "PASS" if result["gate"] else "STOP", flush=True)
            if not result["gate"]:
                status = "STOP"
                return

        where = "EYE"
        start = check_stage(where, PUBLIC_SECONDS)
        tick, worker_cpu = now(), time.process_time()
        result = public()
        write(where, dict(start=start, finish=stamp(), timing=elapsed(tick, worker_cpu), **result))
        if result["qualifying"]:
            check_stage("FACT", 0)
            number = append_fact()
            write("FACT", dict(**stamp(), number=number))
        print(where, result["status"], flush=True)
        status = result["status"]
    except Exception as exc:
        write("STOP", dict(**stamp(), stage=where, error=f"{type(exc).__name__}: {exc}"))
        raise
    finally:
        write("RUN", dict(checkpoint=stamp(), process=elapsed(origin, cpu), terminal_stage=where,
                          status=status, public_attempt=(OUT / "EYE_ATTEMPT.json").exists()))


if __name__ == "__main__":
    if len(sys.argv) > 1:
        raise SystemExit("Run once from the repository root without arguments.")
    main()
