"""Freeze, execute, and seal the step 1914 practice puzzle decisions."""
from importlib.metadata import version
from pathlib import Path
import subprocess
import sys

import pysolvers

from cg1914_intake import (CPU_LIMIT, OUT, ROOT, WORK, begin, checkpoint, child, cpu, grade, receipt, setup)
from cg1914_solver import PILOT_CPU, ROUND_LIMIT, ROUND_WIDTH, SHRINK_CPU
from ft1578_runtime import pin, read, verify, write

VERSION = "cg1914-v1.1"
PER_DECK_CPU = 2000
BRIDGE = WORK / "cg1914_deadline.dylib"
CLOSEOUT_CPU = 15


def freeze():
    begin("STAGE1_FREEZE")
    assert read(receipt("STAGE0"))["status"] == "PASS" and read(receipt("TOYS"))["status"] == "PASS"
    files = [ROOT / "scripts" / name for name in (
        "cg1914_solver.py", "cg1914_deadline.cpp", "cg1914_intake.py", "cg1914_toys.py", "cg1914_run.py",
        "wr1910_solver.py", "wr1784_rule.py", "jm1896_solver.py", "ft1578_runtime.py",
        "fl1887_intake.py", "lw1780_layout.py")]
    inputs = read(receipt("INPUTS"))
    retained_inputs = {tag: {name: row[name] for name in ("packet", "mask", "menu", "supplied", "effective")}
                       for tag, row in inputs["decks"].items()}
    for row in retained_inputs.values():
        packet = read(verify(row["packet"])["path"])
        menus = read(verify(row["menu"])["path"])
        assert isinstance(menus, list) and len(menus) == packet["a"]
        assert "mask" in read(verify(row["mask"])["path"])
    checkpoint(
        "FREEZE", status="FROZEN", version=VERSION, code=list(map(pin, files)),
        build_command="clang++ -std=c++17 -O2 -dynamiclib scripts/cg1914_deadline.cpp "
                      "-o generated/coreguide_1914/cg1914_deadline.dylib",
        python_sat=version("python-sat"), backend=pin(Path(pysolvers.__file__)), deadline_bridge=pin(BRIDGE),
        prior_replay=pin(receipt("STAGE0")), toys=pin(receipt("TOYS")), intake=pin(receipt("INPUTS")),
        decks=retained_inputs, stage2=["EN1-600", "shuffle-600"],
        stage3=["FA-360", "FB-360", "shuffle-360", "FA-480"],
        stage3_gate="EN1 is READ and its matched shuffle returns no legal key. A capped shuffle opens "
                    "the transfer stage but does not count as proved keyless.",
        initial_state="All arm A menus assumed. All rows encode every legal W4 move subject to "
                      "immutable pins, adjacent supplied glyph bans and unguarded all-native prefix propagation.",
        reset="wr1910-v1 shared unknown glyph permutation, constrained by the original reset pins only.",
        main="Keep one incremental CaDiCaL 1.9.5 circuit per deck. Add exact lazy read constraints "
             "on replay failure and guarded wr1910-v1 prefix implications for each assumption set tested.",
        shrink="Take CaDiCaL failed positive row assumptions. Visit them once in row order, splitting "
               "remaining shrink CPU evenly among remaining checks. Drop a row only on confirmed UNSAT.",
        release="At most four remaining core rows per round by originally supplied distinct unequal glyph "
                "pairs (fewer first), then numeric row index. Release is permanent.",
        stopping="Stop at full legal replay, empty core, round limit, or CPU/awake cap. "
                 "Only an empty core certifies full-family keylessness.",
        grading="Independent nine-message forward/reverse replay and >=98% planted letters with "
                "every difference certified by the recovered legal key. Any replaying shuffle key is a false read.",
        pilot="Log EN1 round 1 through its decision or the first 120 solver CPU seconds, whichever comes first. "
              "Continue the same incremental state and include the pilot in the deck limit.",
        caps=dict(deck_cpu_s=PER_DECK_CPU, pilot_cpu_s=PILOT_CPU, shrink_cpu_s=SHRINK_CPU,
                  max_rounds=ROUND_LIMIT, max_release_per_round=ROUND_WIDTH,
                  step_cpu_s=CPU_LIMIT, workers=2,
                  exhaustion="Each admitted deck has a nominal 2,000-second cap; the aggregate step "
                             "ceiling takes priority. Decks are executed serially in declared order."),
        policy="Opened synthetic tests, no Eye fit and zero owner-gate credit.",
        correction="v1 expected a wrapped menu at the CLI. The archived file is a bare list. "
                   "The first launch failed during menu parsing before solver construction. "
                   "v1.1 changes only input parsing and its preflight; solver and settings are unchanged.")


def git_output(*args):
    return subprocess.check_output(["git", *args], cwd=ROOT, text=True).strip()


