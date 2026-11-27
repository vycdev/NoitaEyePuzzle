"""Pin and publish the replacement prefix before the fresh held-out panel."""

from platform import python_version
import subprocess

from pysat import __version__ as pysat_version

from ft1578_runtime import pin, read
from pf1937_common import FR, JM, OUT, ROOT, begin, checkpoint, initialize
from pf1937_release import (CONFLICT_BATCH, DEPTHS, DEPTH_CPU, EXTENSION, PREFIX_CPU,
                            RELEASE_CAP, ROUTE_ENGINE)
from wr1784_runtime import push

BUILD_FLAGS = ("-std=c++20", "-O3", "-Wall", "-Wextra", "-Werror")


def freeze():
    begin("RELEASE_FREEZE")
    assert read(OUT / "STAGE2.json")["status"] == "PASS"
    assert read(OUT / "STAGE3.json")["status"] == "DEVELOPMENT_COMPLETE"
    toy = read(OUT / "TOYS.json")
    assert toy["status"] == "PASS" and toy["binary"] == pin(ROUTE_ENGINE)
    assert not any(OUT.glob("HELD_*.json"))
    sources = sorted((ROOT / "scripts").glob("pf1937_*"))
    frozen = read(ROOT / FR / "FREEZE.json")
    prior = [ROOT / FR / "FREEZE.json", ROOT / JM / "jm1896_FREEZE.json"]
    code = [pin(path) for path in sources if path.suffix in (".py", ".cpp")] + frozen["code"]
    checkpoint(
        "RELEASE_FREEZE", "FROZEN", version="pr1937-v1", code=code, binary=pin(ROUTE_ENGINE),
        design=pin(OUT / "DESIGN.json"), draws=pin(OUT / "DRAWS.json"), toy_receipt=pin(OUT / "TOYS.json"),
        development=pin(OUT / "STAGE3.json"), menu_assets=pin(OUT / "MENU_ASSETS.json"),
        downstream=[pin(path) for path in prior],
        frozen_downstream_binaries=read(OUT / "STAGE0.json")["binaries"],
        compiler=subprocess.check_output(["clang++", "--version"], text=True).splitlines()[0],
        build_flags=BUILD_FLAGS, python=python_version(), pysat=pysat_version,
        settings=dict(depths=DEPTHS, release_cap=RELEASE_CAP, depth_cpu=DEPTH_CPU,
                      prefix_cpu=PREFIX_CPU, conflict_batch=CONFLICT_BATCH, extension=EXTENSION,
                      backbone_cpu=300, frontier_profile_cpu=180,
                      release_order="Most opened failed constraints first, then most traced uses, "
                                    "then lowest row index."),
        case_order=[*(f"T{i}" for i in range(1, 5)), *(f"T{i}-shuffle" for i in range(1, 5)),
                    "FA-480", "FB-480"],
        budgets=dict(proposal_cpu=1100, root_cpu=100, solver_cpu=1500,
                     optional_s_cpu=600, workers=2),
        controls="Use each fresh plant's Arm A menu for its matched glyph shuffle. Only a full W4 "
                 "refutation counts as keyless. A refutation with remaining menu restrictions "
                 "has its own scope and a cap leaves the control unresolved.",
        success="At least three of four plants read with 1007 of 1027 letters, all differences "
                "certified by nine exact legal re-encryptions, four keyless shuffles, and both "
                "opened regressions pass the same read rule.",
        seal="Write and pin every available held-out solver decision before opening the local "
             "held-out answer records. Grade a partial panel as incomplete.",
        owner_gate_credit=False)
    revision = push("Freeze step 1937 Finnish W4 prefix release", [OUT, *sources])
    checkpoint("RELEASE_FREEZE_PUSH", "ON_ORIGIN_MAIN", commit=revision)


if __name__ == "__main__":
    initialize()
    freeze()
