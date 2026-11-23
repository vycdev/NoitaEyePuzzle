"""Bounded synthetic practice run for the shared suffix score graph."""

from contextlib import contextmanager
import json
from math import ceil
import os
from pathlib import Path
from resource import RUSAGE_CHILDREN, getrusage
from shutil import disk_usage
import subprocess
import sys
from time import process_time

from fm1577_common import GIB, ROOT, awake, read, replay, utc, write
from br1619_prefix import independent_positions
from ore1638_checks import legal_witness
from s770_1650_panel import grade, prefix_freeze, shuffle_body
from sr1652_develop import select_panel
from sr1652_panel import crop, reading_hash
from sr1652_rule import select
from sr1652_runtime import RULE
from sr1664_run import (
    EN, SHUFFLE, NULLS, PANELS, TRIAL, FALLBACK, answer_guard, checked, committed, load, panel_inputs, pin,
)

OUT = ROOT / "results/suffixscore770_1666_20261123"
WORK = ROOT / "generated/suffixscore770_1666"
PREVIOUS = ROOT / "results/suffixrepair770_1664_20261123"
MODELS = ROOT / "results/poolselect_1648_20261123"
PROTOCOL = OUT / "PROTOCOL.json"
CAP = 900
REQUIRED = 1007
RESERVE = 180
ENV = os.environ | {name: "1" for name in (
    "PYTHONDONTWRITEBYTECODE", "OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS",
    "MKL_NUM_THREADS", "VECLIB_MAXIMUM_THREADS", "NUMEXPR_NUM_THREADS", "BLIS_NUM_THREADS")}
ENV.update({name: str(WORK / "tmp") for name in ("TMPDIR", "TMP", "TEMP")})
ENV.update(XDG_CACHE_HOME=str(WORK / "cache"), PYTHONPYCACHEPREFIX=str(WORK / "cache/pyc"))
os.environ.update(ENV)
START = read(OUT / "START.json")
STOP = START["start_awake"] + START["hard_awake_seconds"]


def append(name, row):
    with (OUT / name).open("a") as file:
        file.write(json.dumps(row) + "\n")


def cpu():
    children = getrusage(RUSAGE_CHILDREN)
    return process_time() + children.ru_utime + children.ru_stime


def checkpoint(stage, status, **details):
    row = dict(stage=stage, status=status, utc=utc(), awake_seconds=awake()-START["start_awake"],
               remaining_awake_seconds=STOP-awake(), **details)
    append("STAGES.jsonl", row)
    print(json.dumps(row), flush=True)


def budget():
    assert awake() < STOP-RESERVE, "Reached hard-limit closeout reserve"
    free = disk_usage(WORK).free
    assert free >= 6*GIB, "Available disk below 6 GiB"
    return free


@contextmanager
def stage(number):
    free = budget()
    start, initial_cpu = awake(), cpu()
    checkpoint(number, "START", free_disk_bytes=free)
    details = {}
    try:
        yield details
    except BaseException as error:
        checkpoint(number, "ERROR", error=str(error), stage_awake_seconds=awake()-start,
                   cpu_seconds=cpu()-initial_cpu)
        raise
    else:
        checkpoint(number, details.pop("status", "PASS"), stage_awake_seconds=awake()-start,
                   cpu_seconds=cpu()-initial_cpu, **details)


def manifests():
    inputs = load(read(TRIAL / "INPUT_SEAL.json")["inputs"])
    archives = load(read(TRIAL / "DECISION_SEAL.json")["decisions"])["outcomes"]
    return inputs, archives


