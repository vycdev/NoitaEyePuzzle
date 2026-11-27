"""Run the frozen step 1896 puzzle solver without opening the step 1902 vaults."""

from collections import deque
from math import ceil
from pathlib import Path
from shutil import copy2
import sys
from time import sleep

import cp1876_pilot as ties
import jm1896_run as joint
import sj1902_intake as intake
from ft1578_runtime import Child, ROOT, awake, environment, free_disk, pin, read, task_info, verify, write
from lw1780_layout import physical
from se1731_panel import checked, confirm_pushed
from wr1784_rule import bans, row_legal
from wr1784_runtime import push

OUT, WORK = intake.OUT, intake.WORK
SCRIPT = Path(__file__).resolve()
ARM_CPU, PROPOSAL_CPU = 1500, 1100
RESERVE = 300
ENGLISH_MIN = 5400
SHUFFLES = tuple(f"{tag}-shuffle" for tag in intake.FINNISH)
receipt, checkpoint, begin = intake.receipt, intake.checkpoint, intake.begin


def locked(path):
    assert path.stat().st_mode & 0o444 == 0, path


def preregister():
    begin("DESIGN")
    assert intake.elapsed() < 2400
    old = intake.frozen_assets()
    assets = {}
    (WORK / "assets").mkdir(exist_ok=True)
    for name, spec in old["assets"].items():
        destination = WORK / "assets" / name
        copy2(checked(spec), destination)
        assets[name] = verify(spec, destination)
    assert tuple(joint.prior.runner.STARTS) == tuple(old["archived_proposer"])
    sources = read(receipt("SOURCES"))
    historical_projection = {
        "proposal_cpu_per_case": 850, "root_cpu_per_case": 100, "solver_cpu_per_case": ARM_CPU,
        "concurrent_workers": 2, "awake_per_cpu_factor": 1.12, "projected_overhead_awake": 420,
        "basis": "1896 FB-480 used 740.08 proposal CPU seconds. Reserve the entire solver cap for each case.",
    }
    projected_pair = 1.12 * (850 + 100 + ARM_CPU)
    all_four_awake = 4 * projected_pair + historical_projection["projected_overhead_awake"]
    controls = SHUFFLES if intake.remaining() >= all_four_awake else SHUFFLES[:2]
    checkpoint(
        "DESIGN", "FROZEN_BEFORE_FINAL_DRAW", revision=intake.REVISION,
        prior_freeze=pin(intake.PRIOR_FREEZE), solver=pin(ROOT / "scripts/jm1896_solver.py"),
        code=old["code"], assets=assets,
        method_pins=[pin(ROOT / "scripts" / name) for name in (
            "sj1902_intake.py", "sj1902_run.py", "sj1902_grade.py", "fl1887_intake.py",
            "cp1876_allocate.py", "ctw1873_practice.py", "lw1780_data.py", "eg1279_detect.cpp",
            "rc1879_moves.py", "if1878_floor.py")],
        allocation=pin(ROOT / "results/copypilot_1876_20261126/cp1876_ALLOCATION_RULE.json"),
        framing=pin(intake.geometry.FRAME), starts=old["archived_proposer"],
        weakness_rule=old["weakness_rule"], arm_rule=old["arm_rule"], arms=old["arms"],
        arm_b_admission=read(intake.ARCHIVE / "jm1896_STAGE0.json")["capacity_toy"],
        budget=dict(awake=12600, stage0_awake=2400, root_cpu=100, proposer_cpu=PROPOSAL_CPU,
                    solver_cpu=ARM_CPU, closeout_awake_reserve=RESERVE, workers_at_most=2),
        stage1_cases=[*intake.FINNISH, *controls], source_audit=pin(receipt("SOURCES")),
        generator="Draw one independent 160-bit deck seed and one 160-bit shuffle seed per source. "
                  "The final draw takes place after this design reaches origin. The generation "
                  "smoke test was discarded without proposing or solving on any of its decks.",
        projection=historical_projection | {
            "all_four_shuffles_awake": round(all_four_awake, 3),
            "declared_shuffles": list(controls),
        },
        reshuffle_rule="Independently regenerate all 19 proposals from each matched glyph shuffle.",
        read_rule="A legal key re-encrypts all nine messages. At least 98% of the 1,027 letters agree "
                  "and step 1887 Check A certifies every difference by exact replay.",
        panel_rule="At least three of four reads. Each declared shuffle must prove keyless in arm A "
                   "or finish the full CPU allowance without a legal key. A legal shuffle key, an "
                   "incomplete proposer or an early cutoff fails the shuffle condition.",
        lift_rule="Verify all decision files are on origin main before chmod u+r on that panel's "
                  "vault. Verify SHA-256 and size, and relock immediately. A mismatch voids the panel.",
        opened_diagnostic="For each miss, count truly wrong held rows by 1887 Check B, and assess "
                          "whether arm A contains a Check A qualifying replay. Full-arm refutation "
                          "already answers no. Otherwise use a planted-text witness or a bounded "
                          "opened distance-constrained search. Archive exact and one-row union "
                          "membership separately.",
        english=dict(conditional=True, eligible="EN" in sources["selected"],
                     min_awake_seconds_after_stage2=ENGLISH_MIN, cases=list(intake.ENGLISH),
                     gating=False, vault="english"),
    )
    paths = [receipt("DESIGN"), receipt("DESIGN_START"), receipt("START"), receipt("STAGE0_START"),
             receipt("PREFLIGHT"), receipt("SOURCES"), ROOT / "scripts/sj1902_intake.py",
             SCRIPT, ROOT / "scripts/sj1902_grade.py"]
    revision = push("Preregister the step 1902 Finnish W4 panel design", paths)
    checkpoint("DESIGN_PUSH", "ON_ORIGIN_MAIN", commit=revision, invocation_cpu_seconds=intake.cpu())


