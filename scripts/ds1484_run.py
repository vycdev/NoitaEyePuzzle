"""Run the paired 29–31-card L1249 puzzle experiments."""
from collections import Counter, deque
import copy
from dataclasses import asdict, replace
from pathlib import Path
import random
import subprocess
import sys

from ds1484_watch import GIB, Job, OUT, PYTHON, WORK, checkpoint, initialize_clock, remaining, setup, supervise

setup()

from cl1466_engine import LayoutCase, load_case
from ds1484_frontgrade import definitions, grade as grade_frontier, rules_pin
from ds1484_packets import ASSETS, encrypt, graph, legal_row, render, replay
from lb1394_common import LENGTHS, PREFIXES, awake, parse_packet
from sc1409_replay_io import native_input, pin, read, text_hash, verify, write


DC = Path("results/deckclause_1483_20261119")
DL = Path("results/deckladder2_1457_20261119")
FG = Path("results/freshgate716c_1412_20261118")
CLAUSE_COMMIT = "536f02672d26a819ffb93251c0ad83aba81a241a"
FRONTIER_COMMIT = "97082383247d8b39f3020dca23e70e9b0d3037fd"
FRONTIER = Path("generated/dlb1457/dlb1457")
ROOT_EXPORT = Path("generated/dc1483/root_export")
PANEL = ("en0", "en1", "fi0", "fi1")
PILOT = ("en0", "fi0")
RUNGS = (0, 1, 2, 4, 8, 16)
CAP = 1200
TEXT_LIMIT = 400
MINIMUM = 1007
ENGINES = ("F2", "clause")


def inpath(label):
    return WORK / "inputs" / f"{label}.json"


def answerpath(label):
    return WORK / "answers" / f"{label}.json"


def output(label, suffix=""):
    return WORK / "outputs" / f"{label}.json{suffix}"


def rootpath(label):
    return WORK / "inputs" / f"{label}.root.json"


def git_bytes(revision, path):
    return subprocess.check_output(["git", "show", f"{revision}:{path}"], timeout=25)


def committed(revision, path):
    assert git_bytes(revision, path) == Path(path).read_bytes(), path
    return pin(path)


def checked(spec):
    return read(verify(spec)["path"])


def model():
    base = definitions("scripts/tq1283_common.py",
                       {"readers", "inverse", "defect", "legal", "keygen", "encrypt", "decrypt"},
                       dict(random=random))
    base.update(definitions("scripts/fg1389_run.py", {"match_null"}, dict(copy=copy, random=random)))
    return base


