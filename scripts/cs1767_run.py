"""Freeze and run the one-worker, opened 83-card crib-shape comparison."""
import shutil
import signal
import subprocess
import sys
import time

from cs1767_packets import (
    ARCHIVES, ASSETS, CASES, ORDER, OUT, REVISION, SHUFFLE_SEED, TOTALS, V4W, WORK,
    allocate, allocations, archive_path, archived_cases, checkpoint, deadline,
    describe_pair, exposure, matched_shuffle, packet_pair, prefix_lengths, start_stage,
)
from ft1578_runtime import GIB, ROOT, awake, environment, free_disk, interruptible, pin, read, verify, write
from nj1606_common import LENGTHS, replay
from s83_1739_work import proposal_signature
from sc1409_replay_io import text_hash
from se1731_panel import confirm_pushed, git, publish

RULE = OUT / "FREEZE.json"
COMPATIBILITY = OUT / "WRAPPER_COMPATIBILITY.json"
WORKER = ROOT / "scripts/cs1767_worker.py"
WORKERS = WORK / "workers"
MINIMUM_CORRECT = 1007
CLOSEOUT_SECONDS = 300


def freeze():
    import sh1723_run as frozen

    cuts = allocations(LENGTHS)
    inherited = read(V4W)
    assert read(ARCHIVES[1753] / "SEALED_INPUTS.json")["cuts"] == cuts["720"]["S"]
    assert inherited["cuts"] == cuts["840"]["S"]
    assert tuple(map(tuple, inherited["reader"]["phases"])) == frozen.PHASE_CAPS
    assert inherited["reader"]["cpu_seconds"] == frozen.READ_CPU == 1500
    scripts = [ROOT / f"scripts/cs1767_{name}.py" for name in ("run", "worker", "packets")]
    paths = [RULE, OUT / "START.json", *scripts]
    checkpoint("FREEZE", status="FROZEN_BEFORE_ANY_SOLVER_RUN", model="L1249", cards=83,
               message_order=ORDER, lengths=LENGTHS, cuts=cuts, supplied_totals=TOTALS, workers=1,
               v4w_revision=REVISION, v4w=pin(V4W), proposer=inherited["work_counts"], reader=inherited["reader"],
               start_order=inherited["start_order"], code=list(map(pin, scripts)),
               input_receipts={step: [pin(directory / f"{name}.json") for name in ("SEALED_INPUTS", "GRADE")]
                               for step, directory in ARCHIVES.items()},
               diagnostic_receipt=pin(ARCHIVES[1753] / "SESSION2_DIAGNOSTICS.json"),
               allocation_inputs="Message lengths and order only. S960 is the inherited 1723 standard.",
               extra_clues="Infer a letter only when its entire glyph prefix matches an explicitly supplied path.",
               pure_predictor="Count non-fixed rows without a known following emission, separately from menus.",
               order_rule="Ascending effective absent-row count then hidden-only alphabet count, then en0 before fi0.",
               pilot_rule="Inspect the selected first proposal before reading; report hidden-only menu ranks and their "
               "provenance. Keep the second case if no row can be tested, or if its effective absent-row count "
               "is lower or its absent row set differs. Otherwise hold it if all tested planted rows are missing.",
               stage3_rule="If 2/2 at C840, run 1753 en1 and fi1 at C720. If 0/2, run 1739 en0 at C960.",
               shuffle=dict(seed=SHUFFLE_SEED, rule="First qualifying C840 plant only. Use its effective protected "
                            "prefixes plus the inherited 185 fixed-background cells. Leave whole messages unchanged. "
                            "Reuse proposal only when both proposer input hashes match."),
               qualification=dict(correct_min=MINIMUM_CORRECT, legal_replay_messages=9,
                                  residuals="Both complete texts must re-encrypt under legal keys to the same glyphs."),
               stage0_control="1753 en1 exact planted rows and reset names from the archived certified oracle; "
                              "one raw mixed-prefix native start and a known-key reader adapter replay.",
               synthetic_only=True, reserved_packets_opened=False)
    return publish("Freeze the 83-card concentrated crib comparison", paths)[RULE.name]


