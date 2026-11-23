"""Freeze and run the opened-packet two-row practice benchmark sequentially."""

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
from s770_1650_panel import grade, shuffle_body
from sr1652_develop import select_panel
from sr1652_panel import crop, reading_hash, summary
from tr1663_pool import LIBRARY, POOL_SECONDS, ROW_CAP, WORK
from tr1663_toys import run as check_toys

OUT = ROOT / "results/tworow770_1663_20261123"
TRIAL = ROOT / "results/singleton770_1652_20261123"
FALLBACK = ROOT / "results/fallback770_1660_20261123"
PROTOCOL = OUT / "PROTOCOL.json"
EN = "trial-en0"
PANELS = [EN, EN + "-shuffle", "trial-fi0", "trial-fi0-shuffle", "trial-en1", "trial-en1-shuffle",
          "trial-fi1", "trial-fi1-shuffle"]
ROLES = ["null0", "null1"]
NULL_ONLY = {label for label in PANELS[2:] if label.endswith("-shuffle")}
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


def append(file, record):
    with (OUT / file).open("a") as stream:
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
        checkpoint(number, "ERROR", error=str(error), cpu_seconds=process_time()-cpu+cpu_children()-children)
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
                raise PermissionError(f"Practice search attempted answer access: {path.name}")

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


def case_manifests():
    seal = read(TRIAL / "INPUT_SEAL.json")
    return load(seal["inputs"]), load(read(TRIAL / "DECISION_SEAL.json")["decisions"])["outcomes"]


def panel_inputs(label):
    inputs, archived = case_manifests()
    packet_pin = inputs[label]["packet"]
    if label in PANELS[:2]:
        ref = read(FALLBACK / f"POOLS_{label}.json")
        prefix_pin = read(FALLBACK / f"PREFIX_A-{label}.json")["prefix_key"]
        old_pools = ref["pools"]
        shuffles = ref["matched_shuffles"]
    else:
        ref = archived[label]
        prefix_pin = ref["prefix"]["key"]
        old_pools = ref["pools"]
        shuffles = ref["shuffles"]
    query, raw_key = load(packet_pin), load(prefix_pin)
    assert independent_positions(crop(query), raw_key)["letters"] == 770
    key = {name: raw_key[name] for name in ("q", "T")}
    targets = {"query": query}
    old_pick = {role: rec["decision"].get("reading_sha256") for role, rec in old_pools.items()}
    assert all(old_pick[role] is None for role in ROLES)
    assert (old_pick["query"] is not None) == (label != EN and not label.endswith("-shuffle"))
    for role in ROLES:
        expected = shuffles[role]
        target, meta = shuffle_body(query, ref["weak_body"]-1, expected["seed"])
        assert json.loads(json.dumps(meta)) == expected
        targets[role] = target
    for role, target in targets.items():
        old_request = load(old_pools[role]["request"])
        assert target == old_request["packet"] and old_request["key"] == key
        assert old_pools[role]["status"] == "COMPLETE"
    return targets, key, old_pick


