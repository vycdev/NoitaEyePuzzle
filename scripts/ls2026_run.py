"""Build, freeze, and run the synthetic lazy SAT pilot on macOS."""

import argparse
from collections import Counter, deque
import ctypes
from datetime import datetime, timezone
from hashlib import sha256
from itertools import pairwise, permutations
import math
import os
from pathlib import Path
from random import Random
import resource
import shutil
import signal
import sys
from time import process_time, sleep

from ft1578_runtime import ROOT, awake, environment, free_disk, pin, read, utc, verify, write

OUT = ROOT / "results/lazysat_2026_20261128"
WORK = OUT / "generated"
BUILD = WORK / "build"
PACKETS = WORK / "packets"
ANSWERS = WORK / "answers"
RUNS = WORK / "runs"
TAGS = ("en2", "en11", "fi1", "fi2")
LANE3 = ROOT.with_name("NoitaEyePuzzle-lane3")
LANE2 = ROOT.with_name("NoitaEyePuzzle-lane2")
SD = LANE3 / "results/spacedeck_2019_20261128"
MF = LANE3 / "results/movefirst_2023_20261128"
MP = LANE3 / "results/moveprop_2024_20261128"
CO = LANE3 / "results/cipheronly_2000_20261128"
DR = LANE2 / "results/deckready_2012_20261128"
GIB = 2**30
CLOSEOUT_RESERVE = 150
JETSAM_FATAL_BOTH = 0x04 | 0x08
BUILD_FLAGS = ("-O3", "-std=c++20", "-Wall", "-Wextra", "-Werror")
N, READERS = 83, 27
WIDTHS = dict(en2=16, en11=11, fi1=16, fi2=16)
SCRIPT = Path(__file__).resolve()
LIBC = ctypes.CDLL(None)


def seed(label):
    return int(sha256(f"ls2026-v1/{label}".encode()).hexdigest()[:16], 16)


def start_receipt():
    for path in (OUT, BUILD, PACKETS, ANSWERS, RUNS):
        path.mkdir(parents=True, exist_ok=True)
    initial = OUT / "START.json"
    if not initial.exists():
        write(initial, dict(start_utc=utc(), start_awake=awake(), awake_limit_s=12600,
                            initial_free_bytes=free_disk(), max_workers=2, min_free_bytes=6*GIB,
                            child_hard_footprint_bytes=5*GIB))


def deadline():
    start = read(OUT / "START.json")
    return start["start_awake"] + start["awake_limit_s"] - CLOSEOUT_RESERVE


def check(end=None):
    if awake() >= (deadline() if end is None else end):
        raise TimeoutError("Measured awake deadline reached")


def checkpoint(name, **fields):
    row = dict(utc=utc(), awake_s=round(awake() - read(OUT / "START.json")["start_awake"], 3),
               **fields)
    write(OUT / f"{name}.json", row)
    print(name, row.get("status", ""), row["awake_s"], flush=True)
    return row


def checked(error):
    if error:
        raise OSError(error, os.strerror(error))


def launch(command, log, data=None, cap_mb=5120):
    """Set a fatal kernel memory-footprint limit in the spawn attributes."""
    check()
    free = free_disk()
    log.mkdir(parents=True, exist_ok=True)
    attr, actions = ctypes.c_void_p(), ctypes.c_void_p()
    checked(LIBC.posix_spawnattr_init(ctypes.byref(attr)))
    try:
        checked(LIBC.posix_spawn_file_actions_init(ctypes.byref(actions)))
        try:
            checked(LIBC.posix_spawnattr_setjetsam_ext(
                ctypes.byref(attr), ctypes.c_short(JETSAM_FATAL_BOTH), -1, cap_mb, cap_mb))
            if data is not None:
                (log / "stdin.txt").write_text(data)
            with ((log / "stdin.txt").open("rb") if data is not None else open(os.devnull, "rb")) as src, (
                log / "stdout.txt"
            ).open("wb") as dst, (log / "stderr.txt").open("wb") as err:
                for target, stream in enumerate((src, dst, err)):
                    checked(LIBC.posix_spawn_file_actions_adddup2(
                        ctypes.byref(actions), stream.fileno(), target))
                args = [os.fsencode(arg) for arg in command]
                env = [os.fsencode(f"{key}={value}") for key, value in os.environ.items()]
                argv = (ctypes.c_char_p * (len(args)+1))(*args)
                envp = (ctypes.c_char_p * (len(env)+1))(*env)
                pid = ctypes.c_int()
                checked(LIBC.posix_spawn(ctypes.byref(pid), args[0], ctypes.byref(actions),
                                         ctypes.byref(attr), argv, envp))
                return pid.value, free
        finally:
            checked(LIBC.posix_spawn_file_actions_destroy(ctypes.byref(actions)))
    finally:
        checked(LIBC.posix_spawnattr_destroy(ctypes.byref(attr)))


