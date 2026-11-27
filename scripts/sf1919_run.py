"""Freeze, run, seal, and audit the sparse W4 practice loop."""
from importlib.metadata import version
from itertools import combinations
import subprocess
import sys
from time import sleep

from cg1914_audit import missing_rows
from cg1914_solver import CoreSAT, ROUND_LIMIT, ROUND_WIDTH, SHRINK_CPU
from ft1578_runtime import Child, GIB, ROOT, awake, pin, read, task_info, verify, write
from jm1896_solver import EXTENSION, PREFIX_SWEEPS, initial_prefixes, inspect_candidate
from sf1919_intake import (CG, CPU_LIMIT, RESERVE, ROUND_ONE, ROUND_TWO, WORK, begin, checkpoint,
                           cpu, deadline, grade, load, receipt, setup)
from sf1919_solver import compile_round, resets_and_rows
from wr1784_rule import bans, row_legal
from wr1910_solver import SupportSAT, inputs, propagate

VERSION = "sf1919-v1"
PILOT_CPU = 300
DECK_CPU = 2000
TRANSFER = ("FA-480", "FA-360", "FB-360", "shuffle-360")


def freeze():
    begin("STAGE1_FREEZE")
    assert read(receipt("TOYS"))["status"] == read(receipt("STAGE0"))["status"] == "PASS"
    intake = read(receipt("STAGE0"))
    prior = load(intake["prior_freeze"])
    code = [
        *sorted((ROOT / "scripts").glob("sf1919_*.py")),
        *(ROOT / "scripts" / name for name in (
            "cg1914_solver.py", "cg1914_deadline.cpp", "cg1914_intake.py", "cg1914_toys.py",
            "cg1914_audit.py", "wr1910_solver.py", "wr1784_rule.py", "jm1896_solver.py",
            "jm1896_toys.py", "ft1578_runtime.py", "fl1887_intake.py", "lw1780_layout.py",
            "rc1879_moves.py")),
    ]
    checkpoint(
        "FREEZE", status="FROZEN", version=VERSION, family="W4 / wr1910-v1 / jm1896",
        backend=prior["backend"], bridge=prior["deadline_bridge"], python_sat=version("python-sat"),
        pins=[pin(receipt("START")), pin(receipt("STAGE0")), pin(receipt("TOYS")), *map(pin, code)],
        packets={tag: {name: spec for name, spec in entry.items() if name != "truth"}
                 for tag, entry in intake["decks"].items()},
        control="Use the FA-480 planted reset and one singleton menu per row, with native rows 1 and 2 "
                "also pinned to their planted moves. For rejection replace the first movable held row "
                "with a locally legal transposition that fails the independent replay.",
        encoding="Fresh 1896 one-hot held moves and 1910 symbolic W4 for released rows in each build. "
                 "Run the 1910 prefix pass before encoding and extend only after a failed exact replay.",
        core="The conjunction of material held-row assumptions activates the scoped formula. "
             "Unless a menu is visibly empty, the raw core is the entire material scope. An omitted "
             "assumption deactivates the scoped circuit. Each deletion rebuild independently makes "
             "every omitted row native. Accept only UNSAT deletions. Trivial pins need no assumptions.",
        release="Same 1914 order: at most four post-deletion core rows by ascending distinct supplied "
                "unequal glyph-pair count, ties by numeric row index.",
        decision="Stop on first all-nine legal replay, empty core, or round/CPU/awake cap. "
                 "Read at >=98 percent planted letters with exact replay certifying differences. "
                 "Any replaying key on a shuffle fails the control. A shuffle cap remains unresolved.",
        timing_pilots=[list(ROUND_ONE), list(ROUND_ONE + ROUND_TWO)],
        timing_pilot_rule="Measure each fixed-scope decision without shrinking. If the four-row pilot caps, "
                          "count starting clauses and variables on identical prefixes and stop.",
        stage2=["EN1-600", "shuffle-600"], stage3=list(TRANSFER),
        stage3_gate="English reads and no replaying EN1 shuffle key, then FA-480 must read before 360.",
        budget=dict(pilot_cpu_s=PILOT_CPU, deck_solver_cpu_s=DECK_CPU, deletion_cpu_s=SHRINK_CPU,
                    rounds=ROUND_LIMIT, release_width=ROUND_WIDTH, step_cpu_s=CPU_LIMIT,
                    workers_max=2, scheduling="serial, preserve aggregate CPU ceiling"),
        tier=1, owner_gate_credit=0)