def preflight():
    with stage(0) as state, answer_guard():
        path = TRIAL / "FREEZE.json"
        committed(path)
        assert path.read_bytes() == (ROOT / "generated/singleton770_1652/FREEZE.json").read_bytes()
        freeze = read(path)
        direct = freeze["files"] + freeze["models"] + freeze["native"]
        for spec in direct:
            checked(spec)
        model_freeze = read(MODELS / "FREEZE.json")
        model_pins = model_freeze["models"]
        assert model_freeze["rule"] == freeze["stock"]["rule"]
        assert sorted(model_pins, key=lambda p: p["path"]) == sorted(freeze["models"], key=lambda p: p["path"])
        old_protocol = PREVIOUS / "PROTOCOL.json"
        committed(old_protocol)
        old_pins = read(old_protocol)["files"]
        sources = [p for p in old_pins if p["path"].startswith("scripts/sr1664_")]
        assert len(sources) == 4
        for spec in sources:
            checked(spec)
        selector = next(p for p in old_pins if p["path"] == "scripts/ps1648_selector.py")
        checked(selector)
        assert prefix_freeze() == freeze["prefix"]
        seal = read(TRIAL / "INPUT_SEAL.json")
        assert checked(seal["freeze"]) == path
        public_sources = load(seal["sources"])["sources"]
        for label, spec in public_sources.items():
            checked(spec["raw"])
            assert all(spec["raw"][k] == freeze["trial"]["public_source_hashes"][label]["raw"][k]
                       for k in ("bytes", "sha256"))
        query = load(load(seal["inputs"])[EN]["packet"])
        key = read(FALLBACK / f"PREFIX_A-{EN}.json")["prefix_key"]
        checked(next(p for p in old_pins if p["path"] == f"results/{FALLBACK.name}/PREFIX_A-{EN}.json"))
        assert independent_positions(crop(query), load(key)) == dict(
            messages=9, letters=770, readable_boundaries=0)
        state.update(direct_pins=len(direct), source_pins=len(public_sources),
                     prefix_script_pins=freeze["prefix"]["code_pins_verified"],
                     model_pins=len(model_pins), sr1664_source_pins=len(sources), reencrypted_letters=770)
        write(OUT / "STAGE0.json", dict(status="PASS", utc=utc(), prefix_key=key,
                                        freeze=pin(path), source_protocol=pin(old_protocol), **state))


def exactness():
    from ss1666_toys import run
    with stage(1) as state, answer_guard():
        run(OUT / "EXACTNESS.json", read(TRIAL / "FREEZE.json")["absolute"]["min_mean_log2_bits"])
        state.update(cases=12, compact_weighted_runs=True)


