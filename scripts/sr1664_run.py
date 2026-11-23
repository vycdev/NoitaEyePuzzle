"""Freeze and run the suffix repair on opened synthetic practice packets."""

from contextlib import contextmanager
from hashlib import file_digest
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
from sr1652_panel import crop, reading_hash, summary
from sr1664_pool import LIBRARY, POOL_SECONDS, ROW_CAP, WORK
from sr1664_toys import validate

OUT = ROOT / "results/suffixrepair770_1664_20261123"
TRIAL = ROOT / "results/singleton770_1652_20261123"
FALLBACK = ROOT / "results/fallback770_1660_20261123"
PREVIOUS = ROOT / "results/tworow770_1663_20261123"
PROTOCOL = OUT / "PROTOCOL.json"
EN = "trial-en0"
SHUFFLE = EN + "-shuffle"
PANELS = (EN, SHUFFLE, "trial-fi0", "trial-en1", "trial-fi1",
          "trial-fi0-shuffle", "trial-en1-shuffle", "trial-fi1-shuffle")
NULLS = ("null0", "null1")
START = read(OUT / "START.json")
STOP = START["start_awake"] + START["hard_awake_seconds"]
RESERVE = 180
MIN_CORRECT = 1026
ENV = os.environ | {name: "1" for name in (
    "PYTHONDONTWRITEBYTECODE", "OPENBLAS_NUM_THREADS", "OMP_NUM_THREADS", "MKL_NUM_THREADS",
    "VECLIB_MAXIMUM_THREADS", "NUMEXPR_NUM_THREADS", "BLIS_NUM_THREADS", "MallocSpaceEfficient")}
ENV.update({name: str(WORK / "tmp") for name in ("TMPDIR", "TMP", "TEMP")})
ENV.update(XDG_CACHE_HOME=str(WORK / "cache"), PYTHONPYCACHEPREFIX=str(WORK / "cache/pyc"))
os.environ.update(ENV)


def pin(path):
    with path.open("rb") as stream:
        return dict(path=str(path.relative_to(ROOT)), bytes=path.stat().st_size,
                    sha256=file_digest(stream, "sha256").hexdigest())


def checked(spec):
    path = ROOT / spec["path"]
    assert pin(path) == spec, spec["path"]
    return path


def load(spec):
    return read(checked(spec))


def append(name, record):
    with (OUT / name).open("a") as stream:
        stream.write(json.dumps(record) + "\n")


def cpu_children():
    usage = getrusage(RUSAGE_CHILDREN)
    return usage.ru_utime + usage.ru_stime


def checkpoint(number, status, **details):
    record = dict(stage=number, status=status, utc=utc(), awake_seconds=awake()-START["start_awake"],
                  remaining_awake_seconds=STOP-awake(), **details)
    append("STAGES.jsonl", record)
    print(json.dumps(record), flush=True)


@contextmanager
def stage(number):
    assert STOP-awake() > RESERVE, f"Closeout reserve reached before Stage {number}"
    assert disk_usage(WORK).free >= 6 * GIB, f"Below disk floor before Stage {number}"
    start, cpu, children = awake(), process_time(), cpu_children()
    checkpoint(number, "START")
    outcome = {}
    try:
        yield outcome
    except BaseException as error:
        checkpoint(number, "ERROR", error=str(error), stage_awake_seconds=awake()-start,
                   cpu_seconds=process_time()-cpu+cpu_children()-children)
        raise
    else:
        status = outcome.pop("status", "PASS")
        checkpoint(number, status, stage_awake_seconds=awake()-start,
                   cpu_seconds=process_time()-cpu+cpu_children()-children, **outcome)


@contextmanager
def answer_guard():
    allowed = None

    def hook(event, args):
        if event == "open" and isinstance(args[0], (str, bytes, Path)):
            path = Path(os.fsdecode(args[0])).absolute()
            if path.name.endswith(".answer.json") and path != allowed:
                raise PermissionError(f"Practice answer access attempted: {path.name}")

    def permit(path):
        nonlocal allowed
        allowed = path

    sys.addaudithook(hook)
    try:
        yield permit
    finally:
        permit(None)


def committed(path):
    assert subprocess.check_output(["git", "show", f"HEAD:{path.relative_to(ROOT)}"], cwd=ROOT) == path.read_bytes()