def git(*arguments):
    return subprocess.check_output(["git", *arguments], cwd=ROOT, text=True).strip()


def verify_freeze():
    spec = pin(receipt("FREEZE"))
    rel = spec["path"]
    commit = git("log", "-1", "--format=%H", "--", rel)
    assert commit and git("hash-object", rel) == git("rev-parse", f"{commit}:{rel}")
    subprocess.run(["git", "fetch", "origin", "main"], cwd=ROOT, check=True)
    remote = git("rev-parse", "origin/main")
    subprocess.run(["git", "merge-base", "--is-ancestor", commit, remote], cwd=ROOT, check=True)
    frozen = load(spec)
    for item in [*frozen["pins"], frozen["backend"], frozen["bridge"]]:
        verify(item)
    for entry in frozen["packets"].values():
        for name in ("packet", "mask", "menu"):
            verify(entry[name])
    checkpoint("FREEZE_PUSHED", status="ON_ORIGIN", freeze=spec, commit=commit, observed_origin_main=remote)
    return frozen


def solve_case(tag, entry, mode, budget, frozen):
    begin(f"{tag}_SOLVE", supplied=entry["supplied"], mode=mode, solver_cpu_cap_s=budget)
    output = WORK / "solve" / f"{tag}.json"
    log = WORK / "logs" / f"{tag}.log"
    stop = deadline() - RESERVE
    budget_args = [verify(entry[name])["path"] for name in ("packet", "menu", "mask")]
    args = (*budget_args, mode, output, stop, budget, frozen["bridge"]["path"])
    child = Child("sf1919_solver.py", args, log, stop - awake())
    try:
        while child.result is None:
            _, active_cpu, _ = task_info(child.proc.pid)
            if child.poll("cpu" if active_cpu is not None and active_cpu >= budget + 2 else None) is None:
                sleep(.5)
    finally:
        if child.result is None:
            child.poll("interrupted")
    timing = child.result
    assert timing["reaped"] and timing["peak_sampled_threads"] <= 1
    raw = read(output)
    if raw is None and timing["watchdog"]:
        progress = output.with_suffix(".progress.json")
        data = read(progress) or {}
        row = data.get("current", {})
        rounds = data.get("rounds", [])
        if row:
            row["status"] = "CAPPED"
            rounds.append(row)
        raw = dict(status="CAPPED", reason=f"{timing['watchdog']} watchdog",
                   rounds=rounds, released=data.get("released", []), cpu_s=timing["cpu_seconds"])
        write(output, raw)
    if raw is None or (timing["returncode"] and not timing["watchdog"]):
        raise RuntimeError(f"{tag} failed. See {log.relative_to(ROOT)}")
    witness = raw.pop("key", None)
    seal = checkpoint(f"{tag}_SEALED", status=raw["status"], raw=pin(output))
    result = raw.pop("status")
    certified = None
    if witness:
        assert result == "LEGAL_KEY"
        certified = grade(entry, witness)
        result = ("FALSE_READ" if "parent" in entry else "READ" if certified["read"] else "ALT_REPLAY")
    return checkpoint(tag, status=result, search=raw, certified=certified, sealed=seal["raw"],
                      supplied=entry["supplied"], timing=timing)