def as_case(packet):
    n, a = packet["n"], packet["a"]
    language = packet["language"]
    assert packet["readers"] == [n*x//a for x in range(a)]
    assert a == 27 and language in ("en", "fi")
    assert tuple(map(len, packet["ciphertext"])) == tuple(map(len, packet["crib"])) == LENGTHS
    return LayoutCase(n, a, {}, {0: list(range(n))}, packet["ciphertext"], packet["crib"],
                      str(ASSETS / f"lm_{language}.bin"), str(ASSETS / f"S_{language}.bin"), packet["readers"])


def wrong_key(packet, truth, donor):
    for letter, row in enumerate(donor["T"][1:], start=1):
        if row == truth["T"][letter]:
            continue
        assert legal_row(row, letter, packet["readers"], packet["n"])
        bad = dict(truth, T=truth["T"][:])
        bad["T"][letter] = row
        wrong = encrypt(truth["plaintext"], truth["q"], bad["T"], packet["readers"])
        for b, k in enumerate(PREFIXES):
            for i in range(k):
                if wrong[b][i] != packet["ciphertext"][b][i]:
                    return bad, letter, (b, i)
    raise RuntimeError("No replacement row contradicts the supplied prefix")


def batch(jobs):
    def lane(queue):
        for job in queue:
            print("Starting", job.name, flush=True)
            yield job

    queues = [jobs[i::2] for i in range(min(2, len(jobs)))]
    if queues:
        supervise(**{str(i): lane(queue) for i, queue in enumerate(queues)})
    return {job.name: read(WORK / "outputs" / f"{job.name}.timing.json") for job in jobs}


def root_job(label):
    case = load_case(inpath(label))
    sizes = [next((i for i, value in enumerate(row) if value is None), len(row)) for row in case.crib]
    prefix = replace(case, crib=[row[:k] for row, k in zip(case.crib, sizes, strict=True)],
                     ciphertext=[row[:k] for row, k in zip(case.ciphertext, sizes, strict=True)])
    path = WORK / "inputs" / f"{label}.root.txt"
    native_input(prefix, path, 60)
    return Job(f"root_{label}", 60, lambda _: [ROOT_EXPORT, path, rootpath(label), "root"])


def roots(labels):
    times = batch([root_job(label) for label in labels])
    result = {}
    for label in labels:
        row = read(rootpath(label))
        case = load_case(inpath(label))
        assert row["status"] in ("ROOT_COMPLETE", "UNSAT")
        timing = times[f"root_{label}"]
        assert timing["watchdog"] is None
        if row["status"] == "ROOT_COMPLETE":
            masks = row["root_domains"]
            assert len(masks) == (graph(case.packet())[0] + case.a) * case.n
            assert all(0 < mask < 1 << case.n for mask in masks)
        result[label] = dict(root=pin(rootpath(label)), timing=timing)
    return result


def historical():
    raw = read(DL / "PLANTS.json")["sizes"]["31"]
    opened29 = {row["case"]: row for row in read(DL / "STAGE0.json")["opened"]}
    data = {}
    for name in PANEL:
        item = raw[name]
        p31, a31 = checked(item["packet"]), checked(item["key"])
        assert len(replay(p31, a31)) == 1027
        item29 = opened29[name]
        p29_raw = parse_packet(Path(verify(item29["input"])["path"]))
        a29 = checked(item29["answer"])
        p29 = dict(n=29, a=27, readers=[29*x//27 for x in range(27)],
                   language=p29_raw["language"], ciphertext=list(map(list, p29_raw["ciphertext"])),
                   crib=[[None if x == -1 else x for x in row] for row in p29_raw["crib"]])
        assert len(replay(p29, a29)) == 1027
        assert a29["source_id"] == a31["source_id"] and a29["plaintext"] == a31["plaintext"]
        data[name] = (p29, a29, p31, a31)
    return data


def packet_from(text, key, n, language, generator):
    c = generator["encrypt"](text, key, n)
    assert generator["decrypt"](c, key, n) == text
    assert all(x != y for row in c for x, y in zip(row, row[1:]))
    return dict(n=n, a=27, readers=generator["readers"](n), language=language, ciphertext=c,
                crib=[row[:k] + [None]*(len(row)-k) for row, k in zip(text, PREFIXES, strict=True)])


def save_practice(label, packet, answer=None):
    raw_path = WORK / "inputs" / f"{label}.raw.json"
    write(raw_path, packet)
    case = as_case(packet)
    write(inpath(label), asdict(case) | {"moves": list(case.moves.items()), "names": list(case.names.items())})
    if answer is not None:
        write(answerpath(label), answer)
    return dict(raw=pin(raw_path), clause=pin(inpath(label)),
                answer=pin(answerpath(label)) if answer is not None else None)


def stage0():
    initialize_clock()
    checkpoint("STAGE0_START", status="RUNNING")
    assert remaining() > 1200
    pinned1483 = read(DC / "PINS.json")
    clause_files = [Path(x["path"]) for x in pinned1483["sources"]]
    clause_files += [Path(f"scripts/{name}") for name in (
        "dc1483_engine.py", "dc1483_lean.py", "tq1283_common.py", "fg1389_run.py")]
    clause_files += [DC / name for name in ("PINS.json", "ROOT_BUILD.json", "STAGE1.json", "STAGE1_PILOT_INPUTS.json")]
    sources = [committed(CLAUSE_COMMIT, path) for path in clause_files]
    sources += [committed(FRONTIER_COMMIT, DL / name) for name in ("BUILDS.json", "STAGE0.json")]
    sources += [committed(CLAUSE_COMMIT, DL / "PLANTS.json")]
    frontier_spec = next(row for row in read(DL / "BUILDS.json")["files"] if row["path"] == str(FRONTIER))
    frontier_source = next(row for row in read(DL / "BUILDS.json")["files"] if row["path"] == str(FRONTIER) + ".cpp")
    root_build = read(DC / "ROOT_BUILD.json")
    selection = rules_pin()
    assert selection == read(DL / "STAGE0.json")["selection"]
    checkpoint("PINS", status="VERIFIED", clause_commit=CLAUSE_COMMIT, frontier_commit=FRONTIER_COMMIT,
               sources=sources, frontier=verify(frontier_spec), frontier_source=verify(frontier_source),
               root_export=verify(root_build["binary"]), root_source=verify(root_build["source"]["copied"]),
               score_assets=[verify(spec) for spec in pinned1483["score_assets"]], C1=selection)
    plans = {name: dict(key_seed=14_840_003_000 + i, frontier_seed=1_484_003_000 + i)
             for i, name in enumerate(PANEL)}
    plans["null"] = dict(shuffle_seed=14_841_003_000, frontier_seed=1_484_003_004)
    checkpoint("PLAN", status="FROZEN", cards=30, seeds=plans, known=list(PREFIXES),
               model="L1249 with a reset for each message and supplied floor(30*x/27) readers",
               cap_seconds=CAP, cap_distinct=TEXT_LIMIT, pilot=list(PILOT), engines=list(ENGINES),
               frontier_slots=6430, minimum_characters=MINIMUM,
               progression="Continue only if a pilot engine yields a full certificate; pass requires >=3/4 under C1 plus silent null on one engine.",
               diagnosis="Add the first k hidden letters in message order, k total across nine messages, and stop at the first independently replayed certificate. No oracle data enters practice.")
    archive, generator = historical(), model()
    inputs = {}
    for name in PANEL:
        _, _, _, original = archive[name]
        key, rejection_counts = generator["keygen"](plans[name]["key_seed"], 30)
        text = original["plaintext"]
        packet = packet_from(text, key, 30, name[:2], generator)
        truth = dict(key, plaintext=text, source_id=original["source_id"])
        assert len(replay(packet, truth)) == 1027
        inputs[name] = dict(save_practice(f"dev30_{name}", packet, truth),
                            row_rejections=rejection_counts, source_id=truth["source_id"],
                            plaintext_sha256=text_hash(text), exact_messages=9)
        if name == "en0":
            null, attempts = generator["match_null"](packet, plans["null"]["shuffle_seed"])
            for old, new, k in zip(packet["ciphertext"], null["ciphertext"], PREFIXES, strict=True):
                assert old[:k] == new[:k] and Counter(old[k:]) == Counter(new[k:])
                assert old[k:] != new[k:] and all(x != y for x, y in zip(new[k-1:], new[k:]))
            inputs["null"] = dict(save_practice("dev30_null", null), attempts=attempts)
    checkpoint("INPUTS", status="READY", cases=inputs, paired_29_31_texts=4, physical_messages=36)
    known_output, toy_output = output("known30"), output("toys")
    checks = batch([
        Job("known30", 180, lambda _: [PYTHON, "-B", "scripts/ds1484_checks.py", "known", known_output,
                                      inpath("dev30_en0"), answerpath("dev30_en0"), answerpath("dev30_en1")]),
        Job("toys", 300, lambda _: [PYTHON, "-B", "scripts/ds1484_checks.py", "toys", toy_output,
                                    inpath("dev30_en0")]),
    ])
    known, toys = read(known_output), read(toy_output)
    assert known["truth"] == "SAT" and known["wrong_legal_row"] == "UNSAT" and known["reencrypted_messages"] == 9
    assert Counter(x["n"] for x in toys["cases"]) == {7: 6, 9: 6}
    assert all(row["watchdog"] is None for row in checks.values())
    checkpoint("STAGE0", status="PASS", paired_historical_texts=4, fresh_keys_reencrypting_all_nine=4,
               known=known, toys=toys, timing=checks)


def clause_job(label, packet_label, cap, limit=TEXT_LIMIT, rejected_limit=None):
    script = "scripts/dc1483_engine.py" if rejected_limit is None else "scripts/ds1484_diagnostic.py"
    extras = [] if rejected_limit is None else [rejected_limit]
    return Job(label, cap, lambda start: [
        PYTHON, "-B", script, inpath(packet_label), rootpath(packet_label), output(label),
        start + cap - 0.8, limit, start, *extras,
    ])


def diagnostic_grade(job, timing, packet):
    raw = read(output(job.name))
    first = next(iter(raw["certificates"]), None)
    first_time = None
    if first is not None:
        assert len(replay(packet, first["witness"])) == 1027
        first_time = raw["solver_startup_seconds"] + first["seconds"]
        assert first_time <= job.cap and first["peak_rss_bytes"] < 4 * GIB
    return dict(status=raw["status"], first_certificate_seconds=first_time,
                first_model_seconds=raw.get("first_model_seconds"), conflicts=raw.get("sat", {}).get("conflicts"),
                models=raw.get("complete_sat_models"), rejected_models=raw.get("rejected_partial_models"),
                peak_rss_bytes=timing["peak_rss_bytes"], budget_seconds=job.cap,
                watchdog=timing["watchdog"], timing=timing, output=pin(output(job.name)))


def stage1():
    assert read(OUT / "STAGE0.json")["status"] == "PASS"
    start = awake()
    deadline = start + 35 * 60
    assert remaining() > 35 * 60
    checkpoint("STAGE1_START", status="RUNNING", cap_per_rung=300, oracle_letters_total=list(RUNGS))
    archive = historical()
    trace_label = "trace31_fi0"
    fi_packet = archive["fi0"][2]
    save_practice(trace_label, fi_packet)
    receipt1483 = read(DC / "STAGE1.json")["cases"]["fi0"]["clause"]
    archived_fi = checked(receipt1483["output"])
    jobs = [(clause_job(trace_label, trace_label, CAP, limit=1, rejected_limit=3), fi_packet)]
    for k in RUNGS:
        for name, packet, truth in (("oracle31_en1", *archive["en1"][2:]),
                                    ("oracle29_en0", *archive["en0"][:2])):
            oracle = copy.deepcopy(packet)
            left = k
            for crib, planted in zip(oracle["crib"], truth["plaintext"], strict=True):
                for index, value in enumerate(crib):
                    if value is None and left:
                        crib[index] = planted[index]
                        left -= 1
            assert not left and sum(x is not None for row in oracle["crib"] for x in row) == 449 + k
            label = f"{name}_k{k}"
            save_practice(label, oracle)
            jobs.append((clause_job(label, label, 300, limit=1), oracle))
    ready = roots([job.name for job, _ in jobs])
    root_fi = read(rootpath(trace_label))
    pinned_root = checked(read(DC / "STAGE1_PILOT_INPUTS.json")["pilot_roots"]["opened31_fi0"]["root"])
    assert root_fi["root_domains"] == pinned_root["root_domains"]
    checkpoint("ORACLE_INPUTS", status="READY", roots=ready, fi0_root_masks_equal_1483=True)

    queue, rows, dropped = deque(jobs), {}, []

    def lane():
        while queue:
            job, packet = queue.popleft()
            if awake() + job.cap + 4 > deadline:
                dropped.append(job.name)
                continue
            print("Starting", job.name, flush=True)
            timing = yield job
            rows[job.name] = diagnostic_grade(job, timing, packet)
            if job.name == trace_label:
                replayed = read(output(trace_label))
                comparable = ("initial_cnf", "current_cnf", "topology", "learned_path_clause_lengths",
                              "deepest_model_replay_by_message", "complete_sat_models", "rejected_partial_models")
                match = {field: replayed.get(field) == archived_fi.get(field) for field in comparable}
                rows[job.name].update(reproduces_archived_trajectory=all(match.values()),
                                      archived_checks=match, failures=replayed.get("rejection_trace"),
                                      archived_first_model_seconds=archived_fi["first_model_seconds"],
                                      archive=receipt1483["output"])
            checkpoint("STALL_" + job.name, **rows[job.name])

    supervise(first=lane(), second=lane())
    fi0_failure_audit()
    checkpoint("STAGE1", status="COMPLETE" if not dropped else "STAGE_TIME_LIMIT",
               stage_awake_seconds=awake()-start, reports=list(rows), dropped=dropped,
               oracle_letters_unit="k total, in message order after the supplied prefixes",
               fi0_1483_replayed=rows.get(trace_label, {}).get("reproduces_archived_trajectory"))


def fi0_failure_audit():
    """Recover the archived third model's first failure if the replay was slower."""
    path = OUT / "STALL_trace31_fi0.json"
    trace = read(path)
    archived = checked(trace["archive"])
    observed = trace["failures"]
    raw = checked(trace["output"])
    assert raw["initial_cnf"] == archived["initial_cnf"]
    assert raw["policy"] == archived["policy"]
    assert raw["complete_sat_models"] == raw["rejected_partial_models"] == len(observed)
    observed_max_lengths = [max((row["replayed_lengths"][i] for row in observed), default=0) for i in range(9)]
    archived_max_lengths = archived["deepest_model_replay_by_message"]
    assert all(a <= b for a, b in zip(observed_max_lengths, archived_max_lengths, strict=True))
    observed_explanations = Counter(raw["learned_path_clause_lengths"])
    archived_explanations = Counter(archived["learned_path_clause_lengths"])
    assert observed_explanations <= archived_explanations
    first = [dict(model=row["model"], first=row["failures"][0], method="direct replay") for row in observed]
    missing_exact, remaining_failure_count = [], 0
    absent = archived["complete_sat_models"] - len(observed)
    if absent == 1:
        remaining_failure_count = sum((archived_explanations - observed_explanations).values())
        missing_exact = [[i, archived_max + 1] for i, (observed_max, archived_max, total) in enumerate(
            zip(observed_max_lengths, archived_max_lengths, LENGTHS, strict=True), 1)
            if observed_max < archived_max < total]
        if missing_exact and missing_exact[0][0] == 1:
            first.append(dict(model=archived["complete_sat_models"], first=missing_exact[0],
                              method="deduced from the archived per-message maximum and two reproduced models"))
    checkpoint("FI0_REPLAY_ANALYSIS", status="COMPLETE" if len(first) == 3 else "PARTIAL",
               first_failures=first, archived_model_count=archived["complete_sat_models"],
               observed_max_lengths=observed_max_lengths, archived_max_lengths=archived_max_lengths,
               direct_trace_matches_all_archived_aggregates=trace["reproduces_archived_trajectory"],
               inferred_failures=missing_exact, inferred_model_failure_count=remaining_failure_count,
               final_conflicts_replay=raw["sat"]["conflicts"], final_conflicts_archive=archived["sat"]["conflicts"])


def frontier_job(label, packet, seed, cap=CAP):
    # The pinned best-first loop counts one survivor per distinct traced text.
    # Use its existing survivor limit to cap that pool at 400 and leave a small
    # margin for its final snapshot before the parent watchdog reaps it.
    path = render(label, packet, cap - 1.5, seed, text_limit=TEXT_LIMIT)
    return Job(label, cap, lambda _: [FRONTIER, path, output(label), "--frontier-6430"])


def seal_job(job, timing):
    paths = (output(job.name), output(job.name, ".certificates.jsonl"), output(job.name, ".texts.jsonl"),
             output(job.name, ".expansions.jsonl"), output(job.name, ".observation.json"))
    return dict(timing=timing, files=[pin(path) for path in paths if path.is_file()])


def graded_frontier(job, timing, packet, truth):
    from ds1484_frontgrade import lines

    raw = read(output(job.name))
    acceptable = raw["status"] in ("ALL", "UNSAT", "BEAM_EXHAUSTED", "CAPPED", "SAT")
    complete = timing["returncode"] == 0 and timing["watchdog"] is None and acceptable
    witnesses = lines(output(job.name, ".texts.jsonl"))
    metas_file = output(job.name, ".certificates.jsonl")
    metas = lines(metas_file) if metas_file.is_file() else []
    assert len(witnesses) == len(metas) == raw["distinct_texts"] == raw["certified_completions"] <= TEXT_LIMIT
    if raw["root_consistent"]:
        assert raw["frontier_cap"] == 6430
    if raw["status"] == "SAT":
        assert len(witnesses) == TEXT_LIMIT
    scores = grade_frontier(job.name, packet, truth, job.cap, read(OUT / "PINS.json")["C1"])
    picked = scores["C1"]
    first = min((row["seconds"] for row in metas if row["seconds"] <= job.cap), default=None)
    if first is not None:
        assert abs(first - raw["first_certificate_seconds"]) < 0.05
    passed = bool(complete and truth is not None and picked and
                  picked["correct"] >= MINIMUM and picked["reencrypted_messages"] == 9)
    clean = complete and picked is None and scores["readable"] == 0 if truth is None else None
    return dict(status=raw["status"], certificates=scores["eligible_distinct"], first_certificate_seconds=first,
                best_correct=scores["best_retained_correct"], C1=picked, pass_98=passed,
                null_clean=clean, readable=scores["readable"], nodes=raw["nodes"],
                evictions=raw["beam_pruned"], peak_rss_bytes=timing["peak_rss_bytes"],
                native_seconds=raw["elapsed_seconds"], timing=timing, evaluable=complete)


def graded_clause(job, timing, packet, truth):
    from lr1434_score import Model, select

    raw = read(output(job.name))
    startup = raw.get("solver_startup_seconds", 0)
    candidates = [row for row in raw["certificates"] if
                  row["seconds"] + startup <= job.cap and row["peak_rss_bytes"] < 4 * GIB]
    assert len(candidates) <= TEXT_LIMIT
    reference = replay(packet, truth) if truth is not None else None
    decoded = [replay(packet, row["witness"]) for row in candidates]
    assert all(text_hash(row["witness"]["plaintext"]) == row["text_sha256"] for row in candidates)
    assert len(set(decoded)) == len(candidates)
    # The pinned clause grader evaluates the last atomic on-budget pool,
    # including time-watchdog exits. A memory-watchdog exit invalidates it.
    complete = timing["reaped"] and (timing["returncode"] == 0 or timing["watchdog"] == "time")
    chosen = None
    readable = 0
    best = None
    if candidates:
        selection, scores = select(Model(as_case(packet)), candidates, read(DC / "PINS.json")["scoring_rule"]["thresholds"])
        readable = sum(row["old4"] >= -2.46 for row in scores)
        residuals = [None if reference is None else
                     [i for i, (left, right) in enumerate(zip(text, reference, strict=True)) if left != right]
                     for text in decoded]
        if reference is not None:
            best = max(len(reference) - len(row) for row in residuals)
        index = selection["C1"]
        if index is not None:
            chosen = dict(scores[index], correct=None if reference is None else len(reference)-len(residuals[index]),
                          residual_positions=residuals[index], equivalent=reference is not None,
                          exact_messages=9, seconds=candidates[index]["seconds"] + startup)
    passed = bool(complete and truth is not None and chosen and chosen["correct"] >= MINIMUM)
    clean = complete and chosen is None and readable == 0 if truth is None else None
    return dict(status=raw["status"], certificates=len(candidates),
                first_certificate_seconds=(candidates[0]["seconds"] + startup if candidates else None),
                best_correct=best, C1=chosen, pass_98=passed, null_clean=clean, readable=readable,
                conflicts=raw.get("sat", {}).get("conflicts"), first_model_seconds=raw.get("first_model_seconds"),
                models=raw.get("complete_sat_models"), rejected_models=raw.get("rejected_partial_models"),
                peak_rss_bytes=timing["peak_rss_bytes"], native_seconds=raw["elapsed"] + startup,
                timing=timing, evaluable=complete)


def score_panel(prefix, names, engines):
    rows = {}
    for name in names:
        packet_label = f"{prefix}_{name}"
        packet = read(WORK / "inputs" / f"{packet_label}.raw.json")
        truth = None if name == "null" else read(answerpath(packet_label))
        rows[name] = {}
        for engine in engines:
            label = f"{prefix}_{engine}_{name}"
            timing = read(WORK / "outputs" / f"{label}.timing.json")
            shell = Job(label, CAP, None)
            grader = graded_frontier if engine == "F2" else graded_clause
            rows[name][engine] = grader(shell, timing, packet, truth)
            print(label, rows[name][engine]["status"], "certificates", rows[name][engine]["certificates"], flush=True)
    return rows


def launch_panel(prefix, names, engines, seeds):
    packet_labels = [f"{prefix}_{name}" for name in names]
    root_receipts = roots(packet_labels) if "clause" in engines else {}
    jobs = []
    for name in names:
        packet_label = f"{prefix}_{name}"
        packet = read(WORK / "inputs" / f"{packet_label}.raw.json")
        assert sum(x is not None for row in packet["crib"] for x in row) == 449
        assert len(set(map(tuple, packet["crib"]))) > 1 and packet["n"] == 30
        for engine in engines:
            label = f"{prefix}_{engine}_{name}"
            job = (frontier_job(label, packet, seeds[name]["frontier_seed"]) if engine == "F2"
                   else clause_job(label, packet_label, CAP))
            jobs.append(job)
    timings = batch(jobs)
    return dict(roots=root_receipts, solver_outputs={job.name: seal_job(job, timings[job.name]) for job in jobs})


def stage2():
    assert read(OUT / "STAGE1.json")["status"] in ("COMPLETE", "STAGE_TIME_LIMIT")
    assert remaining() > 2 * CAP + 240
    checkpoint("STAGE2_START", status="RUNNING", cards=30, caps=dict(seconds=CAP, distinct=TEXT_LIMIT),
               frontier=6430, known=449, pilot=list(PILOT))
    seeds = read(OUT / "PLAN.json")["seeds"]
    sealed = launch_panel("dev30", PILOT, ENGINES, seeds)
    checkpoint("STAGE2_PILOT_SEAL", status="SEALED", **sealed)
    rows = score_panel("dev30", PILOT, ENGINES)
    any_cert = any(cell["certificates"] for cases in rows.values() for cell in cases.values())
    checkpoint("STAGE2_PILOT", status="CONTINUE" if any_cert else "STOP_ZERO_CERTIFICATES", cases=rows)
    if not any_cert:
        return checkpoint("STAGE2", status="STOP_ZERO_CERTIFICATES", cases=rows, passing_engines=[],
                          unrun=[name for name in (*PANEL, "null") if name not in PILOT])
    rest = tuple(name for name in (*PANEL, "null") if name not in PILOT)
    assert remaining() > 3 * CAP + 240
    sealed = launch_panel("dev30", rest, ENGINES, seeds)
    checkpoint("STAGE2_REMAINDER_SEAL", status="SEALED", **sealed)
    rows.update(score_panel("dev30", rest, ENGINES))
    counts = {engine: sum(rows[name][engine]["pass_98"] for name in PANEL) for engine in ENGINES}
    passing = [engine for engine in ENGINES if counts[engine] >= 3 and rows["null"][engine]["null_clean"]]
    return checkpoint("STAGE2", status="PASS" if passing else "FAIL", cases=rows,
                      passing_engines=passing, pass_counts=counts, unrun=[])


def regrade2():
    """Apply the pinned snapshot policy to the existing sealed pilot and panel."""
    prior = read(OUT / "STAGE2.json")
    for name in ("STAGE2_PILOT_SEAL", "STAGE2_REMAINDER_SEAL"):
        path = OUT / f"{name}.json"
        if path.is_file():
            for cell in read(path)["solver_outputs"].values():
                for spec in cell["files"]:
                    verify(spec)
    names = tuple(name for name in (*PANEL, "null") if name in prior["cases"])
    rows = score_panel("dev30", names, ENGINES)
    counts = {engine: sum(rows[name][engine]["pass_98"] for name in PANEL if name in rows)
              for engine in ENGINES}
    passing = [engine for engine in ENGINES if counts[engine] >= 3 and rows["null"][engine]["null_clean"]]
    state = ("STOP_ZERO_CERTIFICATES" if prior["unrun"] else "PASS" if passing else "FAIL")
    changes = [dict(case=name, engine=engine, old=prior["cases"][name][engine]["pass_98"],
                    new=cell["pass_98"])
               for name, cells in rows.items() for engine, cell in cells.items()
               if cell["pass_98"] != prior["cases"][name][engine]["pass_98"]]
    checkpoint("STAGE2_GRADING_AUDIT", status="COMPLETE", changes=changes,
                       original_decision=prior["status"], final_decision=state,
                       rule="Use the last atomic on-budget clause snapshot when the time watchdog interrupts shutdown, as 1483 does. Fresh search was unnecessary.")
    return checkpoint("STAGE2", status=state, cases=rows, passing_engines=passing, pass_counts=counts,
                      unrun=prior["unrun"], previous_checkpoint_awake_seconds=prior["awake_seconds"],
                      grading_audit=pin(OUT / "STAGE2_GRADING_AUDIT.json"))


def cli():
    action, = sys.argv[1:]
    actions = dict(stage0=stage0, stage1=stage1, stage2=stage2, regrade2=regrade2,
                   fi0_failure_audit=fi0_failure_audit)
    actions[action]()


if __name__ == "__main__":
    cli()
