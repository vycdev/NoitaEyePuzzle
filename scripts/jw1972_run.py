"""Run the staged synthetic Separator16 copy-window experiment."""
from datetime import datetime, timezone
from importlib.metadata import version
import json
from pathlib import Path
import shutil
import signal
import subprocess
import sys

from ft1578_runtime import ROOT, awake, environment, free_disk, interruptible, pin, read, utc, verify, write
from jc1962_cases import replay
from jl1966_cases import at_zero, score
from jw1972_model import RETRACTION_LIMIT, SEGMENT_WIDTH, SHRINK_CONFLICTS, SHRINK_CPU, split_windows
from wj1969_cases import emit, packet
from wj1969_windows import agrees, equalities, project
import jl1966_run as prior
import wj1969_run as hard

OUT = ROOT / "results/softwindow_1972_20261128"
WORK = OUT / "generated"
OLD = hard.OUT
START = OUT / "START.json"
CAP = 900
PILOTS = ("EN1", "FI1")
LADDER = (24, 18, 12)
ORIGIN_SEEDS = "edd4bf2b9"
PARENT = hard.PARENT_INPUTS
CONTROLS = ("W4", "L1249", "shuffle", "wrong-pattern", "other-pilot-windows", "shuffle-detected")


def commit_bytes(commit, path):
    return subprocess.check_output(["git", "show", f"{commit}:{path.relative_to(ROOT)}"], cwd=ROOT, timeout=60)


def initialize(observed_utc):
    assert not START.exists()
    checked_utc = datetime.fromisoformat(utc())
    seen = datetime.fromisoformat(observed_utc).astimezone(timezone.utc)
    start = awake() - (checked_utc - seen).total_seconds()
    write(START, dict(start_utc=seen.isoformat(), start_awake=start, hard_awake_seconds=12600,
                      measured_by="macOS CLOCK_UPTIME_RAW, anchored to first UTC check",
                      disk_bytes=free_disk(), workers=2, cpu_per_case=CAP,
                      scope="Synthetic practice packets only"))


def checkpoint(label, **payload):
    row = dict(utc=utc(), awake_seconds=round(awake() - read(START)["start_awake"], 3),
               **payload)
    write(OUT / f"{label}.json", row)
    print(label, row["awake_seconds"], flush=True)
    return row


def stage(label, intake=False):
    start = read(START)["start_awake"]
    deadline = start + (1200 if intake else 12600 - 180)
    if awake() >= deadline:
        raise TimeoutError(f"No awake time remains for {label}")
    checkpoint(f"{label}_START", free_bytes=free_disk(), deadline_awake=deadline)
    return deadline


def configure():
    environment(WORK / "tmp")
    interruptible()
    prior.guard.WORK = WORK
    prior.guard.LAUNCHER = WORK / "limit"
    hard.WORK = WORK


def archived_worker(path):
    import jl1966_worker

    jl1966_worker.guard.WORK = WORK
    jl1966_worker.guard.check_limit()
    jl1966_worker.solve(Path(path), "first", "v2")


def launch_archive(args, log, deadline, cap):
    free_disk()
    if awake() >= deadline:
        raise TimeoutError("No awake time remains for the archived run")
    command = [str(WORK / "limit"), str(5 << 30), str(cap), sys.executable, "-B",
               __file__, "archived_worker", *map(str, args)]
    with log.open("xb") as output:
        child = subprocess.Popen(command, cwd=ROOT, stdout=output, stderr=subprocess.STDOUT)
    return dict(process=child, utc=utc(), start=awake(), peak=0, threads=0, stdout=log,
                cpu_outer=cap)


def pilot_answer(tag):
    path = PARENT / f"{tag}-answer.json"
    spec = read(PARENT.parent / "STAGE0.json")["plants"][tag]["answer"]
    verify(spec, path)
    raw = read(path)
    pilot = read(OLD / "PILOT_CIPHERTEXT.json")[tag]
    answer = raw | {"plaintext": project(raw["plaintext"], pilot["planted_windows"])}
    saved = OLD / "generated/pilot-evaluator" / f"{tag}-answer.json"
    if saved.exists():
        assert read(saved) == answer
    from wj1969_cases import physical
    assert physical(answer, hard.geometry()) == pilot["ciphertext"]
    return answer