def freeze_protocol():
    assert read(OUT / "STAGE0.json")["status"] == read(OUT / "EXACTNESS.json")["status"] == "PASS"
    assert not PROTOCOL.exists()
    budget()
    freeze = read(TRIAL / "FREEZE.json")
    assert REQUIRED == freeze["trial"]["required_correct"]
    files = [ROOT / "scripts" / ("ss1666_" + name) for name in (
        "run.py", "pool.py", "toys.py", "search.cpp", "graph.h", "score.h")]
    files += [ROOT / "scripts" / name for name in ("ps1648_selector.py", "sr1652_rule.py", "sr1664_run.py")]
    files += [OUT / name for name in ("START.json", "STAGE0.json", "EXACTNESS.json")]
    files += [TRIAL / name for name in ("FREEZE.json", "INPUT_SEAL.json", "DECISION_SEAL.json")]
    files += [PREVIOUS / "PROTOCOL.json", WORK / "tmp/graph.dylib", MODELS / "FREEZE.json"]
    write(PROTOCOL, dict(
        status="FROZEN_BEFORE_EN0", utc=utc(), workers=1, pins=[pin(p) for p in files],
        build=["xcrun", "clang++", "-std=c++17", "-O3", "-ffp-contract=off", "-Wall", "-Wextra",
               "-Werror", "-dynamiclib", "scripts/ss1666_search.cpp", "-o",
               "generated/suffixscore770_1666/tmp/graph.dylib"],
        legal_pool="At most two width-four row replacements, fixed readers and reset, exact crop and all nine complete bodies.",
        graph="Project rows against the crop, enforce every crop path, then branch only on queried transitions. Traverse hidden letters in body order. Union equal-labelled edges recursively and intern identical continuation languages. Cache row-domain continuations at resets. Path count measures distinct readings.",
        scores="Compute the pool-wide varying columns, then the order-five affected positions as in 1648. Expand by the four-letter history, resetting at each body; pack unary segments. Apply the frozen table in binary64 body/position order. Conservative rounding envelopes prune top two and exact <= counts. Bisect ordered binary64 values for the adjacent 95th-percentile ranks, then apply NumPy linear interpolation. Retain the lexically first witness at each score, and both first witnesses for a top tie. Rebuild and independently replay those keys. Median and absolute-pool maximum are omitted because neither selector reads them.",
        selection=dict(stock=freeze["stock"], absolute=freeze["absolute"],
                       refs="Both completed matched nulls for each final query. The other matched null for each null. In the pilot use the first available null for the query and no null reference for the first null, then run the same rules on the completed EN0 panel in Stage 3.",
                       one_row="Reapply 1648 and 1652 to the retained one-row evidence, verify and preserve its three picks, and run the graph only on roles where that arm abstains."),
        caps=dict(readings=None, per_pool_awake_seconds=CAP, hard_awake_seconds=START["hard_awake_seconds"],
                  closeout_reserve_awake_seconds=RESERVE, floor_free_disk_bytes=6*GIB,
                  toy_graph_seconds=180, toy_literal_search_seconds=180, toy_literal_stream_reading_cap=500000),
        pilot_gate="Both complete within cap and first null silent. Seal the outcome before reading the EN0 answer. Independently verify any residual by replay of both legal keys.",
        panel_gate="Stage 3 only after the pilot gate. All remaining controls must complete and stay silent. Freeze the fallback only after all controls and one-row rechecks pass.",
        later_sealed_panel=dict(plants=4, full_shuffles=4, matched_nulls=16, qualified_plants=3,
                                min_letters=REQUIRED, total_letters=1027, exact_messages=9,
                                all_residuals_ciphertext_equivalent=True, all_controls_finish=True,
                                control_picks_allowed=0, seal_before_reveal=True),
        input_scope="Synthetic practice only. Step 1652 trial packets and their step 1660 keys for EN0 and its shuffle; exact step 1652 matched controls; step 1664 toy recipes. Only the previously opened EN0 practice answer is permitted after a pilot decision seal."
    ))
    checkpoint("freeze", "READY_TO_COMMIT", protocol=pin(PROTOCOL))


def frozen():
    committed(PROTOCOL)
    result = read(PROTOCOL)
    for spec in result["pins"]:
        checked(spec)
    return result


def worker(label, role, packet, key):
    free = budget()
    stem = WORK / "tmp" / f"{label}-{role}"
    request = stem.with_suffix(".request.json")
    output = stem.with_suffix(".pool.json")
    log = stem.with_suffix(".log")
    assert not request.exists() and not output.exists()
    start, initial = awake(), cpu()
    assert start + CAP < STOP-RESERVE, f"Full pool cap unavailable for {label}/{role}"
    write(request, dict(packet=packet, key=key, language=label[6:8]))
    command = [sys.executable, "-B", ROOT / "scripts/ss1666_pool.py", request, output, start+CAP-2]
    with log.open("xb") as stream:
        try:
            child = subprocess.run(list(map(str, command)), cwd=ROOT, env=ENV, timeout=CAP-(awake()-start),
                                   stdout=stream, stderr=subprocess.STDOUT)
            exit_code = child.returncode
        except subprocess.TimeoutExpired:
            exit_code = None
    elapsed = awake()-start
    report = dict(label=label, role=role, exit=exit_code, reaped=True,
                  awake_seconds=elapsed, cpu_seconds=cpu()-initial, free_disk_bytes=free)
    result = read(output) if output.exists() else {}
    if exit_code or exit_code is None or elapsed > CAP or not result:
        result["status"] = "TIME_CAP" if exit_code is None or elapsed > CAP else "WORKER_ERROR"
        progress = output.with_suffix(".progress.json")
        if progress.exists():
            result["graph"] = read(progress)
        report["log"] = pin(log)
    result.update(worker=report, request=pin(request))
    append("WORKERS.jsonl", report | dict(status=result["status"], graph=result.get("graph")))
    print(json.dumps(dict(label=label, role=role, status=result["status"], seconds=elapsed,
                          graph=result.get("graph"))), flush=True)
    return result


