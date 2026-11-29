"""Rebuild the two archived solvers and derive the supplied-site scout."""
from pathlib import Path
import shutil
import subprocess

from ft1578_runtime import ROOT, awake, pin, read, verify

HERE = ROOT / "results/scoutdescent_2065_20261129"
BUILD = HERE / "generated/build"
EXACT = ROOT / "results/exactmove_2064_20261129"
REACH = ROOT / "results/readerreach_2056_20261129"
ARCHIVE = ROOT / "results/movedescent_2062_20261129"
SOURCE = ROOT / "scripts/dr2012_v1.cpp"
SCOUT = BUILD / "sd2065-scout"
DLL = BUILD / "em2064-v1.dylib"
READER = BUILD / "em2064-reader"
CO = BUILD / "co2012-v1"
MODELS = tuple(BUILD / f"{lang}.lm" for lang in ("en", "fi"))
FLAGS = ["clang++", "-O3", "-std=c++20", "-Wall", "-Wextra", "-Werror"]


def derive(source):
    """Keep proposal, acceptance and phase logic from the pinned implementation."""
    edits = [
        ("#include <cmath>", '#include <cmath>\n#include <compare>'),
        ("class Search {", '#include "sd2065_scout.hpp"\n\nclass Search {'),
        ("    int model = 0;", """    int model = 0;
    static constexpr int ScoutMin = 8, ScoutMax = 16;
    std::array<Winner, MaxWidth + 1> scout_keys{};
    std::array<ScoutReplay, MaxWidth + 1> scout_scores{};"""),
        ("void record(const Key& key, Score value, int size) {", """void record(const Key& key, Score value, int size, const Trace& path) {
        const auto strict = scout_replay(packet, key, path);
        if (!scout_keys[size].present || strict > scout_scores[size]) {
            scout_keys[size].save(key, value);
            scout_scores[size] = strict;
        }"""),
        ("record(current, value, size);", "record(current, value, size, path);"),
        ("record(candidate, trial, trial_size);", "record(candidate, trial, trial_size, candidate_path);"),
        ("""        if (time_left(budget) && !exact.present)
            record(current, score(packet, current, trace(packet, current, Cells), Cells, model), size);""",
         """        if (time_left(budget) && !exact.present) {
            const auto final_path = trace(packet, current, Cells);
            record(current, score(packet, current, final_path, Cells, model), size, final_path);
        }"""),
        ("!allowed(moves) || (!flexible", "moves < ScoutMin || moves > ScoutMax || (!flexible"),
        ("double start, double budget_, double deadline)", "double start, double budget_, double deadline, int supplied_space)"),
        ("for (int s = 0; s < N; ++s) {\n            Mask required", "for (int s : {supplied_space}) {\n            Mask required"),
        ("        small_moves(initial);", "        // The native two- and three-site prelude is outside the requested widths."),
        ("void small_moves(", "[[maybe_unused]] void small_moves("),
        ("record(complete, value, size);", "record(complete, value, size, path);"),
        ("for (int size = MinWidth; size <= MaxWidth &&", "for (int size = ScoutMin; size <= ScoutMax &&"),
        ("std::array<int, MaxWidth - MinWidth + 1> sizes{};", "std::array<int, ScoutMax - ScoutMin + 1> sizes{};"),
        ("std::iota(sizes.begin(), sizes.end(), MinWidth);", "std::iota(sizes.begin(), sizes.end(), ScoutMin);"),
        ("pick(static_cast<int>(sizes.size())) + MinWidth", "pick(static_cast<int>(sizes.size())) + ScoutMin"),
        ('        if (covered.present) print("coverage", covered);', """        if (covered.present) print("coverage", covered);
        for (int size = ScoutMin; size <= ScoutMax; ++size) {
            if (!scout_keys[size].present) continue;
            const auto grade = scout_scores[size];
            std::cout << "scout " << size << ' ' << grade.prefix << ' ' << grade.covered << '\\n';
            print("seed", scout_keys[size]);
        }"""),
        ("Search(packet, key, seed, start, budget, deadline).run(key);", """int space = -1;
            std::cin >> space;
            if (!std::cin || space < 0 || space >= N) throw std::runtime_error("supplied space");
            Search(packet, key, seed, start, budget, deadline, space).run(key);"""),
    ]
    for old, new in edits:
        if source.count(old) != 1:
            raise ValueError(f"Expected exactly one frozen scout patch point: {old}")
        source = source.replace(old, new)
    return source


def rebuild(deadline):
    BUILD.mkdir(parents=True, exist_ok=True)
    exact = read(EXACT / "STAGE0.json")["builds"]
    reach = read(REACH / "STAGE0.json")
    freeze = read(ROOT / "results/deckready_2012_20261128/FREEZE.json")
    pins = [verify(next(spec for spec in freeze["source_pins"] if spec["path"] == "scripts/dr2012_v1.cpp"))]
    pins += [verify(spec) for spec in exact["inherited_source_pins"]]
    reader_source = ROOT / verify(exact["reader_source"])["path"]
    archive_headers = ARCHIVE / "generated/build/near/scripts"
    generated = BUILD / "sd2065_scout.cpp"
    generated.write_text(derive(SOURCE.read_text()))
    exact_name = exact["commands"][0][-1]
    commands = [
        [*FLAGS, "-dynamiclib", "-DEM2064_ARCHIVED=0", "-install_name", str(exact_name),
         "scripts/em2064_score.cpp", "-o", str(DLL)],
        [*FLAGS, "-I", str(archive_headers), "-I", str(ROOT / "scripts"), str(reader_source),
         "-o", str(READER)],
        [*FLAGS, str(SOURCE), "-o", str(CO)],
        [*FLAGS, "-I", str(ROOT / "scripts"), str(generated), "-o", str(SCOUT)],
    ]
    for command in commands:
        subprocess.run(command, check=True, timeout=min(120, deadline - awake()))
    for model in MODELS:
        spec = reach["models"][model.stem]
        shutil.copyfile(ROOT / verify(spec)["path"], model)
        verify(spec, model)
    return dict(
        commands=commands,
        original_scorer=verify(exact["binaries"][0], DLL),
        original_reader=verify(exact["binaries"][2], READER),
        original_co=verify(freeze["executable"], CO),
        scout=pin(SCOUT), derived_source=pin(generated),
        named_reader_source=pin(reader_source),
        models=list(map(pin, MODELS)), inherited_sources=pins,
    )
