"""Build and run the step 1421 W4 practice search on revealed synthetic inputs."""
import json
import math
import subprocess
import sys

import wi1418_run as indexed
from ro1421_build import instrument, ordered
from ro1421_trace import delay_rule, diagnose, observe
from lb1394_common import FLOOR, LENGTHS, ROOT, load, pin, rows, verify_pin

WORK = ROOT / "generated/ro1421"
OUT = ROOT / "results/w4order_1421_20261118"
OLD = ROOT / "generated/wi1418"
HISTORY = ROOT / "results/w4index_1418_20261118"
REBUILD = WORK / "indexed"
BINARY = WORK / "ordered"
STALLED = ("fi0", "en1")
COMPARISONS = ("en0", "fi1")
CASES = (*STALLED, *COMPARISONS, "null")
FROZEN_1418 = "85fa1565b"
for name, value in dict(WORK=WORK, OUT=OUT, OLD=OLD, TABLES=WORK / "tables",
                        BINARY=BINARY).items():
    setattr(indexed, name, value)
before, checkpoint, run = indexed.before, indexed.checkpoint, indexed.run_children


def path_out(tag):
    return WORK / "outputs" / f"{tag}.json"


def frozen_index():
    path = HISTORY / "FREEZE.json"
    committed = subprocess.check_output(
        ["git", "show", f"{FROZEN_1418}:{path.relative_to(ROOT)}"], cwd=ROOT)
    assert committed == path.read_bytes()
    return json.loads(committed)


def materialize():
    frozen = frozen_index()
    for spec in frozen["dependencies"]:
        verify_pin(spec)
    source = ROOT / "scripts/fg1386_refill.cpp"
    for target, patch in (("fast", "nc1393_fast"), ("refill", "w4x1414_decoder"),
                          ("indexed", "wi1418_decoder")):
        dest = WORK / f"{target}.cpp"
        dest.unlink(missing_ok=True)
        run([(f"patch_{target}", ["patch", "-s", "-o", dest, source,
                                 "-i", ROOT / f"scripts/{patch}.patch"], 30)])
        source = dest
    verify_pin(frozen["source"], source)
    return source


def runtime(case, cap, *, track=False, limit=0, tag=None, beam=20000):
    packet = load(WORK / "inputs" / f"{case}_50.json")
    key = WORK / "inputs" / f"{case}.key" if track else "-"
    return indexed.write_packet(WORK / "inputs" / f"{tag or case}.txt", packet, cap,
                                tracker=key, limit=limit, beam=beam)