def make_pilot_files(label, k, windows_for):
    files = {}
    pilots = read(OLD / "PILOT_CIPHERTEXT.json")
    patterns = read(OLD / "PILOT_PATTERNS.json")
    for tag, item in pilots.items():
        case = dict(n=83, width=16, reader_count=27, ciphertext=item["ciphertext"],
                    pattern=patterns[tag][str(k)], windows=windows_for(tag, item))
        files[tag] = emit(WORK / label / tag / "input.json", case)
    return files


def hard_batch(files, deadline):
    rows = hard.batch(files, deadline)
    for row in rows.values():
        domains = row["progress"].get("shape", {}).get("reader_domains", [])
        row["sites_bound"] = len(domains) if row["witness_count"] else domains.count(1)
        row["sites_bound_basis"] = "validated full key" if row["witness_count"] else (
            "singleton domains at crib preparation, a lower bound on forced sites")
    return rows


def intake():
    configure()
    end = stage("STAGE0", intake=True)
    plan = read(OLD / "FREEZE.json")
    sources = [verify(item) for item in plan["source"]]
    archive = read(OLD / "ARCHIVE_REPLAY.json")
    for item in read(prior.FREEZE)["source"]:
        verify(item)
    for item in archive["archived_sources"]:
        path = ROOT / "scripts" / Path(item["path"]).name
        assert path.read_bytes() == commit_bytes(archive["base"], path)
    source = ROOT / "scripts/jl1966_limit.c"
    subprocess.run(["clang", "-O2", str(source), "-o", str(WORK / "limit")],
                   check=True, timeout=60)
    subprocess.run(["clang", "-O2", "-dynamiclib", "-DSH1723_LIBRARY",
                    str(ROOT / "scripts/sh1723_limit.c"), "-o", str(WORK / "mf1956_vm.dylib")],
                   check=True, timeout=60)

    old_case = archive["case"]
    reference = read(prior.OUT / "K36_v2.json")["cases"]["EN1"]
    archived_packet = prior.frozen_packet(WORK / "archive", 36, "EN1")
    verify(old_case["input"], archived_packet)
    witness_candidates = [ROOT / row["witnesses"]["path"] for row in (
        old_case, reference, read(OLD / "WINDOWS_OFF.json")["cases"]["EN1"])]
    witness_path = next((p for p in witness_candidates if p.exists()), None)
    if witness_path is None:
        prior.guard.launch = launch_archive
        log = archived_packet.with_name("worker.log")
        proc = prior.guard.run_batch([("EN1", (archived_packet,), log, CAP)], end)["EN1"]
        assert proc["returncode"] == 0, proc
        witness_path = archived_packet.with_name("witnesses.json")
    witness_pin = verify(reference["witnesses"], witness_path)
    verify(old_case["witnesses"], witness_path)
    witness = read(witness_path)[0]
    replay(at_zero(read(archived_packet)), witness)

    core = read(OLD / "CORE_WITNESSES.json")["glyph_only_witnesses"]["EN1"]
    detect = read(OLD / "STAGE1.json")["cases"]["EN1"]["detected"]
    assert [detect[index] for index in core["core_ids"]] == core["window_ranges"]
    core_path = make_pilot_files("archive-core", 24, lambda tag, _item: (
        core["window_ranges"] if tag == "EN1" else []))["EN1"]
    from wj1969_model import chart, overlap_conflicts
    cipher = read(core_path)["ciphertext"]
    left, _, right, _, _ = core["union"]
    assert [cipher[left][t] for t in core["source_positions"]] == [core["source_glyph"]] * 2
    assert [cipher[right][t] for t in core["target_positions"]] == core["target_glyphs"]
    assert all(chart(cipher, window) for window in core["window_ranges"])
    assert list(overlap_conflicts(cipher, core["window_ranges"])) == [(0, 1)]
    row = hard_batch({"EN1": core_path}, end)["EN1"]
    assert row["status"] == "KEYLESS" and row["progress"]["window_core"] == [0, 1], row
    checkpoint("STAGE0_REPLAY", archived_36=dict(packet=pin(archived_packet), witness=witness_pin,
                   hash_matches=True, replayed_messages=len(witness["plaintext"])),
               archived_core=dict(source=pin(OLD / "CORE_WITNESSES.json"), archived_ids=core["core_ids"],
                                  case=row), frozen_sources_verified=len(sources))