def manifests():
    inputs = load(read(TRIAL / "INPUT_SEAL.json")["inputs"])
    archived = load(read(TRIAL / "DECISION_SEAL.json")["decisions"])["outcomes"]
    return inputs, archived


def preflight():
    with stage(0) as state, answer_guard():
        path = TRIAL / "FREEZE.json"
        committed(path)
        assert path.read_bytes() == (ROOT / "generated/singleton770_1652/FREEZE.json").read_bytes()
        freeze = read(path)
        direct = freeze["files"] + freeze["models"] + freeze["native"]
        for spec in direct:
            checked(spec)
        seal = read(TRIAL / "INPUT_SEAL.json")
        assert checked(seal["freeze"]) == path
        sources = load(seal["sources"])["sources"]
        for label, spec in sources.items():
            checked(spec["raw"])
            assert all(spec["raw"][k] == freeze["trial"]["public_source_hashes"][label]["raw"][k]
                       for k in ("bytes", "sha256"))
        prefix = prefix_freeze()
        assert prefix == freeze["prefix"]
        query = load(load(seal["inputs"])[EN]["packet"])
        key_pin = read(FALLBACK / f"PREFIX_A-{EN}.json")["prefix_key"]
        verified = independent_positions(crop(query), load(key_pin))
        assert verified == dict(messages=9, letters=770, readable_boundaries=0)
        state.update(direct_pins=len(direct), source_pins=len(sources),
                     prefix_script_pins=prefix["code_pins_verified"], crop_letters=770, crop_messages=9)
        receipt = OUT / "STAGE0.json"
        if receipt.exists():
            saved = read(receipt)
            assert saved["status"] == "PASS" and saved["prefix_key"] == key_pin
            assert all(saved[k] == value for k, value in state.items())
        else:
            write(receipt, dict(status="PASS", utc=utc(), prefix_key=key_pin, **state))


def panel_inputs(label):
    inputs, archived = manifests()
    if label in (EN, SHUFFLE):
        ref = read(FALLBACK / f"POOLS_{label}.json")
        source = read(FALLBACK / f"PREFIX_A-{label}.json")["prefix_key"]
        old_pools, shuffles = ref["pools"], ref["matched_shuffles"]
    else:
        ref = archived[label]
        source = ref["prefix"]["key"]
        old_pools, shuffles = ref["pools"], ref["shuffles"]
    query, stock = load(inputs[label]["packet"]), load(source)
    assert independent_positions(crop(query), stock)["letters"] == 770
    key = {name: stock[name] for name in ("q", "T")}
    targets = {"query": query}
    for role in NULLS:
        metadata = shuffles[role]
        target, actual = shuffle_body(query, ref["weak_body"]-1, metadata["seed"])
        assert json.loads(json.dumps(actual)) == metadata
        targets[role] = target
    for role, target in targets.items():
        previous = load(old_pools[role]["request"])
        assert target == previous["packet"] and previous["key"] == key
        assert old_pools[role]["status"] == "COMPLETE"
    return targets, key, old_pools


