"""Compare the two solvers on the same opened practice proposals."""

from dataclasses import replace
from pathlib import Path

from cl1466_checks import toy_root
from cl1466_engine import load_case
from ft1578_runtime import environment, interruptible
from jl1751_packets import NULL_SEEDS, PLANT_SEEDS, null_case, plant_case, roots
from jl1751_run import REPORT, WORK, awake, checkpoint, deadline, geometry, pin, read, run_joint
from jl1751_sources import BOOKS, select
from jl1751_v6 import Meter, compare
from jp1746_forcing import alternative
from jp1746_model import infer
from jp1746_solver import root_control
from nj1606_common import grade


PLANT_CPU = 2400
V6_CEILING = 1840
ORACLE_RESERVE = 125
SAFETY_MARGIN = 4


def evaluation(packet, truth, key):
    if not key:
        return None
    result = grade(packet, truth, key, "L1249")
    fields = ("correct", "total", "messages", "ciphertext_equivalent", "residuals",
              "hidden", "hidden_correct", "text_sha256", "exact_reset_names", "exact_move_rows")
    return {field: result[field] for field in fields} | dict(
        qualifies=result["correct"] >= 1007 and result["ciphertext_equivalent"])


def proposal_split(paths, proposal_path):
    truth = read(paths[2])["key"]
    guess = read(proposal_path) if proposal_path else None
    used = sorted({x for body in truth["plaintext"] for x in body[:-1]})
    wrong_rows = absent = wrong_names = None
    if guess:
        wrong_names = [i for i, (a, b) in enumerate(zip(truth["q"], guess["q"], strict=True)) if a != b]
        wrong_rows = [x for x in used if truth["T"][x] != guess["T"][x]]
        absent = [x for x in wrong_rows if truth["T"][x] not in guess["rankings"][x]]
    return truth, dict(used_rows=used, wrong_reset_names=wrong_names, wrong_used_rows=wrong_rows,
                       planted_used_rows_absent_from_v6=absent)


def oracle(label, paths, proposal_path, joint, meter, end):
    truth, split = proposal_split(paths, proposal_path)
    root = root_control(dict(packet=str(paths[0]), root=str(paths[1])),
                        WORK / "joint" / joint.get("scratch_label", label))
    tied = joint["initial_fixed_rows"] or {}
    untied = root.get("rows_without_windows", {})

    def correct(rows):
        return sorted(int(x) for x, row in rows.items() if row == truth["T"][int(x)])

    g = geometry()
    case = load_case(paths[0])
    branches, _ = infer(case, g["windows"], g["edits"])
    targets = split["planted_used_rows_absent_from_v6"] or split["wrong_used_rows"] or []
    conditional = {}
    for offset, x in enumerate(targets):
        if awake() >= end:
            break
        cap = (meter.remaining() - SAFETY_MARGIN) / (2 * (len(targets) - offset))
        if cap < 2:
            break
        anchored = replace(case, names=dict(enumerate(truth["q"])),
                           moves={i: row for i, row in enumerate(truth["T"]) if i != x})
        domains = toy_root(anchored)
        paired = {
            name: alternative(anchored, domains, branches, x, truth["T"][x], mode, cap, end)
            for name, mode in (("tied", True), ("untied", False))
        }
        conditional[str(x)] = paired
    forced = sorted(int(x) for x, pair in conditional.items()
                    if (pair["tied"]["status"], pair["untied"]["status"]) ==
                    ("UNSAT_ALTERNATIVE", "SAT_ALTERNATIVE"))
    return split | dict(planted_rows_fixed_at_root_with_windows=correct(tied),
                planted_rows_fixed_at_root_without_windows=correct(untied),
                planted_rows_fixed_at_root_by_windows=sorted(set(correct(tied)) - set(correct(untied))),
                conditional_test="One move row free; the planted reset and every other planted move fixed. "
                                 "Consider absent rows first, or wrong used rows if every planted row is present.",
                conditional_target_rows=targets, conditional_pairs=conditional,
                conditional_rows_forced_by_windows=forced)


