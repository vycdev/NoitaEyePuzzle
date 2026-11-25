"""Checks and one-worker power pilot for short-return row pruning on L1249."""
from collections import Counter
from hashlib import sha256
import os
from pathlib import Path
from random import Random
import shutil
import subprocess
import sys

import ft1578_runtime as r
import zr1750_data as d
from ls1748_data import alphabet, book, encode, readers
from lf1458_family import make_context
from zr1750_budget import bank_sizes


ROOT = r.ROOT
WORK = ROOT / "generated/shortreturn_1755"
OUT = ROOT / "results/shortreturn_1755_20261125"
PRIOR = ROOT / "generated/rowshare_1752"
ORACLE = ROOT / "generated/zeroread_1750/controls"
HISTORY = ROOT / "results/rowshare_1752_20261125"
HARD_LIMIT = 12600
CLOSEOUT = 300


def record(name, status, **fields):
    began = r.read(OUT / "START.json")["start_awake"]
    elapsed = r.awake() - began
    report = dict(status=status, awake_seconds=round(elapsed, 3), utc=r.utc(),
                  remaining_awake_seconds=round(HARD_LIMIT-elapsed, 3), **fields)
    r.write(OUT / f"{name}.json", report)
    print(name, status, report["awake_seconds"], flush=True)
    return report


def before(stage):
    end = r.read(OUT / "START.json")["start_awake"] + HARD_LIMIT - CLOSEOUT
    assert r.awake() < end, "awake budget reserves closeout"
    record(f"STAGE{stage}_START", "RUNNING", deadline_awake=end, free_bytes=r.free_disk())
    return end


