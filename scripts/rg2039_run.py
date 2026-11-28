"""Replay and measure supplied-move deck recovery on synthetic Separator sheets."""

from collections import Counter
from hashlib import sha256
from itertools import pairwise
from random import Random
import subprocess
import sys
import time
import os

from ft1578_runtime import ROOT, RSS_LIMIT, awake, environment, free_disk, pin, read, task_info, utc, verify, write

OUT = ROOT / "results/deckrung_2039_20261128"
WORK = OUT / "generated"
environment(WORK / "tmp")

from cz1759_model import prefix_lengths
from dr2012_model import N, SPACE, draw, make_factory, replay, shuffle_control, split
from fs1883_geometry import scan
from sz1996_practice import GEOMETRY
from wb2008_model import replay as bank_replay
from wd2007_model import affine_distance

LANE3 = ROOT.with_name("NoitaEyePuzzle-lane3")
MF = LANE3 / "results/movefirst_2023_20261128"
OLD = ROOT / "results/spacedeck_2019_20261128"
CO = ROOT / "results/cipheronly_2000_20261128"
TAGS = ("en2", "en11", "fi1", "fi2")
START = read(OUT / "START.json")
HARD = START["start_awake"] + START["awake_cap_s"]
DEADLINE = HARD - 150
MF_REV = "88e254a3d"
DR_REV = "63035c134"


def seed(label):
    return int.from_bytes(sha256(f"deckrung-2039/v1/{label}".encode()).digest()[:8], "big")


def check(reserve=0):
    if awake() + reserve >= DEADLINE:
        raise TimeoutError("Step 2039 measured awake limit reached its closeout reserve")
    return free_disk()


def receipt(name, **fields):
    record = dict(utc=utc(), awake_s=round(awake() - START["start_awake"], 3), **fields)
    write(OUT / f"{name}.json", record)
    print(name, record["awake_s"], record.get("status", ""), flush=True)
    return record


def wire(rows):
    return "".join(" ".join(map(str, row)) + "\n" for row in rows)


def run(name, command, data=None, limit=None, watch_memory=True):
    free = check()
    folder = WORK / "jobs" / name
    folder.mkdir(parents=True, exist_ok=True)
    infile = folder / "stdin.txt"
    infile.write_text(data or "")
    before = awake()
    with infile.open() as src, (folder / "stdout.txt").open("w") as dst, (
        folder / "stderr.txt"
    ).open("w") as err:
        child = subprocess.Popen(command, stdin=src, stdout=dst, stderr=err, text=True)
        stopped = None
        peak = 0
        max_threads = 0
        reaped = False
        try:
            while True:
                pid, status, usage = os.wait4(child.pid, os.WNOHANG)
                if pid:
                    reaped = True
                    break
                rss, _, threads = task_info(child.pid)
                peak = max(peak, rss)
                max_threads = max(max_threads, threads)
                if watch_memory and peak >= RSS_LIMIT:
                    stopped = "5 GiB RSS cap"
                elif awake() >= min(DEADLINE, before + limit if limit else DEADLINE):
                    stopped = "awake limit"
                if stopped:
                    try:
                        child.kill()
                    except ProcessLookupError:
                        pass
                    _, status, usage = os.wait4(child.pid, 0)
                    reaped = True
                    break
                time.sleep(.06)
        finally:
            if not reaped:
                try:
                    child.kill()
                except ProcessLookupError:
                    pass
                _, status, usage = os.wait4(child.pid, 0)
            child.returncode = os.waitstatus_to_exitcode(status)
    timing = dict(cpu_s=round(usage.ru_utime + usage.ru_stime, 6),
                  free_bytes_before=free, peak_rss_bytes=max(peak, usage.ru_maxrss),
                  sampled_threads=max_threads, awake_s=round(awake() - before, 6),
                  stopped=stopped, returncode=child.returncode)
    if child.returncode and not stopped:
        raise RuntimeError(f"{name}: {(folder / 'stderr.txt').read_text()}")
    return (folder / "stdout.txt").read_text().splitlines(), timing


def build(source, target, revision=None, dependencies=(), options=()):
    check()
    folder = WORK / "build"
    folder.mkdir(exist_ok=True)
    source_path = ROOT / "scripts" / source
    if revision:
        for filename in (source, *dependencies):
            check()
            (folder / filename).write_bytes(subprocess.check_output(
                ["git", "show", f"{revision}:scripts/{filename}"]))
        source_path = folder / source
    command = ["clang++", "-O3", "-std=c++20", "-Wall", "-Wextra", "-Werror", *options,
               str(source_path), "-o", str(folder / target)]
    _, timing = run("build-" + target, command, limit=90)
    assert not timing["returncode"]
    return dict(source=pin(source_path), executable=pin(folder / target), revision=revision,
                timing=timing)


def locate(spec):
    for base in (ROOT, LANE3):
        path = base / spec["path"]
        if path.is_file():
            verify(spec, path)
            return path
    raise FileNotFoundError(spec["path"])


def archive(tag):
    folder = MF / "generated/stage1" / tag
    packet = read(folder / "packet.json")
    archived_deck = read(folder / "exact-suffix-deck.json")
    rec = read(OLD / "STAGE2.json")["rows"][tag]
    answer_path = locate(rec["sealed_answer"])
    answer = read(answer_path)
    shift = answer["sites"][SPACE]
    deck = answer["q"][shift:] + answer["q"][:shift]
    move = [(answer["separator_row"][(i + shift) % N] - shift) % N for i in range(N)]
    key = dict(physical=deck, advance=1, row=move, sites=[(x - shift) % N for x in answer["sites"]])
    assert archived_deck["physical"] == deck and archived_deck["row"] == move
    assert packet == read(locate(rec["packet"]))
    assert scan(packet["ciphertext"]) == list(map(tuple, packet["windows"]))
    replay(key, answer["plaintext"], packet["ciphertext"])
    return packet, key, answer["plaintext"]