def freeze():
    begin("FREEZE")
    assert intake.elapsed() < 2400
    design = read(receipt("DESIGN"))
    revision = confirm_pushed(receipt("DESIGN"))
    assert revision == read(receipt("DESIGN_PUSH"))["commit"]
    ready = read(receipt("INTAKE"))
    for vault in ready["vaults"].values():
        locked(ROOT / vault["path"])
    for case in ready["packets"].values():
        verify(case["packet"])
        verify(case["mask"])
    for spec in (*design["method_pins"], *design["assets"].values()):
        verify(spec)
    fields = {key: value for key, value in design.items()
              if key not in ("utc", "awake_seconds", "awake_remaining", "status")}
    frozen = checkpoint("PROTOCOL", "FROZEN_BEFORE_PROPOSALS", **fields,
                        design_commit=revision, design=pin(receipt("DESIGN")),
                        packets=ready["packets"], vaults=ready["vaults"])
    paths = [receipt("PROTOCOL"), receipt("INTAKE"), receipt("DESIGN_PUSH"), receipt("FREEZE_START")]
    revision = push("Freeze the step 1902 sealed Finnish 480-letter W4 panel", paths)
    checkpoint("STAGE0", "FROZEN_AND_PUSHED", freeze_commit=revision,
               finish_within_40_min=intake.elapsed() <= 2400,
               protocol=pin(receipt("PROTOCOL")), intake_cpu_seconds=read(receipt("INTAKE"))["cpu_seconds"],
               freeze_invocation_cpu_seconds=round(intake.cpu(), 6))
    assert frozen == read(receipt("PROTOCOL"))
    assert intake.elapsed() <= 2400
    return frozen


def trusted_protocol(panel):
    frozen = read(receipt("PROTOCOL"))
    assert confirm_pushed(receipt("PROTOCOL")) == read(receipt("STAGE0"))["freeze_commit"]
    for spec in (*frozen["code"], *frozen["assets"].values(), *frozen["method_pins"],
                 frozen["prior_freeze"], frozen["solver"]):
        verify(spec)
    locked(ROOT / frozen["vaults"][panel]["path"])
    return frozen


