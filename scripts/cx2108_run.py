"""Run the staged, synthetic-only two-mover opening study."""

from itertools import combinations, pairwise
from math import log2
import os
import resource
import signal
import subprocess
import sys
from time import process_time, sleep
from unittest.mock import patch

import cd2089_run as bank_cases
import cg2100_runtime as archive
import sf2097_search as one
import tm2073_sheets as generator
from cd2089_banks import DEPTH, GEOMETRY, digest, pattern, tree_ok
from cx2108_model import CribJoin, crib_tree, prepare, replay, support, verify_key
from cx2108_names import train
from cx2108_search import PREFIX_CPU, WARM
from dr2012_model import CELLS, LENGTHS, MIN_CORRECT, N, SPACE
from ft1578_runtime import ROOT, awake, environment, free_disk, interruptible, pin, read, task_info, utc, verify, write
from pn2020_sheets import source_closure
from wc2048_sheets import Lexicon
from wl2011_cases import source_parts

OUT = ROOT / "results/twomovercrib_2108_20261130"
WORK = OUT / "generated"
BUILD = WORK / "build"
START = OUT / "START.json"
FROZEN = OUT / "CX2108_V1.json"
SOURCES = BUILD / "cx2108-v1"
MODELS = BUILD / "names.json"
LANE3 = ROOT.with_name("NoitaEyePuzzle-lane3")
RF = LANE3 / "results/readfix_2095_20261129"
P32 = LANE3 / "results/readgate_2098_20261129/PROTOCOL.json"
SEED = "step2108/2026-11-30/cx2108-v1/open"
BOOKS = {
    "EN1": ("2097", "D1"), "FI1": ("2097", "D2"),
    "EN2": ("2097", "D3"), "FI2": ("2097", "D4"),
    "EN3": ("2100", "EN1"), "FI3": ("2100", "FI1"),
}
CAP_BASE, CAP_DEV, CAP_COMPARE, CAP_CONTROL = 1200, 2400, 600, 1200
RESERVE = 180


def left():
    start = read(START)
    return start["hard_awake_seconds"] + start["start_awake"] - awake()


def check():
    if left() <= RESERVE:
        raise TimeoutError("Awake limit reached with a closeout reserve")


def checkpoint(name, **fields):
    result = dict(utc=utc(), awake_s=round(14400 - left(), 3), remaining_awake_s=round(left(), 3),
                  free_bytes=free_disk() if fields.get("status") == "RUNNING" else None, **fields)
    write(OUT / f"{name}.json", result)
    print(name, result.get("status"), result["awake_s"], flush=True)
    return result


def begin(name):
    check()
    return checkpoint(f"{name}_START", status="RUNNING")


def start():
    if not START.exists():
        WORK.mkdir(parents=True, exist_ok=True)
        write(START, dict(utc=utc(), start_awake=awake(), hard_awake_seconds=14400,
                          free_bytes=free_disk(), workers=2))
    environment(WORK / "tmp")
    interruptible()


def intake_build():
    if read(OUT / "STAGE0_BUILD.json"):
        result = read(OUT / "STAGE0_BUILD.json")
        for item in [*result["one_mover"]["binaries"], result["one_mover"]["backend"], result["two_mover"]]:
            verify(item)
        return result
    begin("STAGE0")
    count = resource.getrusage(resource.RUSAGE_CHILDREN)
    free_disk()
    old = archive.rebuild()
    frozen = read(RF / "SOLVER_FREEZE.json")
    for item in frozen["pins"]:
        verify(item, LANE3 / item["path"])
    cmd = [*frozen["flags"], "-I", str(RF / "generated/assets"), "-I", str(LANE3 / "scripts"),
           str(LANE3 / frozen["pins"][1]["path"]), "-o", str(BUILD / "rf2095-v1")]
    free_disk()
    subprocess.run(cmd, check=True, timeout=90)
    rf = verify(frozen["pins"][0], BUILD / "rf2095-v1")
    end = resource.getrusage(resource.RUSAGE_CHILDREN)
    return checkpoint("STAGE0_BUILD", status="PASS", one_mover=old, two_mover=rf,
                      rf_source=frozen["pins"][1], rf_pins=len(frozen["pins"]), rf_command=cmd,
                      build_cpu_s=end.ru_utime + end.ru_stime - count.ru_utime - count.ru_stime)