def freeze_protocol():
    assert read(OUT / "STAGE0.json")["status"] == "PASS"
    with stage(1) as state:
        assert not PROTOCOL.exists()
        compile_command = ["xcrun", "clang++", "-std=c++17", "-O3", "-Wall", "-Wextra", "-Werror",
                           "-dynamiclib", "scripts/tr1663_search.cpp", "-o", str(LIBRARY.relative_to(ROOT))]
        subprocess.run(compile_command, check=True, env=ENV, cwd=ROOT, timeout=60)
        check_toys(OUT / "TOYS.json")
        freeze = read(TRIAL / "FREEZE.json")
        pins = [ROOT / "scripts" / f"tr1663_{name}" for name in ("run.py", "pool.py", "search.cpp", "toys.py")]
        pins += [LIBRARY, OUT / "TOYS.json", OUT / "STAGE0.json", TRIAL / "FREEZE.json", TRIAL / "INPUT_SEAL.json",
                 TRIAL / "DECISION_SEAL.json", ROOT / "scripts/ps1648_selector.py", ROOT / "scripts/sr1652_rule.py"]
        write(PROTOCOL, dict(utc=utc(), status="FROZEN_BEFORE_EN0", files=[pin(p) for p in pins],
                             build=compile_command, model=freeze["law"], workers=1,
                             supplied="All nine supplied contiguous prefixes; all nine suffixes reopen",
                             free_rows="All 351 unordered pairs among the 27 reader rows, including rows absent from the crop but possibly used in the suffixes. Reset, readers and every other row fixed.",
                             pair_order="Ascending total pair usage in the stock prefix key's crop replay, then ascending lexicographic zero-based row IDs",
                             domain_order="Identity, then moved-site count, then support bitmask and lexicographic derangement. Enumerate smaller unary domain first, lower row ID on ties. Dependent candidates in catalogue order.",
                             exact_search="Keep all W4 permutations meeting unary crop equations. Isolate dependent entries when they occur once, then check every remaining crop equation. Decode all nine bodies, independently forward-replay each distinct reading and keep its first key.",
                             cap=dict(distinct_readings_per_packet=ROW_CAP, per_pool_awake_seconds=POOL_SECONDS,
                                      pipeline_capacity_seconds=3*POOL_SECONDS, hard_awake_seconds=10800,
                                      closeout_reserve_seconds=RESERVE,
                                      overflow="Abstain on the first new reading beyond the cap; no partial pool reaches the selector",
                                      timeout="Unresolved. Stop the relevant gate; a timeout is not a completed control."),
                             selection=dict(stock=freeze["stock"], absolute=freeze["absolute"],
                                            input="Only distinct full-text readings from complete two-row pools, scored on the unchanged 1648/1652 code with the packet's original crib and all nine reopened bodies",
                                            references="Use both matched two-row nulls for a query and the other null for each null, as in 1652. An overflow does not provide a reference."),
                             pilot=dict(packet=EN, cost_pilot="null0", order=["query", "null0", "null1"],
                                        required_letters=MIN_CORRECT, total_letters=1027, full_replays=9,
                                        answer_policy="Seal selection before accessing the already-opened EN0 answer for grade only. No other answers open."),
                             controls=dict(panels=PANELS, roles=ROLES, matched_nulls=16, full_shuffle_queries=[EN + "-shuffle"],
                                           null_only_panels=sorted(NULL_ONLY),
                                           order="EN0 pilot and its two nulls reused; then full EN0 shuffle panel; then FI0, EN1 and FI1, each followed by the nulls matched to its full shuffle",
                                           pass_rule="All matched nulls and the EN0 full shuffle silent and completed, including certified overflow abstentions. Both the direct two-row picks and one-row-first pipeline must match the three archived non-EN0 picks. Stop on the first failing panel.")))
        state["literal_cases"] = len(read(OUT / "TOYS.json")["cases"])


def verified_protocol():
    committed(PROTOCOL)
    frozen = read(PROTOCOL)
    for spec in frozen["files"]:
        checked(spec)
    return frozen


def worker(label, role, target, key):
    free = disk_usage(WORK).free
    assert free >= 6 * GIB, f"Below disk floor before {label}/{role}"
    stem = WORK / "tmp" / f"{label}-{role}"
    request, output, log = (stem.with_suffix(ext) for ext in (".request.json", ".pool.json", ".log"))
    assert not request.exists() and not output.exists()
    write(request, dict(packet=target, key=key, language=label[6:8]))
    t, cpu = awake(), cpu_children()
    assert t+POOL_SECONDS < STOP-RESERVE, f"Full frozen budget unavailable for {label}/{role}"
    command = [sys.executable, "-B", ROOT / "scripts/tr1663_pool.py", request, output, t+POOL_SECONDS-2]
    with log.open("xb") as log_stream:
        try:
            child = subprocess.run(list(map(str, command)), cwd=ROOT, env=ENV, timeout=POOL_SECONDS,
                                   stdout=log_stream, stderr=subprocess.STDOUT)
        except subprocess.TimeoutExpired:
            code = None
        else:
            code = child.returncode
    run = dict(label=label, role=role, reaped=True, exit=code, awake_seconds=awake()-t,
               cpu_seconds=cpu_children()-cpu, free_disk_bytes=free)
    append("WORKERS.jsonl", run)
    assert code in (None, 0), f"Worker error for {label}/{role}: {log}"
    raw = read(output) if output.exists() else {"status": "TIME_CAP"}
    if code is None:
        raw["status"] = "TIME_CAP"
    records = output.with_suffix(".pairs.json")
    if records.exists():
        raw["pair_records"] = pin(records)
        raw.setdefault("sweep", {k: v for k, v in read(records).items() if k != "pair_records"})
    stream = output.with_suffix(".bin")
    if stream.exists():
        raw["stream"] = pin(stream)
    raw.update(run=run, request=pin(request))
    return raw