def solve_plant(label, preparation_charge=0):
    end = deadline()
    baseline_path = REPORT / f"BASELINE_{label}.json"
    stored = read(baseline_path) if baseline_path.exists() else None
    if stored:
        v6 = stored["result"]
        paths = tuple(map(Path, stored["paths"]))
        meter = Meter(stored["case_cpu_before_joint"])
        v6_key = read(WORK / "v6" / f"{label}.witness.json") if v6["route"] else None
        joint_budget = stored["joint_cpu_budget"]
    else:
        meter = Meter(preparation_charge)
        source = select(label)
        paths, generated = plant_case(label, source)
        intake = roots(paths, planted=True)
        checkpoint(f"INPUT_{label}", status="PLANTED", source=source, controls=generated, **intake)
        v6, v6_key = compare(label, paths[:2], meter, end, V6_CEILING)
        meter.limit = PLANT_CPU
        joint_budget = meter.remaining() - ORACLE_RESERVE - SAFETY_MARGIN
        assert joint_budget >= 30, "No practical joint search budget remains"
        checkpoint(f"BASELINE_{label}", status=v6["status"], result=v6, paths=list(map(str, paths)),
                   case_cpu_before_joint=meter.total(), joint_cpu_budget=joint_budget)
    proposal = v6.get("proposal")
    proposal_path = Path(proposal["path"]) if proposal else None
    meter.limit = PLANT_CPU
    progress = WORK / "joint" / label / "PROGRESS.json"
    if progress.exists():
        meter.charged += read(progress)["cpu_seconds"]
    finished = REPORT / f"JOINT_{label}.json"
    if finished.exists():
        joint = read(finished)["result"]
        witness = progress.with_name("witness_0.json")
        joint_key = read(witness)["key"] if joint["status"] == "LEGAL_KEY" else None
    else:
        joint, joint_key = run_joint(label, *paths[:2], proposal_path, joint_budget, end)
        meter.charged += joint.get("child_cpu_seconds", 0)
        checkpoint(f"JOINT_{label}", status=joint["status"], result=joint)
    packet, truth = read(paths[0]), read(paths[2])["key"]
    v6["grade"] = evaluation(packet, truth, v6_key)
    joint["grade"] = evaluation(packet, truth, joint_key)
    misses = not passes(joint) or not passes(v6)
    diagnostics = oracle(label, paths, proposal_path, joint, meter, end) if misses else None
    total = round(meter.total(), 3)
    assert total < PLANT_CPU, (label, total)
    return dict(v6=v6, joint=joint, joint_cpu_budget=round(joint_budget, 3),
                case_cpu_seconds=total, oracle=diagnostics)


def passes(result):
    return bool(result.get("grade") and result["grade"]["qualifies"])


def solve_null(rung):
    end = deadline()
    label = f"near-{rung}"
    meter = Meter()
    parent = WORK / "packets" / f"en-{rung}.packet.json"
    truth = WORK / "evaluator" / f"en-{rung}.json"
    paths, checks = null_case(label, parent, truth, "near", NULL_SEEDS[label])
    intake = roots(paths, planted=False)
    checkpoint(f"INPUT_{label}", status="MATCHED", controls=checks, **intake)
    meter.limit = PLANT_CPU
    result, key = run_joint(label, *paths[:2], None, meter.remaining() - SAFETY_MARGIN, end)
    meter.charged += result.get("child_cpu_seconds", 0)
    return result | dict(legal_null_key=key is not None, case_cpu_seconds=round(meter.total(), 3))


def stage2():
    assert read(REPORT / "STAGE1.json")["status"] == "PASS"
    end = deadline()
    interruptible()
    environment((WORK / "tmp").resolve())
    if not (REPORT / "STAGE2_START.json").exists():
        checkpoint("STAGE2_START", status="RUNNING", end_awake=end, workers=1, per_case_cpu=PLANT_CPU,
                   combined_cpu="Source draw, native domains, shared v6 proposal, v6 search, joint search and oracle.",
                   v6_cpu_ceiling=V6_CEILING, oracle_reserve=ORACLE_RESERVE,
                   plant_seeds=PLANT_SEEDS, near_seeds={k: v for k, v in NULL_SEEDS.items() if not k.endswith("760")},
                   sources=BOOKS, advance_to_450="Both joint 600-letter plants qualify.",
                   null_rule="Same hidden English text and supplied positions, and the same combined case ceiling. "
                             "The null uses unrestricted joint search without a v6 preference.",
                   code={str(p): pin(p) for p in sorted(Path("scripts").glob("jl1751_*.py"))})
    progress = REPORT / "STAGE2_PROGRESS.json"
    cases = read(progress)["cases"] if progress.exists() else {}
    try:
        for label in ("en-600", "fi-600"):
            if label not in cases:
                cases[label] = solve_plant(label)
                checkpoint("STAGE2_PROGRESS", status="RUNNING", cases=cases)
        qualifies = [label for label, result in cases.items() if label.endswith("-600") and passes(result["joint"])]
        rung = 450 if len(qualifies) == 2 else 600
        if rung == 450 and "en-450" not in cases:
            cases["en-450"] = solve_plant("en-450")
            checkpoint("STAGE2_PROGRESS", status="RUNNING", cases=cases)
        null = solve_null(rung)
    except TimeoutError as exc:
        checkpoint("STAGE2", status="AWAKE_CAP", cases=cases, reason=str(exc))
        return
    silent = null["status"] in ("CAPPED", "PROVED_KEYLESS") and not null["legal_null_key"]
    successful = [label for label, result in cases.items() if passes(result["joint"])
                  and label.endswith(f"-{rung}") and silent]
    checkpoint("STAGE2", status="SUCCESS" if successful else "NO_QUALIFYING_MATCHED_RUNG",
               cases=cases, lowest_rung=rung, matched_near=null, matched_near_silent=silent,
               tested_450=rung == 450, qualifying_at_null_matched_rung=successful)


if __name__ == "__main__":
    stage2()