def books():
    map2097 = read(ROOT / "results/sizefreecrib_2097_20261129/PROFILE_PLAN.json")["books"]
    map2100 = read(ROOT / "results/cribgate_2100_20261129/P31_FREEZE.json")["books"]
    profiles = {"2097": map2097, "2100": map2100}
    selected = {tag: profiles[step][name] for tag, (step, name) in BOOKS.items()}
    excluded = read(P32)["books"]
    assert len({book["id"] for book in selected.values()}) == len(selected)
    assert not {book["id"] for book in selected.values()} & {b["id"] for b in excluded.values()}
    for book in (*selected.values(), map2100["EN2"]):
        verify(book["file"])
    return selected, map2100["EN2"], excluded


def draw(tag, book, root):
    geometry = read(GEOMETRY)
    lex = Lexicon(ROOT / verify(book["file"])["path"], book["lex_limit"])
    with patch.multiple(generator,
                        source_assets=lambda: (geometry, source_parts(geometry), {tag: book}),
                        book_assets=lambda _: (book, lex)):
        case = generator.draw(root, tag, tag, check)
    physical = case["key"]
    assert physical["advance"] == 1
    zero = physical["sites"][-1]
    slots = list(range(N))
    key = dict(deck=physical["physical"][zero:] + physical["physical"][:zero],
               sites=[(p - zero) % N for p in physical["sites"]], movers=case["movers"],
               moves=[[(physical["moves"][a][(p + zero) % N] - zero) % N for p in slots]
                      for a in case["movers"]], plaintext=case["plain"])
    packet = make_packet(case["glyphs"], [line[:DEPTH] for line in case["plain"]])
    verify_key(packet, key, max(LENGTHS))
    assert [support(row) for row in key["moves"]] == case["sizes"]
    assert all(a != b for line in case["glyphs"] for a, b in pairwise(line))
    assert tree_ok(case["plain"], geometry) and tree_ok(case["glyphs"], geometry)
    return case, key, packet


def make_packet(glyphs, prefixes):
    return dict(n=N, reader_count=SPACE + 1, space_width=[8, 16], extra_width=[4, 12],
                ciphertext=glyphs, prefixes=prefixes)


def baseline_packet(packet, key):
    return packet | dict(extra_site=key["sites"][key["movers"][1]], extra_row=key["moves"][1])


def correctness():
    current = pin(ROOT / "scripts/cx2108_model.py")
    result = read(OUT / "KNOWN.json")
    if result and result.get("model_source") == current:
        return result
    begin("CORRECTNESS")
    from cx2108_oracle import check as toys

    if result:
        checkpoint("INTAKE_REVISION", status="RECHECKED_AFTER_EAGER_WIRING",
                   prior_known_cpu_s=result["cpu_s"], prior_toy_cpu_s=read(OUT / "TOYS.json")["toy_cpu_s"],
                   earlier_toy_cpu_s=[19.07167, 11.6298])
    tick = process_time()
    panels = toys()
    toy_cpu = process_time() - tick
    assert any(p["canonical_keys"] < p["full_keys"] for p in panels)
    checkpoint("TOYS", status="PASS", panels=panels, comparisons=4 * len(panels),
               toy_cpu_s=toy_cpu, model_source=current)
    tick = process_time()
    _, book, _ = books()
    case, key, packet = draw("known", book, SEED + "/stage0-known")
    # Pin a legal full-size witness and also test that the general crib model can
    # extend it through the whole sheet with no false contradiction.
    tree = crib_tree(packet)
    extra = key["movers"][1]
    known = baseline_packet(packet, key) | dict(pinned_sites=key["sites"], pinned_deck=key["deck"])
    prepared = prepare(known, tree, extra)
    join = CribJoin(known, tree, extra, prepared, DEPTH)
    try:
        for matrix, row in zip(join.move_rows, key["moves"], strict=True):
            for d, s in enumerate(row):
                arc = matrix[d][s]
                if arc is not None:
                    join.f.add([arc])
        join.extend(max(LENGTHS))
        witness = join.next_key(check)
        assert witness == key
        verify_key(known, witness, max(LENGTHS))
    finally:
        join.solver.delete()
    target = WORK / "known.json"
    write(target, dict(case=case, key=key, packet=packet))
    return checkpoint("KNOWN", status="PASS", known=pin(target), cpu_s=process_time() - tick, model_source=current,
                      characters=CELLS, bodies=len(LENGTHS),
                      forks=sorted({r[2] for r in read(GEOMETRY)["opening_pairs"]}), doubles=0)


