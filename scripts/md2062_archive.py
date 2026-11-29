"""Rebuild the pinned local puzzle tools and copy exact allowed archive inputs."""

from pathlib import Path
import shutil
import subprocess

from ft1578_runtime import ROOT, awake, read, verify

OUT = ROOT / "results/movedescent_2062_20261129"
WORK = OUT / "generated"
BUILD = WORK / "build"
LOCAL = WORK / "archive-inputs"
LANE = ROOT.with_name("NoitaEyePuzzle-lane2")
NEAR = Path("results/nearrepair_2059_20261129")
DECK = Path("results/deckanneal_2046_20261128")
PEEL = Path("results/peelrepair_2058_20261129")
ARCHIVED_JOB = "en1-e16"
FLAGS = ["clang++", "-O3", "-std=c++20", "-Wall", "-Wextra", "-Werror"]


def compile_one(args, cwd, deadline):
    left = deadline - awake()
    if left <= 0:
        raise TimeoutError("Build deadline reached")
    subprocess.run(args, cwd=cwd, timeout=min(120, left), check=True)


def copy_pin(spec, directory):
    relative = Path(spec["path"])
    source = LANE / relative
    verify(spec, source)
    target = directory / relative
    target.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(source, target)
    return verify(spec, target)


def rebuild(deadline):
    original = read(LANE / DECK / "FREEZE.json")
    archived = read(LANE / NEAR / "STAGE0.json")["builds"]
    protocol = read(LANE / NEAR / "PROTOCOL.json")
    peel = read(LANE / PEEL / "PROTOCOL.json")
    retained = read(LANE / NEAR / "RETAINED.json")["files"]
    peel_retained = read(LANE / PEEL / "RETAINED.json")["files"]
    original_build = original["build"]
    compiler = subprocess.check_output(["clang++", "--version"], text=True).splitlines()[0]
    assert compiler == archived["compiler"] == original_build["compiler"], compiler

    da_tree = BUILD / "rebuild"
    da_source = next(spec for spec in original["files"] if spec["path"] == "scripts/da2046_v1.cpp")
    sources = [copy_pin(da_source, da_tree)]
    da_binary = da_tree / original_build["binary"]["path"]
    da_binary.parent.mkdir(parents=True, exist_ok=True)
    compile_one(original_build["command"], da_tree, deadline)
    matched = [verify(original_build["binary"], da_binary)]

    near_tree = BUILD / "near"
    header_specs = {spec["path"]: spec for spec in peel["inputs"] + protocol["inherited_sources"]
                    + protocol["task_sources"] if spec["path"].startswith("scripts/")
                    and spec["path"].endswith(".hpp")}
    names = ("dh2050_replay", "dh2050_search", "ec2055_probe", "ew2057_probe", "ew2057_reader",
             "pr2058_peel", "nd2059_entry", "nd2059_descent")
    sources += [copy_pin(header_specs[f"scripts/{name}.hpp"], near_tree) for name in names]
    expected = {Path(row["path"]).name: row for row in archived["task_builds"]}
    for name in ("nd2059_reader.cpp", "nd2059_fixed_scorer.hpp"):
        spec = expected[name]
        verify(spec, LANE / spec["path"])
        shutil.copyfile(LANE / spec["path"], near_tree / name)
        sources.append(verify(spec, near_tree / name))
    near_binary = near_tree / "nd2059-v1"
    compile_one([*FLAGS, "-I", str(near_tree / "scripts"), str(near_tree / "nd2059_reader.cpp"),
                 "-o", str(near_binary)], ROOT, deadline)
    matched.append(verify(expected["nd2059-v1"], near_binary))

    seal = read(LANE / NEAR / "STAGE2_SEAL.json")["jobs"][ARCHIVED_JOB]
    evaluator = f"{NEAR}/generated/stage2/evaluator/{ARCHIVED_JOB}.json"
    copied_inputs = [seal["input"], seal["output"], next(row for row in retained if row["path"] == evaluator)]
    copied_inputs.extend(row for row in peel["inputs"] if row["path"].endswith(("/en.lm", "/fi.lm", "/framing.json")))
    copied_inputs.extend(book["raw"] for book in protocol["books"].values())
    prior_pools = [f"{PEEL}/generated/stage2/fragments.json", f"{NEAR}/generated/stage3/fragments.json"]
    copied_inputs.extend(next(row for row in peel_retained + retained if row["path"] == path) for path in prior_pools)
    return dict(compiler=compiler, matched=matched, sources=sources,
                copied_inputs=[copy_pin(row, LOCAL) for row in copied_inputs],
                books=protocol["books"], prior_pools=prior_pools, archived_answer_sha256=seal["answer_sha256"])


def build_move(deadline):
    source = ROOT / "scripts/md2062_score.cpp"
    binary = BUILD / "md2062-v1.dylib"
    compile_one([*FLAGS, "-I", str(BUILD / "near"), "-dynamiclib", str(source),
                 "-o", str(binary)], ROOT, deadline)
    return binary
