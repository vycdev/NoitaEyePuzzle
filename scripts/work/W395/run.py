"""Run the frozen W395 experiment using unchanged W376 selection and scoring."""

import argparse
import importlib
import os
from pathlib import Path
import subprocess
import sys


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
W376 = ROOT / "scripts/work/W376"
NOTE = ROOT / "notes/work/WORK_W395.md"
MAIN_BULK = ROOT / "generated/work_W395"
MAIN_RESULTS = ROOT / "results/work/W395"
STEPS = ("freeze", "generate", "select", "register", "score", "audit")
COMPILER = ["clang++", "-std=c++17", "-O3", "-Wall", "-Wextra", "-Werror"]


def load_modules(bulk, compact):
    # W350 helpers prepend their directories to sys.path. Load W376's named
    # modules explicitly before loading W395's two local modules.
    drivers = {}
    for name in ("replay", "protocol", "predictor", "distinct", "transfer", "packets395", "replay395"):
        location = HERE if name.endswith("395") else W376
        sys.path.insert(0, str(location))
        module = importlib.import_module(name)
        assert Path(module.__file__).resolve().parent == location, module.__file__
        drivers[name] = module
        if hasattr(module, "BULK"):
            module.BULK = bulk
        if hasattr(module, "RESULTS"):
            module.RESULTS = compact
    drivers["transfer"].WIDTHS = drivers["replay395"].WIDTHS
    return drivers


def stamp():
    return subprocess.check_output(["date", "-u", "+%Y-%m-%dT%H:%M:%SZ"], text=True).strip()


def source_paths():
    modules = {Path(module.__file__).resolve() for module in list(sys.modules.values())
               if getattr(module, "__file__", None)}
    local = {path for path in modules if (ROOT / "scripts") in path.parents}
    local.update({W376 / "weights.cpp", W376 / "replay_weights.cpp"})
    return sorted(local)


def build(bulk):
    for tool in ("weights", "replay_weights"):
        subprocess.run([*COMPILER, str(W376 / f"{tool}.cpp"), "-o", str(bulk / tool)],
                       env=dict(os.environ, TMPDIR=str(bulk)), check=True)


def freeze(drivers, bulk, compact):
    rules = drivers["protocol"]
    inputs = [*rules.BOOKS.values(), ROOT / drivers["packets395"].PRIOR_RECEIPT]
    content = NOTE.read_text(encoding="utf-8")
    fixed_text = content.split("## Test as fixed before running\n", 1)[1].split("\n## ", 1)[0].strip()
    build(bulk)
    receipt = {"utc": stamp(), "protocol": fixed_text, "python": sys.version.splitlines()[0],
               "compiler": subprocess.check_output([COMPILER[0], "--version"], text=True).splitlines()[0],
               "compiler_flags": COMPILER[1:], "namespace": drivers["packets395"].NAMESPACE,
               "inputs": {str(path.relative_to(ROOT)): rules.sha(path) for path in sorted(inputs)},
               "source": {str(path.relative_to(ROOT)): rules.sha(path) for path in source_paths()},
               "binaries": {name: rules.sha(bulk / name) for name in ("weights", "replay_weights")}}
    rules.store(compact / "freeze.json", receipt)


def main():
    arguments = argparse.ArgumentParser(description=__doc__)
    arguments.add_argument("stage", choices=(*STEPS, "tiny"))
    arguments.add_argument("--rebuild", default=False, action="store_true", help="use a separate ignored rebuild directory")
    args = arguments.parse_args()
    bulk = MAIN_BULK / "rebuild" if args.rebuild else MAIN_BULK
    compact = bulk / "receipts" if args.rebuild else MAIN_RESULTS
    bulk.mkdir(parents=True, exist_ok=True)
    ignore = MAIN_BULK / ".gitignore"
    if not ignore.exists():
        ignore.write_text("*\n", encoding="utf-8")
    compact.mkdir(parents=True, exist_ok=True)
    drivers = load_modules(bulk, compact)
    rules = drivers["protocol"]
    if args.stage == "freeze":
        freeze(drivers, bulk, compact)
        return
    prior = rules.read(compact / "freeze.json")
    for category in ("inputs", "source"):
        for path, digest in prior[category].items():
            assert rules.sha(ROOT / path) == digest, path
    for path, digest in prior["binaries"].items():
        assert rules.sha(bulk / path) == digest, path
    if args.stage == "generate":
        drivers["packets395"].generate(bulk, compact, ROOT)
    elif args.stage == "audit":
        drivers["replay395"].audit(bulk, compact, ROOT)
    elif args.stage == "tiny":
        rules.store(compact / "small_audit.json", {"matching": drivers["replay"].tiny(),
                                                   "anchors": drivers["distinct"].check_sampler()})
    else:
        getattr(drivers["transfer"], args.stage)()


if __name__ == "__main__":
    main()