def stage0():
    if read(OUT / "STAGE0.json"):
        return
    if not read(OUT / "STAGE0_START.json"):
        begin("STAGE0")
    intake_build()
    known = correctness()
    if not read(OUT / "D2_REPLAY.json"):
        archive.replay_d2()
    old = read(OUT / "D2_REPLAY.json")
    assert old["normalized_match"] and old["observed"]["correct"] == CELLS
    checkpoint("STAGE0", status="PASS", build=pin(OUT / "STAGE0_BUILD.json"),
               regression=dict(agreement=old["normalized_match"], cpu_s=old["new_cpu_s"],
                               recovered=old["observed"]["correct"], bodies=old["observed"]["bodies"]),
               toys=pin(OUT / "TOYS.json"), known=pin(OUT / "KNOWN.json"), known_cpu_s=known["cpu_s"],
               characters=CELLS, bodies=len(LENGTHS), forks=known["forks"], doubles=0)


def freeze():
    if read(FROZEN):
        return trust_freeze()
    begin("FREEZE")
    assert read(OUT / "STAGE0.json")["status"] == "PASS"
    tick = process_time()
    import pysolvers
    selected, _, excluded = books()
    source = set(source_closure(("cx2108_search", "cx2108_names")))
    source.update(ROOT / "scripts" / f"cx2108_{name}.py" for name in ("run", "oracle"))
    SOURCES.mkdir(parents=True, exist_ok=False)
    for path in source:
        (SOURCES / path.name).write_bytes(path.read_bytes())
    inputs = {lang: [(ROOT / verify(book["file"])["path"], book["lex_limit"])
                     for tag, book in excluded.items() if tag.startswith(lang)] for lang in ("EN", "FI")}
    train(inputs, MODELS)
    frozen = checkpoint("CX2108_V1", status="FROZEN", solver="cx2108-v1", seed=SEED,
                        geometry=pin(GEOMETRY), stage0=pin(OUT / "STAGE0.json"),
                        books=selected, naming_books=excluded, naming=pin(MODELS),
                        solver_files=[pin(SOURCES / p.name) for p in sorted(source)],
                        backend=pin(pysolvers.__file__), model="Exact size-bounded two-mover Separator, space-zero",
                        preprocessing="Project exact crib board relations and move domains by each possible extra label",
                        symmetry="Space site zero, ascending unobserved ordinary sites, one unobserved-extra role",
                        search=dict(prefix_arm_cpu=PREFIX_CPU, warm_horizons=WARM,
                                    role_order="Feasible prefix first, then fewer site bits, root cards and move wires",
                                    allocations="Equal remaining CPU per unresolved role, with early proofs donating time",
                                    selection="First independently verified full witness; frozen bilingual trigram naming"),
                        budgets=dict(baseline=CAP_BASE, development=CAP_DEV, comparison=CAP_COMPARE,
                                     controls=CAP_CONTROL, workers=2),
                        pass_rule=dict(baseline=5, development=3, denominator=6, correct=MIN_CORRECT,
                                       reencrypted_bodies=9, control_maximum_legal_witnesses=0),
                        freeze_cpu_s=process_time() - tick)
    write(OUT / "CX2108_V1_SHA256.json", pin(FROZEN))
    return frozen