def stage0():
    before("STAGE0_START", 960)
    frozen = frozen_index()
    rebuilt = materialize()
    frozen_binary = verify_pin(frozen["binary"])
    indexed.build(rebuilt, REBUILD, "build_indexed")
    tables = [indexed.local_copy(spec, WORK / "tables" / (ROOT / spec["path"]).name)
              for spec in frozen["tables"]]
    inputs = {}
    for case in CASES:
        specs = frozen["inputs"][case]
        inputs[case] = {}
        for role, suffix in (("packet", "_50.json"), ("answer", ".truth.json"), ("tracker", ".key")):
            if specs[role]:
                inputs[case][role] = indexed.local_copy(specs[role], WORK / "inputs" / (case + suffix))
        puzzle = load(WORK / "inputs" / f"{case}_50.json")
        known = [sum(x is not None for x in line) for line in puzzle["crib"]]
        assert tuple(map(len, puzzle["ciphertext"])) == LENGTHS
        assert known == [size // 2 for size in LENGTHS] and sum(known) == 511
        truth = load(WORK / "inputs" / f"{case}.truth.json")
        assert len(indexed.physical(truth, puzzle)) == 1027
        inputs[case].update(replayed_messages=9, replayed_characters=1027)
    tag = "pin_fi0"
    packet = runtime("fi0", 900, track=True, limit=5200, tag=tag)
    run([indexed.native_job(tag, packet, 900, binary=REBUILD)])
    assert load(path_out(tag))["status"] == "NODE_LIMIT"
    prefix = indexed.prefix(OLD / "outputs/fi0_index_prefix.json", path_out(tag))
    archived = load(HISTORY / "STAGE1_EXACT.json")["prefixes"]["fi0"]
    assert prefix == {k: archived[k] for k in ("records", "sha256")}
    checkpoint("STAGE0", status="PASS", prefix=prefix, original_binary=frozen_binary,
               rebuild=pin(REBUILD), source=pin(rebuilt), tables=tables, inputs=inputs,
               previous_freeze=pin(HISTORY / "FREEZE.json"))


def event_path(tag, suffix="order.tsv"):
    return path_out(tag).with_suffix(".json." + suffix)


def stage1():
    before("STAGE1_START", 1450)
    assert load(OUT / "STAGE0.json")["status"] == "PASS"
    checkpoint("DIAGNOSIS_RULE", **delay_rule())
    source = WORK / "diagnose.cpp"
    source.write_text(instrument((WORK / "indexed.cpp").read_text()))
    binary = WORK / "diagnose"
    indexed.build(source, binary, "build_diagnose")
    results = {}
    for wave in (STALLED, COMPARISONS):
        cases = [(case, f"diagnose_{case}") for case in wave]
        run([indexed.native_job(tag, runtime(case, 600, track=True, tag=tag), 600,
                                binary=binary, flags=("--ro-diagnose",))
             for case, tag in cases])
        for case, tag in cases:
            native = indexed.native_metrics(tag)
            events = event_path(tag)
            labels = event_path(tag, "labels")
            observational = observe(events, labels)
            assert observational["expanded_depth"] == native["path"]["planted_expanded_depth"]
            assert observational["planted_expansions"] == native["path"]["planted_expansions"]
            expected = load(HISTORY / "STAGE2.json")["rows"].get(case)
            if expected:
                # Check the common fixed prefix, independently of the timed endpoints.
                common = min(native["nodes"], expected["nodes"]) // 2
                assert common >= 1000
                matched = indexed.prefix(OLD / "outputs" / f"pilot_{case}_50_600.json",
                                         path_out(tag), min(5000, common))
            else:
                matched = None
            results[case] = dict(native=native, audit=diagnose(events, native),
                                 observer=observational, prefix=matched,
                                 log=pin(events), labels=pin(labels))
            # Preserve the comparison data even if a subsequent case or stage fails.
            checkpoint(f"DIAGNOSIS_{case}", **results[case])
    checkpoint("STAGE1", status="PASS", cases={case: pin(OUT / f"DIAGNOSIS_{case}.json")
                                                for case in CASES if case != "null"},
               source=pin(source), binary=pin(binary), rule=pin(OUT / "DIAGNOSIS_RULE.json"))


VARIANT_FLAGS = ("--ro-depth-order",)
MAIN_WAVES = ((("fi0", 3600), ("en1", 3600)),
              (("en0", 1200), ("fi1", 1200)),
              (("null", 1800),))
OPTIONAL = (("en2", 1800), ("fi2", 1800))
RULES = ("R2", "R0_guard")


def order_job(tag, packet, cap, flags=()):
    return indexed.native_job(tag, packet, cap, binary=BINARY, flags=(*VARIANT_FLAGS, *flags))


def make_variant():
    source = WORK / "ordered.cpp"
    source.write_text(ordered(instrument((WORK / "indexed.cpp").read_text())))
    run([("build_ordered_libcompression", ["clang++", *indexed.FLAGS, source, "-lcompression",
                            "-o", BINARY], 90)])
    return source


def keys_and_texts():
    puzzle, given = indexed.archived_toy()
    expected, tested = indexed.toy_brute(puzzle, given)
    tag = "v1_toy"
    path = indexed.write_packet(WORK / "inputs" / f"{tag}.txt", puzzle, 90, witness=given,
                                beam=0, keepall=True)
    run([order_job(tag, path, 90, ("--all-keys",))])
    result = load(path_out(tag))
    w4 = load(event_path(tag, "w4.json"))
    keys = {tuple(key) for key in result["solutions"]}
    assert result["status"] == "ALL" and result["beam_pruned"] == 0
    assert len(keys) == len(result["solutions"]) == result["certified_completions"]
    assert keys == expected.keys()
    assert set(expected.values()) == {tuple(map(tuple, w["plaintext"]))
                                      for w in indexed.current_texts(path_out(tag))}
    assert w4["spilled_states"] == result["enqueued"] == result["expanded"]
    for key, text in expected.items():
        n, a = puzzle["n"], puzzle["a"]
        moves = [[(x-1) % n for x in key[i*n:(i+1)*n]] for i in range(a)]
        indexed.physical(dict(q=list(key[a*n:]), T=moves, plaintext=text), puzzle)
    return dict(brute_force_trials=tested, keys=len(keys), texts=len(set(expected.values())),
                expanded=result["expanded"], spilled=w4["spilled_states"],
                spill_bytes=w4["spill_bytes"], output=pin(path_out(tag)), runtime=pin(path))


def forced_row_control():
    puzzle = load(WORK / "inputs/en0_50.json")
    names = ("true_rows", "wrong_row")
    fixtures = {}
    for name in names:
        src = OLD / "inputs" / f"{name}.txt"
        lines = src.read_text().splitlines()
        q = list(map(int, lines[1].split()))
        assert q == [-1]*29
        moves = [list(map(int, line.split())) for line in lines[2:29]]
        assert len(moves) == 27
        fixtures[name] = (pin(src), dict(q=q, T=moves))
    truth = load(WORK / "inputs/en0.truth.json")
    assert fixtures["true_rows"][1]["T"] == truth["T"]
    a, b = (fixtures[name][1]["T"] for name in names)
    assert sum(x != y for x, y in zip(a, b, strict=True)) == 1
    identity = list(range(29))
    readers = [29*x//27 for x in range(27)]
    for x, row in enumerate(b):
        assert sorted(row) == identity and sum(i != v for i, v in enumerate(row)) <= 4
        assert all((row[r]+1) % 29 != readers[x] for r in readers)
    inputs = {name: indexed.write_packet(WORK / "inputs" / f"v1_{name}.txt", puzzle, 180,
                                         witness=fixtures[name][1], beam=0) for name in names}
    run([order_job("v1_" + name, inputs[name], 180) for name in names])
    right, wrong = (indexed.native_metrics("v1_" + name) for name in names)
    assert right["status"] == "ALL" and right["certificates"] == 1
    assert wrong["status"] == "UNSAT" and wrong["certificates"] == 0
    witness, = indexed.current_texts(path_out("v1_true_rows"))
    assert indexed.physical(witness, puzzle) == indexed.physical(truth, puzzle)
    return dict(true_rows=dict(correct=1027, messages=9, seconds=right["seconds"]),
                wrong_row=dict(status="UNSAT", seconds=wrong["seconds"]),
                fixtures=[fixtures[name][0] for name in names])


def states_and_metas(endpoint):
    yield from zip(rows(endpoint.with_suffix(".json.certificates.jsonl")),
                   indexed.current_texts(endpoint), strict=True)


def comparison_control(case, tag):
    packet = load(WORK / "inputs" / f"{case}_50.json")
    native = indexed.native_metrics(tag)
    assert native["certificates"] and 0 < native["first_certificate_seconds"] <= 300
    best = []
    first = None
    count = 0
    for meta, key in states_and_metas(path_out(tag)):
        if first is None:
            indexed.physical(key, packet)
            first = meta["seconds"]
        if meta["old4"] >= FLOOR:
            count += 1
            if not best or meta["S"] > best[0]["S"]:
                best = meta, key
    if best:
        indexed.physical(best[1], packet)
    assert first is not None and first <= 300
    return dict(native=native, at_floor=count, first_emit_seconds=first,
                best_readable_seconds=best[0]["seconds"] if best else None)


def native_path(case, cap):
    return indexed.runtime_path(case, 50, cap)


def stage2():
    before("STAGE2_START", 720)
    previous = load(OUT / "STAGE1.json")
    assert previous["status"] == "PASS"
    diagnoses = {case: load(OUT / f"DIAGNOSIS_{case}.json") for case in STALLED}
    assert any(row["audit"]["classification"] == "ORDER-BOUND" for row in diagnoses.values())
    checkpoint("VARIANT_CHOICE", variant="V1 depth-bucketed best-first",
               scheduler="Alternate the original global winner and one pick from a shallow-to-deep "
                         "sweep of occupied depths. Keep the original priority within each depth.",
               new_pruning=False, frontier_eviction=False,
               rationale="Repeated deep expansions were preferred over queued shallow branches. "
                         "Give occupied depths recurring turns and keep the global heuristic in rotation.",
               variant_count=1, first_controls=list(COMPARISONS))
    source = make_variant()
    finite = keys_and_texts()
    forced = forced_row_control()
    checkpoint("STAGE2_EXACT", status="PASS", toy=finite, **forced)
    tags = {case: f"v1_control_{case}" for case in COMPARISONS}
    run([order_job(tags[case], runtime(case, 300, tag=tags[case], beam=0), 300)
         for case in COMPARISONS])
    controls = {case: comparison_control(case, tags[case]) for case in COMPARISONS}
    stage2_result = checkpoint("STAGE2", status="PASS", controls=controls,
                               binary=pin(BINARY), source=pin(source))

    previous_freeze = frozen_index()
    for spec in previous_freeze["rules"]:
        verify_pin(spec)
    r2 = load(indexed.R2)
    assert (r2["chosen_rule"], r2["R2_agreement"], r2["k"], r2["readability_floor"],
            r2["correct_threshold"]) == ("R2", .98, 20, FLOOR, math.ceil(1027 * .98))
    specs = [(case, 600) for case in (*STALLED, *COMPARISONS)]
    specs += [entry for wave in MAIN_WAVES for entry in wave]
    runtime_pins = []
    for case, cap in sorted(set(specs)):
        path = native_path(case, cap)
        runtime(case, cap, tag=path.stem, beam=0)
        assert path.read_text().splitlines()[-1] == "- 0 frequent"
        runtime_pins.append(pin(path))
    checkpoint("FREEZE", status="FROZEN_BEFORE_PILOT", variant="V1 depth-bucketed best-first",
               binary=stage2_result["binary"], source=stage2_result["source"],
               stage0=pin(OUT / "STAGE0.json"), stage1=pin(OUT / "STAGE1.json"),
               exact=pin(OUT / "STAGE2_EXACT.json"), control=pin(OUT / "STAGE2.json"),
               choice=pin(OUT / "VARIANT_CHOICE.json"), dependencies=[
                   *previous_freeze["dependencies"],
                   *(pin(ROOT / f"scripts/ro1421_{name}") for name in
                     ("build.py", "run.py", "trace.py", "trace.h", "order.h", "sources.py"))],
               flags=["--w4", "--w4-index", *VARIANT_FLAGS], compiler_flags=[
                   *map(str, indexed.FLAGS[:-1]), "scripts", "-lcompression"],
               rules=previous_freeze["rules"], minimum_correct=1007, minimum_per_rule=3, floor=FLOOR,
               selection=RULES, geometry=dict(deck=29, readers=27, lengths=LENGTHS,
                                             known=[n//2 for n in LENGTHS], support=4),
               frontier=dict(beam=0, no_eviction=True, resident_domain_mib=96,
                             spill="Lossless LZ4 with raw fallback in a local unlinked file."),
               work="Development only on the 1414 practice cohort, no owner gate credit.",
               native_packets=runtime_pins, inputs=load(OUT / "STAGE0.json")["inputs"],
               tables=load(OUT / "STAGE0.json")["tables"],
               pilot=dict(cases=STALLED, seconds=600, continue_if="Either case has a certificate "
                          "or expands four more planted levels than its Stage 1 baseline.",
                          baseline_depth={case: row["observer"]["expanded_depth"]
                                          for case, row in diagnoses.items()},
                          observer="The solver sees no tracker. After pinning outputs, an external "
                                   "evaluator uses Stage 1 membership labels and the blind edge log "
                                   "only for the explicitly required pilot progress decision."),
               main=dict(waves=MAIN_WAVES, optional=OPTIONAL, short_comparison_seconds=600,
                         drop_order=["optional plants", "shorten comparison pair"],
                         success="At least three original plants reach 1007 under the same rule, "
                                 "all nine replay with legal keys including residuals, and the null "
                                 "has zero certificates at or above the floor and both rules abstain."),
               optional_source_policy=dict(source_seeds={"en2": 14210021, "fi2": 14210022},
                                           key_seed_offset=10**13,
                                           retry="Advance seed by 1 only on a failed frozen generator "
                                                 "assertion; maximum 32 attempts with receipts.",
                                           reservation="Two cross-checked previously unused public works, "
                                                       "reserved before generating texts."))


def committed_freeze():
    path = OUT / "FREEZE.json"
    for ref in ("HEAD", "origin/main"):
        committed = subprocess.check_output(["git", "show", f"{ref}:{path.relative_to(ROOT)}"],
                                            cwd=ROOT, timeout=20)
        assert committed == path.read_bytes(), f"The step 1421 freeze is absent from {ref}"
    protocol = load(path)
    for item in (protocol["binary"], protocol["source"], *protocol["dependencies"],
                 *protocol["rules"], *protocol["tables"], *protocol["native_packets"]):
        verify_pin(item)
    return protocol


def stage3():
    before("STAGE3_START", 700)
    protocol = committed_freeze()
    pilot = protocol["pilot"]
    cap = pilot["seconds"]
    run([order_job(f"pilot_{case}", native_path(case, cap), cap, ("--ro-path",))
         for case in pilot["cases"]])
    outcomes = {}
    for case in pilot["cases"]:
        tag = f"pilot_{case}"
        native = indexed.native_metrics(tag)
        path = event_path(tag)
        assert load(event_path(tag, "observation.json"))["tracker"] is False
        checkpoint(f"PILOT_SEAL_{case}", log=pin(path), **seal(case, cap, tag))
        label = verify_pin(load(OUT / f"DIAGNOSIS_{case}.json")["labels"])
        observed = observe(path, ROOT / label["path"])
        gain = observed["expanded_depth"] - pilot["baseline_depth"][case]
        outcomes[case] = dict(native=native, path=observed, depth_gain=gain,
                              continue_case=native["certificates"] > 0 or gain >= 4)
    go = any(row["continue_case"] for row in outcomes.values())
    checkpoint("STAGE3", status="GO" if go else "STOP", rows=outcomes)
    if not go:
        checkpoint("STAGE4", status="SKIPPED_PILOT_RULE", rows={}, success=False)
        checkpoint("STAGE5", status="WITHHELD", handoff=False, reason="Stage 4 success required.")


def seal(case, cap, tag):
    endpoint = path_out(tag)
    assets = [pin(endpoint), pin(native_path(case, cap))]
    for suffix in ("w4.json", "observation.json", "expansions.jsonl", "texts.jsonl",
                   "alltexts.jsonl", "certificates.jsonl"):
        path = event_path(tag, suffix)
        if path.exists():
            assets.append(pin(path))
    return dict(case=case, cap=cap, native=indexed.native_metrics(tag), files=assets)


def main_wave(items, *, optional=False):
    jobs = []
    for case, cap in items:
        tag = f"main_{case}_50_{cap}"
        path = native_path(case, cap)
        if optional:
            runtime(case, cap, tag=path.stem, beam=0)
        jobs.append(order_job(tag, path, cap))
    run(jobs)
    return {case: seal(case, cap, job[0])
            for (case, cap), job in zip(items, jobs, strict=True)}


def grade_sealed(seals):
    result = {}
    for case, receipt in seals.items():
        for spec in receipt["files"]:
            verify_pin(spec)
        cap = receipt["cap"]
        result[case] = indexed.grade(case, 50, cap, f"main_{case}_50_{cap}")
    return result


def stage4():
    before("STAGE4_START")
    protocol = committed_freeze()
    assert load(OUT / "STAGE3.json")["status"] == "GO"
    plan = protocol["main"]
    waves = plan["waves"]
    deadline = indexed.HARD - indexed.CLOSEOUT
    # Reserve 30 seconds per wave for the watchdog margins and 90 for sealing.
    required = sum(max(cap for _, cap in wave) for wave in waves) + 180
    remaining = deadline - indexed.elapsed()
    full_optional = remaining > required + 1980
    short = remaining <= required
    if short:
        waves[1] = [[case, plan["short_comparison_seconds"]] for case, _ in waves[1]]
    required = sum(max(cap for _, cap in wave) for wave in waves) + 180
    before("MAIN_SCHEDULE", required, deadline)
    checkpoint("MAIN_BUDGET", waves=waves, optional_if_time=full_optional, shortened_controls=short)

    seals = {}
    for number, wave in enumerate(waves, 1):
        before(f"MAIN_WAVE_{number}_START", max(cap for _, cap in wave) + 45, deadline)
        seals.update(main_wave(wave))
        checkpoint(f"MAIN_WAVE_{number}_SEALED", cases={case: seals[case] for case, _ in wave})
    assert set(seals) == set(CASES)
    results = grade_sealed(seals)
    pass_by_rule = {
        rule: [case for case in (*STALLED, *COMPARISONS)
               if (chosen := results[case]["selections"][rule])
               and chosen["correct"] >= protocol["minimum_correct"]
               and chosen["same_ciphertext"] and chosen["replayed_messages"] == 9]
        for rule in RULES}
    null = results["null"]
    null_clean = null["floor_hits"] == 0 and all(null["selections"][rule] is None for rule in RULES)
    success = null_clean and max(map(len, pass_by_rule.values())) >= protocol["minimum_per_rule"]
    checkpoint("STAGE4_CORE", rows=results, passing=pass_by_rule, null_clean=null_clean, success=success)

    optional_results = {}
    optional_status = "SKIPPED_TIME"
    optional_detail = None
    if full_optional and indexed.elapsed() + 1980 < deadline:
        before("OPTIONAL_START", 1980, deadline)
        import ro1421_sources
        try:
            ro1421_sources.generate(WORK, BINARY, protocol["optional_source_policy"], checkpoint, run)
            optional_seals = main_wave(plan["optional"], optional=True)
            checkpoint("OPTIONAL_SEALED", cases=optional_seals)
            optional_results = grade_sealed(optional_seals)
            optional_status = "COMPLETE"
        except (OSError, RuntimeError, TimeoutError, AssertionError) as exc:
            optional_status = "BLOCKED"
            optional_detail = f"{type(exc).__name__}: {exc}"
    checkpoint("STAGE4", status="PASS" if success else "MISSED", rows=results,
               null_clean=null_clean, passing=pass_by_rule, success=success,
               optional_status=optional_status, optional_detail=optional_detail, optional=optional_results)


def stage5():
    before("STAGE5_START", 45)
    main = load(OUT / "STAGE4.json")
    if not main["success"]:
        checkpoint("STAGE5", status="WITHHELD", handoff=False, reason="Stage 4 success required.")
        return
    protocol = committed_freeze()
    receipt = OUT / "HANDOFF.md"
    passing = ", ".join(f"{rule} {len(cases)}/4" for rule, cases in main["passing"].items())
    optional = "; ".join(f"{case} " + ", ".join(
        f"{rule} {row['selections'][rule]['correct']}/1,027" if row["selections"][rule] else
        f"{rule} abstained" for rule in RULES) for case, row in main["optional"].items())
    receipt.write_text(f"""# W4 half-known recovery gate handoff for lane 3

The revealed practice group cleared the development criterion ({passing}). The original shuffle
had {main['rows']['null']['floor_hits']} certificates at the reading floor, and both rules
abstained. The optional practice cases were {optional or main['optional_status'].lower()}.
[Development grading](STAGE4.json) · [Frozen method](FREEZE.json)

Use the frozen V1 depth-bucketed build. Reference source SHA-256 `{protocol['source']['sha256']}`.
Reference Mac binary SHA-256 `{protocol['binary']['sha256']}`. Materialize the 1393, 1414
and 1418 patches in order, apply the two functions in `scripts/ro1421_build.py`, and
link Apple's libcompression. Use `--w4 --w4-index --ro-depth-order`, beam zero,
one native worker per case, the pinned language tables, and no tracker or pilot observer.
Keep the given reader formula and the nine lengths and per-message prefixes from the freeze.

- Freeze a 3,600-awake-second cap for each fresh plant and the matched null. The development
  trial used 1,800 seconds for the null. The longer gate null cap matches the plant cap.
- Reserve two English and two Finnish full public-domain works and an independent fifth
  work for the matched shuffled null. Compare provider IDs, spelling and translation
  aliases for titles and authors, raw and normalized body hashes, language-table training
  and prior practice and gate reservations, including the step 1421 optional sources.
  Freeze edition digests, independent source and key seeds, and a deterministic retry
  rule for generator assertions before making any inputs.
- Draw the existing step 1321 W4 source law using `tq1283_model.source` and independently
  sampled uniform legal W4 rows and names. For the null, use `shuffled=True` on the
  fifth English source with the same framing, key law and known-text mask. Replay every
  key and all nine messages before releasing only solver inputs to the runner.
- Freeze both R2 and guarded R0, including the latter's 1404 worst-message rule and the
  −2.46 four-gram floor. Predeclare one rule for the owner gate, or predeclare how the
  two-rule decision will be counted before generating answers. Require 1,007/1,027 or
  better in at least three of four under the same rule, legal exact re-encryption of
  all nine messages, and certification of all residual coordinates by the common
  ciphertext. Require zero certificates at the floor and both rules to abstain on
  the null. Hash selected outputs and all candidate evidence before the evaluator
  reveals answers.

Lane 3 owns sealing and running the fresh gate. Step 1421 used revealed synthetic practice
data only. No fresh gate inputs or outputs were created or opened here.
""")
    checkpoint("STAGE5", status="HANDOFF", handoff=True, file=pin(receipt))


if __name__ == "__main__":
    indexed.initialize()
    globals()[sys.argv[1]]()