def audit_and_install_assets():
    import sh1723_run as frozen

    assert confirm_pushed(V4W, REVISION) == REVISION
    assert confirm_pushed(V4W) == REVISION
    rule = read(V4W)
    protocol = read(archive_path(rule["inherited_protocol"]))
    inherited = read(archive_path(protocol["inherited"]))
    correction = read(archive_path(protocol["memory_correction"]))
    work = read(ARCHIVES[1739] / "WORK_VERIFY.json")
    native = read(ROOT / "results/fastprop83_1737_20261124/REPRODUCTION.json")["native_build"]
    assert work["status"] == rule["v4w_checks"] == "PASS" and rule["mode"] == "native-work"
    assert tuple(map(tuple, rule["reader"]["phases"])) == frozen.PHASE_CAPS
    assert rule["reader"]["cpu_seconds"] == frozen.READ_CPU
    specs = (*rule["code"], rule["generator"], rule["geometry"], rule["pre_read_cutoff"], native,
             work["launcher"], *protocol["code"],
             *(protocol[field] for field in ("continuation", "inherited", "memory_correction",
                "read_compatibility", "opened_feasibility", "original")),
             *inherited["code"].values(), *inherited["assets"].values(), *inherited["launcher"],
             inherited["schedule"], *correction["code"], *correction["assets"])
    for spec in specs:
        archive_path(spec)
    ASSETS.mkdir(exist_ok=True)
    copied = {}
    for spec in (*inherited["assets"].values(), *correction["assets"], native, work["launcher"]):
        source = archive_path(spec)
        target = WORK / source.name if spec in (native, work["launcher"]) else ASSETS / source.name
        shutil.copy2(source, target)
        copied[target.name] = verify(spec, target)
    return dict(freeze_code=pin(V4W), v4w_freeze_commit=REVISION, verified_pins=len(specs), assets=copied)


def install_runner():
    import sh1723_guarded as guarded
    import sh1723_run as frozen
    from cs1767_worker import allow_empty_prefixes
    from sh1727_panel import install_telemetry

    allow_empty_prefixes()
    frozen.ASSETS = ASSETS
    WORKERS.mkdir(exist_ok=True)
    frozen.SOLVER = WORKERS
    frozen.deadline = lambda _: deadline() - CLOSEOUT_SECONDS + 300
    guarded.verify = lambda spec: verify(spec, ASSETS / spec["path"].split("/")[-1]
                                         if spec["path"].startswith("generated/") else None)
    guarded.install()
    install_telemetry()
    reader_command = frozen.command

    def command(phase, cap, *args):
        if phase == "native-work":
            assert cap is None
            limit = str(5 * GIB)
            return [str(WORK / "proposal-footprint"), limit, sys.executable, "-B", str(WORKER),
                    limit, phase, *map(str, args)]
        argv = reader_command(phase, cap, *args)
        argv[5] = str(WORKER)
        return argv

    frozen.command = command


def run_start(tag, index, prefix, rows):
    from s83_1739_calibrate import check_work, collect, started
    import sh1723_run as frozen

    end = deadline() - CLOSEOUT_SECONDS
    assert awake() < end
    job = started(tag, "native-work", index, prefix, rows, WORKERS)
    try:
        while (row := collect(job, end)) is None:
            time.sleep(.75)
    finally:
        if job[0].child.returncode is None:
            job[0].poll(True)
    if row["timing"]["status"] == "SESSION_LIMIT":
        raise TimeoutError(f"Hard awake allowance reached in {tag} proposal start {index}")
    check_work(row, read(frozen.SCHEDULE)["starts"])
    print(tag, "start", index, "hits", row["hits"], "CPU", row["timing"]["cpu_seconds"], flush=True)
    return row


def memory_probes():
    results = {}
    for phase, launcher in (("work-probe", WORK / "proposal-footprint"),
                            ("footprint-probe", ASSETS / "sh1723_footprint")):
        for mib, code in ((5120, 0), (64, -signal.SIGKILL)):
            cap = str(mib << 20)
            args = [str(launcher), cap, *(["20"] if phase == "footprint-probe" else []),
                    sys.executable, "-B", str(WORKER), cap, phase]
            result = subprocess.run(args, capture_output=True, text=True, timeout=25)
            log = result.stderr + result.stdout
            assert result.returncode == code and f"FOOTPRINT_ACTIVE {cap}" in log, log
            assert mib == 64 or "128 MiB committed" in log
            results[f"{phase}-{mib}"] = {"returncode": code, "limit_bytes": int(cap)}
    return results