def trust_freeze():
    verify(read(OUT / "CX2108_V1_SHA256.json"))
    frozen = read(FROZEN)
    assert frozen["seed"] == SEED
    for item in [*frozen["solver_files"], frozen["geometry"], frozen["naming"], frozen["backend"]]:
        verify(item)
    return frozen


def unused_wires(key, text, mover):
    """Find output wires never crossed by any crib glyph's backward trace."""
    rows = dict(zip(key["movers"], key["moves"], strict=True))
    used = set()
    for body in text:
        for t, letter in enumerate(body):
            p = key["sites"][letter]
            for a in reversed(body[:t]):
                if a == mover:
                    used.add(p)
                if a in rows:
                    p = rows[a][p]
                p = (p + 1) % N
    return set(range(N)) - used


def freedom(key, packet):
    text = packet["prefixes"]
    result = {}
    sample = []
    for mover, row, (lo, hi), name in zip(key["movers"], key["moves"], ([8, 16], [4, 12]),
                                         ("space", "extra"), strict=True):
        free = unused_wires(key, text, mover)
        forbidden = (key["sites"][mover] - 1) % N
        free.discard(row.index(forbidden))
        legal = 0
        first = row
        for i, j in combinations(sorted(free), 2):
            replacement = row[:]
            replacement[i], replacement[j] = row[j], row[i]
            if lo <= support(replacement) <= hi:
                legal += 1
                if legal == 1:
                    first = replacement
        sample.append(first)
        result[name] = dict(untouched_destinations=len(free), legal_pair_swaps=legal)
    # The two sets of untouched wires can be varied independently. Every
    # traced wire stays fixed, and so do the two no-double arcs.
    result["joint_lower_bound"] = (result["space"]["legal_pair_swaps"] + 1) * (result["extra"]["legal_pair_swaps"] + 1)
    result["extra_row_factor_lower_bound"] = result["extra"]["legal_pair_swaps"] + 1
    result["extra_row_factor_bits"] = log2(result["extra_row_factor_lower_bound"])
    assert replay(key | {"moves": sample}, text) == [line[:DEPTH] for line in packet["ciphertext"]]
    return result


def draw_sheets(frozen):
    if read(OUT / "PACKETS.json"):
        return read(OUT / "PACKETS.json")["cases"]
    begin("DRAW")
    tick = process_time()
    cases = {}
    archive_books = read(ROOT / "results/cribgate_2100_20261129/P31_FREEZE.json")
    fallbacks = [archive_books["books"]["FI2"], *archive_books["generation_fallbacks"].values()]
    excluded = {book["id"] for book in frozen["naming_books"].values()}
    used = {book["id"] for book in frozen["books"].values()}
    assert not excluded & used
    failures = {"FI2": [dict(book=frozen["books"]["FI2"]["id"], reason="Exhausted 32 source namespaces",
                             measured=False)]}
    for tag in BOOKS:
        check()
        directory = WORK / "sheets" / tag
        directory.mkdir(parents=True, exist_ok=True)
        files = {field: directory / f"{field}.json" for field in ("baseline", "development", "answer")}
        if all(path.is_file() for path in files.values()):
            saved = read(files["answer"])
            case, key, packet = saved["case"], saved["key"], read(files["development"])
            verify_key(packet, key, max(LENGTHS))
            assert read(files["baseline"]) == baseline_packet(packet, key)
            used.add(case["book"])
        else:
            first = frozen["books"][tag]
            candidates = [first] if tag not in failures else []
            if tag.startswith("FI"):
                candidates += [book for book in fallbacks if book["id"] not in excluded | used]
            for book in candidates:
                before = process_time()
                try:
                    case, key, packet = draw(tag, book, SEED)
                except RuntimeError as exc:
                    if str(exc) != f"{tag} exhausted 32 source namespaces":
                        raise
                    failures.setdefault(tag, []).append(dict(book=book["id"], reason=str(exc),
                                                            cpu_s=process_time() - before))
                    continue
                used.add(book["id"])
                break
            else:
                raise RuntimeError(f"{tag} has no eligible source after the recorded lexical retries")
        extra = key["movers"][1]
        _, paths, _, labels = crib_tree(packet)
        firings = [sum(labels[i] == extra for i in path[:DEPTH]) for path in paths]
        unique = sum(a == extra for a in labels.values())
        refs = {}
        for field, data in (("baseline", baseline_packet(packet, key)), ("development", packet),
                            ("answer", dict(case=case, key=key))):
            target = files[field]
            if not target.exists():
                write(target, data)
            refs[field] = pin(target)
        cases[tag] = dict(**refs, source_book=case["book"], widths=case["sizes"],
                          second_firings=firings, unique_second_firings=unique,
                          freedom=freedom(key, packet))
    checkpoint("PACKETS", status="OPENED", cases=cases, frozen_solver=pin(FROZEN),
               source_amendment=dict(failures=failures, fallback_books=fallbacks,
                                     runner=pin(ROOT / "scripts/cx2108_run.py"), timing="before any case search"),
               draw_cpu_s=process_time() - tick)
    return cases