def oracle():
    configure()
    end = stage("STAGE1")
    evaluator = WORK / "pilot-evaluator"
    for tag in PILOTS:
        emit(evaluator / f"{tag}-answer.json", pilot_answer(tag))
    all_rows = {}
    for k in (24, 18):
        cases = make_pilot_files(f"oracle-{k}", k, lambda _tag, item: item["planted_windows"])
        for tag, path in cases.items():
            assert agrees(read(evaluator / f"{tag}-answer.json")["plaintext"], equalities(read(path)["windows"]))
        rows = hard_batch(cases, end)
        for tag, row in rows.items():
            row["planted_pair_count"] = len(set(equalities(read(cases[tag])["windows"])))
            score(row, tag, evaluator)
            assert row["status"] in {"KEY", "KEYLESS", "CAPPED", "AWAKE_LIMIT", "AWAKE_LIMIT_BEFORE_START"}, row
        checkpoint(f"ORACLE_K{k}", cases=rows, reads=sum(row["read"] for row in rows.values()))
        all_rows[str(k)] = rows
    gate = any(row["read"] for row in all_rows["24"].values())
    checkpoint("STAGE1", cases=all_rows, oracle_24_gate=gate,
               status="PASS" if gate else "STOP_AT_ORACLE")


def launch_soft(args, log, deadline, cap):
    free_disk()
    if awake() >= deadline:
        raise TimeoutError("No awake time remains for the soft reader")
    command = [str(WORK / "limit"), str(5 << 30), str(cap), sys.executable, "-B",
               str(ROOT / "scripts/jw1972_worker.py"), str(WORK), *map(str, args)]
    with log.open("xb") as output:
        child = subprocess.Popen(command, cwd=ROOT, stdout=output, stderr=subprocess.STDOUT)
    return dict(process=child, utc=utc(), start=awake(), peak=0, threads=0, stdout=log,
                cpu_outer=cap)


def validate():
    assert read(OUT / "STAGE1.json")["oracle_24_gate"]
    configure()
    end = stage("STAGE2_VALIDATE")
    prior.guard.launch = launch_soft
    tests = WORK / "validation"
    tests.mkdir(exist_ok=True)
    toys = OUT / "TOYS.json"
    full = OUT / "KNOWN_KEY.json"
    jobs = [("toys", ("toys", toys), tests / "toys.log", 180),
            ("known-key", ("known-key", full, WORK / "pilot-evaluator/EN1-answer.json",
                            WORK / "oracle-24/EN1/input.json"), tests / "known-key.log", 180)]
    rows = prior.guard.run_batch(jobs, end)
    assert all(row["returncode"] == 0 for row in rows.values()), rows
    assert read(toys)["status"] == read(full)["status"] == "PASS"
    checkpoint("VALIDATION", cases=rows, toys=pin(toys), known_key=pin(full))