def wait(pid, options=0):
    actual, status, usage = os.wait4(pid, options)
    if actual == 0:
        return None
    return actual, os.waitstatus_to_exitcode(status), usage.ru_utime+usage.ru_stime, usage.ru_maxrss


def native(command, label, data=None):
    log = RUNS / label
    pid, free = launch(command, log, data)
    _, code, cpu, rss = wait(pid)
    if code:
        raise RuntimeError(f"{label} exited {code}: {(log / 'stderr.txt').read_text()[-2000:]}")
    check()
    return (log / "stdout.txt").read_text().splitlines(), dict(cpu_s=cpu, rss_bytes=rss, free=free)


def cap_probe():
    code = ("import sys; b = bytearray(int(sys.argv[1])*2**20);"
            "\nfor i in range(0,len(b),4096): b[i]=1\nprint('allocation completed',flush=True)")
    rows = []
    for mb in (32, 128):
        log = RUNS / f"memory-probe-{mb}"
        pid, free = launch([sys.executable, "-B", "-c", code, str(mb)], log, cap_mb=64)
        _, status, cpu, rss = wait(pid)
        rows.append(dict(mib=mb, limit_mib=64, exit=status, peak_rss_bytes=rss, cpu_s=cpu, free=free))
    assert rows[0]["exit"] == 0 and rows[1]["exit"] == -signal.SIGKILL
    return rows


def freeze_sources():
    files = ("ls2026_v1.py", "ls2026_run.py", "ft1578_runtime.py", "wb2008_model.py",
             "wd2007_model.py", "wj1969_windows.py")
    for file in files[:2]:
        shutil.copyfile(ROOT / "scripts" / file, BUILD / file)
    return [pin(ROOT / "scripts" / file) for file in files]


def copy_pin(spec, source, target):
    verify(spec, source)
    shutil.copyfile(source, target)
    return verify(spec, target)


def inputs():
    from mf2023_run import coordinates
    sd_rows = read(SD / "STAGE2.json")["rows"]
    mf_rows = read(MF / "RETAINED.json")["archived_diagnostics"]
    mp = read(MP / "STAGE0_REPLAY.json")
    pins = {}
    for tag in TAGS:
        check()
        packet = sd_rows[tag]["packet"]
        a = copy_pin(packet, LANE3 / packet["path"], PACKETS / f"{tag}.json")
        verify(packet, LANE3 / mf_rows[tag]["packet"]["path"])
        answer = sd_rows[tag]["sealed_answer"]
        b = copy_pin(answer, LANE3 / answer["path"], ANSWERS / f"{tag}.json")
        exact = mf_rows[tag]["exact_decks"][-1]
        c = verify(exact, LANE3 / exact["path"])
        direct = read(LANE3 / exact["path"])
        deck, row = coordinates(read(ROOT / b["path"]))
        assert (deck, row) == (direct["physical"], direct["row"])
        flags = read(ROOT / a["path"])["flags"]
        pins[tag] = dict(packet=a, answer=b, mf2023_exact_deck=c, width=WIDTHS[tag],
                         supplied_flags=sum(f >= 0 for body in flags for f in body),
                         leading_spaces=sum(body[0] == 1 for body in flags))
    verify(mp["archive_packet"], LANE3 / mp["archive_packet"]["path"])
    verify(mp["exact_deck"], LANE3 / mp["exact_deck"]["path"])
    pins["mp2024"] = dict(packet=mp["archive_packet"], exact_deck=mp["exact_deck"])
    return pins