def controls(entry, frozen):
    begin("STAGE1_CONTROL")
    packet = load(entry["packet"])
    truth = load(entry["truth"])
    packet.update(names=list(enumerate(truth["q"])), moves=packet["moves"] + [[x, truth["T"][x]] for x in (1, 2)])
    menus = [[row] for row in truth["T"]]
    observed = bans(packet["crib"], packet["ciphertext"], packet["a"])
    fault = None
    for x in range(3, packet["a"]):
        if x in dict(packet["moves"]):
            continue
        for d, s in combinations(range(packet["n"]), 2):
            row = list(range(packet["n"]))
            row[d], row[s] = s, d
            if not row_legal(row, x, packet["sites"], packet["n"], observed[x]):
                continue
            alternative = truth["T"].copy()
            alternative[x] = row
            _, errors = inspect_candidate(packet, truth["q"], alternative)
            if any(i is not None for i in errors):
                fault = (x, row)
                break
        if fault:
            break
    assert fault is not None
    destination = WORK / "control.packet.json"
    write(destination, packet)
    prepared = entry | {"packet": pin(destination)}
    results = {}
    for tag in ("TRUE_KEY", "WRONG_MOVE"):
        if tag == "WRONG_MOVE":
            menus[fault[0]] = [fault[1]]
        destination = WORK / f"{tag}.menu.json"
        write(destination, menus)
        results[tag] = solve_case(tag, prepared | {"menu": pin(destination)}, "1,2", 120, frozen)
    assert results["TRUE_KEY"]["status"] == "READ" and results["TRUE_KEY"]["certified"]["exact_planted_key"]
    assert results["WRONG_MOVE"]["status"] == "UNSAT"
    return checkpoint("STAGE1_CONTROL", status="PASS", accepted=results["TRUE_KEY"]["sealed"],
                      rejected=results["WRONG_MOVE"]["sealed"], injected_row=fault[0])


class Counter:
    """Sink for formula clauses when only the emitted counts are needed."""

    def add_clause(self, _clause):
        pass


def compare_sizes(entry, released):
    begin("FORMULA_SIZES")
    packet, menus = (load(entry[name]) for name in ("packet", "menu"))
    held = sorted(set(range(packet["a"])) - set(released))

    def check_clock():
        if awake() >= deadline() - RESERVE:
            raise TimeoutError("Formula count reached awake closeout reserve")

    def count(circuit):
        for m, end in enumerate(initial_prefixes(packet)):
            check_clock()
            circuit.extend(m, end)
        return dict(vars=circuit.top, clauses=circuit.clauses, lengths=circuit.lengths)

    sizes = {}
    filtered, _ = inputs(packet, menus, set())
    free_choices, native = inputs(packet, menus, set(range(packet["a"])))
    _, reset, _ = propagate(packet, free_choices, native, check_clock, PREFIX_SWEEPS)
    cg = CoreSAT(Counter(), packet, filtered, reset, native)
    cg.strengthen(packet, filtered, held, check_clock)
    sizes["cg1914-v1.1"] = count(cg)
    choices, native, reset = resets_and_rows(packet, menus, held, check_clock)
    sizes["wr1910-v1"] = count(SupportSAT(Counter(), packet, choices, reset, native)) if choices else None
    stats = {}
    sf, assumptions = compile_round(Counter(), packet, menus, held, check_clock, stats)
    sizes[VERSION] = count(sf) if sf else stats
    if sf and assumptions:
        sizes[VERSION]["clauses"] += 1
    return checkpoint("FORMULA_SIZES", status="COUNTED", released=list(released),
                      scope="Full menus, identical initial contiguous prefixes, no lazy extensions.",
                      formulas=sizes)