def decisions(label, results, targets, stock_key, cutoff, seal):
    available = {role: results.get(role, {"status": "NOT_RUN"}) for role in ("query", *NULLS)}
    choices = select_panel(available, NULLS, cutoff)
    rows = {}
    for role, result in results.items():
        pick, reason, branch, refs = choices[role]
        chosen, changed = None, None
        if pick is not None:
            assert legal_witness(targets[role], pick) == replay(targets[role], pick, "W4") == 9
            changed = [i for i, (a, b) in enumerate(zip(pick["T"], stock_key["T"], strict=True)) if a != b]
            assert len(changed) <= 2
            path = WORK / "tmp" / f"{seal}-{label}-{role}.selection.json"
            write(path, pick)
            chosen = pin(path)
        row = {k: v for k, v in result.items() if k not in ("top", "absolute", "profiles")}
        if result["status"] == "COMPLETE":
            row.update(stock=result["profiles"]["5"]["evidence"],
                       top=[dict(score=score, sha256=reading_hash(witness),
                                 reencrypted_bodies=9) for score, witness in
                            zip(result["top_scores"], result["top"], strict=True)])
            eligible = result["absolute"]["eligible"]
            row["absolute_candidate"] = {k: v for k, v in eligible.items() if k != "certificate"} if eligible else None
        rows[role] = row | dict(decision=dict(selected=chosen, sha256=reading_hash(pick) if pick else None,
                                             reason=reason, branch=branch, references=refs,
                                             changed_rows=changed))
    return rows


def grade_en0(query, decision, permit):
    inputs, _ = manifests()
    answer_pin = inputs[EN]["answer"]
    permit(ROOT / answer_pin["path"])
    try:
        answer = load(answer_pin)
    finally:
        permit(None)
    assert legal_witness(query, answer) == replay(query, answer, "W4") == 9
    result = grade(query, answer, load(decision) if decision else None)
    result["ciphertext_equivalent_residuals"] = result["exact_messages"] == 9 if decision else None
    return result


def project_timeout(progress):
    # Construction has no known final node count until the root union completes.
    # Extrapolate the observed work rate in a graph-sized increment.
    elapsed = progress.get("search_awake", 0.0)
    nodes = progress.get("allocated_nodes", 0)
    phase = progress.get("phase", "before progress")
    result = dict(phase=phase, observed_graph_nodes=nodes,
                  projected_completion_lower_bound_awake_seconds=CAP)
    if nodes and elapsed:
        result.update(observed_seconds_per_million_allocated_nodes=elapsed*1e6/nodes,
                      extrapolated_seconds_at_twice_observed_work=2*elapsed,
                      assumption="Constant average throughput and twice the observed work. The final work count is unknown.")
    return result


def pilot():
    protocol = frozen()
    cutoff = protocol["selection"]["absolute"]["min_mean_log2_bits"]
    with stage(2) as state, answer_guard() as permit:
        assert not (OUT / "PILOT_SEAL.json").exists()
        targets, key, _ = panel_inputs(EN)
        results = {"query": worker(EN, "query", targets["query"], key)}
        if results["query"]["status"] == "COMPLETE":
            results["null0"] = worker(EN, "null0", targets["null0"], key)
        rows = decisions(EN, results, targets, key, cutoff, "pilot")
        passed = (set(rows) == {"query", "null0"} and all(row["status"] == "COMPLETE" for row in rows.values())
                  and rows["null0"]["decision"]["selected"] is None)
        seal = OUT / "PILOT_SEAL.json"
        write(seal, dict(utc=utc(), protocol=pin(PROTOCOL), answer_reads_before_seal=0, pools=rows,
                         scope="First matched null only. The complete EN0 selector panel belongs to Stage 3.",
                         extrapolation={role: project_timeout(row.get("graph", {})) for role, row in rows.items()
                                        if row["status"] == "TIME_CAP"}))
        if passed:
            result = grade_en0(targets["query"], rows["query"]["decision"]["selected"], permit)
        else:
            result = None
        status = "PASS" if passed else "FAIL"
        write(OUT / "STAGE2.json", dict(status=status, seal=pin(seal), grade=result, answer_opened=passed))
        state.update(status=status, reported_roles=list(rows), grade=result["correct"] if result else None)