def spawn(tag, spec, cap, path):
    check()
    free = free_disk()
    path.mkdir(parents=True, exist_ok=True)
    assert not (path / "receipt.json").exists()
    source = ROOT / verify(spec)["path"]
    command = [str(BUILD / "js2005-v1"), str(5 << 30), str(cap),
               sys.executable, "-B", str(SOURCES / "cx2108_search.py"),
               str(source), str(path), str(cap - 3), str(MODELS)]
    with (path / "log.txt").open("w") as log:
        child = subprocess.Popen(command, cwd=path, stdout=log, stderr=subprocess.STDOUT)
    job = dict(proc=child, path=path, cap=cap, utc=utc(), awake=awake(), free=free)
    try:
        write(path / "launch.json", dict(pid=child.pid, utc=job["utc"], cap=cap, free_before=free))
    except Exception:
        child.kill()
        child.wait()
        raise
    return job


def reap(job, raw, usage, stop):
    child = job["proc"]
    child.returncode = code = os.waitstatus_to_exitcode(raw)
    path = job["path"]
    cpu = usage.ru_utime + usage.ru_stime
    receipt = read(path / "receipt.json")
    status = receipt["status"] if receipt is not None else None
    if stop in ("AWAKE_LIMIT", "RESOURCE_LIMIT"):
        status = stop
    elif status is None and (stop == "CPU_LIMIT" or code in (-signal.SIGPROF, -signal.SIGXCPU)
                             or (code == -signal.SIGKILL and cpu >= job["cap"] - 1)):
        status = "CAPPED"
    elif code != 0 or status is None:
        status = "ERROR"
    key = pin(path / "key.json") if status == "KEY" else None
    assert cpu <= job["cap"] + .1 or status in ("AWAKE_LIMIT", "RESOURCE_LIMIT")
    progress = read(path / "progress.json")
    return dict(status=status, witness=key, worker=receipt or progress, returncode=code,
                watchdog=stop, cpu_s=round(cpu, 6), cap=job["cap"], awake_s=round(awake() - job["awake"], 6),
                started_utc=job["utc"], free_before=job["free"], peak_rss=usage.ru_maxrss,
                log=pin(path / "log.txt"))


def batch(stage, specs):
    begin(stage)
    directory = WORK / stage.lower()
    queue = list(specs)
    active, results = {}, {}
    try:
        while queue or active:
            while len(active) < 2 and queue and left() > RESERVE:
                tag = queue.pop(0)
                spec, cap = specs[tag]
                active[tag] = spawn(tag, spec, cap, directory / tag)
            if not active:
                break
            for tag, job in list(active.items()):
                child = job["proc"]
                pid, raw, usage = os.wait4(child.pid, os.WNOHANG)
                stop = None
                if not pid:
                    rss, cpu, threads = task_info(child.pid)
                    if left() <= RESERVE:
                        stop = "AWAKE_LIMIT"
                    elif rss >= 5 << 30 or threads > 1:
                        stop = "RESOURCE_LIMIT"
                    elif cpu is not None and cpu >= job["cap"] - .3:
                        stop = "CPU_LIMIT"
                    if stop is None:
                        continue
                    child.kill()
                    _, raw, usage = os.wait4(child.pid, 0)
                del active[tag]
                results[tag] = reap(job, raw, usage, stop)
                checkpoint(stage + "_PROGRESS", status="CHECKPOINT", results=results,
                           pending=queue, running=list(active))
                print(stage, tag, results[tag]["status"], results[tag]["cpu_s"], flush=True)
            if active:
                sleep(.25)
    finally:
        for job in active.values():
            proc = job["proc"]
            proc.kill()
            _, raw, _ = os.wait4(proc.pid, 0)
            proc.returncode = os.waitstatus_to_exitcode(raw)
    return results