def audit(decks, decisions):
    assert read(receipt("DECISIONS"))["status"] == "SEALED"
    begin("STAGE4", decisions=pin(receipt("DECISIONS")))
    previous = read(CG / "cg1914_ORACLE.json")["decks"]
    audited = {}
    for tag, entry in decks.items():
        result = decisions.get(tag)
        rounds = result["search"]["rounds"] if result else []
        releases = {x: r["round"] for r in rounds for x in r["released"]}
        if result:
            verify(result["sealed"])
            assert set(releases) == set(result["search"]["released"])
        if "truth" not in entry:
            audited[tag] = dict(release_round=releases, scope="The shuffled deck has no planted schedule.")
            continue

        missing = set(missing_rows(entry))
        assert missing == set(previous[tag]["missing_arm_A"])

        def metric(selected, eligible):
            hits = len(selected & eligible)
            return dict(hits=hits, selected=len(selected), missing=len(eligible),
                        precision=hits / len(selected) if selected else None,
                        recall=hits / len(eligible) if eligible else None)

        per_round = []
        for row in rounds:
            if "core" in row:
                eligible = missing & set(row["assumed"])
                per_round.append(dict(round=row["round"], raw=metric(set(row["raw_core"]), eligible),
                                      shrunk=metric(set(row["core"]), eligible),
                                      released=metric(set(row["released"]), eligible)))
        audited[tag] = dict(status=result["status"] if result else "GATED", planted_missing=sorted(missing),
                            release_round=releases, metrics=metric(set(releases), missing), rounds=per_round,
                            released_with_equivalent=sorted(set(releases) - missing),
                            every_missing_free_after_round=max((releases.get(x, 0) for x in missing), default=0)
                            if missing <= set(releases) else None)
    kept = sorted(path for path in WORK.rglob("*") if path.is_file())
    size = sum(path.stat().st_size for path in kept)
    pruned = []
    for path in sorted(kept, key=lambda item: item.stat().st_size, reverse=True):
        if size <= GIB:
            break
        if path.is_relative_to(WORK / "tmp"):
            item = pin(path)
            path.unlink()
            pruned.append(item)
            size -= item["bytes"]
    checkpoint("STAGE4", status="COMPLETE", decks=audited, retained_bytes=size, pruned=pruned,
               retained=[pin(path) for path in kept if path.exists()],
               scope="Equivalence substitutes one row at a time under the planted reset and schedule. "
                     "All other rows stay fixed. Different-reset or joint alternatives can have other gaps.")


def experiment():
    frozen = verify_freeze()
    decks = read(receipt("STAGE0"))["decks"]
    controls(decks["FA-480"], frozen)
    begin("STAGE1_PILOTS")
    pilots = {}
    entry = decks["EN1-600"]
    for tag, released in (("PILOT_FOUR", ROUND_ONE), ("PILOT_EIGHT", ROUND_ONE + ROUND_TWO)):
        mode = ",".join(map(str, released))
        pilots[tag] = solve_case(tag, entry, mode, PILOT_CPU, frozen)
        if tag == "PILOT_FOUR" and pilots[tag]["status"] == "CAPPED":
            compare_sizes(entry, released)
            break
    advance = pilots["PILOT_FOUR"]["status"] in {"UNSAT", "PROVED_KEYLESS", "READ", "ALT_REPLAY"}
    checkpoint("STAGE1", status="PASS" if advance else "PILOT_STOP",
               pilots={tag: row["status"] for tag, row in pilots.items()})
    prior_cpu = sum(read(receipt(tag))["invocation_cpu_s"] for tag in ("STAGE0", "TOYS", "FREEZE"))
    decisions = {}

    def one(tag):
        early = CPU_LIMIT - prior_cpu - cpu() - 25
        if early < 1 or awake() >= deadline() - RESERVE:
            return "AGGREGATE_CAP"
        result = solve_case(tag, decks[tag], "run", min(DECK_CPU, early), frozen)
        decisions[tag] = result
        return result["status"]

    if advance:
        begin("STAGE2")
        english, shuffle = one("EN1-600"), one("shuffle-600")
        passed = english == "READ" and shuffle not in ("FALSE_READ", "AGGREGATE_CAP")
        checkpoint("STAGE2", status="PASS" if passed else "MISS", english=english, shuffle=shuffle)
    else:
        passed = False
        checkpoint("STAGE2", status="GATED", reason="Four-row timing pilot capped")

    if passed:
        begin("STAGE3")
        outcomes = {"FA-480": one("FA-480")}
        for tag in TRANSFER[1:]:
            outcomes[tag] = one(tag) if outcomes["FA-480"] == "READ" else "GATED"
        checkpoint("STAGE3", status="DECIDED", decks=outcomes)
    else:
        checkpoint("STAGE3", status="GATED", reason="English stage did not pass")
    checkpoint("DECISIONS", status="SEALED", decks={tag: result["status"] for tag, result in decisions.items()},
               pilots={tag: result["status"] for tag, result in pilots.items()},
               aggregate_cpu_s=cpu() + prior_cpu, eye_access=False, owner_gate_credit=0)
    audit(decks, decisions)


if __name__ == "__main__":
    setup()
    {"freeze": freeze, "run": experiment}[sys.argv[1]]()
