"""Rebuild the archived Separator score and repair reader without touching their runs."""

import ctypes
import json
from pathlib import Path
import shutil
import subprocess

from ft1578_runtime import ROOT, awake, environment, free_disk, pin, read, utc, verify, write

OUT = ROOT / "results/windowmove_2068_20261129"
WORK = OUT / "generated"
BUILD = WORK / "build"
BOOKS = WORK / "books"
MODELS = WORK / "models"
LANE2 = ROOT.with_name("NoitaEyePuzzle-lane2")
LANE3 = ROOT.with_name("NoitaEyePuzzle-lane3")
ARCHIVE = "results/movedescent_2062_20261129"
EXACT = "results/exactmove_2064_20261129"
REPAIR = "results/basinreach_2061_20261129"
WINDOW = "results/windowcrib_2048_20261128"
EXACT_REV = "6b4c887a7"
REPAIR_REV = "00432cfdf"
FLAGS = ["clang++", "-O3", "-std=c++20", "-Wall", "-Wextra", "-Werror"]
START = read(OUT / "START.json")
END = START["uptime_s"] + START["hard_awake_s"] - 120


def check():
    if awake() >= END:
        raise TimeoutError("Measured awake deadline reached, closeout time reserved")


def checkpoint(name, **details):
    info = dict(utc=utc(), awake_s=round(awake() - START["uptime_s"], 3), **details)
    write(OUT / f"{name}.json", info)
    print(name, info["awake_s"], details.get("status", ""), flush=True)
    return info


def git(*args):
    return subprocess.check_output(["git", *args], cwd=ROOT, timeout=45)


def committed(revision, name):
    return json.loads(git("show", f"{revision}:{name}"))


def source(revision, filename):
    relative = f"scripts/{filename}"
    content = git("show", f"{revision}:{relative}")
    assert (ROOT / relative).read_bytes() == content, relative
    return pin(ROOT / relative)


def command(argv, **kwargs):
    check()
    return subprocess.run(argv, cwd=ROOT, check=True, timeout=min(120, END - awake()), **kwargs)


def copy_verified(spec, origin, target):
    verify(spec, origin)
    target.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(origin, target)
    return verify(spec, target)


def edit(content, old, new):
    assert content.count(old) == 1, old
    return content.replace(old, new)


def build():
    em = committed(EXACT_REV, f"{EXACT}/STAGE0.json")["builds"]
    assert em == read(LANE3 / EXACT / "STAGE0.json")["builds"]
    br = committed(REPAIR_REV, f"{REPAIR}/STAGE0.json")["build"]
    freeze = committed(REPAIR_REV, f"{REPAIR}/FREEZE.json")
    assert (freeze["arm"], freeze["top"]) == ("K", 24)
    compiler = command(["clang++", "--version"], capture_output=True, text=True).stdout.splitlines()[0]
    assert compiler == em["compiler"] == br["compiler"]
    sources = [source(EXACT_REV, name) for name in
               ("em2064_score.cpp", "em2064_scorer.hpp", "em2064_bank.hpp", "em2064_run.py")]
    sources += [source(REPAIR_REV, name) for name in
                ("br2061_build.py", "br2061_entry.hpp", "br2061_escape.hpp", "br2061_toy.cpp",
                 "nd2059_descent.hpp")]
    archive_build = f"{ARCHIVE}/generated/build/near"
    for spec in em["inherited_source_pins"]:
        relative = Path(spec["path"]).relative_to(archive_build)
        sources.append(copy_verified(spec, LANE3 / spec["path"], BUILD / relative))
    for spec in em["input_pins"]:
        name = Path(spec["path"]).name
        if name in ("en.lm", "fi.lm"):
            copy_verified(spec, LANE3 / spec["path"], MODELS / name)

    reader = (BUILD / "nd2059_reader.cpp").read_text()
    exact_reader = BUILD / "em2064_reader.cpp"
    exact_reader.write_text(edit(edit(reader, '#include "nd2059_fixed_scorer.hpp"',
                                      '#include "em2064_scorer.hpp"'),
                                 "nd_packet(packet, key, seed, start, budget, deadline, arm, limit);",
                                 """if (arm == 'N')
                Search(packet, key, seed, start, budget, deadline, true).run_supplied(key, 0);
            else
                nd_packet(packet, key, seed, start, budget, deadline, arm, limit);"""))
    matched = [verify(em["reader_source"], exact_reader)]
    em_flags = ["-I", str(BUILD / "scripts"), "-I", str(ROOT / "scripts")]
    for name, spec in zip(("em2064-v1.dylib", "em2064-archived.dylib", "em2064-reader"),
                          em["binaries"], strict=True):
        archived = LANE3 / spec["path"]
        verify(spec, archived)
        if name.endswith(".dylib"):
            old = int(name == "em2064-archived.dylib")
            args = ["-dynamiclib", "-install_name", str(archived), f"-DEM2064_ARCHIVED={old}",
                    "-I", str(BUILD), "scripts/em2064_score.cpp"]
        else:
            args = [*em_flags, str(exact_reader)]
        command([*FLAGS, *args, "-o", str(BUILD / name)])
        matched.append(verify(spec, BUILD / name))

    repair_reader = BUILD / "br2061_reader.cpp"
    repair_reader.write_text(edit(edit(reader, '#include "nd2059_entry.hpp"', '#include "br2061_entry.hpp"'),
                                  "nd_packet(packet, key, seed, start, budget, deadline, arm, limit);",
                                  "br_packet(packet, key, seed, start, budget, deadline, arm, limit);"))
    assert (ROOT / "scripts/nd2059_descent.hpp").read_bytes() == (BUILD / "scripts/nd2059_descent.hpp").read_bytes()
    repair_sources = (repair_reader, ROOT / "scripts/br2061_toy.cpp")
    for name, path in zip(("br2061-v1", "br2061-toy"), repair_sources, strict=True):
        command([*FLAGS, "-I", str(ROOT / "scripts"), "-I", str(BUILD),
                 "-I", str(BUILD / "scripts"), str(path), "-o", str(BUILD / name)])
    for spec in br["escape_builds"]:
        matched.append(verify(spec, BUILD / Path(spec["path"]).name))
    assert verify(freeze["program"], BUILD / "br2061-v1") in matched
    return dict(compiler=compiler, hashes=matched, sources=sources, repair_arm=freeze["arm"],
                repair_top=freeze["top"], exact_revision=EXACT_REV, repair_revision=REPAIR_REV,
                models=[pin(MODELS / f"{lang}.lm") for lang in ("en", "fi")])