def precheck(freeze_commit, compatibility_commit):
    start_stage("STAGE0")
    audit = audit_and_install_assets()
    cases, provenance = archived_cases()
    cuts = read(RULE)["cuts"]
    install_runner()
    memory = memory_probes()

    archive = cases["1739-en0"]
    packet = allocate(archive["packet"], archive["text"], cuts["840"]["S"])
    pair, prefix = packet_pair("standard-840-replay", packet)
    for actual, expected in zip((*pair, prefix[0]), archive["paths"], strict=True):
        assert actual.read_bytes() == expected.read_bytes(), actual.name

    control = cases["1753-en1"]
    assert control["exact_planted_key"]
    raw = allocate(control["packet"], control["text"], cuts["840"]["C"], infer=False)
    raw_cuts = prefix_lengths(raw)
    assert 0 in raw_cuts and any(c == n for c, n in zip(raw_cuts, LENGTHS, strict=True))
    physical = replay(raw, control["key"], "L1249")
    raw_pair, raw_prefix = packet_pair("gate-compat", raw)
    from ss1686_moves import adapter
    from wt1694_solver import adapt, stock

    score = adapt(stock.load_case(raw_pair[0]))
    assert list(map(len, score["crib"])) == [cut for cut in raw_cuts if cut]
    assert list(map(len, adapter(raw)["crib"])) == raw_cuts
    selection = run_start("gate-compat", 13, raw_prefix, [])
    proposal = read(archive_path(selection["proposal"]))
    proposal.update({field: control["key"][field] for field in ("q", "T")})
    proposal["prefix_hits"] = sum(raw_cuts)
    known = WORKERS / "gate-compat-known.json"
    write(known, proposal)

    import sh1723_run as frozen

    reading = frozen.read_case("gate-compat", 0, raw_pair, selection | {"proposal": pin(known)})
    assert reading and reading["status"] == "CERTIFIED" and reading["replay"]["letters"] == 1027, reading
    checkpoint("STAGE0", status="PASS", freeze_commit=freeze_commit, compatibility_commit=compatibility_commit,
               free_bytes=free_disk(), **audit,
               archived_plants=provenance, known_key_round_trip=physical, raw_control_cuts=raw_cuts,
               standard_840_packet_root_and_proposal_bytes_match=True, standard_840=describe_pair(pair, prefix),
               mixed_prefix_control=describe_pair(raw_pair, raw_prefix), mixed_prefix_proposer=selection,
               mixed_prefix_reader=reading, footprint_probes=memory)
    return cases


def stage1(cases):
    start_stage("STAGE1")
    cuts = read(RULE)["cuts"]
    table = {}
    for name, entry in cases.items():
        original, text = entry["packet"], entry["text"]
        rows = {}
        for total in TOTALS:
            for kind in ("S", "C"):
                supplied = cuts[str(total)][kind]
                effective_packet = allocate(original, text, supplied)
                effective = prefix_lengths(effective_packet)
                assert all(s <= e for s, e in zip(supplied, effective, strict=True))
                assert effective_packet["crib"] == mask_by_known_text(text, effective)
                rows[f"{kind}{total}"] = dict(supplied=supplied, effective=effective,
                    inferred_letters=sum(effective) - total, raw=exposure(text, supplied, original),
                    effective_exposure=exposure(text, effective, original))
        table[name] = rows

    diagnostics = read(ARCHIVES[1753] / "SESSION2_DIAGNOSTICS.json")["misses"]
    historical = {}
    for tag in ("en0", "en1", "fi1"):
        entry = cases[f"1753-{tag}"]
        original = entry["packet"]
        observed = table[f"1753-{tag}"]["S720"]["raw"]["absent_rows"]
        assert original == allocate(original, entry["text"], cuts["720"]["S"], infer=False)
        selected = read(ARCHIVES[1753] / f"PROPOSALS_{tag}.json")["selection"]
        guess = read(archive_path(selected["proposal"]))
        used = {letter for row in entry["text"] for letter in row[:-1] if letter}
        omitted = sorted(x for x in used if entry["key"]["T"][x] not in guess["rankings"][x])
        oracle = diagnostics[tag]["oracle"]
        assert omitted == sorted(int(x) for x, rank in oracle["all_used_planted_menu_ranks"].items() if rank is None)
        missing_and_unseen = sorted(set(observed) & set(omitted))
        historical[tag] = dict(structural_absence=observed, archived_menu_omissions=omitted,
                               omitted_without_a_known_following_emission=missing_and_unseen)
    order = sorted(("1739-en0", "1739-fi0"), key=lambda name: (
        len(table[name]["C840"]["effective_exposure"]["absent_rows"]),
        len(table[name]["C840"]["effective_exposure"]["hidden_only_letters"]), name))
    checkpoint("STAGE1", status="COMPLETE", table=table, s720_history=historical, stage2_order=order)
    return table, order