def decision_rows(label, results, targets, cutoff, key):
    rows = {}
    available = {role: results.get(role, {"status": "NOT_RUN"}) for role in ("query", *ROLES)}
    for role, (pick, reason, branch, refs) in select_panel(available, ROLES, cutoff).items():
        if role not in results:
            continue
        selected = changes = None
        if pick is not None:
            assert legal_witness(targets[role], pick) == replay(targets[role], pick, "W4") == 9
            changes = [i for i, (before, after) in enumerate(zip(key["T"], pick["T"], strict=True)) if before != after]
            path = WORK / f"tmp/{label}-{role}.selection.json"
            write(path, pick)
            selected = pin(path)
        rows[role] = summary(results[role]) | dict(decision=dict(
            selected=selected, reading_sha256=reading_hash(pick) if pick else None,
            reason=reason, branch=branch, references=refs, changed_rows_zero_based=changes))
    return rows


def pilot():
    frozen = verified_protocol()
    with stage(2) as state, answer_guard() as permit:
        assert not (OUT / "PILOT_SEAL.json").exists()
        targets, key, _ = panel_inputs(EN)
        results = {"query": worker(EN, "query", targets["query"], key)}
        results["null0"] = worker(EN, "null0", targets["null0"], key)
        cost = results["null0"]
        projected = 3*cost["run"]["awake_seconds"]
        within_budget = cost["status"] in ("COMPLETE", "OVERFLOW") and projected <= 3*POOL_SECONDS
        query = results["query"]
        can_pick = query["status"] == "COMPLETE" and query["sweep"]["distinct_texts"] > 0
        if can_pick and within_budget:
            results["null1"] = worker(EN, "null1", targets["null1"], key)
        rows = decision_rows(EN, results, targets, frozen["selection"]["absolute"]["min_mean_log2_bits"], key)
        selected = rows["query"]["decision"]["selected"]
        seal = OUT / "PILOT_SEAL.json"
        write(seal, dict(utc=utc(), protocol=pin(PROTOCOL), answer_reads=0, pools=rows,
                         cost_pilot_role="null0", projected_three_pool_awake_seconds=projected))
        result = None
        if selected is not None:
            packet_manifest, _ = case_manifests()
            answer_pin = packet_manifest[EN]["answer"]
            permit(ROOT / answer_pin["path"])
            answer = load(answer_pin)
            permit(None)
            assert legal_witness(targets["query"], answer) == replay(targets["query"], answer, "W4") == 9
            result = grade(targets["query"], answer, load(selected))
        passed = bool(within_budget and "null1" in results and results["null1"]["status"] != "TIME_CAP"
                      and result and result["correct"] >= MIN_CORRECT and result["exact_messages"] == 9)
        write(OUT / "STAGE2.json", dict(status="PASS" if passed else "FAIL", seal=pin(seal),
                                        null_within_budget=within_budget, grade=result))
        state.update(status="PASS" if passed else "FAIL", selected=bool(selected),
                     grade=result["correct"] if result else None, cost_pilot_seconds=cost["run"]["awake_seconds"])