def freeze():
    configure()
    stage("STAGE2_FREEZE")
    from wj1969_windows import Detector

    assert read(OUT / "VALIDATION.json")
    Detector(WORK)
    old = read(OLD / "FREEZE.json")
    for item in old["source"]:
        verify(item)
    seed_path = OLD / "SEEDS.json"
    assert seed_path.read_bytes() == commit_bytes(ORIGIN_SEEDS, seed_path)
    names = ("PILOT_CIPHERTEXT.json", "PILOT_PATTERNS.json", "STAGE1.json", "DETECTOR_RULE.json",
             "DETECTOR_PACKETS.json", "SEEDS.json")
    inputs = [pin(OLD / name) for name in names]
    inputs += [old["frame"], old["source_plan"], *old["public_corpora"].values(), *old["control_inputs"]]
    assert verify(read(OLD / "STAGE1.json")["detection_ciphertexts"])
    for item in inputs:
        verify(item)
    checkpoint("FREEZE", solver="jw1972-v1", base="jc1969-v3",
               python=sys.version, python_sat=version("python-sat"), scipy=version("scipy"),
               compiler=prior.compiler_version(),
               source=[*old["source"], *(pin(ROOT / "scripts" / f"jw1972_{name}.py")
                                        for name in ("model", "run", "worker", "toys"))],
               runtime=[pin(WORK / name) for name in ("limit", "mf1956_vm.dylib", "eg1279_detector.dylib")],
               inputs=inputs, seed_commit=ORIGIN_SEEDS, ladder=LADDER, cpu_per_case=CAP,
               workers=2, max_segment_cells=SEGMENT_WIDTH, retractions_at_most=RETRACTION_LIMIT,
               core_shrink=dict(cpu_seconds=SHRINK_CPU, conflicts_per_probe=SHRINK_CONFLICTS,
                                order="highest trust first; keep on unproved deletion"),
               trust="ascending distance to the nearer parent-window edge, then shorter parent window, "
                     "then detector window index and segment offset",
               policy="Keep one selector per segment with guarded v3 glyph charts and overlap clauses. "
                      "Search all active assumptions and retract the least trusted member of each shrunk "
                      "proved core. Preserve learned clauses. The 40 CPU s warm horizon cap remains v2's. "
                      "Stop retraction after a valid full key; block and enumerate replay classes under the "
                      "retained subset. Every class must physically replay. Controls stop on the first key.",
               reading="First sealed full key, exact plaintext class under one crib-anchored renaming, "
                       "and all nine messages re-encrypted. Class-count exhaustion recorded separately.",
               selected_rung="Stage 3 needs one or more reads at 24, then test both 18 and 12. "
                             "Choose the lowest rung with any exact pilot read.",
               controls=dict(kinds=CONTROLS, copies_per_kind=2, seed_base=19724001,
                             policy="A single replayed control key closes the fresh panel. "
                                    "Proof of keylessness or a witness-free cap is quiet."),
               fresh="Four previously committed copied plants, one matched shuffle per plant. "
                     "Shuffle seed derived with jw1972/shuffle. Detector runs on each deck independently. "
                     "Seal all first keys and dispositions before grading. Report exact replay class "
                     "and 98 percent with certified discrepancies separately. Opened practice only.",
               scope="All key components withheld. Crib supplies only the equality pattern and spaces. "
                     "The space site is fixed to zero by deck rotation. Synthetic input only, no Eye fit or gate.")
    checkpoint("STAGE2", status="FROZEN", freeze=pin(OUT / "FREEZE.json"), validation=pin(OUT / "VALIDATION.json"))


def verify_pushed():
    path = OUT / "FREEZE.json"
    plan = read(path)
    assert (sys.version, version("python-sat"), version("scipy")) == (
        plan["python"], plan["python_sat"], plan["scipy"])
    revision = subprocess.check_output(["git", "log", "-1", "--format=%H", "--", str(path)],
                                       cwd=ROOT, text=True, timeout=30).strip()
    assert path.read_bytes() == commit_bytes(revision, path)
    subprocess.run(["git", "merge-base", "--is-ancestor", revision, "origin/main"],
                   cwd=ROOT, check=True, timeout=30)
    for item in [*plan["source"], *plan["runtime"], *plan["inputs"]]:
        verify(item)
    return revision


def soft_batch(files, end, enumerate_classes=True):
    prior.guard.launch = launch_soft
    args = ("enumerate",) if enumerate_classes else ()
    jobs = [(tag, ("solve", path, *args), path.with_name("worker.log"), CAP)
            for tag, path in files.items()]
    raw = prior.guard.run_batch(jobs, end)
    results = {}
    for tag, path in files.items():
        process = raw[tag]
        progress = read(path.with_name("status.json")) or {}
        witness_file = path.with_name("witnesses.json")
        classes_file = path.with_name("classes.ndjson")
        witnesses = read(witness_file) or []
        status = process.get("watchdog")
        cpu = process.get("process_cpu_seconds", 0)
        if status is None:
            returncode = process["returncode"]
            if returncode in (-signal.SIGPROF, -signal.SIGXCPU) or (returncode == -signal.SIGKILL and cpu >= CAP):
                status = "CAPPED"
            elif returncode == 0:
                status = progress.get("status", "ERROR")
            else:
                status = "ERROR"
        packet = read(path)
        case = at_zero({k: v for k, v in packet.items() if k != "windows"})
        for witness in witnesses:
            replay(case, witness)
        if classes_file.exists():
            fingerprints = [json.loads(line)["sha256"] for line in classes_file.read_text().splitlines(keepends=True)
                            if line.endswith("\n")]
            assert len(set(fingerprints)) == len(fingerprints)
            count = len(fingerprints)
        else:
            count = 0
        assert status in {"KEY", "KEYLESS", "CAPPED", "CLASSES_EXHAUSTED", "RETRACTION_CAP",
                          "AWAKE_LIMIT", "AWAKE_LIMIT_BEFORE_START"}, (tag, status, process)
        shape = progress.get("shape", {})
        results[tag] = dict(status=status, process=process, progress=progress, input=pin(path),
                            budget_cpu_seconds=CAP, sites_bound=(case["reader_count"] if witnesses else
                                shape.get("reader_domains", []).count(1)),
                            witnesses=pin(witness_file) if witnesses else None, witness_count=len(witnesses),
                            reencrypted_messages=len(case["ciphertext"]) if witnesses else 0,
                            class_fingerprints=pin(classes_file) if classes_file.exists() else None,
                            replay_classes_lower_bound=max(count, len(witnesses)),
                            class_count_exact=status == "CLASSES_EXHAUSTED")
    return results


