"""Rebuild the pinned puzzle tools and port the score call without editing archives."""

import json
from pathlib import Path
import shutil
import subprocess

from br2061_build import marked_replace, models
from dh2050_build import FLAGS
from ft1578_runtime import ROOT, awake, environment, free_disk, pin, read, utc, verify, write

OUT = ROOT / "results/twomoverrepair_2087_20261129"
WORK = OUT / "generated"
BUILD = WORK / "build"
BR = ROOT / "results/basinreach_2061_20261129"
SW = ROOT / "results/siterepair_2075_20261129"
DA = ROOT / "results/deckanneal_2046_20261128"
PROGRAM = BUILD / "tr2087-v1"
LEGACY = BUILD / "br2061-v1"
API = BUILD / "tr2087-score.dylib"
VERSION = "tr2087-v1"


def check(end):
    if awake() >= end:
        raise TimeoutError("Step 2087 reached its measured awake deadline")


def checkpoint(label, **fields):
    start = read(OUT / "START.json")
    row = dict(utc=utc(), awake_s=round(awake() - start["awake_start"], 3), **fields)
    write(OUT / f"{label}.json", row)
    print(label, row.get("status", ""), row["awake_s"], flush=True)
    return row


def begin(stage, reserve=240):
    start = read(OUT / "START.json")
    end = start["awake_start"] + start["hard_awake_s"] - reserve
    check(end)
    checkpoint(f"{stage}_START", status="RUNNING", deadline_awake=end, free_bytes=free_disk())
    return end


def command(argv, end, cwd=ROOT, **kwargs):
    check(end)
    free_disk()
    return subprocess.run(argv, cwd=cwd, check=True, timeout=min(180, end - awake()), **kwargs)


def pinned_file(spec, destination):
    """Copy an allowlisted historical dependency into this task's scratch."""
    rel = Path(spec["path"])
    paths = (ROOT / rel, ROOT.parent / "NoitaEyePuzzle" / rel,
             *(ROOT.parent / f"NoitaEyePuzzle-lane{i}" / rel for i in range(3, 16)))
    for source in paths:
        if source.is_file():
            verify(spec, source)
            destination.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(source, destination)
            return dict(source=str(source), copy=verify(spec, destination))
    raise FileNotFoundError(f"Pinned input absent from local clones: {rel}")


def assemble():
    reader = (BUILD / "br2061_reader.cpp").read_text()
    reader = marked_replace(reader, '#include "br2061_entry.hpp"', '#include "tr2087_entry.hpp"')
    reader = marked_replace(reader, "br_packet(packet, key, seed, start, budget, deadline, arm, limit);",
                            """int extra_site = -1;
            Deck extra_pull;
            std::cin >> extra_site;
            for (int& p : extra_pull) std::cin >> p;
            if (!std::cin || !permutation(extra_pull) || extra_site < -1 || extra_site >= N ||
                (extra_site < 0 ? width(extra_pull) != 0 : width(extra_pull) < 4 || width(extra_pull) > 12))
                throw std::runtime_error("second mover packet");
            tr_packet(packet, key, seed, start, budget, deadline, arm, limit, extra_site, extra_pull);""")
    (BUILD / "tr2087_reader.cpp").write_text(reader)

    descent = (ROOT / "scripts/nd2059_descent.hpp").read_text()
    descent = marked_replace(descent, """template<int Cards, int Readers, int Bodies, class Expired>
Stage<Cards> descend(const pr2058::Peel<Cards, Readers, Bodies>& peel, FixedScore<Cards>& score,""",
        """template<int Cards, int Readers, int Bodies, class Expired, class ExactScore>
Stage<Cards> descend(const pr2058::Peel<Cards, Readers, Bodies>& peel, ExactScore& score,""")
    (BUILD / "tr2087_descent.hpp").write_text(descent)

    escape = (ROOT / "scripts/br2061_escape.hpp").read_text()
    escape = marked_replace(escape, '#include "nd2059_descent.hpp"', '#include "tr2087_descent.hpp"')
    (BUILD / "tr2087_escape.hpp").write_text(escape)

    entry = (ROOT / "scripts/br2061_entry.hpp").read_text()
    entry = marked_replace(entry, '#include "br2061_escape.hpp"',
                           '#include "tr2087_escape.hpp"\n#include "tr2087_score.hpp"\n#include "tr2087_naming.hpp"')
    entry = marked_replace(entry, "static void br_packet", "static void tr_packet")
    entry = marked_replace(entry, "double deadline, char arm, int top) {",
                           "double deadline, char arm, int top, int extra_site, const Deck& extra_pull) {")
    entry = marked_replace(entry, """nd2059::FixedScore<N> score(Letters, Lines, 20, packet.bounds.data(), packet.glyphs.data(),
                               pull.data(), space);""",
        """tr2087::Score score(N, Letters, Lines, 20, packet.bounds.data(), packet.glyphs.data(),
                        pull.data(), space, extra_pull.data(), extra_site);
    if (!score.legal) throw std::runtime_error("supplied movers leave no legal bank");""")
    entry = marked_replace(entry, """    const int depth = peel.read(deck).depth;
    if (score(deck) != value || (value == 0 && depth != Cells))""",
        """    std::vector<int> path;
    const int depth = extra_site < 0 ? peel.read(deck).depth : (value == 0 ? Cells : -1);
    if (score(deck, 0, extra_site >= 0 && value == 0 ? &path : nullptr) != value ||
        (value == 0 && depth != Cells))""")
    entry = marked_replace(entry, """    if (depth == Cells && !expired()) {
        key.reset = deck;
        Search(packet, key, seed, start, budget, deadline, true).run_supplied(key, 0);
    }""",
        """    if (extra_site < 0 && depth == Cells && !expired()) {
        key.reset = deck;
        Search(packet, key, seed, start, budget, deadline, true).run_supplied(key, 0);
    }
    if (extra_site >= 0 && value == 0 && arm == 'K' && !expired())
        tr_name(packet, path, score.complete_bank(path), seed, expired);""")
    (BUILD / "tr2087_entry.hpp").write_text(entry)