def rebuild():
    from mf2023_run import mach_layout
    mf = read(MF / "RETAINED.json")
    pins = {Path(r["path"]).name: r for r in mf["sources"]}
    bins = {Path(r["path"]).name: r for r in read(MF / "STAGE0_TOYS.json")["executables"]}
    model_pins = read(SD / "STAGE0.json")["assets"]["data"]
    actual = {}
    for lang in ("en", "fi"):
        actual[f"{lang}.lm"] = copy_pin(model_pins[f"{lang}-model"], CO / f"generated/{lang}.lm",
                                        BUILD / f"{lang}.lm")
    from_co = read(CO / "PROTOCOL.json")["executable"]
    from_dr = read(DR / "FREEZE.json")["executable"]
    old_builds = read(MF / "STAGE0_BUILDS.json")["builds"]
    compile_items = (
        ("mf2023-move", "mf2023_move.cpp", ROOT / "scripts/mf2023_move.cpp", bins["mf2023-move"], LANE3),
        ("mf2023-deck", "mf2023_deck.cpp", ROOT / "scripts/mf2023_deck.cpp", bins["mf2023-deck"], LANE3),
        ("co2000-v1", "co2000_v1.cpp", ROOT / "scripts/co2000_v1.cpp", from_co, LANE3),
        ("co2012-v1", "dr2012_v1.cpp", LANE2 / "scripts/dr2012_v1.cpp", from_dr, LANE2),
    )
    for name in ("sd2019_v1.cpp", "sd2019_wb.cpp"):
        if name in pins:
            verify(pins[name], ROOT / "scripts" / name)
        shutil.copyfile(ROOT / "scripts" / name, BUILD / name)
        archive = MF / "generated/build" / name
        assert pin(BUILD / name)["sha256"] == pin(archive)["sha256"]
    clang = shutil.which("clang++")
    for name, file, src, binary_pin, archive_root in compile_items:
        spec = pins[file] if file in pins else next(
            row["source"] for row in old_builds if Path(row["source"]["path"]).name == file)
        source = copy_pin(spec, src, BUILD / file)
        reference = archive_root / binary_pin["path"]
        verify(binary_pin, reference)
        binary = BUILD / name
        _, metrics = native([clang, *BUILD_FLAGS, BUILD / file, "-o", binary], f"build-{name}")
        actual_bytes, expected = binary.read_bytes(), reference.read_bytes()
        metadata = []
        if actual_bytes != expected:
            assert len(actual_bytes) == len(expected) and mach_layout(actual_bytes) == mach_layout(expected)
            uuid, hashes, width, page, limit = mach_layout(actual_bytes)
            assert uuid // page == (uuid+15) // page
            slot = uuid // page
            code_page = slice(slot*page, min((slot+1)*page, limit))
            entry = hashes + slot*width
            assert actual_bytes[entry:entry+width] == sha256(actual_bytes[code_page]).digest()
            normalized = bytearray(actual_bytes)
            normalized[uuid:uuid+16] = expected[uuid:uuid+16]
            normalized[entry:entry+width] = sha256(normalized[code_page]).digest()
            assert normalized == expected
            metadata = [[uuid, 16], [entry, width]]
        actual[name] = dict(executable=pin(binary), source=source, archived=binary_pin,
                            differing_link_metadata=metadata, **metrics)
    return actual