def models():
    protocol = read(CO / "PROTOCOL.json")
    return [locate(protocol["model_pins"][lang]["pin"]) for lang in ("en", "fi")]


def known_wire(glyphs, key):
    return wire([[-1, key["advance"], seed("known"), 0, DEADLINE], key["physical"],
                 *([len(row), *row] for row in glyphs), key["sites"], key["row"]])


def stage0():
    started = time.process_time()
    receipt("STAGE0_START", status="STARTED", free_bytes=check())
    builds = [build("mf2023_deck.cpp", "mf2023-deck", MF_REV,
                    ("sd2019_v1.cpp", "sd2019_wb.cpp")),
              build("dr2012_v1.cpp", "co2012-v1", DR_REV)]
    archived = {}
    for tag in TAGS:
        packet, key, plain = archive(tag)
        old = MF / "generated/stage1" / tag / "deck-suffix" / "wire.txt"
        first, *body = old.read_text().splitlines()
        mode, fixed_seed, _, _ = first.split()
        lines, timing = run("stage0-" + tag, [WORK / "build/mf2023-deck"],
                            wire([[mode, fixed_seed, 60, DEADLINE]]) + "\n".join(body) + "\n")
        assert lines and lines[0].startswith("summary ")
        deck = list(map(int, lines[2].split()[1:])) if len(lines) > 2 else None
        exact = deck == key["physical"]
        aligned = affine_distance(deck, key["physical"]) if deck else None
        fits = (bank_replay(packet["ciphertext"], deck, key["row"], 0, packet["flags"])
                if deck else None)
        archived[tag] = dict(exact_fixed_gauge=exact, affine_alignment=aligned,
                             replay_bodies=len(replay(key, plain, packet["ciphertext"])) if exact else 0,
                             bank_replay=bool(fits), solver_summary=lines[0], **timing)
    if not all(row["exact_fixed_gauge"] and row["bank_replay"] for row in archived.values()):
        return receipt("STAGE0", status="FAIL", builds=builds, archived=archived)
    packet, key, plain = archive("fi1")
    lines, known_cpu = run("stage0-reader",
                           [WORK / "build/co2012-v1", *models()],
                           known_wire(packet["ciphertext"], key), limit=20)
    assert lines[0].split()[:2] == ["decode", "1027"]
    assert split(list(map(int, lines[1].split())), packet["ciphertext"]) == plain
    fresh = generate()
    return receipt("STAGE0", status="PASS", builds=builds, archived=archived,
                   reader_roundtrip=dict(characters=1027, bodies=9, **known_cpu), fresh=fresh,
                   controller_cpu_s=round(time.process_time() - started, 6),
                   free_bytes_after=check())


def normalized_move(key):
    shift = key["sites"][SPACE]
    return [(key["row"][(i + shift) % N] - shift) % N for i in range(N)]


def generate():
    input_dir, eval_dir = WORK / "input", WORK / "evaluator"
    input_dir.mkdir(exist_ok=True)
    eval_dir.mkdir(exist_ok=True)
    eval_dir.chmod(0o700)
    protocol = read(CO / "PROTOCOL.json")
    specs = protocol["plant_specs"]
    books = WORK / "books"
    books.mkdir(exist_ok=True)
    for spec in specs.values():
        source = locate(spec["raw"])
        path = books / f'pg{spec["id"]}.txt'
        if not path.exists():
            path.write_bytes(source.read_bytes())
    old = read(CO / "STAGE1_SEAL.json")["cases"]
    prior = [read(locate(old[tag]["answer"])) for tag in ("en1", "en2", "fi1", "fi2")]
    factory = make_factory(read(ROOT / GEOMETRY)["geometry"]["frame"], prior, specs, books)
    cases = {}
    for tag in ("en1", "en2", "fi1", "fi2"):
        spec = specs[tag[:2] + str(int(tag[-1]) - 1)]
        case = draw(factory, spec, books / f'pg{spec["id"]}.txt',
                    f"deckrung-2039/v1/fresh/{tag}", 16, check)
        cases[tag] = case
    fresh = {}
    for lang in ("en", "fi"):
        tag = f"{lang}1"
        control = shuffle_control(cases[tag], seed(f"shuffle/{tag}"))
        control["supplied_move"] = normalized_move(cases[tag]["key"])
        cases["shuffle-" + lang] = control
    for tag, case in cases.items():
        glyphs = case["glyphs"]
        assert all(a != b for row in glyphs for a, b in pairwise(row))
        move = normalized_move(case["key"]) if case["role"] == "plant" else case["supplied_move"]
        path = input_dir / f"{tag}.json"
        write(path, dict(ciphertext=glyphs, supplied_move=move, windows=scan(glyphs)))
        answer = eval_dir / f"{tag}.json"
        write(answer, case)
        fresh[tag] = dict(input=pin(path), evaluator=pin(answer),
                          fork_pairs=len(prefix_lengths(glyphs)), glyphs=sum(map(len, glyphs)),
                          source=case.get("source", case.get("matching")),
                          counts_matched=(all(Counter(a) == Counter(b) for a, b in zip(
                              glyphs, cases[tag.removeprefix("shuffle-") + "1"]["glyphs"], strict=True))
                              if tag.startswith("shuffle") else None))
    return fresh


if __name__ == "__main__":
    if sys.argv[1:] == ["stage0"]:
        stage0()
    else:
        raise SystemExit("usage: rg2039_run.py stage0")