def mask_by_known_text(text, lengths):
    return [row[:cut] + [None] * (len(row) - cut) for row, cut in zip(text, lengths, strict=True)]


def propose(tag, prefix):
    from ji1728_run import choose

    progress = WORKERS / f"{tag}.starts.json"
    starts = read(progress) or []
    for index in read(RULE)["start_order"]:
        if not any(row["index"] == index for row in starts):
            starts.append(run_start(tag, index, prefix, starts))
            write(progress, starts)
    selection = choose(starts)
    return checkpoint(f"PROPOSALS_{tag}", status="SELECTED", selection=selection, starts=starts,
                      input_signature=proposal_signature(prefix),
                      cpu_seconds=round(sum(row["timing"]["cpu_seconds"] for row in starts), 6))


def menu_diagnostic(entry, shape, guess):
    effective = shape["effective_exposure"]
    target = entry["key"]["T"]
    ranks = {}
    for x in sorted(set(effective["absent_rows"]) | set(effective["hidden_only_letters"])):
        menu = guess["rankings"][x]
        ranks[x] = menu.index(target[x]) + 1 if target[x] in menu else None
    hidden_only = effective["hidden_only_letters"]
    return dict(reference="exact planted rows" if entry["exact_planted_key"] else "archive legal witness rows",
                absent_row_ranks=ranks, hidden_only_letter_ranks={x: ranks.get(x) for x in hidden_only},
                hidden_only_tested=len(hidden_only), hidden_only_in_menu=sum(ranks.get(x) is not None for x in hidden_only))


def solve(name, entry, total, shape, *, tag=None, reused=None):
    import sh1723_run as frozen

    tag = tag or f"C{total}-{name}"
    assert awake() < deadline() - CLOSEOUT_SECONDS
    packet = allocate(entry["packet"], entry["text"], shape["supplied"])
    shuffle = None
    if reused:
        packet, shuffle = matched_shuffle(packet)
    pair, prefix = packet_pair(tag, packet)
    specs = describe_pair(pair, prefix)
    if reused:
        source = read(OUT / f"PROPOSALS_{reused}.json")
        assert specs["proposal_signature"] == source["input_signature"]
        assert specs["packet"]["sha256"] != read(OUT / f"DECISION_{reused}.json")["inputs"]["packet"]["sha256"]
        proposal = {"selection": source["selection"], "cpu_seconds": 0}
    else:
        proposal = propose(tag, prefix)
    selected = proposal["selection"]
    guess = read(archive_path(selected["proposal"]))
    report = None if reused else menu_diagnostic(entry, shape, guess)
    checkpoint(f"PRE_READ_{tag}", status="SELECTED", inputs=specs, supplied_letters=total,
               effective_letters=sum(shape["effective"]), proposal_cpu_seconds=proposal["cpu_seconds"],
               selected_start=selected["index"], prefix_hits=selected["hits"],
               menu=report, matched_shuffle=shuffle, proposal_reused_from=reused)
    result = frozen.read_case(tag, 0, pair, selected)
    if result is None:
        phases = read(WORKERS / f"{tag}.phases.json") or {}
        result = dict(status="AWAKE_LIMIT", witness=None, trials=phases, replay=None,
                      cpu_seconds=sum(row["timing"]["cpu_seconds"] for row in phases.values()))
    correct, differences = None, []
    if result["witness"]:
        key = read(archive_path(result["witness"]))
        assert replay(packet, key, "L1249") | {"text_sha256": text_hash(key["plaintext"])} == result["replay"]
        if not reused:
            differences = [[m, i, expected, got] for m, (before, after) in
                           enumerate(zip(entry["text"], key["plaintext"], strict=True)) for i, (expected, got)
                           in enumerate(zip(before, after, strict=True)) if expected != got]
            correct = 1027 - len(differences)
    return checkpoint(f"DECISION_{tag}", **result, inputs=specs, supplied_letters=total,
                      inferred_letters=shape["inferred_letters"], correct=correct, residuals=differences,
                      qualifies=correct is not None and correct >= MINIMUM_CORRECT, menu=report,
                      known_crib_replay=selected["hits"], proposal_cpu_seconds=proposal["cpu_seconds"],
                      selected_start=selected["index"], proposal_reused_from=reused, matched_shuffle=shuffle,
                      shuffle_keyless_full_allowance=bool(reused and not result["witness"] and (
                          result["status"] == "PROVED_KEYLESS" or result["cpu_seconds"] >= 1499.95)))