def report_row(name, entry, result, kind):
    result = result.copy()
    result.update(read=False, correct=None, differences=None, reencrypted_bodies=0)
    if not result["witness"]:
        return result
    key = read(ROOT / verify(result["witness"])["path"])
    packet = read(ROOT / verify(entry[kind])["path"])
    verify_key(packet, key, max(LENGTHS))
    result.update(reencrypted_bodies=len(LENGTHS), widths=[support(row) for row in key["moves"]])
    if "answer" not in entry:
        return result
    planted = read(ROOT / verify(entry["answer"])["path"])["key"]
    assert replay(planted, planted["plaintext"]) == packet["ciphertext"]
    differences = [[i + 1, j + 1, a, b]
                   for i, (old, new) in enumerate(zip(planted["plaintext"], key["plaintext"], strict=True))
                   for j, (a, b) in enumerate(zip(old, new, strict=True)) if a != b]
    correct = CELLS - len(differences)
    result.update(read=correct >= MIN_CORRECT, correct=correct, differences=differences)
    return result


def stage1(cases):
    if previous := read(OUT / "STAGE1.json"):
        return previous
    interrupted = read(OUT / "STAGE1_INTERRUPTED.json") or {}
    charged = interrupted.get("reserved_cpu_s", {})
    specs = {tag: (row["baseline"], CAP_BASE - charged.get(tag, 0)) for tag, row in cases.items()}
    rows = batch("STAGE1", specs)
    results = {tag: report_row(tag, cases[tag], row, "baseline") for tag, row in rows.items()}
    count = sum(row["read"] for row in results.values())
    done = len(rows) == len(cases) and all(row["status"] in ("KEY", "KEYLESS", "CAPPED")
                                          for row in results.values())
    return checkpoint("STAGE1", status=("PASS" if count >= 5 else "FAIL") if done else "INCOMPLETE",
                      reads=count, total=len(cases), rows=results, cpu_s=sum(row["cpu_s"] for row in results.values()),
                      interrupted_cpu_reserve=charged)


def controls(cases):
    geometry = read(GEOMETRY)
    clean = read(ROOT / cases["FI1"]["development"]["path"])
    with patch.object(bank_cases, "check", check):
        shuffled = bank_cases.shuffle(clean["ciphertext"], SEED, "tree-shuffle", geometry)
    tree = clean | dict(ciphertext=shuffled)
    donor = read(ROOT / cases["EN1"]["development"]["path"])
    entries = read(bank_cases.WORK / "BANK_PATTERNS.json")
    spec = None
    if entries:
        current = digest(pattern(donor["prefixes"]))
        spec = next(entry for entry in entries
                    if entry["bank"] in ("980 A27_real", "980 A30_real") and entry["sha256"] != current)
        wrong = donor | dict(prefixes=spec["pattern"])
    else:
        # The compact bank pins the raw records used to regenerate attempts.
        # Rebuild the public menu in this run's ignored directory if needed.
        bank_dir = WORK / "bank"
        bank_dir.mkdir(exist_ok=True)
        from cd2089_banks import inventory
        with patch("cd2089_banks.OUT", bank_dir), patch("cd2089_banks.WORK", bank_dir):
            raw = inventory()
        current = digest(pattern(donor["prefixes"]))
        spec = next(e for e in raw if e["bank"] in ("980 A27_real", "980 A30_real") and e["sha256"] != current)
        wrong = donor | dict(prefixes=spec["pattern"])
    assert tree_ok(wrong["prefixes"], geometry)
    output = {}
    for name, packet in (("tree-shuffle", tree), ("wrong-crib", wrong)):
        target = WORK / "sheets" / f"{name}.json"
        write(target, packet)
        output[name] = dict(development=pin(target), form=spec if name == "wrong-crib" else None)
    return output