def freeze_protocol():
    assert read(OUT / "STAGE0.json")["status"] == "PASS"
    with stage(1) as state, answer_guard():
        assert not PROTOCOL.exists()
        command = ["xcrun", "clang++", "-std=c++17", "-O3", "-Wall", "-Wextra", "-Werror",
                   "-dynamiclib", "scripts/sr1664_search.cpp", "-o", str(LIBRARY.relative_to(ROOT))]
        subprocess.run(command, check=True, env=ENV, cwd=ROOT, timeout=60)
        validate(OUT / "TOYS.json")
        freeze = read(TRIAL / "FREEZE.json")
        files = [ROOT / "scripts" / f"sr1664_{name}" for name in ("run.py", "pool.py", "search.cpp", "toys.py")]
        files += [ROOT / "scripts" / name for name in (
            "ps1648_selector.py", "sr1652_rule.py", "sr1652_develop.py", "sr1652_pool.py", "tr1663_pool.py",
            "tr1663_toys.py")]
        files += [LIBRARY, OUT / "START.json", OUT / "TOYS.json", OUT / "STAGE0.json", PREVIOUS / "TOYS.json",
                  TRIAL / "FREEZE.json", TRIAL / "INPUT_SEAL.json", TRIAL / "DECISION_SEAL.json"]
        files += [WORK.parent / "tworow770_1663" / "tmp" / f"toy-{i}.bin" for i in range(6)]
        files += [FALLBACK / f"POOLS_{label}.json" for label in (EN, SHUFFLE)]
        files += [FALLBACK / f"PREFIX_A-{label}.json" for label in (EN, SHUFFLE)]
        protocol = dict(
            utc=utc(), status="FROZEN_BEFORE_EN0", files=[pin(p) for p in files],
            build=command, model=freeze["law"], workers=1,
            formulation=dict(
                max_changed_rows=2, reset_and_readers_fixed=True,
                candidate_rows="All width-four permutations. When a crop trajectory fails with only one changed row, its other repair must occur among the trajectory's labels. Intersect those masks as a necessary filter.",
                search="Follow each suffix ciphertext glyph from its last observed reader or the reset. Look up only relevant transitions, split open-row candidate sets on their required destinations, and open a new row only on its first lookup that differs from stock.",
                order="Suffixes interleaved by depth, with bodies ordered by the first unreadable stock suffix glyph, then length and index. Try the unopened stock entry first, then destinations in ascending site order.",
                certificates="Deduplicate full readings. Try the first completion from the remaining row domains and independently replay all nine bodies; if this fails, find a witness by enforcing the crop trajectories. Keep one verified key per reading, retaining stock for unopened rows."),
            caps=dict(readings=ROW_CAP, per_pool_awake_seconds=POOL_SECONDS, hard_awake_seconds=10800,
                      closeout_reserve_seconds=RESERVE,
                      overflow="The cap-plus-one distinct verified reading certifies overflow and forces abstention. Partial pools never reach selection and do not provide references.",
                      deadline="Budget includes search and scoring. A timeout fails the current gate."),
            selection=dict(
                stock=freeze["stock"], absolute=freeze["absolute"],
                feed="Only full distinct readings in each completed pool enter the unchanged 1648 profiles and the 1652 singleton rule, with all nine hidden suffixes reopened. Use the two matched pools for the query and the other matched pool for each null. Incomplete or overflowing references are omitted by the unchanged selector.",
                preserved_one_row_picks=True),
            pilot=dict(label=EN, phases=["query", "null0", "null1 only when query has a complete nonempty pool and null0 fits"],
                       required_correct=MIN_CORRECT, total_letters=1027, replay_bodies=9,
                       null_projection="A finished or overflowing null0 under 900 seconds qualifies for the per-null cost check. Report its cost and the three-pool extrapolation.",
                       grade="Seal picks and counts before reading the previously opened practice answer, then grade only EN0. Every residual must be covered by the independently replayed legal witness."),
            controls=dict(
                panels=PANELS, matched_nulls=16, full_shuffle_query=SHUFFLE,
                pass_rule="Reuse both pilot nulls. Evaluate EN0's full shuffle and its two nulls, followed by the other 12 archived 1652 trial nulls with no one-row pick. Verify that FI0, EN1 and FI1 keep their one-row picks. Each control must finish or certify overflow with no pick. Stop on the first failed panel."),
        )
        write(PROTOCOL, protocol)
        state["literal_cases"] = len(read(OUT / "TOYS.json")["cases"])


def verified_protocol():
    committed(PROTOCOL)
    frozen = read(PROTOCOL)
    for spec in frozen["files"]:
        checked(spec)
    return frozen