def configure():
    for folder in ("inputs", "solve", "logs"):
        (WORK / folder).mkdir(exist_ok=True)
    joint.WORK, joint.OUT = WORK, OUT
    prior = joint.prior
    prior.WORK, prior.OUT, prior.SCRIPT = WORK, OUT, SCRIPT
    prior.remaining, prior.RESERVE, prior.PROPOSAL = intake.remaining, RESERVE, PROPOSAL_CPU
    prior.configure()


def start_id(case):
    return f"sj1902_{case}"


def prepare(case, spec):
    path = receipt(f"ROOT_{case}")
    saved = read(path)
    if saved is not None:
        entry = saved["entry"]
        for field in ("packet", "domains", "prefix", "evidence"):
            verify(entry[field])
        return entry
    entry = joint.prior.prepare(start_id(case), spec)
    checkpoint(f"ROOT_{case}", "EXPORTED", entry=entry)
    return entry


def validate_key(packet, key):
    observed = bans(packet["crib"], packet["ciphertext"], packet["a"])
    assert all(row_legal(row, x, packet["sites"], packet["n"], observed[x])
               for x, row in enumerate(key["T"]))
    return physical(packet, key, frozen_law=False)


def record_menu(case, entry, menu, mask):
    path = receipt(f"MENU_{case}")
    saved = read(path)
    if saved is not None:
        return saved
    complete = menu["status"] == "COMPLETE"
    choices = joint.domains(start_id(case), read(checked(entry["packet"])),
                            read(checked(mask))["mask"], menu) if complete else None
    return checkpoint(f"MENU_{case}", menu["status"], choices=choices, starts=menu["completed"],
                      selection=menu["selection"], proposal_cpu_seconds=menu["cpu_seconds"],
                      root_cpu_seconds=entry["root_timing"]["cpu_seconds"],
                      starts_manifest=[{field: row[field] for field in (
                          "index", "hits", "loss", "proposal", "timing")} for row in menu["rows"]])


def record_decision(case, menu, spec, raw, timing):
    key = raw.pop("key", None)
    key_spec, replay = None, None
    if key is not None:
        replay = validate_key(read(checked(spec["packet"])), key)
        path = WORK / "witnesses" / f"{case}.json"
        path.parent.mkdir(exist_ok=True)
        write(path, key)
        key_spec = pin(path)
    propagation = raw.get("propagation", [])
    width = raw.get("rank_width")
    product = propagation[-1]["product"] if propagation else None
    if raw["status"] == "PROVED_KEYLESS" and raw["reason"] != "SAT refutation":
        product = 0
    solver_cpu = timing["cpu_seconds"] if timing else 0
    reason = raw.get("reason")
    full_allowance = raw["status"] == "PROVED_KEYLESS" or (
        raw["status"] == "CAPPED" and (timing["watchdog"] == "cpu" or
        reason == "solver resource limit" and raw.get("solver_cpu_seconds", 0) >= ARM_CPU - 1))
    flags = menu["choices"]["weakness"]["flagged"] if menu["choices"] else joint.prior.weak_rows(
        read(checked(spec["packet"])), read(checked(spec["mask"]))["mask"])["flagged"]
    checkpoint(f"DECISION_{case}", raw["status"], case=case, key_found=key is not None,
               key=key_spec, replay=replay, arm="A", flags=flags, domain_product=product,
               rank_width=width, reason=reason, full_allowance=full_allowance,
               solver_cpu_seconds=solver_cpu, proposal_cpu_seconds=menu["proposal_cpu_seconds"],
               root_cpu_seconds=menu["root_cpu_seconds"], timing=timing, solver=raw,
               packet=spec["packet"], menu=pin(receipt(f"MENU_{case}")))