def restore_pool(result, reference):
    # Stage 3 reuses the completed pilot worker output, checked against its sealed compact evidence.
    label, role = result["worker"]["label"], result["worker"]["role"]
    path = WORK / "tmp" / f"{label}-{role}.pool.json"
    data = read(path)
    assert data["status"] == result["status"] == "COMPLETE"
    assert data["profiles"]["5"]["evidence"] == result["stock"]
    assert [reading_hash(c) for c in data["top"]] == [c["sha256"] for c in result["top"]]
    return data | dict(worker=result["worker"], request=reference)


def one_row_recheck(pools, targets, cutoff):
    packed, recorded = {}, {}
    for role, row in pools.items():
        archived = row["decision"]
        certificate = load(archived["selected"]) if archived.get("selected") else None
        if certificate is not None:
            assert legal_witness(targets[role], certificate) == replay(targets[role], certificate, "W4") == 9
            assert reading_hash(certificate) == archived["reading_sha256"]
        placeholder = certificate or {"no_archived_pick": True}
        eligible = row["absolute"]["eligible"]
        packed[role] = dict(status=row["status"], profiles={"5": dict(
            evidence=row["stock"], best=placeholder if row["stock_top_sha256"] else None)},
            absolute=dict(eligible=dict(certificate=placeholder, **eligible) if eligible else None))
        recorded[role] = certificate
    rechecked = select_panel(packed, NULLS, cutoff)
    for role, (pick, reason, branch, _) in rechecked.items():
        archived = pools[role]["decision"]
        assert (reason, branch) == (archived["reason"], archived["branch"])
        assert pick == recorded[role], (role, "Archived one-row pick changed")
    return reading_hash(recorded["query"]) if recorded["query"] else None


def controls():
    protocol = frozen()
    cutoff = protocol["selection"]["absolute"]["min_mean_log2_bits"]
    pilot_result = read(OUT / "STAGE2.json")
    assert pilot_result["status"] == "PASS"
    pilot_rows = load(pilot_result["seal"])["pools"]
    reports = {}
    stopped = False
    with stage(3) as state, answer_guard() as permit:
        for label in PANELS:
            budget()
            targets, key, old = panel_inputs(label)
            retained = one_row_recheck(old, targets, cutoff)
            assert bool(retained) == (label in ("trial-fi0", "trial-en1", "trial-fi1"))
            roles = ["query", *NULLS] if label in (EN, SHUFFLE) else list(NULLS)
            results = {}
            if label == EN:
                results.update({role: restore_pool(row, row["request"]) for role, row in pilot_rows.items()})
            for role in roles:
                if role in results:
                    continue
                assert not old[role]["decision"].get("selected")
                if awake() + CAP >= STOP-RESERVE:
                    stopped = True
                    break
                results[role] = worker(label, role, targets[role], key)
                if results[role]["status"] != "COMPLETE":
                    stopped = True
                    break
            rows = decisions(label, results, targets, key, cutoff, "controls")
            finished = set(roles) == set(rows) and all(row["status"] == "COMPLETE" for row in rows.values())
            control_roles = [role for role in roles if label != EN or role != "query"]
            silent = sum(role in rows and rows[role]["status"] == "COMPLETE" and
                         rows[role]["decision"]["selected"] is None for role in control_roles)
            archive = OUT / f"CONTROL_{label}.json"
            write(archive, dict(utc=utc(), pools=rows, complete=finished, controls_silent=silent,
                                controls_expected=len(control_roles), retained_one_row_pick=retained))
            reports[label] = pin(archive)
            if label == EN and finished and silent == len(control_roles):
                selected = rows["query"]["decision"]["selected"]
                original = pilot_rows["query"]["decision"]["selected"]
                same = rows["query"]["decision"]["sha256"] == pilot_rows["query"]["decision"]["sha256"]
                grade_result = pilot_result["grade"] if same else grade_en0(targets["query"], selected, permit)
                write(OUT / "EN0_FINAL_GRADE.json", dict(seal=pin(archive), grade=grade_result,
                                                        selection_unchanged=bool(same),
                                                        had_provisional_pick=bool(original)))
            if not (finished and silent == len(control_roles)):
                stopped = True
                break
        status = "FAIL" if stopped else "PASS"
        unrun = [label for label in PANELS if label not in reports]
        write(OUT / "STAGE3.json", dict(status=status, reports=reports, unrun_panels=unrun,
                                        closeout_reserve_reached=awake()+CAP >= STOP-RESERVE))
        state.update(status=status, panels=len(reports), unrun_panels=unrun)