def intake():
    from dr2012_model import replay as named_replay, split, trace
    from mf2023_run import coordinates, fields, packet_rows, prefix_rows, probe_rows_for, wire
    from ls2026_v1 import inverse, replay
    cpu = process_time()
    checkpoint("STAGE0_START", status="running", deadline_awake=deadline())
    memory = cap_probe()
    inp, builds = inputs(), rebuild()
    tag = "fi1"
    packet = read(PACKETS / f"{tag}.json")
    answer = read(ANSWERS / f"{tag}.json")
    deck, row = coordinates(answer)
    sizes = [len(r) for r in packet["ciphertext"]]
    key = dict(physical=deck, row=row, sites=[(p-answer["sites"][-1]) % N for p in answer["sites"]],
               advance=1)
    assert named_replay(key, answer["plaintext"], packet["ciphertext"]) == sizes
    _, rows = probe_rows_for(tag, row, row)
    wrong = next(p for p in rows[2:] if sum(i != v for i, v in enumerate(p)) == WIDTHS[tag])
    calls = {}
    probes, calls["mf2023-move"] = native(
        [BUILD / "mf2023-move"], "intake-probe",
        wire([["probe", 10, deadline(), 0], *prefix_rows(packet), [2], row, wrong]))
    depths = [int(fields(line, "probe")[0]) for line in probes[1:-3]]
    assert depths[0] == -1 and depths[1] >= 0
    found, calls["mf2023-deck"] = native(
        [BUILD / "mf2023-deck"], "intake-deck",
        wire([["suffix", seed("intake"), 10, deadline()], *packet_rows(packet), *packet["flags"], row]))
    assert list(map(int, fields(found[2], "deck"))) == deck
    assert trace(key, packet["ciphertext"]) == answer["plaintext"]
    actual, failure = replay(packet, inverse(deck), inverse(row), READERS)
    assert actual and failure is None
    assert replay(packet, inverse(deck), inverse(wrong), READERS)[1] is not None
    for name in ("co2000-v1", "co2012-v1"):
        args = [BUILD / name, BUILD / "fi.lm"]
        if name == "co2012-v1":
            args += [BUILD / "en.lm"]
        checked_rows, calls[name] = native(
            args, "intake-" + name, wire([[-1, 1, seed(name), 0, deadline()], deck,
                                         *([len(r), *r] for r in packet["ciphertext"]), key["sites"], row]))
        assert checked_rows[0].split()[:2] == ["decode", "1027"]
        assert split(list(map(int, checked_rows[1].split())), packet["ciphertext"]) == answer["plaintext"]
    checkpoint("STAGE0_INTAKE", status="pass", inputs=inp, builds=builds, memory_probe=memory,
               wrong_move_first_rejection_depth=depths[1], replayed_bodies=sizes, oracle_calls=calls,
               cpu_s=process_time()-cpu + sum(v["cpu_s"] for v in (*calls.values(), *memory,
                     *(r for r in builds.values() if "cpu_s" in r))))


def worker(job):
    from ls2026_v1 import search
    checked(LIBC.pthread_set_qos_class_self_np(9, 0))
    cpu = process_time()
    target = RUNS / job["name"] / "result.json"
    def record(data):
        write(target, data)
    maximum = math.ceil(job["cap"])
    resource.setrlimit(resource.RLIMIT_CPU, (maximum, maximum))
    data = search(read(PACKETS / f'{job["packet"]}.json'), N, READERS, job["widths"],
                  job["backend"], job["cap"], job["deadline"], progress=record, start=cpu)
    record(data)


def run_jobs(jobs, done):
    running = {}
    pending = deque(jobs)
    try:
        while running or pending:
            while pending and len(running) < 2 and awake() < pending[0]["deadline"]:
                job = pending.popleft()
                check(job["deadline"])
                log = RUNS / job["name"]
                log.mkdir(parents=True, exist_ok=True)
                write(log / "job.json", job)
                entry = BUILD / SCRIPT.name if job.get("frozen") else SCRIPT
                pid, free = launch([sys.executable, "-B", entry, "worker", log / "job.json"], log)
                running[pid] = (job, free)
            if not running:
                raise TimeoutError("Measured awake deadline before remaining jobs")
            reaped = wait(-1, os.WNOHANG)
            if reaped is None:
                now = awake()
                for pid, (job, _) in running.items():
                    if now >= job["deadline"]:
                        try:
                            os.kill(pid, signal.SIGTERM)
                        except ProcessLookupError:
                            pass
                sleep(1)
                continue
            pid, exit_code, cpu, rss = reaped
            job, free = running.pop(pid)
            target = RUNS / job["name"] / "result.json"
            result = read(target)
            if exit_code in (-signal.SIGKILL, -signal.SIGXCPU, -signal.SIGTERM):
                result = (result or {}) | dict(status="cap", hard_stop_signal=-exit_code,
                                                partial_statistics=True)
            elif exit_code:
                log = RUNS / job["name"] / "stderr.txt"
                raise RuntimeError(f'{job["name"]} exited {exit_code}: {log.read_text()[-3000:]}')
            done(job, result | dict(child_cpu_s=cpu, child_peak_rss_bytes=rss,
                                    prelaunch_free_bytes=free, exit_code=exit_code))
    finally:
        for pid in running:
            try:
                os.kill(pid, signal.SIGTERM)
            except ProcessLookupError:
                pass
        for pid in running:
            wait(pid)