def worker(label, role, packet, key):
    free = disk_usage(WORK).free
    assert free >= 6 * GIB, f"Below disk floor before {label}/{role}"
    stem = WORK / "tmp" / f"{label}-{role}"
    request, output, log = (stem.with_suffix(ext) for ext in (".request.json", ".pool.json", ".log"))
    assert not request.exists() and not output.exists()
    write(request, dict(packet=packet, key=key, language=label[6:8]))
    start, cpu = awake(), cpu_children()
    assert start+POOL_SECONDS < STOP-RESERVE, f"Full frozen budget unavailable for {label}/{role}"
    command = [sys.executable, "-B", ROOT / "scripts/sr1664_pool.py", request, output, start+POOL_SECONDS-2]
    with log.open("xb") as log_stream:
        try:
            child = subprocess.run(list(map(str, command)), cwd=ROOT, env=ENV, timeout=POOL_SECONDS,
                                   stdout=log_stream, stderr=subprocess.STDOUT)
            code = child.returncode
        except subprocess.TimeoutExpired:
            code = None
    run = dict(label=label, role=role, exit=code, reaped=True, awake_seconds=awake()-start,
               cpu_seconds=cpu_children()-cpu, free_disk_bytes=free)
    append("WORKERS.jsonl", run)
    assert code in (None, 0), f"Worker error for {label}/{role}. See {log}"
    result = read(output) if output.exists() else {"status": "TIME_CAP"}
    if code is None:
        result["status"] = "TIME_CAP"
    result.update(run=run, request=pin(request))
    stream = output.with_suffix(".bin")
    if stream.exists():
        result["stream"] = pin(stream)
    print(json.dumps(dict(label=label, role=role, status=result["status"],
                          readings=result.get("sweep", {}).get("distinct_texts"), **{
                              k: run[k] for k in ("awake_seconds", "cpu_seconds")})), flush=True)
    return result


def decisions(label, results, targets, cutoff, key):
    available = {role: results.get(role, {"status": "NOT_RUN"}) for role in ("query", *NULLS)}
    rows = {}
    for role, (pick, reason, branch, refs) in select_panel(available, NULLS, cutoff).items():
        if role not in results:
            continue
        selected = changes = None
        if pick is not None:
            assert legal_witness(targets[role], pick) == replay(targets[role], pick, "W4") == 9
            changes = [i for i, (old, new) in enumerate(zip(key["T"], pick["T"], strict=True)) if old != new]
            assert len(changes) <= 2
            path = WORK / "tmp" / f"{label}-{role}.selection.json"
            write(path, pick)
            selected = pin(path)
        rows[role] = summary(results[role]) | dict(decision=dict(
            selected=selected, reading_sha256=reading_hash(pick) if pick else None,
            reason=reason, branch=branch, references=refs, changed_rows_zero_based=changes))
    return rows


def completed(result):
    return result["status"] in ("COMPLETE", "OVERFLOW")


def pilot():
    frozen = verified_protocol()
    with stage(2) as state, answer_guard() as permit:
        seal = OUT / "PILOT_SEAL.json"
        assert not seal.exists()
        targets, key, _ = panel_inputs(EN)
        results = {}
        for role in ("query", "null0"):
            results[role] = worker(EN, role, targets[role], key)
        cost = results["null0"]
        projected = 3*cost["run"]["awake_seconds"]
        within_budget = completed(cost) and cost["run"]["awake_seconds"] <= POOL_SECONDS
        query = results["query"]
        if within_budget and query["status"] == "COMPLETE" and query["sweep"]["distinct_texts"]:
            results["null1"] = worker(EN, "null1", targets["null1"], key)
        rows = decisions(EN, results, targets, frozen["selection"]["absolute"]["min_mean_log2_bits"], key)
        selected = rows["query"]["decision"]["selected"]
        write(seal, dict(utc=utc(), protocol=pin(PROTOCOL), answer_reads_before_seal=0, pools=rows,
                         projected_three_pool_awake_seconds=projected))
        result = None
        if selected is not None:
            inputs, _ = manifests()
            answer_pin = inputs[EN]["answer"]
            permit(ROOT / answer_pin["path"])
            answer = load(answer_pin)
            permit(None)
            assert legal_witness(targets["query"], answer) == replay(targets["query"], answer, "W4") == 9
            result = grade(targets["query"], answer, load(selected))
        passed = bool(within_budget and "null1" in results and completed(results["null1"])
                      and result and result["correct"] >= MIN_CORRECT and result["exact_messages"] == 9)
        status = "PASS" if passed else "FAIL"
        write(OUT / "STAGE2.json", dict(status=status, seal=pin(seal), null_within_budget=within_budget,
                                        grade=result, missing_roles=sorted({"query", *NULLS}-results.keys())))
        state.update(status=status, selected=bool(selected), grade=result["correct"] if result else None,
                     cost_pilot_seconds=cost["run"]["awake_seconds"])


