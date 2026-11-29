"""Rebuild the two frozen puzzle instruments and patch copies for tie scoring."""

import shutil
import subprocess

from br2061_build import marked_replace
from dh2050_build import FLAGS
from ft1578_runtime import ROOT, pin, read, verify

ARCHIVE = ROOT / "results/restartrepair_2076_20261129"
BASE = ROOT / "results/basinreach_2061_20261129"
EXACT = ROOT / "results/exactmove_2064_20261129"
CROSS_LANE = ROOT.parent / "NoitaEyePuzzle-lane2"


def replacements(text, blocks):
    for old, new in blocks:
        text = marked_replace(text, old, new)
    return text


def build(directory, limit):
    directory.mkdir(exist_ok=True)
    original = ARCHIVE / "generated/build"
    near = ROOT / "results/nearrepair_2059_20261129/STAGE0.json"
    base = read(BASE / "STAGE0.json")["build"]
    exact = read(EXACT / "STAGE0.json")["builds"]
    restart = read(ARCHIVE / "STAGE0.json")["builds"]
    expected = {row["path"].rsplit("/", 1)[1]: row for row in base["escape_builds"]}
    fixed = next(row for row in read(near)["builds"]["task_builds"]
                 if row["path"].endswith("/nd2059_fixed_scorer.hpp"))
    inputs, commands = [], []

    def copy(spec, source, name):
        inputs.append(verify(spec, source))
        target = directory / name
        shutil.copy2(source, target)
        verify(spec, target)
        return target

    def run(args, **kwargs):
        commands.append(args)
        return subprocess.run(args, check=True, timeout=min(limit(), 120), **kwargs)

    compiler = run(["clang++", "--version"], capture_output=True, text=True).stdout.splitlines()[0]
    assert compiler == base["compiler"] == exact["compiler"]
    reader = copy(expected["br2061_reader.cpp"], original / "br2061_reader.cpp", "br2061_reader.cpp")
    score = copy(fixed, original / "nd2059_fixed_scorer.hpp", "nd2059_fixed_scorer.hpp")
    inputs.append(verify(expected["br2061-v1"], CROSS_LANE / expected["br2061-v1"]["path"]))
    for name in ("en.lm", "fi.lm"):
        copy(restart[name]["historical"], original / name, name)
    br = directory / "br2061-v1"
    em = directory / "em2064-v1.dylib"
    run([*FLAGS, "-I", str(directory), str(reader), "-o", str(br)])
    br_pin = verify(expected["br2061-v1"], br)
    verify(restart["br2061-v1"]["historical"], br)
    spec = next(row for row in exact["binaries"] if row["path"].endswith("/em2064-v1.dylib"))
    run([*exact["commands"][0][:-2], "-install_name", exact["commands"][0][-1], "-o", str(em)])
    em_pin = verify(spec, em)
    verify(restart["em2064-v1.dylib"]["historical"], em)

    # Instrument the exact original replay. The suffix update already visits
    # each changed read, so unchanged endpoints come from the cached base.
    tied_scorer = replacements(score.read_text(), [
        ('namespace nd_score {', '#include "tq2094_ties.hpp"\n\nnamespace nd_score {'),
        ("    State identity;", "    State identity;\n    tq2094::Ties ties;"),
        ("                grammar += penalty(age, space);",
         "                ties.read(t, p);\n                grammar += penalty(age, space);"),
        ("        Counts counts = cache.counts;", "        ties.restart(cache.reads);\n        Counts counts = cache.counts;"),
        ("                ++counts[p];\n                continue;", "                ++counts[p];\n                ties.read(cell, p);\n                continue;"),
        ("                ++counts[site];", "                ++counts[site];\n                ties.read(t, site);"),
        ("        return cost(target, counts, grammar);\n    }\n\n    int update",
         "        return cost(target, counts, grammar) + ties.penalty();\n    }\n\n    int update"),
        ("        return cost(target, counts, grammar);\n    }\n\n    static void consider",
         "        return cost(target, counts, grammar) + ties.penalty();\n    }\n\n    static void consider"),
        ("    Chart inverse(", "    void set_ties(int weight, const std::vector<tq2094::Pair>& pairs) {\n"
         "        ties.configure(static_cast<int>(glyphs.size()), weight, pairs);\n    }\n\n    Chart inverse("),
    ])
    (directory / "tq2094_scorer.hpp").write_text(tied_scorer)
    descent = (ROOT / "scripts/nd2059_descent.hpp").read_text()
    descent = marked_replace(descent, "    int operator()(const Deck& deck",
         "    void set_ties(int weight, const std::vector<tq2094::Pair>& pairs) {\n"
         "        scorer.set_ties(weight, pairs);\n    }\n\n    int operator()(const Deck& deck")
    # Leave the search and all its tie breaks intact.
    (directory / "tq2094_descent.hpp").write_text(descent)
    escape = marked_replace((ROOT / "scripts/br2061_escape.hpp").read_text(),
                            '"nd2059_descent.hpp"', '"tq2094_descent.hpp"')
    (directory / "tq2094_escape.hpp").write_text(escape)
    entry = replacements((ROOT / "scripts/br2061_entry.hpp").read_text(), [
        ('"br2061_escape.hpp"', '"tq2094_escape.hpp"'),
        ("    const auto cpu =", "    int weight = 0;\n"
         "    const auto ties = tq2094::read_pairs(std::cin, Cells, weight);\n"
         "    score.set_ties(weight, ties);\n"
         "    const auto cpu ="),
    ])
    (directory / "tq2094_entry.hpp").write_text(entry)
    patched = replacements(reader.read_text(), [
        ('"nd2059_fixed_scorer.hpp"', '"tq2094_scorer.hpp"'),
        ('"br2061_entry.hpp"', '"tq2094_entry.hpp"'),
    ])
    native = directory / "tq2094_reader.cpp"
    native.write_text(patched)
    run([*FLAGS, "-I", str(directory), str(native), "-o", str(directory / "tq2094-v1")])
    run([*FLAGS, "-I", str(directory), "-dynamiclib", "scripts/tq2094_api.cpp",
         "-o", str(directory / "tq2094-score.dylib")])
    return dict(compiler=compiler, commands=commands, archived_inputs=inputs,
                exact_hashes=[br_pin, em_pin], tied=pin(directory / "tq2094-v1"),
                tie_api=pin(directory / "tq2094-score.dylib"))