def retraction_anatomy(row, truth):
    packet = read(ROOT / row["input"]["path"])
    segments = split_windows(packet["windows"])
    false = {i: [pair for pair in equalities([s.span]) if not agrees(truth, [pair])]
             for i, s in enumerate(segments)}
    dropped = {r["dropped"] for r in row["progress"].get("retractions", [])}
    row["anatomy"] = dict(segments=len(segments), false_initial=sum(map(bool, false.values())),
                          false_dropped=sum(bool(false[i]) for i in dropped),
                          true_dropped=sum(not false[i] for i in dropped),
                          false_kept=sum(bool(cells) for i, cells in false.items() if i not in dropped),
                          dropped=[dict(segment=i, window=segments[i].window, offset=segments[i].offset,
                                        span=segments[i].span, false_cells=false[i]) for i in sorted(dropped)],
                          remaining_false_segments=[i for i, cells in false.items() if cells and i not in dropped])


def rung(k, scanner):
    end = stage(f"K{k}")
    detections = read(OLD / "STAGE1.json")["cases"]

    def windows_for(tag, item):
        windows = scanner(item["ciphertext"])
        assert windows == list(map(tuple, detections[tag]["detected"]))
        return windows

    files = make_pilot_files(f"soft-{k}", k, windows_for)
    rows = soft_batch(files, end)
    checkpoint(f"K{k}_SEALED", cases=rows)
    for tag, row in rows.items():
        evaluator = WORK / "pilot-evaluator"
        score(row, tag, evaluator)
        retraction_anatomy(row, read(evaluator / f"{tag}-answer.json")["plaintext"])
    return checkpoint(f"K{k}", k=k, cases=rows, reads=sum(row["read"] for row in rows.values()))


def controls(k, scanner):
    from cd1917_intake import encode
    from cm1959_run import DONORS
    from wj1969_cases import shuffled

    end = stage("CONTROLS")
    pilots = read(OLD / "PILOT_CIPHERTEXT.json")
    opening = list(map(tuple, hard.geometry()["opening_pairs"]))
    windows = {tag: scanner(item["ciphertext"]) for tag, item in pilots.items()}
    files = {kind: {} for kind in CONTROLS}
    for index, tag in enumerate(PILOTS):
        plain = read(WORK / "pilot-evaluator" / f"{tag}-answer.json")["plaintext"]
        cipher = pilots[tag]["ciphertext"]
        glyph_shuffle = shuffled(cipher, opening, k, 19724001 + index)
        donor = read(PARENT / f"{DONORS[tag]}-answer.json")["plaintext"]
        other = PILOTS[1 - index]
        cases = {"shuffle": packet(glyph_shuffle, plain, k, windows[tag]),
                 "wrong-pattern": packet(cipher, plain, k, windows[tag], donor),
                 "other-pilot-windows": packet(cipher, plain, k, windows[other]),
                 "shuffle-detected": packet(glyph_shuffle, plain, k, scanner(glyph_shuffle))}
        assert cases["wrong-pattern"]["pattern"] != packet(cipher, plain, k)["pattern"]
        for law in ("W4", "L1249"):
            key = read(PARENT / f"{tag}-{law}-key.json")
            glyphs = encode(key["sites"], key["q"], key["rows"], plain)
            cases[law] = packet(glyphs, plain, k, scanner(glyphs))
        for kind, case in cases.items():
            label = f"{tag}-{kind}"
            files[kind][label] = emit(WORK / "controls" / label / "input.json", case)
    rows = {}
    for kind in CONTROLS:
        new = soft_batch(files[kind], end, enumerate_classes=False)
        rows.update(new)
        checkpoint(f"CONTROL_{kind.upper().replace('-', '_')}", cases=new)
        if any(row["witness_count"] for row in new.values()) or awake() >= end:
            break
    quiet = len(rows) == len(CONTROLS) * len(PILOTS) and all(
        row["status"] in {"KEYLESS", "CAPPED", "RETRACTION_CAP"} and not row["witness_count"]
        for row in rows.values())
    return checkpoint("CONTROLS", k=k, cases=rows, quiet=quiet,
                      false_reads=sum(bool(row["witness_count"]) for row in rows.values()))