def compare(cases):
    begin("COMPARISON")
    results = {}
    with patch.multiple(one, BUILD=BUILD, PORTFOLIO_CAP=CAP_COMPARE, time_left=left, RESERVE=RESERVE):
        for tag in ("EN1", "FI1"):
            if left() <= RESERVE:
                break
            row = cases[tag]
            source = read(ROOT / row["development"]["path"])
            target = WORK / "sheets" / f"{tag}-one-mover.json"
            write(target, bank_cases.packet(source["ciphertext"], pattern(source["prefixes"])) | {"width": 0})
            result = archive.run_case(WORK / "comparison" / tag, pin(target), use_refutation=False)
            if result["key"]:
                size = result["key"]["key_size"]
                witness = read(ROOT / result["key"]["witness"]["path"])[0]
                truth = read(ROOT / row["answer"]["path"])["key"]["plaintext"]
                from cs2093_pilot import anchoring
                names = anchoring(witness["plaintext"], truth, set())
                correct = sum(names[a] == b for x, y in zip(witness["plaintext"], truth, strict=True)
                              for a, b in zip(x, y, strict=True))
                result.update(correct=correct, read=correct >= MIN_CORRECT,
                              reencrypted_bodies=result["key"]["reencrypted_bodies"], width=size)
            results[tag] = result
    return checkpoint("COMPARISON", status="COMPLETE" if len(results) == 2 else "INCOMPLETE",
                      rows=results, cpu_s=sum(r["cpu_s"] for r in results.values()))


def stage2(cases, baseline):
    if previous := read(OUT / "STAGE2.json"):
        return previous
    if baseline["status"] != "PASS":
        return checkpoint("STAGE2", status="NOT_STARTED", reason="Baseline required five certified reads",
                          development={}, controls={}, comparison={}, cpu_s=0)
    begin("STAGE2_INPUTS")
    panel = cases | controls(cases)
    checkpoint("STAGE2_INPUTS", status="PINNED", packets={k: entry["development"] for k, entry in panel.items()})
    specs = {tag: (row["development"], CAP_DEV if tag in cases else CAP_CONTROL) for tag, row in panel.items()}
    runs = batch("STAGE2", specs)
    rows = {tag: report_row(tag, panel[tag], row, "development") for tag, row in runs.items()}
    comparison = compare(cases) if left() > RESERVE else dict(status="INCOMPLETE", rows={}, cpu_s=0)
    dev = {tag: row for tag, row in rows.items() if tag in cases}
    nulls = {tag: row for tag, row in rows.items() if tag not in cases}
    reads = sum(row["read"] for row in dev.values())
    false_reads = sum(bool(row["witness"]) for row in nulls.values())
    done = (len(rows) == len(panel) and comparison["status"] == "COMPLETE" and
            all(row["status"] in ("KEY", "KEYLESS", "CAPPED") for row in rows.values()))
    eligible = done and reads >= 3 and not false_reads and left() >= 45 * 60
    return checkpoint("STAGE2", status=("PASS" if reads >= 3 and not false_reads else "FAIL") if done else "INCOMPLETE",
                      development=dev, controls=nulls, comparison=comparison["rows"],
                      reads=reads, false_reads=false_reads, control_packets={k: panel[k] for k in nulls},
                      cpu_s=sum(row["cpu_s"] for row in rows.values()) + comparison["cpu_s"],
                      p38_preregistration_eligible=eligible)


if __name__ == "__main__":
    start()
    archive.OUT, archive.WORK, archive.BUILD, archive.START = OUT, WORK, BUILD, START
    stage0()
    frozen = freeze()
    cohort = draw_sheets(frozen)
    base = stage1(cohort)
    stage2(cohort, base)