def freeze_fallback():
    protocol = frozen()
    controls = read(OUT / "STAGE3.json")
    assert controls["status"] == "PASS" and len(controls["reports"]) == 8
    with stage(4), answer_guard():
        trial = read(TRIAL / "FREEZE.json")
        paths = [FALLBACK / f"PREFIX_A-{label}.json" for label in (EN, SHUFFLE)]
        paths += [TRIAL / f"PREFIX_{label}.json" for label in PANELS[2:]]
        boxes = [read(p) for p in paths]
        times = [row.get("first_verified_prefix_seconds", row.get("first_verified_awake_seconds"))
                 for row in boxes]
        prefix_cap = 60 * ceil(1.25 * max(times) / 60)
        pool_cap = trial["trial"]["budgets"]["pool"]
        graph_seconds = [row["worker"]["awake_seconds"] for spec in controls["reports"].values()
                         for row in load(spec)["pools"].values()]
        timed_rows = [row for row in (json.loads(line) for line in (OUT / "WORKERS.jsonl").read_text().splitlines())
                      if row["status"] == "COMPLETE"]
        assert len(graph_seconds) == len(timed_rows) == 18
        maximum = 8*prefix_cap + 24*pool_cap + 24*CAP + RESERVE
        observed_graph_projection = 24*max(graph_seconds)
        write(OUT / "FALLBACK_FREEZE.json", dict(
            utc=utc(), protocol=pin(PROTOCOL), control_receipt=pin(OUT / "STAGE3.json"), workers=1,
            prefix=dict(solver=trial["prefix"]["solver"], boundary_glyphs=False, measured_seconds=times,
                        measurement_pins=[pin(p) for p in paths], soft_margin="125% of slowest rounded up to a minute",
                        cap_awake_seconds=prefix_cap),
            one_row=dict(cap_awake_seconds=pool_cap, law=trial["row_pool"]),
            two_row=dict(cap_awake_seconds=CAP, reading_cap=None,
                         dispatch="Preserve each one-row pick. Score the two-row graph on each silent role, with same-arm matched references. A control pick from either arm fails."),
            selection=protocol["selection"],
            panel=protocol["later_sealed_panel"] | dict(
                worst_awake_seconds_one_worker=maximum,
                observed_graph_seconds_max=max(graph_seconds),
                observed_based_graph_projection_seconds=observed_graph_projection,
                observed_based_whole_panel_seconds=sum(times)+24*pool_cap+observed_graph_projection+RESERVE,
                projection_basis="Eight measured prefix times plus 24 one-row caps, 24 times the slowest measured graph pool, and the closeout reserve. Frozen worst case instead uses every arm's cap.")
        ))


if __name__ == "__main__":
    actions = {"preflight": preflight, "exactness": exactness, "protocol": freeze_protocol,
               "pilot": pilot, "controls": controls, "fallback": freeze_fallback}
    actions[sys.argv[1]]()
