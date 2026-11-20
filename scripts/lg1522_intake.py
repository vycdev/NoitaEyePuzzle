"""Copy and hash the frozen synthetic job before reading solver output."""
from hashlib import sha256
from pathlib import Path
import shutil
import subprocess

from lg1522_common import COPY, LONG, PLAN, THRESHOLDS, checkpoint, initialize, setup
from sc1409_replay_io import pin, read

SOURCE = Path("/Users/vycdev/code/NoitaEyePuzzle-longjob-eagersuffix31_1499_20261120")
FROZEN_REVISION = "55efd8e7d4912ca5e206c4b9dcfea747519592e5"


def verify_pair(relative):
    expected = pin(SOURCE / relative)
    actual = pin(COPY / relative)
    assert (actual["sha256"], actual["bytes"]) == (expected["sha256"], expected["bytes"]), relative
    return actual


def main():
    setup()
    initialize()
    checkpoint("STAGE0_START")
    shutil.copytree(SOURCE / LONG, COPY / LONG, symlinks=True, dirs_exist_ok=True)
    copied = []
    source_files = sorted(p.relative_to(SOURCE) for p in (SOURCE / LONG).rglob("*") if p.is_file())
    copied_files = sorted(p.relative_to(COPY) for p in (COPY / LONG).rglob("*") if p.is_file())
    assert source_files == copied_files
    for relative in source_files:
        assert not (SOURCE / relative).is_symlink(), relative
        copied.append(verify_pair(relative))
    protocol = pin(PLAN)["sha256"]
    assert protocol.startswith("4c0565fe"), protocol
    plan = read(PLAN)
    inputs = []
    for entry in plan["cases"].values():
        for field in ("clause", "root", "answer", "archived_packet"):
            expected = entry[field]
            if expected is None:
                continue
            relative = Path(expected["path"])
            if field in ("answer", "archived_packet"):
                assert relative.parent == Path("generated/dl1457/inputs"), relative
                (COPY / relative).parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(SOURCE / relative, COPY / relative)
            actual = verify_pair(relative)
            assert (actual["sha256"], actual["bytes"]) == (expected["sha256"], expected["bytes"])
            inputs.append(actual)
    tree = sha256()
    for item in copied + inputs:
        tree.update(f'{item["sha256"]} {item["bytes"]} {item["path"]}\n'.encode())
    for item in plan["source_pins"] + [plan["C1"]]:
        p = Path(item["path"])
        data = (subprocess.check_output(["git", "show", f"{FROZEN_REVISION}:{p}"], timeout=25)
                if p == Path("scripts/es1487_long.py") else p.read_bytes())
        assert sha256(data).hexdigest() == item["sha256"] and len(data) == item["bytes"], p
    assert plan["C1"]["path"] == str(THRESHOLDS)
    checkpoint("COPY", protocol_sha256=protocol, files=len(copied), bytes=sum(x["bytes"] for x in copied),
               dl1457_files=9, checked_inputs=inputs, checked_tree_sha256=tree.hexdigest(),
               arm=plan["arm"], branches=len(plan["tasks"]))
    checkpoint("GRADE_RULE", protocol_sha256=protocol, minimum_characters=1007, minimum_passes=3,
               pool=plan["final_pool"], readable_old4_floor=-2.46, selector="C1",
               passing_pick="Replay all nine messages under its legal witness and certify every residual.",
               silent_shuffle="C1 abstains and no scored text reaches old4 >= -2.46.",
               branch_rule="Inspect native result status, rc, watchdog and time together. Force the planted key on early model-free branches.",
               selected_pool_miss="At least 1,007 correct in selector pool but no qualifying C1 pick.",
               publication="Opened development panel; no fresh gate credit.")


if __name__ == "__main__":
    main()