def witness_and_toy():
    from md2062_model import Native, cpu, literal, load_native, left
    dll = load_native(BUILD / "em2064-v1.dylib")
    old = load_native(BUILD / "em2064-archived.dylib")
    spec = read(ROOT / ARCHIVE / "STAGE0.json")["toys"]["mismatch"]
    args = [spec[k] for k in ("glyphs", "deck", "edited_move", "space", "readers", "word")]
    bodies, deck, move, site, readers, word = args
    with Native(dll, bodies, len(deck), site, readers, word) as fixed:
        exact = fixed.score(deck, move)
        scores = fixed.sweep(deck, spec["baseline_move"], False, cpu() + 5, END)
        assert scores[spec["index"]] == exact == literal(*args, brute=True)[0] == 64
    with Native(old, bodies, len(deck), site, readers, word) as prior:
        assert prior.score(deck, move) == 62

    deck = [8, 3, 2, 7, 1, 4, 9, 0, 6, 5]
    move = [5, 1, 2, 3, 4, 0, 6, 7, 8, 9]
    bodies = [[8, 5, 9, 4, 3, 7, 5, 8, 1, 2], [8, 4, 1, 6, 2, 7, 0, 5, 9, 3, 2]]
    site, readers, word = 0, 4, 5
    with Native(dll, bodies, len(deck), site, readers, word) as fixed:
        scores = fixed.sweep(deck, move, False, cpu() + 5, END)
        expected = [literal(bodies, deck, left(move, a, b), site, readers, word, brute=True)[0]
                    for a, b in fixed.pairs]
        assert scores == expected
    rows = command([str(BUILD / "br2061-toy")], capture_output=True, text=True)
    return dict(witness=dict(old=62, exact=64, exhaustive=64), toy_neighbors=len(expected),
                repair_toy_counts=[list(map(int, line.split())) for line in rows.stdout.splitlines()])


def inputs():
    here = ROOT / WINDOW / "GEOMETRY.json"
    external = LANE2 / WINDOW / "GEOMETRY.json"
    verify(pin(here), external)
    geometry = read(here)
    for directory in ("windowimply_2013_20261128", "fixsize_2041_20261128"):
        assert read(LANE3 / "results" / directory / "STAGE0.json")[
            "unique_pairs" if directory.startswith("fixsize") else "unique_aligned_pairs"] == 246
    whitelist = ("n", "lengths", "windows", "opening_pairs", "opening_tree", "cell_pairs", "index_convention")
    clean = {k: geometry[k] for k in whitelist}
    write(OUT / "GEOMETRY.json", clean)
    f = read(LANE2 / WINDOW / "FREEZE.json")
    archived = read(ROOT / ARCHIVE / "STAGE0.json")["builds"]["books"]
    books = {}
    for name, rows in f["inputs"].items():
        for label, row in rows.items():
            spec = row["local"]
            target = BOOKS / Path(spec["path"]).name
            books[f"{name}-{label}"] = dict(id=row["id"], lex_limit=row["max_word"],
                                            file=copy_verified(spec, LANE2 / spec["path"], target))
    for label, row in archived.items():
        spec = row["raw"]
        original = LANE3 / ARCHIVE / "generated/archive-inputs" / spec["path"]
        books[f"P12-{label.upper()}"] = dict(id=row["id"], lex_limit=12 if row["lang"] == "en" else 16,
                                            file=copy_verified(spec, original, BOOKS / original.name))
    return dict(source_geometry=pin(here), geometry=pin(OUT / "GEOMETRY.json"), books=books)


def main():
    environment(WORK / "tmp")
    check()
    checkpoint("STAGE0_START", status="RUNNING", free_bytes=free_disk())
    checkpoint("INTAKE_BUILD", status="PASS", builds=build(), checks=witness_and_toy(), inputs=inputs())


if __name__ == "__main__":
    main()