def fresh(n, language, label, shuffle=True):
    seed = int.from_bytes(sha256(f"SHORTRETURN1755/{label}".encode()).digest()[:8], "big")
    rng = Random(seed)
    source = book(language)
    corpus = encode(source[len(source)//4:], alphabet(n))
    offsets = [rng.randrange(len(corpus) - size + 1) for size in d.LENGTHS]
    tokens = [list(corpus[i:i+size]) for i, size in zip(offsets, d.LENGTHS, strict=True)]
    sites = readers(n)
    key_seed = rng.getrandbits(63)
    generated, retries = make_context(sites)["keygen"](key_seed, n, len(sites))
    packet = d.packet(n, d.encrypt(tokens, generated["q"], generated["T"], sites))
    key = d.certify(packet, generated["q"], generated["T"], tokens)
    folder = WORK / "packets"
    folder.mkdir(exist_ok=True)
    public = folder / f"{label}.packet.json"
    truth = folder / f"{label}.key.json"
    r.write(public, packet)
    r.write(truth, key)
    rows = [dict(label=f"{label}-plant", input=r.pin(public), answer=r.pin(truth),
                 cards=n, language=language, kind="plant",
                 source=dict(seed=seed, offsets=offsets, key_seed=key_seed, row_draws=sum(retries)))]
    if shuffle:
        control = []
        for body in packet["ciphertext"]:
            line = body[:]
            for _ in range(40 * len(line)):
                i, j = rng.sample(range(len(line)), 2)
                if line[i] == line[j]:
                    continue
                line[i], line[j] = line[j], line[i]
                edges = [k for k in (i - 1, i, j - 1, j) if 0 <= k < len(line) - 1]
                if any(line[k] == line[k+1] for k in edges):
                    line[i], line[j] = line[j], line[i]
            assert Counter(line) == Counter(body) and line != body
            control.append(line)
        null = folder / f"{label}.shuffle.json"
        r.write(null, d.packet(n, control))
        rows.append(dict(label=f"{label}-shuffle", input=r.pin(null), answer=None,
                         cards=n, language=language, kind="shuffle"))
    return rows


def inherited(label, historical_id, n, language, kind, folder):
    # Take local copies only of explicitly named, opened synthetic packets.
    path = folder / f"{historical_id}.{'packet' if kind == 'plant' else 'shuffle'}.json"
    destination = WORK / "packets" / f"{label}.packet.json"
    destination.parent.mkdir(exist_ok=True)
    shutil.copyfile(path, destination)
    row = dict(label=label, input=r.pin(destination), answer=None, cards=n,
               language=language, kind=kind, inherited=r.pin(path))
    if kind == "plant":
        path = folder / f"{historical_id}.key.json"
        destination = WORK / "packets" / f"{label}.key.json"
        shutil.copyfile(path, destination)
        row["answer"] = r.pin(destination)
    return row


def seven(language, kind):
    return inherited(f"7-{language}-{kind}", f"stage2-7-{language}", 7, language, kind,
                     PRIOR / "archived-inputs")


def nine():
    rows = [inherited(f"9-{lang}-{kind}", f"stage2-9-{lang}", 9, lang, kind,
                      PRIOR / "archived-inputs")
            for lang in ("en", "fi") for kind in ("plant", "shuffle")]
    rows += [inherited(f"fresh-pilot-9-en-{kind}", "fresh-pilot-9-en", 9, "en", kind,
                       PRIOR / "packets") for kind in ("plant", "shuffle")]
    return rows


def load_case(row):
    path = d.path(row["input"])
    r.verify(row["input"])
    packet = r.read(path)
    assert set(packet) == {"n", "sites", "ciphertext"}
    assert packet["sites"] == readers(packet["n"])
    return path, packet


def native_input(packet, destination, crib=None):
    bodies = packet["ciphertext"]
    if crib is None:
        crib = [[None] * len(body) for body in bodies]
    with destination.open("w") as stream:
        print(packet["n"], len(packet["sites"]), len(bodies), file=stream)
        print(*packet["sites"], file=stream)
        for body, known in zip(bodies, crib, strict=True):
            print(len(body), *(v for g, x in zip(body, known, strict=True)
                               for v in (g, -1 if x is None else x)), file=stream)


def guard_library():
    guard = WORK / "memory.dylib"
    if not guard.exists():
        subprocess.run(["clang", "-O2", "-dynamiclib", ROOT / "scripts/lp1722_memory.c",
                        "-o", guard], check=True, timeout=45)
    return guard


def child(command, logfile, end, awake_cap):
    import time

    start = r.awake()
    stop = min(end, start + awake_cap)
    if stop <= start:
        raise TimeoutError("awake budget prevents launch")
    r.free_disk()
    watchdog = None
    peak_rss = threads = 0
    environment = dict(os.environ, DYLD_INSERT_LIBRARIES=str(guard_library()))
    with logfile.open("w") as stream:
        process = subprocess.Popen(command, stdout=stream, stderr=subprocess.STDOUT,
                                   env=environment)
        try:
            while True:
                pid, status, usage = os.wait4(process.pid, os.WNOHANG)
                if pid:
                    break
                rss, _, count = r.task_info(process.pid)
                peak_rss = max(peak_rss, rss)
                threads = max(count, threads)
                if rss >= r.RSS_LIMIT or r.awake() >= stop:
                    watchdog = "memory" if rss >= r.RSS_LIMIT else "awake"
                    process.kill()
                    _, status, usage = os.wait4(process.pid, 0)
                    break
                time.sleep(0.20)
            process.returncode = os.waitstatus_to_exitcode(status)
        finally:
            if process.returncode is None:
                process.kill()
                process.wait()
    if process.returncode == 86:
        watchdog = "memory"
    return dict(worker_exit=process.returncode, watchdog=watchdog,
                worker_cpu_seconds=usage.ru_utime+usage.ru_stime,
                worker_awake_seconds=r.awake()-start,
                peak_rss_bytes=max(peak_rss, usage.ru_maxrss), peak_sampled_threads=threads)


def projection_cases(end, row, letter, size, path, packet):
    import sr1755_probe

    folder = WORK / "pilot"
    folder.mkdir(exist_ok=True)
    stem = folder / row["label"]
    native = stem.with_suffix(".input")
    native_input(packet, native)
    projected = stem.with_suffix(".returns")
    stats = child([WORK / "returns", native, str(letter)], projected, end, 605)
    assert stats["worker_exit"] == 0, (row["label"], stats, projected.read_text()[-200:])
    survivors = set(map(int, projected.read_text().split()))
    assert survivors <= set(range(size))
    projection = dict(rows_after=len(survivors), output=r.pin(projected), **stats)

    probed = stem.with_suffix(".probe.json")
    log = stem.with_suffix(".probe.log")
    stats = child([sys.executable, "-B", ROOT / "scripts/sr1755_probe.py", path, str(letter),
                   probed], log, end, 480)
    if stats["watchdog"]:
        rejected = set()
        result = dict(rejected=[], unknown=list(range(size)), witnessed=[], bank_size=size,
                      incomplete=stats["watchdog"], conflict_budget=sr1755_probe.CONFLICTS)
        r.write(probed, result)
    else:
        assert stats["worker_exit"] == 0, (row["label"], stats, log.read_text()[-2000:])
        result = r.read(probed)
        rejected = set(result["rejected"])
    assert set(result["witnessed"]) | set(result["unknown"]) | rejected == set(range(size))
    assert sum(map(len, (result["witnessed"], result["unknown"], rejected))) == size
    probing = dict(rows_after=size-len(rejected), rejected=len(rejected),
                   witnessed=len(result["witnessed"]), unresolved=len(result["unknown"]),
                   conflicts=result.get("conflicts"), output=r.pin(probed), **stats)
    return projection, probing, survivors, set(range(size))-rejected


def returns_count(packet):
    gaps = Counter()
    for line in packet["ciphertext"]:
        previous = {}
        for t, glyph in enumerate(line):
            if glyph in previous:
                gaps[t-previous[glyph]] += 1
            previous[glyph] = t
    return sum(gaps[x] for x in range(2, 13))


def arm(end, row, oracle=None):
    path, packet = load_case(row)
    sizes = bank_sizes(packet["n"], packet["sites"])
    letter = max(range(len(sizes)), key=sizes.__getitem__)
    size = sizes[letter]
    projection, probing, surviving_projection, surviving_probe = projection_cases(
        end, row, letter, size, path, packet)
    result = dict(row, letter=letter, rows_before=size, bank_sizes=sizes, returns_gap_2_to_12=returns_count(packet),
                  projection=projection, probe=probing,
                  intersection_size=len(surviving_projection & surviving_probe))
    if oracle:
        key_count = 0
        legal_rows = set()
        for _, indices in d.keys(packet, oracle):
            legal_rows.add(indices[letter])
            key_count += 1
        assert legal_rows <= (surviving_projection & surviving_probe), (
            row["label"], legal_rows - surviving_projection, legal_rows - surviving_probe)
        result.update(oracle=r.pin(oracle), legal_keys_before=key_count,
                      legal_keys_after_projection=key_count, legal_keys_after_probe=key_count,
                      distinct_oracle_rows=len(legal_rows))
    if row.get("answer"):
        r.verify(row["answer"])
        answer = r.read(d.path(row["answer"]))
        d.certify(packet, answer["q"], answer["T"], answer["plaintext"])
        catalogue = d.catalogues(packet["n"], tuple(packet["sites"]))
        index = catalogue[letter].index(tuple(answer["T"][letter]))
        result.update(planted_row_index=index, planted_after_projection=index in surviving_projection,
                      planted_after_probe=index in surviving_probe)
        assert result["planted_after_projection"] and result["planted_after_probe"], result
    print(row["label"], size, projection["rows_after"], probing["rows_after"], flush=True)
    return result


def regression():
    frozen = r.read(HISTORY / "FREEZE.json")
    binary = r.verify(frozen["native_binary"])
    row = seven("en", "plant")
    path = WORK / "regression.bin"
    stats = WORK / "regression.stats"
    archive = PRIOR / "seven/7-en-plant.bin"
    packet = load_case(row)[1]
    if not stats.exists():
        inp = WORK / "regression.input"
        native_input(packet, inp)
        observation = child([d.path(binary), inp, path, stats, "600", "1400", "learn"],
                            WORK / "regression.log", before(0), 1405)
        assert observation["worker_exit"] == 0, observation
    found = list(d.keys(packet, path))
    status, _, cpu, count, *_ = stats.read_text().splitlines()[0].split()
    assert status == "COMPLETE" and len(found) == int(count) == 12
    assert set(found) == set(d.keys(packet, archive)) and len(set(found)) == 12
    from zr1750_run import graded
    result = graded(dict(row, output=r.pin(path), status=status, keys=len(found)), WORK, frozen)
    record("STAGE0", "PASS", regression=dict(cpu_seconds=float(cpu), keys=len(found),
           archive=r.pin(archive), same_key_set=True, binary=binary, score=result["selected"]),
           ledger_previous_exact_test=False, ledger_related_steps=[1591, 1594, 1636, 1643, 1644, 1646],
           free_bytes=r.free_disk())


def pilot():
    from sr1755_probe import CONFLICTS, PREFIX_DEPTH

    end = before(1)
    assert r.read(OUT / "STAGE0.json")["status"] == "PASS"
    rows = nine()
    # The archived six cases are three distinct plants and their shuffles.
    # Add one new Finnish pair to reach four genuinely distinct pilot plants.
    rows += fresh(9, "fi", "additional-9-fi")
    record("PILOT_PLAN", "FROZEN", pilot_cases=rows, probe_conflicts_per_row=CONFLICTS,
           probe_initial_prefix_depth=PREFIX_DEPTH, probe_case_awake_cap=480, rss_limit_bytes=r.RSS_LIMIT,
           pass_rule="At least two plant banks shrink by at least 5x in an arm; "
                     "the matched shuffle must retain no larger fraction for each credited plant.",
           source_dependencies=[r.pin(ROOT/"scripts"/name) for name in
                                ("lp1722_memory.c", "rs1752_search.cpp", "rs1752_solver.py", "sr1755_returns.cpp",
                                 "sr1755_probe.py", "sr1755_run.py")])
    subprocess.run(["clang++", "-Wall", "-Wextra", "-std=c++20", "-O3",
                    ROOT / "scripts/sr1755_returns.cpp", "-o", WORK / "returns"],
                   check=True, timeout=min(45, end-r.awake()))
    tiny = r.read(HISTORY / "TINY.json")["cases"]
    audit = []
    for case in tiny:
        oracle = ORACLE / f"{case['label']}.brute.bin"
        assert r.verify(case["output"])["bytes"] == r.pin(oracle)["bytes"]
        result = arm(end, {k: case[k] for k in ("label", "cards", "input")}, oracle)
        assert result["legal_keys_before"] == case["keys"]
        audit.append(result)
    for lang in ("en", "fi"):
        for kind in ("plant", "shuffle"):
            row = seven(lang, kind)
            oracle = PRIOR / "seven" / f"{row['label']}.bin"
            audit.append(arm(end, row, oracle))
    record("SOUNDNESS", "PASS", tiny_sets=len(tiny), seven_card_sets=4, cases=audit)
    results = []
    for row in rows:
        results.append(arm(end, row))
        record("PILOT_PROGRESS", "RUNNING", cases=results)
    passes = {}
    for method in ("projection", "probe"):
        credited = []
        for plant, null in zip(results[::2], results[1::2], strict=True):
            assert (plant["kind"], null["kind"]) == ("plant", "shuffle")
            before_count, after = plant["rows_before"], plant[method]["rows_after"]
            if after * 5 <= before_count and null[method]["rows_after"] * before_count <= (
                    after * null["rows_before"]):
                credited.append(plant["label"])
        passes[method] = credited
    passed = [method for method, cases in passes.items() if len(cases) >= 2]
    record("STAGE1", "PASS" if passed else "STOP_AT_POWER_PILOT",
           cases=results, qualifying_plants=passes, passing_methods=passed)


if __name__ == "__main__":
    r.environment(WORK / "tmp")
    commands = {"regression": regression, "pilot": pilot}
    commands[sys.argv[1]]()
