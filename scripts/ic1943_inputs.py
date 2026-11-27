"""Rebuild and verify synthetic inputs for the Separator16 window-chain pilot."""

import argparse
from hashlib import sha256
from itertools import combinations
import json
from random import Random
from resource import RUSAGE_CHILDREN, getrusage
from stat import S_IMODE
from subprocess import check_output, run
from time import process_time
from unittest.mock import patch

from cz1759_model import prefix_lengths
from el1774_model import Practice
from ft1578_runtime import ROOT, awake, environment, pin, read, utc, verify, write
from nj1775_run import parse_body
import ss1942_inputs as previous


OUT = ROOT / "results/isochain_1943_20261127"
WORK = OUT / "generated"
PREVIOUS = "f2dd61922"
ORIGINAL = "results/sepsolve_1942_20261127"
N, SPACE = previous.N, previous.SPACE
LENGTHS = previous.LENGTHS
SHIFTS = ((0, 24, 1, 26, 33), (6, 20, 8, 21, 33))


def checkpoint(name, **fields):
    elapsed = awake() - read(OUT / "START.json")["awake_start"]
    record = dict(utc=utc(), awake_seconds=round(elapsed, 3), **fields)
    write(OUT / f"{name}.json", record)
    return record


def begin(stage, cap):
    start = read(OUT / "START.json")["awake_start"]
    now = awake()
    old = read(OUT / f"{stage}_START.json")
    deadline = old["deadline_awake"] if old else min(start + 14400, now + cap)
    check_clock(deadline)
    if old is None:
        checkpoint(f"{stage}_START", deadline_awake=deadline, stage_awake_cap=cap)
    return deadline


def check_clock(deadline):
    if awake() >= deadline:
        raise TimeoutError("Stage awake time limit")


def cpu():
    children = getrusage(RUSAGE_CHILDREN)
    return process_time() + children.ru_utime + children.ru_stime


def git_blob(revision, path):
    return check_output(["git", "-c", "pack.threads=1", "show", f"{revision}:{path}"],
                        cwd=ROOT, timeout=30)


def load_packet(spec):
    cipher = [list(map(int, line.split())) for line in (ROOT / verify(spec)["path"]).read_text().splitlines()]
    assert tuple(map(len, cipher)) == LENGTHS
    assert all(0 <= g < N for body in cipher for g in body)
    return cipher


def new_practice(book, frame, shifted=False):
    _, prose = parse_body((ROOT / verify(book["raw"])["path"]).read_text(encoding="utf-8-sig"))
    assert sha256(prose.encode()).hexdigest() == book["body_sha256"]
    practice = Practice(frame, {book["id"]: prose})
    if not shifted:
        return practice
    practice.windows = [*practice.windows, *SHIFTS]
    draw_source = practice.source

    def source(spec, seed):
        plain, offsets = draw_source(spec, seed)
        rng = Random(seed)
        for i, s, j, t, width in SHIFTS:
            assert plain[i][:s] == plain[j][:s]
            siblings = {row[s] for row in plain if row[:s] == plain[i][:s]}
            plain[j][s:t] = [rng.choice(sorted(set(range(SPACE)) - siblings)),
                             *[rng.randrange(SPACE) for _ in range(t - s - 1)]]
            assert plain[i][s:s + width] == plain[j][t:t + width]
        assert prefix_lengths(plain) == practice.pairs
        assert all(plain[i][s:s + w] == plain[j][t:t + w] for i, s, j, t, w in practice.windows)
        return plain, offsets

    practice.source = source
    return practice


def unrelated_windows(tag, windows, opening_pairs):
    """Replace the other endpoint, preserving its clock and the window width."""
    openings = {(i, j): depth for i, j, depth in opening_pairs}
    parent = {(i, t): (i, t) for i, size in enumerate(LENGTHS) for t in range(size)}

    def root(cell):
        while parent[cell] != cell:
            cell = parent[cell]
        return cell

    for i, j in combinations(range(len(LENGTHS)), 2):
        for k in range(openings[i, j]):
            parent[root((i, k))] = root((j, k))
    for i, s, j, t, width in windows:
        for k in range(width):
            parent[root((i, s + k))] = root((j, t + k))
    rng = Random(f"ic1943/{tag}/n3")
    result = []
    for i, s, j, t, width in windows:
        choices = [b for b, size in enumerate(LENGTHS) if b not in (i, j) and t + width <= size
                   and all(root((i, s + k)) != root((b, t + k)) for k in range(width))]
        # Prefer a different opening branch so the window is an unrelated stretch.
        distant = [b for b in choices if openings[tuple(sorted((i, b)))] == 2]
        assert choices
        result.append([i, s, rng.choice(distant or choices), t, width])
    return result


def prefix_geometry(plain, windows):
    result = []
    for i, s, j, t, width in windows:
        left, right = plain[i][:s], plain[j][:t]
        common = next((k for k, (x, y) in enumerate(zip(left, right)) if x != y), min(s, t))
        action = next((k for k, (x, y) in enumerate(zip(left, right)) if (x == SPACE) != (y == SPACE)),
                      min(s, t))
        branch_spaces = [[k for k, x in enumerate(seq) if k >= common and x == SPACE]
                         for seq in (left, right)]
        assert plain[i][s:s + width] == plain[j][t:t + width]
        result.append(dict(window=[i, s, j, t, width], offset=t-s, common_plain_clock=common,
                           common_action_clock=action, differing_prefix_space_clocks=branch_spaces,
                           shared_space_schedule=all(x != SPACE for seq in (left, right) for x in seq[action:]),
                           copy_spaces=plain[i][s:s + width].count(SPACE)))
    return result


