"""Reproduce the archived binaries and build a one-site copy of the score."""

from pathlib import Path
import shutil
import subprocess

from dh2050_build import FLAGS
from ft1578_runtime import ROOT, awake, pin, read, verify

OUT = ROOT / "results/nearrepair_2059_20261129"
WORK = OUT / "generated"
BUILD = WORK / "build"
REBUILD = WORK / "rebuild"
DA = ROOT / "results/deckanneal_2046_20261128"
PR = ROOT / "results/peelrepair_2058_20261129"
EA = ROOT / "results/errlocal_2057_20261129"


def edit(source, before, after):
    if source.count(before) != 1:
        raise ValueError(f"Expected one source marker {before!r}")
    return source.replace(before, after)


def compile_one(command, end, cwd=ROOT):
    if end <= awake():
        raise TimeoutError("Build awake deadline")
    subprocess.run(command, cwd=cwd, check=True, timeout=min(120, end - awake()))


def build(end):
    freeze = read(DA / "FREEZE.json")
    protocol = read(PR / "PROTOCOL.json")
    compiler = subprocess.check_output(["clang++", "--version"], text=True).splitlines()[0]
    assert compiler == freeze["build"]["compiler"], compiler
    source_path = ROOT / "scripts/da2046_v1.cpp"
    archived_literal = freeze["build"]["binary"]
    da_binary = REBUILD / archived_literal["path"]
    mirror = REBUILD / "scripts"
    mirror.mkdir(parents=True, exist_ok=True)
    da_binary.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(source_path, mirror / source_path.name)
    compile_one(freeze["build"]["command"], end, REBUILD)
    verified = [verify(archived_literal, da_binary)]
    BUILD.mkdir(exist_ok=True)

    # Recreate the frozen step 2058 source from the checked step 2057 copy.
    source2057 = EA / "generated/build/ew2057_reader.cpp"
    verify(next(spec for spec in protocol["inputs"] if ROOT / spec["path"] == source2057))
    source = source2057.read_text()
    for before, after in (
        ('#include <limits>', '#include <limits>\n#include <utility>'),
        ('#include "ew2057_probe.hpp"', '#include "ew2057_probe.hpp"\n#include "pr2058_peel.hpp"'),
        ('}  // namespace\n\nint main', '#include "pr2058_entry.hpp"\n}  // namespace\n\nint main'),
        ('Search(packet, key, seed, start, budget, deadline, true).run_supplied(key, rank_cpu);',
         '''int k = 0, beam = 0, limit = -1;
            std::cin >> k >> beam >> limit;
            if (!std::cin || key.advance != 1 || rank_cpu != 0 || !permutation(key.reset))
                throw std::runtime_error("peel packet");
            peel_packet(packet, key, seed, start, budget, deadline, k, beam, limit);'''),
    ):
        source = edit(source, before, after)
    peel_source = BUILD / "pr2058_peel.cpp"
    peel_source.write_text(source)
    expected_pr = {Path(item["path"]).name: item for item in protocol["builds"]}
    verified.append(verify(expected_pr[peel_source.name], peel_source))
    for src, name in ((peel_source, "pr2058-peel"), (ROOT / "scripts/pr2058_toy.cpp", "pr2058-toy")):
        binary = BUILD / name
        compile_one([*FLAGS, str(src), "-o", str(binary)], end)
        verified.append(verify(expected_pr[name], binary))

    # Keep the archived scorer's replay, penalty and bank optimization. Narrow
    # its site list to the supplied separator, and leave out the random-start solver.
    core, marker, _ = source_path.read_text().partition('extern "C" {')
    assert marker
    core = edit(core, "namespace {", "namespace nd_score {")
    clock = core[core.index("double seconds"):core.index("struct State")]
    core = edit(core, clock, "")
    core = edit(core, "const int* move)\n        : cards", "const int* move, int fixed_site)\n        : cards")
    core = edit(core, "if (forbidden[s] == s) continue;", "if (s != fixed_site || forbidden[s] == s) continue;")
    header = BUILD / "nd2059_fixed_scorer.hpp"
    header.write_text("#pragma once\n" + core)
    # The shipped reader is the frozen peel with this task's entry point added.
    source = edit(source, '#include <utility>', '#include <utility>\n#include <set>\n#include <tuple>\n'
                  '#include "nd2059_fixed_scorer.hpp"')
    source = edit(source, '#include "pr2058_entry.hpp"', '#include "nd2059_entry.hpp"')
    start = source.index("            int k = 0, beam = 0, limit = -1;")
    stop = source.index("\n        } else if", start)
    source = edit(source, source[start:stop], '''            char arm = '?';
            int limit = -1;
            std::cin >> arm >> limit;
            if (!std::cin || key.advance != 1 || rank_cpu != 0 || !permutation(key.reset))
                throw std::runtime_error("descent packet");
            nd_packet(packet, key, seed, start, budget, deadline, arm, limit);''')
    entry = BUILD / "nd2059_reader.cpp"
    entry.write_text(source)
    targets = [entry, header]
    for name, source, flags in (
        ("nd2059-v1", entry, []),
        ("nd2059-toy", ROOT / "scripts/nd2059_toy.cpp", []),
        ("nd2059-score.dylib", ROOT / "scripts/nd2059_score_api.cpp", ["-dynamiclib"]),
    ):
        target = BUILD / name
        compile_one([*FLAGS, "-I", str(BUILD), *flags, str(source), "-o", str(target)], end)
        targets.append(target)
    return dict(compiler=compiler, archived_rebuilds=verified, task_builds=list(map(pin, targets)))