def build(end):
    environment(WORK / "tmp")
    BUILD.mkdir(parents=True, exist_ok=True)
    br = read(BR / "FREEZE.json")
    sw = read(SW / "PROTOCOL.json")
    da = read(DA / "FREEZE.json")["build"]
    compiler = command(["clang++", "--version"], end, capture_output=True, text=True).stdout.splitlines()[0]
    assert da["compiler"] == compiler
    for spec in br["sources"] + sw["sources"]:
        verify(spec)
    for spec in sw["sources"]:
        # The sweep wrapper is interpreted. Verify the exact source and compile
        # it in memory without generating bytecode beside historical files.
        source = ROOT / spec["path"]
        compile(source.read_bytes(), str(source), "exec")
    for name in ("br2061_reader.cpp", "nd2059_fixed_scorer.hpp"):
        spec, = (row for row in br["inputs"] if Path(row["path"]).name == name)
        pinned_file(spec, BUILD / name)
    mirror = WORK / "rebuild"
    scorer = mirror / da["binary"]["path"]
    da_source, = (row for row in br["sources"] if row["path"] == "scripts/da2046_v1.cpp")
    pinned_file(da_source, mirror / da_source["path"])
    scorer.parent.mkdir(parents=True, exist_ok=True)
    command(da["command"], end, cwd=mirror)
    rebuilt_scorer = verify(da["binary"], scorer)
    native = [*FLAGS, "-I", str(BUILD)]
    command([*native, str(BUILD / "br2061_reader.cpp"), "-o", str(LEGACY)], end)
    rebuilt_br = verify(br["program"], LEGACY)
    rebuilt_sw = verify(sw["program"], LEGACY)
    assemble()
    command([*native, str(BUILD / "tr2087_reader.cpp"), "-o", str(PROGRAM)], end)
    command([*native, "-dynamiclib", str(ROOT / "scripts/tr2087_score_api.cpp"), "-o", str(API)], end)
    info = dict(compiler=compiler, scorer_2046=rebuilt_scorer, br2061=rebuilt_br,
                sw2075_native=rebuilt_sw, sw2075_wrapper=sw["sources"],
                builds=[pin(path) for path in sorted(BUILD.iterdir())],
                models=list(map(pin, models())))
    write(WORK / "BUILD.json", info)
    return info


def git(*args, end):
    return command(["git", *args], end, capture_output=True, text=True).stdout.strip()


def pushed_protocol(name, end):
    path = OUT / f"{name}.json"
    git("fetch", "origin", "main", end=end)
    tracked = git("show", f"origin/main:{path.relative_to(ROOT)}", end=end)
    if tracked != path.read_text().strip():
        raise ValueError(f"{name} differs from pushed origin/main")
    row = json.loads(tracked)
    for spec in row["pins"]:
        verify(spec)
    return row