def intake():
    started = cpu()
    deadline = begin("STAGE0", 1800)
    manifest = json.loads(git_blob(PREVIOUS, f"{ORIGINAL}/STAGE0.json"))
    sources = json.loads(git_blob(PREVIOUS, f"{ORIGINAL}/SOURCES.json"))["selected"]
    close = json.loads(git_blob(PREVIOUS, f"{ORIGINAL}/STAGES_2_TO_4.json"))
    assert close["answers_locked"] and "0 of 4 plants" in close["stage3"]
    frame = read(ROOT / verify(manifest["framing"])["path"])["framing"]
    windows = frame["planted_windows"]
    source = ROOT / "scripts/ss1942_generator.cpp"
    verify(manifest["generator"], source)
    assert source.read_bytes() == git_blob(previous.BASE, "scripts/ra1941_sim.cpp")
    binary = WORK / "bin/ss1942-generator"
    run(["clang++", "-std=c++17", "-O3", source, "-o", binary], check=True, timeout=75)
    decks, replays, geometry = {}, {}, {}
    with patch.object(previous, "WORK", WORK):
        for tag in previous.TAGS:
            check_clock(deadline)
            old = manifest["decks"][tag]
            heldout = tag.startswith("T")
            origin = PREVIOUS
            try:
                cipher = {kind: load_packet(spec) for kind, spec in old["packets"].items()}
                answer_stat = (ROOT / old["answer"]["path"]).stat()
                if heldout and (S_IMODE(answer_stat.st_mode) != 0 or answer_stat.st_size != old["answer"]["bytes"]):
                    raise ValueError(f"Held-out answer no longer matches its sealed metadata: {tag}")
            except (OSError, ValueError, AssertionError):
                if not heldout:
                    raise
                model = new_practice(sources[tag], frame)
                old = previous.draw(tag, sources[tag], model, deadline)
                cipher = {kind: load_packet(spec) for kind, spec in old["packets"].items()}
                origin = "fresh draw from the step 1942 audited edition and source recipe"
            if not heldout:
                truth = read(ROOT / verify(old["answer"])["path"])
                replays[tag] = previous.generator_check([(truth["keys"][k], truth["plaintext"], cipher[k])
                                                        for k in ("plant", "n1")])
                assert replays[tag] == old["native_replay"]
                geometry[tag] = prefix_geometry(truth["plaintext"], windows)
            decks[tag] = dict(origin=origin, answer=old["answer"], packets=old["packets"],
                              answer_access="metadata only, mode 000" if heldout else "opened development")

        # A single short copy cannot by itself supply 60 links. Add the preselected
        # E1/W1 and E4/E5 insertion controls if either development deck lacks even
        # 60 clock pairs from identical space schedules since the reset.
        insufficient = any(sum(row["window"][-1] for row in rows if row["shared_space_schedule"] and row["offset"])
                           < 60 for rows in geometry.values())
        if insufficient:
            for original in ("D1", "D2"):
                check_clock(deadline)
                tag = f"{original}s"
                book = sources[original]
                model = new_practice(book, frame, shifted=True)
                master = int.from_bytes(sha256(f"ic1943/shift/{tag}".encode()).digest()[:20], "big")
                fresh = previous.draw(tag, book, model, deadline, master=master)
                replays[tag] = fresh["native_replay"]
                decks[tag] = dict(origin="fresh shifted diagnostic", seed=master, answer=fresh["answer"],
                                  packets=fresh["packets"], answer_access="opened development")
                truth = read(ROOT / verify(fresh["answer"])["path"])
                geometry[tag] = prefix_geometry(truth["plaintext"], model.windows)

    for tag, deck in decks.items():
        check_clock(deadline)
        declared = [*windows, *SHIFTS] if tag.endswith("s") else windows
        partners = unrelated_windows(tag, declared, frame["opening_pairs"])
        path = WORK / "packets" / f"{tag}-n3.json"
        write(path, dict(ciphertext=deck["packets"]["plant"], windows=partners))
        deck.update(windows=declared, n3=pin(path))

    checkpoint("STAGE0", status="PASS", cpu_seconds=round(cpu() - started, 6),
               upstream=PREVIOUS, generator_revision=previous.BASE, generator=pin(source),
               rebuilt_binary=pin(binary), frame=manifest["framing"], decks=decks,
               recipe="Independent prose after each opening fork, with copy equality components projected after drawing. Shift controls add two exact insertions after the shared openings.",
               shifted_windows=SHIFTS if insufficient else [], opened_geometry=geometry,
               native_replays=replays)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.parse_args()
    for part in ("bin", "eval", "packets", "tmp"):
        (WORK / part).mkdir(parents=True, exist_ok=True)
    environment(WORK / "tmp")
    intake()