def solve_group(cases, menus, packets):
    pending, jobs = deque(cases), {}
    try:
        while pending or jobs:
            while pending and len(jobs) < 2:
                case = pending.popleft()
                if receipt(f"DECISION_{case}").exists():
                    continue
                spec, menu = packets[case], menus[case]
                if not menu["choices"]:
                    record_decision(case, menu, spec, dict(status="PROPOSER_INCOMPLETE", reason=menu["status"]), None)
                    continue
                free_disk()
                output = WORK / "solve" / f"{case}.arm-A.json"
                log = WORK / "logs" / f"{case}.arm-A.log"
                cap = intake.remaining() - RESERVE
                assert cap > 0
                args = (checked(spec["packet"]), checked(menu["choices"]["arms"]["A"]["input"]),
                        output, awake() + cap, ARM_CPU - 1)
                jobs[case] = (Child("jm1896_solver.py", args, log, cap), output)
            for case, (child, output) in list(jobs.items()):
                _, live_cpu, _ = task_info(child.proc.pid)
                timing = child.poll("cpu" if live_cpu is not None and live_cpu >= ARM_CPU - .5 else None)
                if timing is None:
                    continue
                del jobs[case]
                assert timing["cpu_seconds"] <= ARM_CPU, timing
                raw = read(output)
                if timing["watchdog"]:
                    raw = (read(output.with_suffix(".progress.json")) or {}) | {
                        "status": "CAPPED", "reason": timing["watchdog"] + " watchdog"
                    }
                elif timing["returncode"] != 0 or raw is None:
                    raise RuntimeError(f"Frozen arm A solver failed for {case}. See {child.log}.")
                assert raw["status"] in {"LEGAL_KEY", "PROVED_KEYLESS", "CAPPED"}
                record_decision(case, menus[case], packets[case], raw, timing)
            if jobs:
                sleep(.2)
    finally:
        for child, _ in jobs.values():
            child.poll("interrupted")


def solve_panel(panel):
    stage = "STAGE1" if panel == "finnish" else "STAGE3_BLIND"
    begin(stage, RESERVE)
    frozen = trusted_protocol(panel)
    cases = frozen["stage1_cases"] if panel == "finnish" else frozen["english"]["cases"]
    if panel == "english":
        assert frozen["english"]["eligible"] and intake.remaining() >= ENGLISH_MIN
    started = intake.cpu()
    configure()
    for left in range(0, len(cases), 2):
        if intake.remaining() <= RESERVE:
            raise TimeoutError("Panel reached its awake closeout reserve")
        pair = cases[left:left + 2]
        packets = frozen["packets"]
        unsolved = [case for case in pair if not receipt(f"DECISION_{case}").exists()]
        if not unsolved:
            continue
        entries = {start_id(case): prepare(case, packets[case]) for case in unsolved
                   if not receipt(f"MENU_{case}").exists()}
        if entries:
            menus = joint.prior.paired.proposals(entries, f"sj1902_{panel}_{left}")
            for case in unsolved:
                if start_id(case) in entries:
                    record_menu(case, entries[start_id(case)], menus[start_id(case)], packets[case]["mask"])
        menus = {case: read(receipt(f"MENU_{case}")) for case in unsolved}
        solve_group(unsolved, menus, packets)
    locked(ROOT / frozen["vaults"][panel]["path"])
    decisions = {case: pin(receipt(f"DECISION_{case}")) for case in cases}
    checkpoint(stage, "ALL_DECISIONS_SEALED", decisions=decisions,
               cpu_seconds=round(intake.cpu() - started, 6),
               solver_cpu_seconds=sum(read(checked(spec))["solver_cpu_seconds"] for spec in decisions.values()))
    owned = [receipt(stage), receipt(stage + "_START")]
    for case in cases:
        owned.extend(receipt(f"{kind}_{case}") for kind in ("ROOT", "MENU", "DECISION"))
    revision = push(f"Seal step 1902 {panel} W4 panel decisions", owned)
    assert all(confirm_pushed(checked(spec)) == revision for spec in decisions.values())
    checkpoint(stage + "_PUSH", "ON_ORIGIN_MAIN", commit=revision, decisions=decisions,
               invocation_cpu_seconds=round(intake.cpu(), 6))


def main():
    action = sys.argv[1]
    if action == "worker":
        ties.WORK = WORK
        ties.worker(*sys.argv[2:])
        return
    environment(WORK / "tmp")
    if action == "preregister":
        preregister()
    elif action == "freeze":
        freeze()
    else:
        solve_panel(action)


if __name__ == "__main__":
    main()