def stage2(cases, table, order):
    start_stage("STAGE2")
    decisions = {}
    for i, name in enumerate(order):
        shape = table[name]["C840"]
        if i:
            first = decisions[order[0]]["menu"]
            old_absent = table[order[0]]["C840"]["effective_exposure"]["absent_rows"]
            new_absent = shape["effective_exposure"]["absent_rows"]
            hold = (first["reference"] == "exact planted rows" and first["hidden_only_tested"] > 0
                    and first["hidden_only_in_menu"] == 0 and old_absent == new_absent)
            if hold:
                break
            checkpoint("PILOT_DECISION", status="RUN_SECOND", first_case=order[0], first_menu=first,
                       first_absent_rows=old_absent, second_absent_rows=new_absent)
        decisions[name] = solve(name, cases[name], 840, shape)
    passing = [name for name in order if name in decisions and decisions[name]["qualifies"]]
    null = None
    if passing:
        name = passing[0]
        null = solve(name, cases[name], 840, table[name]["C840"], tag=f"C840-{name}-shuffle",
                     reused=f"C840-{name}")
    status = "COMPLETE" if len(decisions) == 2 else "PILOT_HELD_SECOND"
    checkpoint("STAGE2", status=status, order=order, qualified=len(passing), attempted=len(decisions),
               decisions={name: pin(OUT / f"DECISION_C840-{name}.json") for name in decisions},
               shuffle=null and pin(OUT / f"DECISION_C840-{passing[0]}-shuffle.json"))
    return len(passing), len(decisions)


def stage3(cases, table, qualifying, attempted):
    start_stage("STAGE3")
    plan = [(720, "1753-en1"), (720, "1753-fi1")] if qualifying == 2 else (
        [(960, "1739-en0")] if qualifying == 0 and attempted == 2 else [])
    results = {}
    for total, name in plan:
        if awake() >= deadline() - CLOSEOUT_SECONDS:
            break
        solve(name, cases[name], total, table[name][f"C{total}"])
        results[f"C{total}-{name}"] = pin(OUT / f"DECISION_C{total}-{name}.json")
    checkpoint("STAGE3", status="COMPLETE" if len(results) == len(plan) and plan else
               "NOT_TRIGGERED" if not plan else "AWAKE_LIMIT", plan=plan, decisions=results)


def publish_compatibility():
    initial_gate = read(OUT / "STAGE0.json")
    assert initial_gate["status"] == "FAILED"
    scripts = [ROOT / f"scripts/cs1767_{name}.py" for name in ("run", "worker", "packets")]
    checkpoint(COMPATIBILITY.stem, status="PRECHECK_COMPATIBILITY_BEFORE_COMPARISON",
               allocation_freeze=confirm_pushed(RULE), code=list(map(pin, scripts)),
               first_gate_attempt=initial_gate,
               correction="Omit empty trimmed sequences from the proposal scorer only. "
                          "The native joint scorer and the fallback Python scorer require first observations. "
                          "Keep all nine messages in the reader and root export; correct the duplicate receipt field.",
               discard="Discard the first mixed-prefix proposal. Its input admitted an empty sequence to a native "
                       "scorer that assumes nonempty input.",
               extra_stage1_diagnostic="Literal hidden positions omit any row whose letter appears at any supplied "
                                       "position. The transition-based ranking predictor is unchanged.")
    return publish("Handle empty prefixes in the 83-card crib scorer", [COMPATIBILITY, *scripts])[COMPATIBILITY.name]


def main():
    environment(WORK / "tmp")
    interruptible()
    action = sys.argv[1]
    if action == "freeze":
        print("PUSHED", freeze(), flush=True)
        return

    if action == "compatibility":
        print("PUSHED", publish_compatibility(), flush=True)
        return

    assert action == "run"
    for spec in read(COMPATIBILITY)["code"]:
        verify(spec)
    commit = confirm_pushed(RULE)
    compatibility = confirm_pushed(COMPATIBILITY)
    assert read(COMPATIBILITY)["allocation_freeze"] == commit
    try:
        cases = precheck(commit, compatibility)
    except Exception as error:
        checkpoint("STAGE0", status="FAILED", error=repr(error))
        raise
    try:
        table, order = stage1(cases)
        qualifying, attempted = stage2(cases, table, order)
        stage3(cases, table, qualifying, attempted)
    except TimeoutError as error:
        checkpoint("AWAKE_LIMIT", status="STOPPED", reason=str(error))
        raise


if __name__ == "__main__":
    main()