def controls():
    frozen = verified_protocol()
    pilot_result = read(OUT / "STAGE2.json")
    assert pilot_result["status"] == "PASS"
    cutoff = frozen["selection"]["absolute"]["min_mean_log2_bits"]
    reports = {}
    with stage(3) as state, answer_guard():
        for label in PANELS:
            if label == EN:
                rows = load(pilot_result["seal"])["pools"]
                old_pick = None
            else:
                targets, key, old = panel_inputs(label)
                old_pick = old["query"]["decision"].get("reading_sha256")
                if old_pick:
                    selected = load(old["query"]["decision"]["selected"])
                    assert legal_witness(targets["query"], selected) == 9 and reading_hash(selected) == old_pick
                pools = {}
                roles = ("query", *NULLS) if label == SHUFFLE else NULLS
                for role in roles:
                    assert old[role]["decision"].get("selected") is None
                    pools[role] = worker(label, role, targets[role], key)
                    if not completed(pools[role]):
                        break
                rows = decisions(label, pools, targets, cutoff, key)
            roles = ("query", *NULLS) if label == SHUFFLE else NULLS
            finished = all(role in rows and completed(rows[role]) for role in roles)
            silent = all(row["decision"]["selected"] is None for role, row in rows.items()
                         if role in roles)
            expected = not label.endswith("-shuffle") and label != EN
            preserved = bool(old_pick) == expected
            archive = OUT / f"CONTROL_{label}.json"
            write(archive, dict(pools=rows, complete=finished, silent=silent,
                                retained_one_row_pick=old_pick, existing_pick_unchanged=preserved,
                                missing_roles=sorted(set(roles)-rows.keys())))
            reports[label] = pin(archive)
            if not (finished and silent and preserved):
                break
        passed = len(reports) == len(PANELS) and finished and silent and preserved
        status = "PASS" if passed else "FAIL"
        write(OUT / "STAGE3.json", dict(status=status, controls=reports,
                                        unrun=[label for label in PANELS if label not in reports]))
        state.update(status=status, panels=len(reports))


def fallback():
    verified_protocol()
    assert read(OUT / "STAGE3.json")["status"] == "PASS"
    with stage(4) as state, answer_guard():
        paths = [FALLBACK / f"PREFIX_A-{label}.json" for label in (EN, SHUFFLE)]
        paths += [TRIAL / f"PREFIX_{label}.json" for label in PANELS[2:]]
        boxes = [read(path) for path in paths]
        times = [box.get("first_verified_prefix_seconds", box.get("first_verified_awake_seconds"))
                 for box in boxes]
        prefix_cap = 60 * ceil(1.25 * max(times) / 60)
        freeze = read(TRIAL / "FREEZE.json")
        one_row_cap = freeze["trial"]["budgets"]["pool"]
        worst = 8*prefix_cap + 24*(one_row_cap+POOL_SECONDS) + RESERVE
        write(OUT / "FALLBACK_FREEZE.json", dict(
            utc=utc(), protocol=pin(PROTOCOL), controls=pin(OUT / "STAGE3.json"), workers=1,
            prefix=dict(algorithm=freeze["prefix"]["solver"], boundary_glyphs=False,
                        measurement_pins=[pin(p) for p in paths], verified_seconds=times,
                        margin="25 percent rounded up to a minute", cap_awake_seconds=prefix_cap),
            one_row=dict(cap_awake_seconds=one_row_cap, law=freeze["row_pool"]),
            suffix=dict(max_changed_rows=2, cap_awake_seconds=POOL_SECONDS, reading_cap=ROW_CAP,
                        dispatch="Run the one-row panel and preserve its picks. Search every silent role and use its matched suffix pools as references. A control pick from either arm fails."),
            selection=dict(stock=freeze["stock"], absolute=freeze["absolute"], rules_from=pin(TRIAL / "FREEZE.json")),
            panel=dict(plants=4, full_shuffles=4, matched_nulls=16, required_plants=3,
                       correct_per_plant=freeze["trial"]["required_correct"], full_body_replays=9,
                       control_picks_allowed=0, all_controls_must_finish=True,
                       worst_awake_seconds_one_worker=worst,
                       formula="8 prefix caps + 24 one-row caps + 24 suffix caps + 180 closeout seconds",
                       reveal="Generate fresh packets in a later run. Seal all outcomes before opening any answer.")))
        state["projected_awake_seconds"] = worst


if __name__ == "__main__":
    action = {"preflight": preflight, "protocol": freeze_protocol, "pilot": pilot,
              "controls": controls, "fallback": fallback}
    action[sys.argv[1]]()