def controls():
    frozen = verified_protocol()
    pilot_result = read(OUT / "STAGE2.json")
    assert pilot_result["status"] == "PASS"
    results = {}
    cutoff = frozen["selection"]["absolute"]["min_mean_log2_bits"]
    with stage(3) as state, answer_guard():
        for label in PANELS:
            if label == EN:
                rows = load(pilot_result["seal"])["pools"]
                old_pick = {k: None for k in rows}
            else:
                targets, key, old_pick = panel_inputs(label)
                pools = {}
                roles = ROLES if label in NULL_ONLY else ["query", *ROLES]
                for role in roles:
                    pools[role] = worker(label, role, targets[role], key)
                    if pools[role]["status"] == "TIME_CAP":
                        break
                rows = decision_rows(label, pools, targets, cutoff, key)
            picks = {role: row["decision"]["reading_sha256"] for role, row in rows.items()}
            primary = old_pick["query"] or picks.get("query")
            positive = old_pick["query"] is not None
            expected_size = 2 if label in NULL_ONLY else 3
            complete = len(rows) == expected_size and all(row["status"] in ("COMPLETE", "OVERFLOW") for row in rows.values())
            silent = all(picks.get(role) is None for role in ROLES) and (
                not label.endswith("-shuffle") or picks.get("query") is None)
            unchanged = not positive or (picks["query"] == primary == old_pick["query"])
            results[label] = dict(pools=rows, complete=complete, silent=silent, existing_pick_unchanged=unchanged,
                                  old_query_pick=old_pick["query"], pipeline_query_pick=primary)
            write(OUT / f"CONTROL_{label}.json", results[label])
            print(label, complete, silent, unchanged, flush=True)
            if not (complete and silent and unchanged):
                break
        fully_run = len(results) == len(PANELS)
        passed = fully_run and all(r["complete"] and r["silent"] and r["existing_pick_unchanged"] for r in results.values())
        write(OUT / "STAGE3.json", dict(status="PASS" if passed else "FAIL", dispatched=list(results),
                                        unrun=[label for label in PANELS if label not in results],
                                        results=[pin(OUT / f"CONTROL_{label}.json") for label in results]))
        state.update(status="PASS" if passed else "FAIL", checked_panels=len(results))


def fallback():
    verified_protocol()
    assert read(OUT / "STAGE3.json")["status"] == "PASS"
    with stage(4), answer_guard():
        paths = [FALLBACK / f"PREFIX_A-{label}.json" for label in PANELS[:2]] + [
            TRIAL / f"PREFIX_{label}.json" for label in PANELS[2:]]
        times = [read(path).get("first_verified_prefix_seconds", read(path).get("first_verified_awake_seconds"))
                 for path in paths]
        prefix_cap = 60 * ceil(1.25 * max(times) / 60)
        trial = read(TRIAL / "FREEZE.json")
        one_row_cap = trial["trial"]["budgets"]["pool"]
        worst_awake = 8*prefix_cap+24*(one_row_cap+POOL_SECONDS)+RESERVE
        write(OUT / "FALLBACK_FREEZE.json", dict(utc=utc(), protocol=pin(PROTOCOL),
                                                 controls=pin(OUT / "STAGE3.json"), workers=1,
                                                 prefix=dict(algorithm=trial["prefix"]["solver"], boundary_glyphs=False,
                                                             measured=times, measurements=[pin(p) for p in paths],
                                                             margin="25 percent, rounded up to a minute", cap_awake_seconds=prefix_cap),
                                                 one_row=dict(cap_awake_seconds=one_row_cap, frozen=trial["row_pool"]),
                                                 two_row=dict(cap_awake_seconds=POOL_SECONDS, distinct_reading_cap=ROW_CAP,
                                                              dispatch="Select the one-row query with its two one-row matched references first. Evaluate any silent role with the two-row stage and both two-row null pools where needed as references. Preserve all one-row picks verbatim and treat a pick on either arm in any control as a failure."),
                                                 selection=dict(stock=trial["stock"], absolute=trial["absolute"],
                                                                rules_from=pin(TRIAL / "FREEZE.json")),
                                                 panel=dict(plants=4, full_shuffles=4, matched_nulls=16, required_qualifying=3,
                                                            correct_per_plant=trial["trial"]["required_correct"],
                                                            legal_replays_per_pick=9, control_picks_allowed=0,
                                                            early_stop="Stop when sealed plant picks plus unprocessed plants total fewer than three. Seal all outcomes before grading.",
                                                            worst_awake_seconds_one_worker=worst_awake,
                                                            budget_formula="8 independently budgeted prefixes + 24 one-row pools + 24 two-row pools + 180 s for closeout"),
                                                 state="Protocol only. Generate a fresh panel and seal answers in a later run."))


if __name__ == "__main__":
    {"protocol": freeze_protocol, "pilot": pilot, "controls": controls, "fallback": fallback}[sys.argv[1]]()
