"""Run the pinned synthetic DECKSCHED31 stages under the awake-time watchdog."""
from itertools import chain, islice
from pathlib import Path
import signal
import sys

from ds1461_grade import grade, rules_pin
from ds1461_packets import decrypt, encrypt, legal_row, render, replay
from ds1461_runtime import (GRACE, OUT, WORK, begin, can_fit, checkpoint, children,
                            committed, git, interrupt, lines, load, native_path, pin,
                            publish, validate_stage, verify)
from lb1394_common import parse_packet, PREFIXES

HISTORY = Path("results/deckladder2_1457_20261119")
STOCK = Path("generated/dlb1457/dlb1457")
STOCK_SOURCE = STOCK.with_suffix(".cpp")
BASELINE = "dee255eef"
CASES = ("en0", "en1", "fi0", "fi1")
F1 = 3215


def case(n, name):
    if n == 29:
        item = next(row for row in load(HISTORY / "STAGE0.json")["opened"] if row["case"] == name)
        raw = parse_packet(Path(verify(item["input"])["path"]))
        truth = load(verify(item["answer"])["path"])
        packet = dict(n=29, a=27, readers=[29*x//27 for x in range(27)],
                      language=raw["language"], ciphertext=list(map(list, raw["ciphertext"])),
                      crib=[[None if x == -1 else x for x in row] for row in raw["crib"]])
        assert truth["source_id"] == item["source_id"]
        seed = raw["seed"]
    else:
        item = load(HISTORY / "PLANTS.json")["sizes"][str(n)][name]
        packet = load(verify(item["packet"])["path"])
        truth = load(verify(item["key"])["path"]) if item["key"] else None
        seed = item["seed"]
    assert packet["n"] == n and packet["readers"] == [n*x//27 for x in range(27)]
    assert tuple(sum(x is not None for x in row) for row in packet["crib"]) == tuple(PREFIXES)
    if truth:
        assert len(replay(packet, truth)) == 1027
    return packet, truth, seed


def make_job(tag, n, name, cap, binary, *flags, known=False, expand=0, track=True, frontier=F1):
    packet, truth, seed = case(n, name)
    tracker = "-"
    if truth and track and not known:
        tracker = WORK / "inputs" / f"{tag}.truth"
        tracker.write_text(" ".join(map(str, chain(truth["q"], *truth["T"]))) + "\n")
    path = render(tag, packet, cap, seed, key=truth if known else None,
                  tracker=tracker, expansion_limit=expand)
    return tag, [binary, path, native_path(tag), f"--frontier-{frontier}", *flags], cap


def checked(tag, timing):
    assert timing["returncode"] == 0 and not timing["watchdog"], (
        timing, Path(timing["log"]["path"]).read_text()[-2000:])
    return load(native_path(tag))


def prefix(path, count):
    with Path(path).open("rb") as stream:
        rows = list(islice(stream, count))
    assert len(rows) == count
    return b"".join(rows)


def stage0():
    begin("STAGE0")
    prior = committed(BASELINE, HISTORY / "STAGE0.json")
    for name in ("BUILDS", "PLAN", "PLANTS", "SEAL_replay_F1_29_en0"):
        committed(BASELINE, HISTORY / f"{name}.json")
    assets = [verify(spec) for spec in prior["originals"] + prior["builds"] + prior["fg1412_assets"]]
    selection = rules_pin()
    assert selection == prior["selection"] and selection["floor"] == -2.46
    assert prior["arm_counts"]["F1"] == F1
    pins = [pin(Path("scripts") / name) for name in
            ("dl1457_frontier.patch", "dl1457_tie_range.patch", "tt1443_ties.patch", "wm1439_fast.h")]
    plants = load(HISTORY / "PLANTS.json")["sizes"]["31"]
    for name in (*CASES, "null"):
        case(31, name)
    trace, = [row for row in load(HISTORY / "SEAL_replay_F1_29_en0.json")["outputs"]
              if row["path"].endswith(".expansions.jsonl")]
    verify(trace)
    checkpoint("PINS", status="VERIFIED", assets=assets, patches=pins, selection=selection,
               plants=plants, historic_trace=trace, revision=BASELINE)
    search, known = "replay_29_en0", "known_31_en0"
    timings = children([make_job(search, 29, "en0", 600, STOCK),
                        make_job(known, 31, "en0", 30, STOCK, known=True)])
    native = checked(search, timings[search])
    assert prefix(trace["path"], 150) == prefix(native_path(search, ".expansions.jsonl"), 150)
    packet, truth, _ = case(29, "en0")
    score = grade(search, packet, truth, 600, native, selection)
    assert score["C1"] and score["C1"]["correct"] == 1027 and score["C1"]["reencrypted_messages"] == 9
    native = checked(known, timings[known])
    assert native["status"] == "ALL" and native["certified_completions"] == 1
    packet, truth, _ = case(31, "en0")
    witness, = lines(native_path(known, ".texts.jsonl"))
    assert replay(packet, witness["witness"]) == replay(packet, truth)
    checkpoint("STAGE0", status="PASS", replay=score, off_matching_records=150,
               known_key_characters=1027, known_key_messages=9, children=timings,
               outputs={tag: seal_outputs(tag) for tag in timings})


def build(tag, base, patch):
    source = WORK / f"{tag}.cpp"
    binary = WORK / tag
    patch_path = Path("scripts") / patch
    jobs = [(tag + "_patch", ["patch", "-s", "-o", source, base, "-i", patch_path.resolve()], 10)]
    timings = children(jobs)
    timing = timings[jobs[0][0]]
    assert timing["returncode"] == 0 and not timing["watchdog"], timing
    build_tag = tag + "_build"
    args = ["clang++", "-O3", "-std=c++17", "-Wno-deprecated-declarations",
            "-I", "scripts", source, "-o", binary]
    timing = children([(build_tag, args, 90)])[build_tag]
    assert timing["returncode"] == 0 and not timing["watchdog"], (
        timing, Path(timing["log"]["path"]).read_text()[-3000:])
    return binary, dict(base=pin(base), patch=pin(patch_path), source=pin(source),
                        solver=pin(binary), timing=timing)


def diagnose():
    assert load(OUT / "STAGE0.json")["status"] == "PASS"
    begin("STAGE1_DIAGNOSIS")
    prof, profile_build = build("profile", STOCK_SOURCE, "ds1461_profile.patch")
    audited, audit_build = build("audit", STOCK.parent / "tt1457.cpp", "ds1461_audit.patch")
    profiles = [(29, "en1"), (31, "en1"), (31, "fi1")]
    jobs = [make_job(f"profile_{n}_{name}", n, name, 180, prof, "--profile", expand=2000)
            for n, name in profiles]
    audited_cases = profiles[1:]
    for n, name in audited_cases:
        tag, args, cap = make_job(f"audit_{n}_{name}", n, name, 120, audited, "--audit-planted")
        args.remove("--frontier-3215")
        jobs.append((tag, args, cap))
    timings = children(jobs)
    sampled = []
    for n, name in profiles:
        tag = f"profile_{n}_{name}"
        result = checked(tag, timings[tag])
        assert result["status"] == "NODE_LIMIT" and result["expanded"] == 2000, result
        costs = load(native_path(tag, ".profile.json"))
        per_node = native_path(tag, ".profile.csv")
        with per_node.open() as rows:
            header = next(rows).strip().split(",")
            assert header[0] == "node" and set(header[1:]) == set(costs)
            count = 0
            for count, row in enumerate(rows, 1):
                fields = row.strip().split(",")
                assert len(fields) == len(header) and int(fields[0]) == count
            assert count == 2000
        trace = native_path(tag, ".expansions.jsonl")
        old_matches = None
        if n == 31:
            earlier = f"ladder_31_F1_{name}"
            frozen = load(HISTORY / f"SEAL_{earlier}.json")
            orig, = [row for row in frozen["outputs"] if row["path"].endswith(".expansions.jsonl")]
            verify(orig)
            old_matches = prefix(orig["path"], 2000) == prefix(trace, 2000)
            assert old_matches
        seconds = sum(row["seconds"] for row in costs.values())
        sampled.append(dict(n=n, case=name, timings=costs, expansion_seconds=seconds,
                            nodes_per_second=2000/seconds, nodes=result["expanded"],
                            frontier_peak=result["frontier_peak"], matches_1457=old_matches,
                            propops=result["propagator_operations"], trace=pin(trace),
                            per_expansion=pin(per_node),
                            timing=timings[tag]))
    audit_summary = []
    for n, name in audited_cases:
        tag = f"audit_{n}_{name}"
        result = checked(tag, timings[tag])
        assert result["status"] == "AUDIT" and result["certified_completions"] == 1
        packet, truth, _ = case(n, name)
        witness, = lines(native_path(tag, ".texts.jsonl"))
        assert replay(packet, witness["witness"]) == replay(packet, truth)
        trace = native_path(tag, ".planted.jsonl")
        depths = lines(trace)
        first = next(row for row in depths if row["decided"])
        assert list(range(len(depths))) == [row["depth"] for row in depths]
        assert all((parent["child_decided"], parent["child_priority"]) ==
                   (child["decided"], child["priority"])
                   for parent, child in zip(depths, depths[1:]))
        ties = [row for row in depths[:first["depth"]] if row["other_tied_siblings"]]
        assert all(len(row["choices"]) == 2 and
                   row["choices"][0]["priority"] == row["choices"][1]["priority"] and
                   sum(arm["compatible"] for arm in row["choices"]) == 1 for row in ties)
        audit_summary.append(dict(n=n, case=name, first_informative_depth=first["depth"],
                                  first_characters=first["decided"], binary_ties=len(ties),
                                  certificate_depth=depths[-1]["depth"], trace=pin(trace),
                                  timing=timings[tag], tied_choices=ties))
    checkpoint("DIAGNOSIS", status="COMPLETE", profiles=sampled, planted_audits=audit_summary,
               profile_build=profile_build, audit_build=audit_build,
               note="Exclusive timers cover 2,000 expansions after root enqueue; their sum includes timer overhead.")


SCHEDULER = WORK / "scheduler"
TOY_HISTORY = Path("results/tieturn43_1443_20261119/CHECK_TINY.json")
RULES = {"off": (), "tie": ("--r-tie",), "depth": ("--r-depth",),
         "combined": ("--r-tie", "--r-depth")}
EVICTION_BASELINE = {"en0": 83, "fi0": 34}
PROFILE_DEPTH_REFERENCE = {"en1": 55, "fi1": 25}
F2 = 6430
PILOT_CAP = 600
PANEL_CAP = 1200
MIN_CORRECT = 1007


def tiny(binary):
    from itertools import permutations
    import random

    n, a, readers = 7, 2, [0, 3]
    names = list(permutations(range(n)))
    catalogue = [row for row in names if legal_row(row, 1, readers, n)]
    assert len(catalogue) == 146
    manifest = load(TOY_HISTORY)["cases"]
    jobs, checks = [], {}
    for index, item in enumerate(manifest):
        seed = 14390000 + index
        rng = random.Random(seed)
        q = rng.sample(range(n), n)
        # The historical generator draws both rows, including the singleton
        # catalogue for letter zero. Preserve its RNG consumption.
        moves = [rng.choice([tuple(range(n))]), rng.choice(catalogue)]
        text = [[first, *[rng.randrange(a) for _ in range(length-1)]]
                for first, length in ((0, 5+index % 3), (1, 6), (1, 5), (0, 3))]
        cipher = encrypt(text, q, moves, readers)
        crib = [row[:1+index % 3] + [None]*(len(row)-1-index % 3) for row in text]
        if index % 6 == 5:
            cipher[1][0] = cipher[0][0]
        if index % 6 == 4:
            cipher[-1][-1] = (cipher[-1][-1]+1) % n
        packet = dict(n=n, a=a, readers=readers, language="en", ciphertext=cipher, crib=crib)
        tag = f"toy_{index:02d}"
        native_input = render(tag, packet, 30, seed, keep_keys=True)
        verify(item["historical_input"], native_input)
        expect = {}
        for q in names:
            if any(q[readers[row[0]]] != ct[0] for row, ct in zip(crib, cipher, strict=True)):
                continue
            for row in catalogue:
                decoded = decrypt(cipher, q, [moves[0], row], readers, crib)
                if decoded is not None:
                    expect[q, row] = bytes(chain.from_iterable(decoded))
        assert len(expect) == item["brute_keys"] and len(set(expect.values())) == item["brute_texts"]
        checks[tag] = dict(packet=packet, expected=expect, input=pin(native_input),
                           rr_trace=item["runs"]["RR"]["trace"])
        for mode in ("tie", "depth", "combined"):
            run = f"{tag}_{mode}"
            jobs.append((run, [binary, native_input, native_path(run), "--frontier-3215", *RULES[mode]], 30))
    timings = children(jobs)
    summaries = []
    for tag, check in checks.items():
        result = {}
        for mode in ("tie", "depth", "combined"):
            run = f"{tag}_{mode}"
            native = checked(run, timings[run])
            assert native["status"] in ("ALL", "UNSAT") and not native["beam_pruned"]
            assert native["frontier_cap"] == F1 or not native["root_consistent"]
            certs = lines(native_path(run, ".texts.jsonl"))
            returned = {}
            for record in certs:
                witness = record["witness"]
                key = tuple(witness["q"]), tuple(witness["T"][1])
                returned[key] = replay(check["packet"], witness)
            assert returned == check["expected"], (run, returned, check["expected"])
            assert len(returned) == len(certs) == native["certified_completions"]
            rr_matches = None
            if mode == "tie":
                trial = pin(native_path(run, ".expansions.jsonl"))
                rr_matches = trial["sha256"] == check["rr_trace"]["sha256"]
                assert rr_matches, (run, trial, check["rr_trace"])
            result[mode] = dict(keys=len(returned), nodes=native["nodes"],
                                peak=native["frontier_peak"], rr_trace_matches=rr_matches,
                                timing=timings[run])
        summaries.append(dict(tag=tag, input=check["input"], cases=result))
    return checkpoint("TOYS", status="PASS", cases=summaries, brute_cases=len(checks),
                      brute_keys=sum(len(item["expected"]) for item in checks.values()),
                      historical=pin(TOY_HISTORY))


def lock():
    diagnosis = load(OUT / "DIAGNOSIS.json")
    assert diagnosis["status"] == "COMPLETE"
    begin("STAGE1_EXACTNESS")
    binary, build_info = build("scheduler", STOCK_SOURCE, "ds1461_scheduler.patch")
    modes = (("trace_off", "off", True), ("trace_combined", "combined", True),
             ("trace_no_tracker", "combined", False))
    jobs = [make_job(tag, 29, "en0", 100, binary, *RULES[mode], expand=150, track=track)
            for tag, mode, track in modes]
    timings = children(jobs)
    for tag, *_ in modes:
        native = checked(tag, timings[tag])
        assert native["status"] == "NODE_LIMIT" and native["expanded"] == 150
    prior = load(OUT / "PINS.json")["historic_trace"]
    assert prefix(prior["path"], 150) == prefix(native_path("trace_off", ".expansions.jsonl"), 150)
    tracked = load(native_path("trace_combined", ".observation.json"))
    blind = load(native_path("trace_no_tracker", ".observation.json"))
    assert tracked["sequence_sha256"] == blind["sequence_sha256"]
    toys = tiny(binary)
    stage = checkpoint("STAGE1", status="PASS", identical_off_records=150,
                       tracker_off_sequence_matches=True, brute_cases=toys["brute_cases"],
                       exact_key_certificates_per_mode=toys["brute_keys"], build=build_info,
                       prefix_trials=timings, diagnosis=pin(OUT / "DIAGNOSIS.json"))
    first_depth = {row["case"]: row["first_informative_depth"] for row in diagnosis["planted_audits"]}
    checkpoint("FREEZE", status="FROZEN", build=build_info, prior=pin(OUT / "PINS.json"),
               exactness=pin(OUT / "STAGE1.json"), tests=pin(OUT / "TOYS.json"),
               historical_plants=pin(HISTORY / "PLANTS.json"),
               selection=load(OUT / "PINS.json")["selection"],
               rule_tie="1443 RR at exactly equal best priority. Rotate in order of depth-six ancestor creation; at depths 0 through 6 each node owns its group; oldest queued state first within each group. Eviction comparator unchanged.",
               rule_depth="Eight bands of width N, last band open-ended. Each receives floor(cap/16) guaranteed slots; loan every unused slot. At overflow discard the globally worst state from bands above their reservation. Dispatch comparator unchanged.",
               parameters="Depth 6 is inherited from tt1443. Band counts and reserve use only deck width and frontier cap. Planted keys feed observation and grading only.",
               diagnosis="Propagation dominates per-node time. In both stalled historical traces the first 2,000 branch records share priority -3.5, so round-robin addresses queued-state starvation without changing constraint work.",
               reference_correction="Step 1457 measured 55/25 on en0/fi0. The gate uses first informative depths directly audited for en1 and fi1.",
               schedule=RULES, first_informative_depth=first_depth,
               prompt_depth_reference=PROFILE_DEPTH_REFERENCE, earlier_eviction_depth=EVICTION_BASELINE,
               pilot_seconds=PILOT_CAP, panel_seconds=PANEL_CAP, F1=F1, F2=F2,
               pilots=pilot_settings(), panel_cases=(*CASES, "null"),
               pilot_gate="Both 29-card plants exact. At least one stall arm admits a planted branch strictly past its audited first informative depth or selects a passing certificate. At least one eviction arm admits its planted branch strictly past its 1457 eviction depth.",
               practice_gate="At least 3 of 4 C1 selections have >=1007/1027 correct and a legal key that reproduces all nine ciphertexts, including every residual difference. Matched null has no C1 selection and no certificate meeting -2.46.",
               progression="On pilot pass run combined F1 at 31 including the null. On F1 failure, retry the same five cases at F2 if all caps fit. On a 31-card pass, run combined 33 including its null at the passing frontier if all caps fit.",
               limits=dict(awake=12600, workers=2, child_rss_gib=4, min_free_disk_gib=6))
    paths = sorted(Path("scripts").glob("ds1461_*")) + sorted(OUT.glob("*.json"))
    git("add", "--", *map(str, paths))
    validate_stage(paths)
    git("commit", "-m", "Freeze DECKSCHED31 answer-blind tie and depth rules")
    revision = git("rev-parse", "HEAD").stdout.strip()
    checkpoint("FREEZE_COMMIT", status="COMMITTED", revision=revision,
               freeze=pin(OUT / "FREEZE.json"), exactness=pin(OUT / "STAGE1.json"))
    print("Frozen", revision, stage["awake_seconds"], flush=True)


def pilot_settings():
    return [(29, "en0", "combined"), (29, "fi0", "combined"),
            (31, "en1", "tie"), (31, "fi1", "tie"),
            (31, "en0", "depth"), (31, "fi0", "depth")]


def seal_outputs(tag):
    return [pin(path) for suffix in ("", ".certificates.jsonl", ".texts.jsonl",
                                      ".expansions.jsonl", ".observation.json", ".letters.json")
            if (path := native_path(tag, suffix)).is_file()]


def run_cases(stage, settings, budget, frontier, rule):
    assert can_fit((len(settings)+1)//2*(budget+GRACE)+60), "Full stage exceeds awake budget"
    jobs = [make_job(f"{stage}_{n}_{name}", n, name, budget, SCHEDULER, *RULES[mode],
                     frontier=frontier) for n, name, mode in settings]
    timings = children(jobs)
    seals = {tag: dict(timing=timings[tag], outputs=seal_outputs(tag)) for tag, _, _ in jobs}
    checkpoint(f"{stage.upper()}_SEALED", status="SEALED", runs=seals)
    results = {}
    for (tag, _, _), (n, name, mode) in zip(jobs, settings, strict=True):
        path = native_path(tag)
        native = load(path) if path.is_file() else {}
        timing = timings[tag]
        evaluable = (timing["returncode"] == 0 and not timing["watchdog"] and
                     native.get("status") in ("ALL", "CAPPED", "UNSAT", "BEAM_EXHAUSTED"))
        selected = dict(C1=None, R2=None, readable=None, best_retained_correct=None)
        packet, truth, _ = case(n, name)
        if evaluable:
            assert native["frontier_cap"] == frontier or not native["root_consistent"]
            selected = grade(tag, packet, truth, budget, native, rule)
        c1 = selected["C1"]
        passed = bool(truth is not None and c1 and c1["correct"] >= MIN_CORRECT and
                      c1["reencrypted_messages"] == 9 and
                      c1["correct"] + len(c1["equivalent_differences"]) == 1027)
        null_clean = evaluable and truth is None and c1 is None and selected["readable"] == 0
        obs_path = native_path(tag, ".observation.json")
        obs = load(obs_path) if truth is not None and obs_path.is_file() else None
        if obs and obs["truth_eviction_rank"]:
            assert 1 <= obs["truth_eviction_rank"] <= frontier + 1
        fields = ("nodes", "frontier_cap", "frontier_peak", "certified_completions", "distinct_texts",
                  "beam_pruned", "first_certificate_seconds", "maximum_depth", "root_seconds",
                  "scored_enqueues", "scored_characters", "elapsed_seconds", "status")
        results[f"{n}_{name}"] = dict(n=n, case=name, mode=mode, tag=tag, budget=budget, frontier=frontier,
                                      passed=passed, null_clean=null_clean, planted=obs,
                                      evaluable=evaluable, watchdog=timing["watchdog"],
                                      returncode=timing["returncode"], peak_rss_bytes=timing["peak_rss_bytes"],
                                      nodes_per_second=native["nodes"]/native["elapsed_seconds"]
                                      if native.get("elapsed_seconds") else None,
                                      **{key: native.get(key) for key in fields}, **selected)
    return results


def run_pilot():
    record = load(OUT / "FREEZE_COMMIT.json")
    assert record["status"] == "COMMITTED"
    freeze = committed(record["revision"], OUT / "FREEZE.json")
    verify(freeze["build"]["solver"])
    verify(freeze["historical_plants"])
    assert freeze["pilots"] == [list(row) for row in pilot_settings()]
    begin("STAGE2")
    cases = run_cases("pilot", pilot_settings(), PILOT_CAP, F1, freeze["selection"])
    regressions = [name for name in ("en0", "fi0")
                   if not ((pick := cases[f"29_{name}"]["C1"]) and pick["correct"] == 1027
                           and pick["reencrypted_messages"] == 9)]
    def advanced(name, depth):
        trial = cases[f"31_{name}"]
        return trial["evaluable"] and trial["planted"]["truth_deepest_admitted"] > depth

    stalled = {name: cases[f"31_{name}"]["passed"] or advanced(name, depth)
               for name, depth in freeze["first_informative_depth"].items()}
    evicted = {name: advanced(name, depth) for name, depth in EVICTION_BASELINE.items()}
    passed = not regressions and any(stalled.values()) and any(evicted.values())
    return checkpoint("STAGE2", status="PASS" if passed else "STOP",
                      regressions=regressions, stalled_advanced=stalled,
                      evicted_advanced=evicted, cases=cases)


def panel(n, frontier, selection):
    stage = f"panel_{n}_F{1 if frontier == F1 else 2}"
    begin(stage.upper())
    cases = run_cases(stage, [(n, name, "combined") for name in (*CASES, "null")],
                      PANEL_CAP, frontier, selection)
    count = sum(cases[f"{n}_{name}"]["passed"] for name in CASES)
    clean = cases[f"{n}_null"]["null_clean"]
    return checkpoint(stage.upper(), status="PASS" if count >= 3 and clean else "FAIL",
                      n=n, frontier=frontier, passing=count, null_clean=clean, cases=cases)


def timed():
    pilot = run_pilot()
    if pilot["status"] != "PASS":
        checkpoint("STAGE3", status="WITHHELD", reason="Frozen pilot did not pass",
                   stalled_advanced=pilot["stalled_advanced"], evicted_advanced=pilot["evicted_advanced"],
                   regressions=pilot["regressions"])
        checkpoint("STAGE4", status="WITHHELD", reason="No passing 31-card panel")
        return
    begin("STAGE3")
    freeze = load(OUT / "FREEZE.json")
    primary = panel(31, F1, freeze["selection"])
    passing = primary if primary["status"] == "PASS" else None
    fallback = None
    if not passing and can_fit(3*(PANEL_CAP+GRACE)+60):
        fallback = panel(31, F2, freeze["selection"])
        if fallback["status"] == "PASS":
            passing = fallback
    checkpoint("STAGE3", status="PASS" if passing else "FAIL", F1=primary["status"],
               F2=fallback["status"] if fallback else "not run", first_passing_frontier=
               passing["frontier"] if passing else None)
    if not passing or not can_fit(3*(PANEL_CAP+GRACE)+60):
        checkpoint("STAGE4", status="WITHHELD",
                   reason="No passing 31-card panel" if not passing else "Full 33-card panel exceeds awake budget")
        return
    begin("STAGE4")
    climb = panel(33, passing["frontier"], freeze["selection"])
    checkpoint("STAGE4", status=climb["status"], n=33, passing=climb["passing"],
               null_clean=climb["null_clean"], frontier=passing["frontier"])


def closeout():
    begin("CLOSEOUT")
    files = [path for folder in (WORK, WORK / "inputs", WORK / "outputs", WORK / "tmp" / "first_exactness")
             if folder.is_dir() for path in sorted(folder.iterdir()) if path.is_file() and path.name != ".gitignore"]
    timings = [load(path) for path in files if path.name.endswith(".timing.json")]
    assert all(row["reaped"] for row in timings)
    boundaries = sorted((time, order) for row in timings for time, order in (
        (row["awake_at_launch"], 1), (row["awake_at_launch"]+row["elapsed_seconds"], -1)))
    active, peak = 0, 0
    for _, change in boundaries:
        active += change
        peak = max(peak, active)
    assert active == 0 and peak <= 2
    checkpoint("BULK_MANIFEST", status="COMPLETE", files=[pin(path) for path in files],
               children=len(timings), peak_children=peak,
               peak_rss_bytes=max((row["peak_rss_bytes"] for row in timings), default=0),
               watchdogs=[row["tag"] for row in timings if row["watchdog"]],
               all_children_reaped=True, start=load(OUT / "START.json"))
    notes = (Path("notes/DECKSCHED31_20261119.md"), Path("notes/pending/step1461_IDEAS_ROWS.md"))
    paths = sorted(Path("scripts").glob("ds1461_*")) + sorted(OUT.glob("*.json")) + list(notes)
    assert all(path.is_file() for path in notes)
    revision = publish("Report DECKSCHED31 synthetic tie and depth scheduling results", paths)
    print("Pushed", revision, flush=True)


if __name__ == "__main__":
    for sig in (signal.SIGINT, signal.SIGTERM):
        signal.signal(sig, interrupt)
    name, = sys.argv[1:]
    try:
        globals()[name]()
    except Exception as exc:
        checkpoint(name.upper() + "_ERROR", status="ERROR", error=repr(exc))
        raise