def check_witness(packet, candidate, n=N, readers=READERS):
    from ls2026_v1 import inverse
    from wb2008_model import encode, replay
    assert list(range(n)) == sorted(candidate["physical"]) == sorted(candidate["row"])
    assert inverse(candidate["push"]) == candidate["row"]
    assert sum(i != p for i, p in enumerate(candidate["row"])) == candidate["width"]
    actual = replay(packet["ciphertext"], candidate["physical"], candidate["row"], 0,
                    packet["flags"], readers)
    assert actual == (candidate["traces"], candidate["bank"])
    bank = [p for p in candidate["bank"] if p != 0] + [0]
    labels = {p: i for i, p in enumerate(bank)}
    plain = [[labels[site] for site in row] for row in candidate["traces"]]
    assert encode(plain, candidate["physical"], candidate["row"], bank) == packet["ciphertext"]
    return [len(row) for row in plain]


def summarize(job, result):
    result = dict(result)
    packet = read(PACKETS / f'{job["packet"]}.json')
    candidates = result.pop("witnesses", [])
    exact = None
    replays = []
    for candidate in candidates:
        replays.append(check_witness(packet, candidate))
    key = None
    if candidates:
        assert len(candidates) == 1
        key = RUNS / job["name"] / "key.json"
        write(key, candidates[0])
        if job["packet"] in TAGS:
            from mf2023_run import coordinates
            planted = coordinates(read(ANSWERS / f'{job["packet"]}.json'))
            exact = planted == (candidates[0]["physical"], candidates[0]["row"])
    histogram = Counter({int(k): n for k, n in result.get("clauses", {}).items()})
    return dict(result, job=job, key=pin(key) if key else None, planted=exact,
                replayed_bodies=replays, median_clause=histogram_median(histogram),
                max_clause=max(histogram, default=None))


