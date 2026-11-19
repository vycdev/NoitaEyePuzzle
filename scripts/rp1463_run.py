"""Drive the REACHPRUNE31 synthetic puzzle experiments."""
from itertools import chain, islice
from pathlib import Path
import shutil
import signal
import sys

from rp1463_grade import definitions, grade, rules_pin
from rp1463_packets import decrypt, encrypt, legal_row, render, replay
from rp1463_runtime import (GIB, HARD, OUT, WORK, awake, begin, can_fit, checkpoint,
                            children, elapsed, git, interrupt, lines, load, native_path,
                            pin, utc, validate_stage, verify, write)
from lb1394_common import parse_packet, PREFIXES

HISTORY = Path("results/deckladder2_1457_20261119")
SCHEDULE = Path("results/decksched31_1461_20261119")
STOCK = Path("generated/dlb1457/dlb1457")
CASES = ("en0", "en1", "fi0", "fi1")
SIZES = (29, 31, 33, 35, 37)
F1 = 3215
PILOT_CAP = 600
PANEL_CAP = 1200
MIN_CORRECT = 1007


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
        try:
            packet = load(verify(item["packet"])["path"])
            truth = load(verify(item["key"])["path"]) if item["key"] else None
        except FileNotFoundError:
            packet, truth = regenerate(n, name, item)
        seed = item["seed"]
    assert packet["n"] == n and packet["readers"] == [n*x//27 for x in range(27)]
    assert tuple(sum(x is not None for x in row) for row in packet["crib"]) == tuple(PREFIXES)
    if truth:
        assert len(replay(packet, truth)) == 1027
    return packet, truth, seed


def regenerate(n, name, item):
    """Rebuild a missing 1457 cell with the original seed and require its exact pin."""
    import copy
    import random

    manifest = load(HISTORY / "PLANTS.json")
    generator = "scripts/tq1283_common.py"
    shuffle = "scripts/fg1389_run.py"
    for spec in manifest["generator_pins"]:
        if spec["path"] in (generator, shuffle):
            verify(spec)
    truth = None
    if name == "null":
        parent, _, _ = case(n, "en0")
        shuffler = definitions(shuffle, {"match_null"}, dict(copy=copy, random=random))
        packet, attempts = shuffler["match_null"](parent, item["shuffle_seed"])
        assert attempts == item["attempts"]
    else:
        _, original, _ = case(29, name)
        # This import extracts the defined generator without executing its old
        # workspace setup. Generated replacements stay in rp1463.
        model = definitions(generator, {"readers", "inverse", "defect", "legal", "keygen", "encrypt"},
                            dict(random=random))
        key, attempts = model["keygen"](item["key_seed"], n)
        assert attempts == item["row_rejections"]
        text = original["plaintext"]
        packet = dict(ciphertext=model["encrypt"](text, key, n), n=n, a=27, language=name[:2],
                      readers=model["readers"](n),
                      crib=[body[:k] + [None]*(len(body)-k)
                            for body, k in zip(text, PREFIXES, strict=True)])
        truth = dict(key, plaintext=text, source_id=original["source_id"])
        regenerated_key = WORK / "inputs" / f"rebuilt_{n}_{name}.key.json"
        write(regenerated_key, truth)
        verify(item["key"], regenerated_key)
    regenerated_packet = WORK / "inputs" / f"rebuilt_{n}_{name}.json"
    write(regenerated_packet, packet)
    verify(item["packet"], regenerated_packet)
    return packet, truth


def job(tag, n, name, cap, binary, *flags, expand=0, track=True):
    packet, truth, seed = case(n, name)
    tracker = "-"
    if truth and track:
        tracker = WORK / "inputs" / f"{tag}.truth"
        tracker.write_text(" ".join(map(str, chain(truth["q"], *truth["T"]))) + "\n")
    path = render(tag, packet, cap, seed, tracker=tracker, expansion_limit=expand)
    return tag, [binary, path, native_path(tag), "--frontier-3215", *flags], cap


def checked(tag, timing):
    assert timing["returncode"] == 0 and not timing["watchdog"], (
        timing, Path(timing["log"]["path"]).read_text()[-2000:])
    return load(native_path(tag))


def prefix(path, count):
    with Path(path).open("rb") as stream:
        rows = list(islice(stream, count))
    assert len(rows) == count
    return b"".join(rows)


def seal(tag):
    return [pin(path) for suffix in ("", ".certificates.jsonl", ".texts.jsonl",
                                    ".expansions.jsonl", ".observation.json", ".planted.jsonl",
                                    ".reach.json", ".letters.json")
            if (path := native_path(tag, suffix)).is_file()]


def stage0():
    begin("STAGE0")
    prior = load(HISTORY / "STAGE0.json")
    assert prior["arm_counts"]["F1"] == F1
    selection = rules_pin()
    assert selection == prior["selection"]
    for name in ("en0", "fi0"):
        case(29, name)
    for name in (*CASES, "null"):
        case(31, name)
    trace = Path("generated/ds1461/outputs/trace_off.json.expansions.jsonl")
    checkpoint("PINS", status="VERIFIED",
               builds=[verify(spec) for spec in prior["builds"]],
               assets=[verify(spec) for spec in prior["fg1412_assets"]],
               selection=selection, grader=pin("scripts/rp1463_grade.py"),
               plant_manifest=pin(HISTORY / "PLANTS.json"),
               plants=load(HISTORY / "PLANTS.json")["sizes"]["31"],
               opened=[row for row in prior["opened"] if row["case"] in ("en0", "fi0")],
               trace=pin(trace), previous_trace_receipt=pin(SCHEDULE / "STAGE1.json"))
    jobs = [job(f"replay_29_{name}", 29, name, PILOT_CAP, STOCK) for name in ("en0", "fi0")]
    timings = children(jobs)
    checkpoint("STAGE0_SEALED", status="SEALED", outputs={tag: seal(tag) for tag in timings})
    scores = {}
    for name in ("en0", "fi0"):
        tag = f"replay_29_{name}"
        native = checked(tag, timings[tag])
        packet, truth, _ = case(29, name)
        scores[name] = grade(tag, packet, truth, PILOT_CAP, native, selection)
    passed = all(row["C1"] and row["C1"]["correct"] == 1027 and
                 row["C1"]["reencrypted_messages"] == 9 for row in scores.values())
    checkpoint("STAGE0", status="PASS" if passed else "FAIL", scores=scores, timings=timings)


def start_run():
    assert not (OUT / "START.json").exists()
    write(OUT / "START.json", dict(start_awake=awake(), start_utc=utc(),
          first_free_bytes=shutil.disk_usage(WORK).free, limit_seconds=HARD,
          clock="CLOCK_UPTIME_RAW", solver_children=2, max_rss_bytes=4*GIB,
          min_free_bytes=6*GIB))


BINARY = WORK / "rp1463"
PATCH = Path("scripts/rp1463_solver.patch")
TOY_HISTORY = Path("results/tieturn43_1443_20261119/CHECK_TINY.json")


def build():
    source = BINARY.with_suffix(".cpp")
    patch = ("patch", ["patch", "-s", "-o", source, STOCK.with_suffix(".cpp"),
                       "-i", PATCH.resolve()], 10)
    assert children([patch])["patch"]["returncode"] == 0
    compiler = ("compile", ["clang++", "-O3", "-std=c++17", "-Wno-deprecated-declarations",
                            "-I", "scripts", source, "-o", BINARY], 90)
    timing = children([compiler])["compile"]
    assert not timing["watchdog"] and timing["returncode"] == 0, (
        timing, Path(timing["log"]["path"]).read_text())
    return dict(source=pin(source), binary=pin(BINARY), patch=pin(PATCH),
                header=pin("scripts/rp1463_reach.h"), timing=timing)


def toy_packets():
    """Independent seven-card key enumeration from the published 1443 seeds."""
    from itertools import permutations
    import random

    n, a, readers = 7, 2, [0, 3]
    permutations7 = list(permutations(range(n)))
    catalogue = [row for row in permutations7 if legal_row(row, 1, readers, n)]
    assert len(catalogue) == 146
    for index, historic in enumerate(load(TOY_HISTORY)["cases"]):
        seed = 14390000 + index
        rng = random.Random(seed)
        names = rng.sample(range(n), n)
        rows = [rng.choice([tuple(range(n))]), rng.choice(catalogue)]
        text = [[first, *[rng.randrange(a) for _ in range(length-1)]]
                for first, length in ((0, 5+index % 3), (1, 6), (1, 5), (0, 3))]
        cipher = encrypt(text, names, rows, readers)
        crib = [row[:1+index % 3] + [None]*(len(row)-1-index % 3) for row in text]
        if index % 6 == 5:
            cipher[1][0] = cipher[0][0]
        if index % 6 == 4:
            cipher[-1][-1] = (cipher[-1][-1]+1) % n
        packet = dict(n=n, a=a, readers=readers, language="en", ciphertext=cipher, crib=crib)
        tag = f"toy_{index:02d}"
        native_input = render(tag, packet, 30, seed, keep_keys=True)
        verify(historic["historical_input"], native_input)
        expected = set()
        for q in permutations7:
            if any(q[readers[row[0]]] != ct[0] for row, ct in zip(crib, cipher, strict=True)):
                continue
            for row in catalogue:
                if decrypt(cipher, q, [rows[0], row], readers, crib) is not None:
                    expected.add((q, row))
        assert len(expected) == historic["brute_keys"]
        yield tag, packet, native_input, expected


def toy_checks():
    modes = {"off": (), "on": ("--reach",), "mutant": ("--reach-mutant",)}
    packets = list(toy_packets())
    jobs = []
    for tag, _, native_input, _ in packets:
        for mode, flags in modes.items():
            name = f"{tag}_{mode}"
            jobs.append((name, [BINARY, native_input, native_path(name), "--enumerate-keys", *flags], 30))
    durations = children(jobs)
    rows = []
    for tag, _, native_input, expected in packets:
        results = {}
        for mode in modes:
            name = f"{tag}_{mode}"
            native = checked(name, durations[name])
            assert native["status"] in ("ALL", "UNSAT") and not native["beam_pruned"]
            keys = set()
            key_file = native_path(name, ".keycerts.txt")
            if key_file.is_file():
                with key_file.open() as stream:
                    for line in stream:
                        x = list(map(int, line.split()))
                        assert len(x) == 21 and x[:7] == list(range(1, 7)) + [0]
                        keys.add((tuple(x[14:]), tuple((y-1) % 7 for y in x[7:14])))
            assert len(keys) == native["certified_completions"]
            results[mode] = dict(keys=len(keys), missing=len(expected - keys), extra=len(keys - expected),
                                 result=pin(native_path(name)), reaped=durations[name]["reaped"],
                                 reach=load(native_path(name, ".reach.json")) if mode != "off"
                                 and native_path(name, ".reach.json").exists() else None)
        rows.append(dict(case=tag, input=pin(native_input), brute_keys=len(expected), **results))
    mismatches = [row["case"] for row in rows if any(
        row[mode]["missing"] or row[mode]["extra"] for mode in ("off", "on"))]
    mutant_failures = [row["case"] for row in rows if row["mutant"]["missing"] or row["mutant"]["extra"]]
    passed = len(rows) >= 24 and not mismatches and mutant_failures
    return checkpoint("TOYS", status="PASS" if passed else "FAIL", toys=len(rows),
                      brute_keys=sum(row["brute_keys"] for row in rows), rows=rows,
                      mismatches=mismatches, mutant_failures=mutant_failures,
                      mutant_missing=sum(row["mutant"]["missing"] for row in rows),
                      historical=pin(TOY_HISTORY))


def audit(n, names, modes, *, label):
    configs = [(n, name, mode) for name in names for mode in modes]
    jobs = [job(f"{label}_{n}_{name}_{mode}", n, name, 100, BINARY, "--audit-planted",
                *(("--reach",) if mode == "on" else ())) for _, name, mode in configs]
    timings = children(jobs)
    rows = []
    for (tag, _, _), (n, name, mode) in zip(jobs, configs, strict=True):
        native = checked(tag, timings[tag])
        assert native["status"] == "AUDIT" and native["certified_completions"] == 1
        packet, truth, _ = case(n, name)
        witness, = lines(native_path(tag, ".texts.jsonl"))
        assert replay(packet, witness["witness"]) == replay(packet, truth)
        summary = load(native_path(tag, ".reach.json"))
        assert not summary["truth_cuts"]
        trace = lines(native_path(tag, ".planted.jsonl"))
        assert [row["depth"] for row in trace] == list(range(len(trace)))
        assert all((parent["child_decided"], parent["child_priority"]) ==
                   (child["decided"], child["priority"]) for parent, child in zip(trace, trace[1:]))
        first = next(row for row in trace if row["decided"])
        pre_score = trace[:first["depth"]]
        tied = [row for row in pre_score if row["other_tied_siblings"]]
        assert all(len(row["choices"]) == 2 and
                   row["choices"][0]["priority"] == row["choices"][1]["priority"] and
                   sum(arm["compatible"] for arm in row["choices"]) == 1 for row in tied)
        rows.append(dict(n=n, case=name, mode=mode, first_scored_depth=first["depth"],
                         first_scored_chars=first["decided"], pre_score_ties=len(tied),
                         mean_pre_score_seconds=sum(row["expansion_seconds"] for row in pre_score)
                         / max(1, len(pre_score)), mean_expansion_seconds=sum(
                             row["expansion_seconds"] for row in trace[:-1]) / max(1, len(trace)-1),
                         certificate_depth=trace[-1]["depth"], reach=summary,
                         trace=pin(native_path(tag, ".planted.jsonl")), timing=timings[tag]))
    return rows


def stage1():
    begin("STAGE1")
    assert load(OUT / "STAGE0.json")["status"] == "PASS"
    build_info = build()
    tag = "trace_off_150"
    timing = children([job(tag, 29, "en0", 100, BINARY, expand=150)])[tag]
    native = checked(tag, timing)
    earlier = load(OUT / "PINS.json")["trace"]
    assert native["status"] == "NODE_LIMIT" and native["expanded"] == 150
    assert prefix(verify(earlier)["path"], 150) == prefix(native_path(tag, ".expansions.jsonl"), 150)
    checkpoint("TRACE", status="PASS", matched_records=150, previous=earlier,
               current=pin(native_path(tag, ".expansions.jsonl")), timing=timing)
    toys = toy_checks()
    assert toys["status"] == "PASS", "Toy soundness gate failed"
    audits = [row for n in SIZES[:2] for row in audit(n, CASES, ("on",), label="proof")]
    assert len(audits) == 8 and not any(row["reach"]["truth_cuts"] for row in audits)
    result = checkpoint("STAGE1", status="PASS", build=build_info, off_records=150,
                        planted_walks=audits, toy_count=toys["toys"],
                        toy_keys=toys["brute_keys"], mutant_missing=toys["mutant_missing"])
    freeze(result)


def freeze(stage1_result):
    checkpoint("FREEZE", status="FROZEN", build=stage1_result["build"],
               source_pins=[pin(path) for path in sorted(Path("scripts").glob("rp1463_*"))],
               stage1=pin(OUT / "STAGE1.json"), inputs=pin(OUT / "PINS.json"),
               historical_plants=pin(HISTORY / "PLANTS.json"),
               selection=load(OUT / "PINS.json")["selection"], frontier=F1,
               prune="For unscored branches only, check known emissions in trailing windows of at most 12 known actions. Backward position masks, then repeated-row-consistent paths with catalogue support. A 384-work cap per window returns possible on exhaustion.",
               audit=dict(sizes=SIZES, cases=CASES, modes=("off", "on")),
               pilot=dict(seconds=PILOT_CAP, cases=((29, "en0"), (29, "fi0"),
                          *((31, case_name) for case_name in CASES)),
                          gate="Zero planted-path cuts and both 29-card C1 replay selections exactly 1027/1027 with nine-message replay. Also halve pre-score ties on at least two 31-card cases with nonzero baseline ties, or admit the first scored planted state on en1 or fi1 by 600 s.",
                          first_scored_depths=dict(en1=77, fi1=54)),
               panel=dict(seconds=PANEL_CAP, minimum=MIN_CORRECT,
                          case_order=("null", "en1", "fi1", "en0", "fi0"),
                          gate="At least 3 of 4 plants have a C1 selection >=1007/1027 with legal physical replay of all nine messages and certified residuals. The matched null returns no certificate or C1 abstains.",
                          rung_33="On a 31-card pass and at least 40 minutes of awake time remaining, apply the same settings and gate at 33 cards, plus the matched 33-card null.",
                          track="Planted keys supply monitoring only, with no access in the pruning decision.",
                          practice_only=True),
               limits=dict(awake=HARD, child_rss_gib=4, free_gib=6, workers=2))
    paths = sorted(Path("scripts").glob("rp1463_*")) + sorted(OUT.glob("*.json"))
    git("add", "--", *map(str, paths))
    validate_stage(paths)
    git("commit", "-m", "Freeze REACHPRUNE31 reader reachability and search gates")
    checkpoint("FREEZE_COMMIT", status="COMMITTED", revision=git("rev-parse", "HEAD").stdout.strip(),
               freeze=pin(OUT / "FREEZE.json"), stage1=pin(OUT / "STAGE1.json"))


def frozen():
    record = load(OUT / "FREEZE_COMMIT.json")
    freeze_path = OUT / "FREEZE.json"
    assert git("show", f"{record['revision']}:{freeze_path}", binary=True).stdout == freeze_path.read_bytes()
    freeze = load(verify(record["freeze"])["path"])
    for spec in (*freeze["source_pins"], freeze["build"]["binary"], freeze["build"]["source"],
                 freeze["inputs"], freeze["historical_plants"], freeze["stage1"]):
        verify(spec)
    return freeze


def tie_curve():
    begin("TIES")
    from statistics import linear_regression, mean

    cases = []
    for n in SIZES:
        walks = audit(n, CASES, ("off", "on"), label="curve")
        for name in CASES:
            off, on = [row for row in walks if row["case"] == name]
            assert off["mode"] == "off" and on["mode"] == "on"
            assert off["first_scored_depth"] == on["first_scored_depth"]
            assert off["certificate_depth"] == on["certificate_depth"]
            off_trace, on_trace = (lines(Path(row["trace"]["path"])) for row in (off, on))
            cuts = []
            for a, b in zip(off_trace, on_trace, strict=True):
                same = ("depth", "decided", "priority", "choice", "domain_mask",
                        "child_decided", "child_priority", "certificate")
                assert all(a[key] == b[key] for key in same)
                original = {(row["arm"], row["selected"]) for row in a["choices"]}
                retained = {(row["arm"], row["selected"]) for row in b["choices"]}
                rejected = set(map(tuple, b["reach_cut_arms"]))
                assert retained <= original and original - retained == rejected
                if a["other_tied_siblings"] and a["depth"] < off["first_scored_depth"]:
                    cuts.append(dict(parent_depth=a["depth"], removed=b["reach_cut_arms"]))
            assert sum(len(row["removed"]) for row in cuts) == (
                off["pre_score_ties"] - on["pre_score_ties"])
            cases.append(dict(n=n, case=name, off=off, on=on, tied_siblings=cuts))
        checkpoint(f"TIES_{n}", status="COMPLETE", cases=[row for row in cases if row["n"] == n])
    fits = {}
    for mode in ("off", "on"):
        x = [row["n"] for row in cases]
        y = [row[mode]["pre_score_ties"] for row in cases]
        fit = linear_regression(x, y)
        fits[mode] = dict(ties_per_added_card=fit.slope, intercept=fit.intercept,
                         mean_pre_score_ms=1000*mean(row[mode]["mean_pre_score_seconds"] for row in cases))
    return checkpoint("TIES", status="COMPLETE",
                      summaries=[dict(n=row["n"], case=row["case"],
                                      off=row["off"]["pre_score_ties"], on=row["on"]["pre_score_ties"],
                                      depth=row["off"]["first_scored_depth"],
                                      off_mean_ms=1000*row["off"]["mean_pre_score_seconds"],
                                      on_mean_ms=1000*row["on"]["mean_pre_score_seconds"],
                                      reach_cuts=row["on"]["reach"]["cuts"]) for row in cases],
                      fits=fits, removed_ties=sum(len(tie["removed"]) for row in cases
                                                for tie in row["tied_siblings"]))


def search(tag, settings, cap, selection, *, partial_panel=False):
    from rp1463_runtime import GRACE

    # Stop adding lower-priority pairs when there is insufficient time for a full cap.
    remaining = list(settings)
    selected = []
    for start_index in range(0, len(remaining), 2):
        if not can_fit((start_index//2+1)*(cap+GRACE)+30):
            break
        selected.extend(remaining[start_index:start_index+2])
    if not partial_panel and len(selected) != len(remaining):
        raise TimeoutError(f"{tag} needs {(len(remaining)+1)//2*(cap+GRACE)} awake seconds")
    jobs = [job(f"{tag}_{n}_{name}", n, name, cap, BINARY, "--reach") for n, name in selected]
    timings = children(jobs) if jobs else {}
    checkpoint(tag.upper() + "_SEALED", status="SEALED", timings=timings,
               outputs={label: seal(label) for label in timings}, omitted=remaining[len(selected):])
    results = {}
    for (label, _, _), (n, name) in zip(jobs, selected, strict=True):
        timing = timings[label]
        native = load(native_path(label)) if native_path(label).is_file() else {}
        reach = load(native_path(label, ".reach.json")) if native_path(label, ".reach.json").is_file() else {}
        evaluable = (timing["returncode"] == 0 and not timing["watchdog"] and
                     native.get("status") in ("ALL", "CAPPED", "UNSAT", "BEAM_EXHAUSTED"))
        packet, truth, _ = case(n, name)
        scores = dict(C1=None, readable=None)
        if evaluable:
            assert native["frontier_cap"] == F1 or not native["root_consistent"]
            scores = grade(label, packet, truth, cap, native, selection)
        pick = scores["C1"]
        passed = bool(truth and pick and pick["correct"] >= MIN_CORRECT and
                      pick["reencrypted_messages"] == 9 and
                      pick["correct"] + len(pick["equivalent_differences"]) == 1027)
        fields = ("expanded", "frontier_cap", "frontier_peak", "certified_completions",
                  "distinct_texts", "beam_pruned", "first_certificate_seconds", "maximum_depth",
                  "root_seconds", "scored_enqueues", "elapsed_seconds", "status")
        results[f"{n}_{name}"] = dict(n=n, case=name, evaluable=evaluable, cap=cap, reach=reach,
                                      null_clean=evaluable and truth is None and pick is None,
                                      passed=passed, watchdog=timing["watchdog"],
                                      peak_rss_bytes=timing["peak_rss_bytes"], **scores,
                                      **{key: native.get(key) for key in fields})
    return results, remaining[len(selected):]


def panel(n, rules):
    begin(f"PANEL_{n}")
    cases, omitted = search(f"panel_{n}", [(n, name) for name in rules["case_order"]],
                            rules["seconds"], load(OUT / "FREEZE.json")["selection"],
                            partial_panel=True)
    passing = sum(cases.get(f"{n}_{name}", {}).get("passed", False) for name in CASES)
    null_clean = cases.get(f"{n}_null", {}).get("null_clean")
    status = "PASS" if passing >= 3 and null_clean else "INCOMPLETE" if omitted else "FAIL"
    return checkpoint(f"PANEL_{n}", status=status, passing=passing, null_clean=null_clean,
                      cases=cases, omitted=omitted, n=n)


def stage2():
    begin("STAGE2")
    freeze = frozen()
    curve = tie_curve()
    pilot = freeze["pilot"]
    results, omitted = search("pilot", pilot["cases"], pilot["seconds"], freeze["selection"])
    assert not omitted
    regressions = [name for name in ("en0", "fi0") if not (
        (pick := results[f"29_{name}"]["C1"]) and pick["correct"] == 1027 and
        pick["reencrypted_messages"] == 9)]
    truth_cuts = sum(row["reach"].get("truth_cuts", 0) for row in results.values())
    half = [row["case"] for row in curve["summaries"]
            if row["n"] == 31 and row["off"] > 0 and 2*row["on"] <= row["off"]]
    advances = {}
    for name, depth in pilot["first_scored_depths"].items():
        trial = results[f"31_{name}"]
        score = trial["reach"].get("truth_first_scored_seconds", -1)
        advances[name] = (trial["evaluable"] and 0 <= score <= pilot["seconds"]
                          and trial["reach"]["truth_first_scored_depth"] == depth)
    all_complete = all(row["evaluable"] for row in results.values())
    passed = all_complete and not regressions and not truth_cuts and (len(half) >= 2 or any(advances.values()))
    checkpoint("STAGE2", status="PASS" if passed else "STOP", cases=results,
               regressions=regressions, half=half, advances=advances, truth_cuts=truth_cuts,
               curve=pin(OUT / "TIES.json"))
    begin("STAGE3")
    if not passed:
        checkpoint("STAGE3", status="WITHHELD", reason="Frozen Stage 2 progression gate failed",
                   matched_31_null="withheld with panel")
        return
    rules = freeze["panel"]
    primary = panel(31, rules)
    rung = None
    if primary["status"] == "PASS" and HARD-elapsed() >= 2400:
        rung = panel(33, rules)
    checkpoint("STAGE3", status=primary["status"], panel_31=pin(OUT / "PANEL_31.json"),
               panel_33=pin(OUT / "PANEL_33.json") if rung else None,
               largest_passed=(33 if rung and rung["status"] == "PASS" else
                               31 if primary["status"] == "PASS" else 29))


def manifest():
    files = [path for folder in ("inputs", "outputs") for path in (WORK / folder).iterdir()
             if path.is_file()]
    files.extend(path for path in (BINARY, BINARY.with_suffix(".cpp")) if path.is_file())
    files = [pin(path) for path in sorted(files)]
    run = load(OUT / "START.json")
    checkpoint("BULK_MANIFEST", status="COMPLETE", files=files,
               total_bytes=sum(row["bytes"] for row in files), start=run,
               regeneration=[
                   "/Users/vycdev/eyeloop/venv/bin/python -B scripts/rp1463_run.py stage0",
                   "/Users/vycdev/eyeloop/venv/bin/python -B scripts/rp1463_run.py stage1",
                   "/Users/vycdev/eyeloop/venv/bin/python -B scripts/rp1463_run.py stage2",
               ],
               dependencies=["macOS Apple Silicon", "Apple clang++ with C++17", "Python 3.12 with numpy",
                             "1457 F1 build and plants", "1461 rules-off trace", "1412 C1 language tables",
                             "1443 seven-card toy receipts"],
               inputs=pin(OUT / "PINS.json"),
               seeds=pin(HISTORY / "PLANTS.json"),
               deterministic="Inputs, toy seeds and planted-path counts reproduce. Timed node counts, times, RSS and timed output hashes can vary.")
    checkpoint("STAGE4", status="COMPLETE",
               report=pin("notes/REACHPRUNE31_20261119.md"),
               pending=pin("notes/pending/step1463_IDEAS_ROWS.md"),
               bulk=pin(OUT / "BULK_MANIFEST.json"))


def main():
    for sig in (signal.SIGINT, signal.SIGTERM):
        signal.signal(sig, interrupt)
    command, = sys.argv[1:]
    if command == "stage0":
        start_run()
    try:
        actions = {"stage0": stage0, "stage1": stage1, "stage2": stage2,
                   "closeout_start": lambda: begin("STAGE4"), "manifest": manifest}
        actions[command]()
    except Exception as exc:
        checkpoint(command.upper(), status="ERROR", error=repr(exc))
        raise


if __name__ == "__main__":
    main()