def verify_frozen():
    freeze_pin = pin(receipt("FREEZE"))
    relative = freeze_pin["path"]
    commit = git_output("log", "-1", "--format=%H", "--", relative)
    if not commit:
        raise RuntimeError("Commit the freeze before the first full-size core-guided call")
    subprocess.run(["git", "fetch", "origin", "main"], cwd=ROOT, check=True)
    remote = git_output("rev-parse", "origin/main")
    subprocess.run(["git", "merge-base", "--is-ancestor", commit, remote], cwd=ROOT, check=True)
    assert git_output("rev-parse", f"{commit}:{relative}") == git_output("hash-object", relative)
    specification = read(receipt("FREEZE"))
    for entry in [*specification["code"], specification["backend"], specification["deadline_bridge"],
                  specification["intake"], specification["toys"], specification["prior_replay"]]:
        verify(entry)
    checkpoint("FREEZE_PUSHED", status="ON_ORIGIN", commit=commit, observed_origin_main=remote,
               freeze=freeze_pin)


def run_deck(tag, entry, available, pilot=False):
    budget = min(PER_DECK_CPU, available)
    begin(f"DECK_{tag}", deck_solver_cpu_s=budget, nominal_solver_cpu_s=PER_DECK_CPU,
          supply=entry["supplied"])
    if budget < 1:
        return checkpoint(f"DECK_{tag}", status="NOT_RUN", reason="aggregate CPU ceiling",
                          rounds=[], released=[], cpu_s=0)
    raw, timing = child(tag, "cg1914_solver.py",
                        (*[verify(entry[k])["path"] for k in ("packet", "menu", "mask")],
                         "pilot" if pilot else "run"),
                        budget)
    key = raw.pop("key", None)
    sealed = WORK / "solve" / f"cg1914_{tag}.json"
    checkpoint(f"SEALED_{tag}", status=raw["status"], raw=pin(sealed) if sealed.exists() else None,
               released=raw.get("released", []))
    certificate = grade(entry, key) if key else None
    status = raw.pop("status")
    if key:
        assert status == "LEGAL_KEY"
        status = ("FALSE_READ" if "parent" in entry else "READ" if certificate["read"] else "WALL_ALTERNATIVE")
    pilot_file = WORK / "solve" / f"cg1914_{tag}.pilot.json"
    if pilot_file.exists():
        log = read(pilot_file)
        pace = log["conflicts_per_cpu_s"]
        pilot = checkpoint("PILOT", status=log["status"], source=pin(pilot_file),
                           cpu_s=log["cpu_s"], phase=log["phase"], conflicts=log["conflicts"],
                           conflicts_per_cpu_s=pace, projected_conflicts_2000_s=round(PER_DECK_CPU * pace),
                           core=log["current"].get("raw_core"), first_round_decided=log["pilot_finished_round"])
    else:
        pilot = None
    return checkpoint(f"DECK_{tag}", status=status, certified=certificate, search=raw, timing=timing,
                      supply=entry["supplied"], pilot_checkpoint=pilot,
                      round_count=len(raw.get("rounds", [])), released=raw.get("released", []),
                      cpu_s=raw.get("cpu_s", timing["cpu_seconds"]))


def run():
    verify_frozen()
    begin("STAGE2")
    decks = read(receipt("INPUTS"))["decks"]
    specification = read(receipt("FREEZE"))
    already_used = (read(receipt("STAGE0"))["invocation_cpu_s"]
                    + read(receipt("TOYS"))["invocation_cpu_s"])
    outcomes = {}

    def one(tag):
        outcomes[tag] = run_deck(tag, decks[tag], CPU_LIMIT - already_used - cpu() - CLOSEOUT_CPU,
                                 pilot=tag == "EN1-600")

    for tag in specification["stage2"]:
        one(tag)
    stage2 = checkpoint("STAGE2", status="DECIDED", decks={tag: row["status"] for tag, row in outcomes.items()})
    if outcomes["EN1-600"]["status"] == "READ" and outcomes["shuffle-600"]["status"] != "FALSE_READ":
        begin("STAGE3", dependency=stage2["decks"])
        for tag in specification["stage3"]:
            one(tag)
        checkpoint("STAGE3", status="DECIDED",
                   decks={tag: outcomes[tag]["status"] for tag in specification["stage3"]})
    else:
        checkpoint("STAGE3", status="GATED",
                   reason="EN1 missed or its matched shuffle yielded a key",
                   decks={tag: "GATED" for tag in specification["stage3"]})
    checkpoint("DECISIONS", status="SEALED", decks=outcomes, intake_and_toy_cpu_s=already_used,
               step_cpu_s=round(already_used + cpu(), 6), eye_access=False, owner_gate_credit=0)


if __name__ == "__main__":
    setup()
    {"freeze": freeze, "run": run}[sys.argv[1]]()