def histogram_median(histogram):
    count = sum(histogram.values())
    if count == 0:
        return None
    ranks = ((count+1)//2, (count+2)//2)
    def item(rank):
        for length, n in sorted(histogram.items()):
            rank -= n
            if rank <= 0:
                return length
        raise ValueError("clause rank")
    return sum(map(item, ranks)) / 2


def micro():
    from ls2026_v1 import BACKENDS
    start = awake()
    checkpoint("STAGE0_MICRO_START", status="running", deadline_awake=min(deadline(), start+600))
    jobs = [dict(name=f"micro-{backend}", packet="fi1", widths=[WIDTHS["fi1"]],
                 backend=backend, cap=570, deadline=min(deadline(), start+600)) for backend in BACKENDS]
    rows = {}
    def done(job, result):
        rows[job["backend"]] = summarize(job, result)
        checkpoint("STAGE0_MICRO_PARTIAL", rows=rows)
    run_jobs(jobs, done)
    def rank(backend):
        row = rows[backend]
        count = row.get("counts", {})
        return (row["status"] == "key", count.get("prefix_models", 0) > 0,
                count.get("prefix_models", 0)/max(row["child_cpu_s"], 1),
                row["iterations"]/max(row["child_cpu_s"], 1))
    chosen = max(BACKENDS, key=rank)
    checkpoint("STAGE0_MICRO", status="pass", rows=rows, chosen=chosen,
               rule="exact key, any prefix-consistent key, prefix-model rate, proposal rate",
               cpu_s=sum(row["child_cpu_s"] for row in rows.values()))


def brute_moves(packet, n, readers, widths):
    from ls2026_v1 import inverse
    from wb2008_model import replay
    perms = list(permutations(range(n)))
    leading = {body[0] for body, flags in zip(packet["ciphertext"], packet["flags"], strict=True)
               if flags[0] == 1}
    decks = [list(row) for row in perms if not leading or leading == {row[0]}]
    accepted = set()
    moves = 0
    checked_keys = 0
    for push in perms:
        if sum(i != p for i, p in enumerate(push)) not in widths:
            continue
        moves += 1
        pull = inverse(push)
        for deck in decks:
            checked_keys += 1
            if replay(packet["ciphertext"], deck, pull, 0, packet["flags"], readers):
                accepted.add(push)
                break
    return accepted, moves, checked_keys


def toys():
    from ls2026_v1 import inverse, search
    from mf2023_run import draw_row
    from wb2008_model import encode
    check()
    cpu = process_time()
    backend = read(OUT / "STAGE0_MICRO.json")["chosen"]
    cases = []
    checkpoint("STAGE0_TOYS_START", status="running")
    for i in range(24):
        check()
        n = 5 + i%3
        readers = 2 if n < 7 else 3
        widths = [2, 3, 4]
        rng = Random(seed(f"toy/{i}"))
        bank = [*rng.sample(list(range(2, n-1)), readers-1), 0]
        if n == 7:
            bank = [2, 4, 0] if i%2 else [2, 5, 0]
        while True:
            pull = draw_row(n, widths[i%len(widths)], rng)
            if pull.index(n-1) not in bank:
                break
        deck = rng.sample(range(n), n)
        plain = [[rng.randrange(readers) for _ in range(2+i%5+j)] for j in range(3)]
        plain[0][0] = readers-1
        if i%3 == 0:
            for row in plain:
                row[0] = readers-1
        glyphs = encode(plain, deck, pull, bank)
        flags = [[int(a == readers-1) for a in row] for row in plain]
        for j, row in enumerate(flags):
            row[-1-(j+i)%2:] = [-1] * (1+(j+i)%2)
        if i%4 == 0:
            glyphs[1][0] = (glyphs[0][0]+1) % n
            flags[1][0] = 1
        elif i%4 == 1:
            flags[-1][1] ^= 1
        packet = dict(ciphertext=glyphs, flags=flags)
        expected, moves, keys = brute_moves(packet, n, readers, widths)
        got = search(packet, n, readers, widths, backend, 15, deadline(), enumerate_moves=True)
        actual = {tuple(row["push"]) for row in got["witnesses"]}
        assert got["status"] in ("exhausted", "unsat") and actual == expected, (
            i, got["status"], sorted(expected-actual), sorted(actual-expected))
        for candidate in got["witnesses"]:
            check_witness(packet, candidate, n, readers)
        cases.append(dict(case=i, seed=seed(f"toy/{i}"), n=n, widths=widths, move_rows=moves,
                          deck_move_checks=keys, legal_moves=len(expected),
                          truth=tuple(inverse(pull)) in expected, clauses=got["clauses"],
                          status=got["status"]))
    checkpoint("STAGE0_TOYS", status="pass", cases=cases, cpu_s=process_time()-cpu,
               comparisons=sum(r["move_rows"] for r in cases),
               keys_tested=sum(r["deck_move_checks"] for r in cases),
               legal_moves=sum(r["legal_moves"] for r in cases))


def chart_witnesses():
    """Validate the frozen prefix equations on complete archived control keys."""
    from pysat.solvers import Solver
    from ls2026_v1 import Formula, inverse
    from mf2023_run import coordinates

    check()
    cpu = process_time()
    backend = read(OUT / "STAGE0_MICRO.json")["chosen"]
    rows = {}
    for tag in TAGS:
        check()
        packet = read(PACKETS / f"{tag}.json")
        deck, pull = coordinates(read(ANSWERS / f"{tag}.json"))
        push = inverse(pull)
        with Solver(name=backend) as solver:
            formula = Formula(solver, packet, N, READERS)
            formula.exact(formula.moved, WIDTHS[tag])
            positions = inverse(deck) + [None] * (len(formula.chart)-N)
            for parent, child, turn in formula.links:
                positions[child] = (push[(positions[parent]-turn) % N]+turn) % N
            assert not list(formula.link_conflicts(positions, push))
            assumptions = [formula.move[p][dst] for p, dst in enumerate(push)]
            assumptions += [entry[p] for entry, p in zip(formula.chart, positions, strict=True)]
            solver.conf_budget(30_000)
            assert solver.solve_limited(assumptions=assumptions) is True, tag
            rows[tag] = dict(chart_entries=len(positions), move_arrows=N,
                             base_clauses=formula.initial, support=WIDTHS[tag])
    checkpoint("STAGE0_CHART_WITNESSES", status="pass", witnesses=rows, cpu_s=process_time()-cpu)


def wrong_flags(packet, tag):
    from cz1759_model import prefix_lengths

    flags = [row[:] for row in packet["flags"]]
    first_half = sorted((t, b) for b, row in enumerate(flags)
                        for t, flag in enumerate(row) if flag >= 0)
    first_half = first_half[:len(first_half)//2]
    same_until = [0] * len(flags)
    for b, j, depth in prefix_lengths(packet["ciphertext"]):
        same_until[b] = max(same_until[b], depth)
        same_until[j] = max(same_until[j], depth)
    rng = Random(seed(f"wrong-schedule/{tag}"))
    choices = [(t, b) for t, b in first_half if t >= same_until[b] and t > 0]
    removed = rng.sample([(t, b) for t, b in choices if flags[b][t] == 1], 5)
    for t, b in removed:
        flags[b][t] = 0
    rng.shuffle(choices)
    added = []
    for t, b in choices:
        if (t, b) not in removed and flags[b][t] == 0 and 1 not in flags[b][t-1:t+2]:
            flags[b][t] = 1
            added.append((t, b))
            if len(added) == 5:
                break
    assert len(added) == len(removed) == 5
    return packet | {"flags": flags}, dict(removed=removed, added=added,
          order="(time within body, body), first half of supplied cells; shared openings protected")


def shuffled(packet, tag):
    from cz1759_model import prefix_lengths
    from fs1883_geometry import scan
    from ra1941_practice import shuffle_match

    glyphs = packet["ciphertext"]
    fixed = [(b, t) for b, row in enumerate(packet["flags"]) for t, flag in enumerate(row)
             if flag == 1]
    shuffle_seed = seed(f"shuffle/{tag}")
    altered, attempts = shuffle_match(glyphs, fixed, prefix_lengths(glyphs), shuffle_seed)
    assert all(Counter(a) == Counter(b) for a, b in zip(glyphs, altered, strict=True))
    assert all(a != b for row in altered for a, b in pairwise(row))
    return packet | {"ciphertext": altered, "windows": scan(altered)}, dict(
        seed=shuffle_seed, shuffle_attempts=attempts, fixed_space_cells=len(fixed),
        changed_cells=sum(a != b for row, new in zip(glyphs, altered, strict=True)
                          for a, b in zip(row, new, strict=True)))


def freeze():
    import pysat
    import pysolvers
    from ls2026_v1 import CONFLICT_SLICE
    check()
    stages = ("INTAKE", "MICRO", "TOYS", "CHART_WITNESSES")
    assert all(read(OUT / f"STAGE0_{label}.json")["status"] == "pass" for label in stages)
    backend = read(OUT / "STAGE0_MICRO.json")["chosen"]
    controls = {}
    for tag in ("en2", "fi1"):
        packet = read(PACKETS / f"{tag}.json")
        for label, make in (("wrong", wrong_flags), ("shuffle", shuffled)):
            name = f"{tag}-{label}"
            altered, info = make(packet, tag)
            path = PACKETS / f"{name}.json"
            write(path, altered)
            controls[name] = dict(parent=tag, role=label, packet=pin(path), **info)
    widths_wrong = dict(en2=17, en11=10, fi1=15, fi2=17)
    jobs = [(tag, tag, WIDTHS[tag], "plant") for tag in ("en2", "fi1", "en11", "fi2")]
    jobs += [(name, name, WIDTHS[item["parent"]], item["role"]) for name, item in controls.items()]
    jobs += [(tag+"-size", tag, widths_wrong[tag], "wrong-size") for tag in TAGS]
    checkpoint("FREEZE", status="frozen", solver="ls2026-v1", backend=backend,
               sources=freeze_sources(), build=[pin(BUILD / p) for p in (SCRIPT.name, "ls2026_v1.py")],
               backend_version=pysat.__version__, backend_module=pin(Path(pysolvers.__file__)),
               conflict_slice=CONFLICT_SLICE, worker_cap_cpu_s=900,
               controls=controls, jobs=[dict(name=name, packet=packet, widths=[width],
               role=role, backend=backend, cap=900, frozen=True) for name, packet, width, role in jobs],
               stage1_packets={tag: pin(PACKETS / f"{tag}.json") for tag in (*TAGS, *controls)},
               letters=0, read_bank="27 separated sites including zero; exclude push[82]",
               gate="At least 3/4 recovered plant keys with both Finnish cases attempted, "
                    "0 legal controls including wrong sizes, pooled plant clause median at most 40")
    checkpoint("STAGE0", status="pass", cpu_s=sum(read(OUT / f"STAGE0_{label}.json")["cpu_s"]
               for label in stages), gate_oracle="24 exact move-set checks and four archived charts")


def pilot():
    check()
    start = process_time()
    frozen = read(OUT / "FREEZE.json")
    assert read(OUT / "STAGE0.json")["status"] == "pass"
    for spec in (*frozen["sources"], *frozen["build"], frozen["backend_module"],
                 *frozen["stage1_packets"].values()):
        verify(spec)
    jobs = [job | dict(deadline=deadline()) for job in frozen["jobs"]]
    checkpoint("STAGE1_START", status="running", deadline_awake=deadline(), jobs=jobs)
    rows = {}
    def done(job, result):
        rows[job["name"]] = summarize(job, result)
        row = rows[job["name"]]
        checkpoint("STAGE1_PARTIAL", rows=rows)
        print(job["name"], row["status"], round(row["child_cpu_s"], 2), row.get("iterations"),
              row["median_clause"], row["max_clause"], flush=True)
    blocker = None
    try:
        run_jobs(jobs, done)
    except (TimeoutError, OSError) as error:
        blocker = str(error)
    histogram = Counter()
    for tag in TAGS:
        histogram.update({int(k): n for k, n in rows.get(tag, {}).get("clauses", {}).items()})
    hits = sum(rows.get(tag, {}).get("status") == "key" for tag in TAGS)
    control_keys = [job["name"] for job in jobs if job["role"] != "plant"
                    and rows.get(job["name"], {}).get("status") == "key"]
    median = histogram_median(histogram)
    passes = (len(rows) == len(jobs) and hits >= 3 and not control_keys
              and median is not None and median <= 40)
    checkpoint("STAGE1", status="pass" if passes else "fail", G1=passes, rows=rows,
               legal_plant_keys=hits, legal_control_keys=control_keys,
               plant_clause_histogram=dict(sorted(histogram.items())),
               plant_median_clause=median, plant_max_clause=max(histogram, default=None),
               cpu_s=sum(row["child_cpu_s"] for row in rows.values())+process_time()-start,
               missing=[job["name"] for job in jobs if job["name"] not in rows], blocker=blocker)
    checkpoint("GATES", status="G1 pass" if passes else "G1 fail", G1=passes,
               G2="eligible" if passes else "gated", stage3="gated", eyes="outside scope")


COMMANDS = dict(intake=intake, micro=micro, toys=toys, chart=chart_witnesses, freeze=freeze, pilot=pilot)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=(*COMMANDS, "worker"))
    parser.add_argument("job", type=Path, nargs="?")
    args = parser.parse_args()
    if args.stage == "worker":
        worker(read(args.job))
    else:
        start_receipt()
        environment(WORK / "tmp")
        os.environ["PYTHONPATH"] = str(ROOT / "scripts")
        COMMANDS[args.stage]()


if __name__ == "__main__":
    main()