def fresh(k, scanner):
    from ss1942_inputs import derive
    from wj1969_cases import book_tokens, copied_draw, physical, shuffled

    end = stage("STAGE5")
    frame = hard.geometry()
    opening = list(map(tuple, frame["opening_pairs"]))
    corpora, books = hard.books()
    seeds = read(OLD / "SEEDS.json")["seeds"]
    evaluator = WORK / "fresh-evaluator"
    files, draws = {}, {}
    for tag, seed in seeds.items():
        edition = tag.removeprefix("fresh-")
        corpus = book_tokens(corpora[edition], books[edition])
        answer, offsets = copied_draw(frame, corpus, seed)
        plain = answer["plaintext"]
        cipher = physical(answer, frame)
        null = shuffled(cipher, opening, k, derive(seed, "jw1972/shuffle"))
        truth = emit(evaluator / f"{tag}-answer.json", answer)
        files[tag] = emit(WORK / "fresh" / tag / "input.json", packet(cipher, plain, k, scanner(cipher)))
        label = f"{tag}-shuffle"
        files[label] = emit(WORK / "fresh" / label / "input.json", packet(null, plain, k, scanner(null)))
        draws[tag] = dict(seed=seed, source_offsets=offsets, truth=pin(truth),
                          plant=pin(files[tag]), shuffle=pin(files[label]))
    checkpoint("FRESH_DRAWS", cases=draws, seed_commit=ORIGIN_SEEDS)
    rows = {}
    for tag in seeds:
        pair = {label: files[label] for label in (tag, f"{tag}-shuffle")}
        rows.update(soft_batch(pair, end))
        if awake() >= end:
            break
    checkpoint("FRESH_SEALED", cases=rows, k=k)
    for tag in set(seeds).intersection(rows):
        row = rows[tag]
        score(row, tag, evaluator)
        row["equivalent_98_percent"] = row["witness_count"] > 0 and (
            100 * row["correct_characters"] >= 98 * row["total_characters"])
        retraction_anatomy(row, read(evaluator / f"{tag}-answer.json")["plaintext"])
    checkpoint("STAGE5", k=k, cases=rows, exact_reads=sum(row.get("read", False) for row in rows.values()),
               equivalent_98=sum(row.get("equivalent_98_percent", False) for row in rows.values()),
               shuffle_reads=sum(bool(row["witness_count"]) for tag, row in rows.items() if tag.endswith("-shuffle")))


def experiment():
    from wj1969_windows import Detector

    configure()
    stage("STAGE3")
    revision = verify_pushed()
    scanner = Detector(WORK)
    first = rung(24, scanner)
    reads = {24: first["reads"]}
    checkpoint("STAGE3", freeze_commit=revision, reads=reads, passes=bool(first["reads"]))
    if not first["reads"]:
        checkpoint("DECISION", selected_rung=None, stop="Detected-window pilot did not read at 24", reads=reads)
        return
    stage("STAGE4")
    for k in LADDER[1:]:
        reads[k] = rung(k, scanner)["reads"]
    selected = min(k for k, count in reads.items() if count)
    result = controls(selected, scanner)
    checkpoint("STAGE4", k=selected, reads=reads, controls_quiet=result["quiet"])
    checkpoint("DECISION", selected_rung=selected, stop=None if result["quiet"] else "Controls did not pass",
               reads=reads, control_false_reads=result["false_reads"])
    if result["quiet"]:
        fresh(selected, scanner)


if __name__ == "__main__":
    actions = (initialize, intake, oracle, archived_worker, validate, freeze, experiment)
    try:
        {action.__name__: action for action in actions}[sys.argv[1]](*sys.argv[2:])
    except TimeoutError as error:
        checkpoint("TIME_LIMIT", action=sys.argv[1], cause=str(error))
        raise
