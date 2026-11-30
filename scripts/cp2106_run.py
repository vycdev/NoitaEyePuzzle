"""Run preregistered safety and control stages on opened synthetic sheets."""

from collections import Counter
from itertools import chain
from pathlib import Path
import shutil
import sys

from cp2106_engine import cpu, solve, verify_key
from cp2106_intake import LANE1, OUT, P31, PRACTICE, ROOT, WORK, begin, checkpoint, remaining
from ft1578_runtime import environment, pin, read, verify, write
from jl1966_cases import pattern

SIZES = tuple(range(8, 17))
TRUTH = ("EN1", "FI1", "EN2", "FI2", "D1", "D2", "D3", "D4")
MAIN = ("W4", "tree-shuffle")
BONUS = ("2097-tree-shuffle", "2097-near")
ARCHIVED = {"W4": (8, 9, 10), "tree-shuffle": (8, 9, 10, 11, 12, 13)}


def opened_inputs():
    p31 = read(ROOT / P31 / "P31_PACKETS.json")
    p31_path = LANE1 / P31 / "generated/evaluator/answers.json"
    assert p31["evaluator_sha256"] == pin(p31_path)["sha256"]
    p31_truth = read(p31_path)
    plans = {name: p31["packets"][opaque] for opaque, name in p31_truth["identities"].items()
             if name in (*TRUTH, *MAIN)}
    truths = dict(p31_truth["answers"])
    practice = read(ROOT / PRACTICE / "STAGE1.json")["inputs"]
    verify(practice, LANE1 / practice["path"])
    practice = read(LANE1 / practice["path"])["true"]
    retained = {row["path"]: row for row in read(ROOT / PRACTICE / "RETAINED.json")["files"]}
    for tag in TRUTH[4:]:
        plans[tag] = practice[tag]
        answer = f"{PRACTICE}/generated/profile/{tag}-answer.json"
        verify(retained[answer], LANE1 / answer)
        truths[tag] = read(LANE1 / answer)
    for name in BONUS:
        control = read(ROOT / PRACTICE / "STAGE2.json")["controls"][name.removeprefix("2097-")]
        receipt = control["journal"]
        verify(receipt, LANE1 / receipt["path"])
        plans[name] = read(LANE1 / receipt["path"])["identity"]["source"]
    work = WORK / "inputs"
    work.mkdir(exist_ok=True)
    packets = {}
    for name, row in plans.items():
        src = LANE1 / row["path"]
        verify(row, src)
        p = work / f"{name}.json"
        shutil.copy2(src, p)
        packets[name] = verify(row, p)
    checks = {}
    for name, truth in truths.items():
        case = read(ROOT / packets[name]["path"])
        key = truth["key"]
        n, space = case["n"], case["reader_count"] - 1
        text = truth["plaintext"]
        cribs = [row[:len(crib)] for row, crib in zip(text, case["pattern"], strict=True)]
        assert {len(row) for row in cribs} == {30}
        tokens, relabel = pattern(cribs, space)
        assert tokens == case["pattern"]
        rest = sorted(set(range(space)) - set(relabel))
        available = sorted(set(range(space)) - set(relabel.values()))
        relabel.update(zip(rest, available, strict=True))
        up = key["advance"]
        offset = key["sites"][space]
        sites = [0] * (space + 1)
        for a, b in relabel.items():
            sites[b] = (key["sites"][a] - offset) % n
        witness = dict(
            q=[key["physical"][(i + offset) * up % n] for i in range(n)],
            separator_row=[(key["row"][(i + offset) % n] - offset) % n for i in range(n)],
            sites=sites, plaintext=[[relabel[a] for a in row] for row in text],
        )
        assert case["ciphertext"] == truth["glyphs"]
        assert verify_key(dict(case, width=truth["size"]), witness)
        checks[name] = dict(known_size=truth["size"], planted_roundtrip=True)
    return packets, checks, plans


def plan():
    assert not (OUT / "PREREG.json").exists()
    packets, checks, origins = opened_inputs()
    files = [pin(Path(__file__)), pin(ROOT / "scripts/cp2106_model.py"),
             pin(ROOT / "scripts/cp2106_engine.py"), pin(ROOT / "scripts/cp2106_intake.py"),
             pin(ROOT / "scripts/cp2106_reset.py"), pin(ROOT / "scripts/cp2106_proof.py")]
    rows = dict(status="FROZEN_BEFORE_STAGE1", version="pc2106-v1", sources=files,
                packets=packets, archived_origins=origins, truth=checks, sizes=SIZES,
                truth_order=TRUTH, control_order=MAIN, optional_order=BONUS,
                truth_budget_cpu_s=300, truth_prior_cpu_s={"EN1": 205}, control_budget_cpu_s=2400,
                allocation="One exact fixed-size call at each size, smallest first. Each takes the remaining CPU "
                           "budget less a two-second reserve, divided by the count of sizes still untried.",
                cap_scope="Count formula build, solving, and independent checking. Packaging is recorded separately.",
                verdict_rule="KEY requires independent whole-sheet replay. KEYLESS requires a verified DRAT "
                             "proof. A CPU or artifact cap leaves UNKNOWN.",
                truth_bar="No complete proof at a true size and no unchecked reported proof. A false "
                          "refutation or failed certificate aborts immediately.",
                control_bar="Both P31 W4 and tree-shuffle require verified proofs at all nine sizes. "
                            "Only after this pass run the two optional legacy controls if the time cap permits.",
                stage3_bar="Both primary controls pass and at least 3600 measured awake seconds remain.")
    checkpoint("PREREG", **rows)


def one_sheet(name, case, budget, *, known_size=None):
    from cp2106_proof import compact

    current = WORK / "sheets" / name
    current.mkdir(parents=True, exist_ok=True)
    start = cpu()
    packaging = 0
    rows = []
    for width in SIZES:
        charged = cpu() - start - packaging
        cap = (budget - charged - 2) / (SIZES[-1] - width + 1)
        if cap <= 0 or remaining() < 125:
            row = dict(status="UNKNOWN", width=width, cap=max(0, cap), cpu_s=0.0,
                       reason="AWAKE_OR_SHEET_CAP")
        else:
            directory = current / str(width)
            row = solve(dict(case, width=width), directory, cap)
            if row["status"] == "KEYLESS" and width == known_size:
                write(OUT / "TRUTH_BUG.json", dict(sheet=name, known_size=known_size, false_refutation=row))
                raise AssertionError("A true crib was falsely refuted")
            if row["status"] == "KEYLESS":
                before = cpu()
                compact(directory, row["certificate"])
                packaging += cpu() - before
                row["certificate"]["packed_drat"] = pin(directory / "refutation.drat.gz")
                write(directory / "receipt.json", row)
        rows.append(row)
        write(current / "progress.json", dict(sheet=name, sizes=rows, known_size=known_size))
        print(name, width, row["status"], round(row["cpu_s"], 3), flush=True)
    return dict(name=name, known_size=known_size, budget=budget, rows=rows,
                cpu_s=round(sum(row["cpu_s"] for row in rows), 6), packaging_cpu_s=round(packaging, 6),
                status="KEYLESS" if all(row["status"] == "KEYLESS" for row in rows) else
                       "KEY" if any(row["status"] == "KEY" for row in rows) else "UNKNOWN")


def run_stage(which):
    stage = "STAGE1" if which == "safety" else "STAGE2"
    prerequisite = "STAGE0B" if which == "safety" else "STAGE1"
    assert read(OUT / f"{prerequisite}.json")
    if which == "control":
        assert read(OUT / "STAGE1.json")["status"] == "PASS"
    if not (OUT / "PREREG.json").exists():
        assert which == "safety"
        plan()
    locked = read(OUT / "PREREG.json")
    for item in locked["sources"]:
        verify(item)
    begin(stage)
    order = TRUTH if which == "safety" else MAIN
    budget = locked["truth_budget_cpu_s" if which == "safety" else "control_budget_cpu_s"]
    sheets = {}
    for name in order:
        if remaining() <= 120:
            break
        packet = locked["packets"][name]
        verify(packet)
        known = locked["truth"].get(name, {}).get("known_size")
        prior = locked["truth_prior_cpu_s"].get(name, 0) if which == "safety" else 0
        sheets[name] = one_sheet(name, read(ROOT / packet["path"]), budget - prior, known_size=known)
        sheets[name]["prior_cpu_charge_s"] = prior
        write(OUT / (stage + "_PROGRESS.json"), sheets)
    if which == "safety":
        counts = Counter(row["status"] for record in sheets.values() for row in record["rows"])
        complete = len(sheets) == len(TRUTH)
        true_outcomes = {name: row["status"] for name, receipt in sheets.items()
                         for row in receipt["rows"] if row["width"] == receipt["known_size"]}
        checkpoint(stage, status="PASS" if complete else "AWAKE_CAP", sheets=sheets, counts=counts,
                   true_size_outcomes=true_outcomes, no_false_refutations=True)
        return
    old = read(ROOT / P31 / "STAGE2.json")["results"]
    comparison = {name: dict(proved=list(ARCHIVED[name]), per_size_cpu_s=old[name]["spent_by_size"],
                             total_cpu_s=old[name]["cpu_s"]) for name in MAIN}
    success = len(sheets) == len(MAIN) and all(row["status"] == "KEYLESS" for row in sheets.values())
    optional = {}
    if success:
        for name in BONUS:
            if remaining() < budget + 3720:
                break
            packet = locked["packets"][name]
            verify(packet)
            optional[name] = one_sheet(name, read(ROOT / packet["path"]), budget)
    checkpoint(stage, status="PASS" if success else "FAIL" if len(sheets) == len(MAIN) else "AWAKE_CAP",
               comparison=comparison, sheets=sheets, optional=optional,
               cpu_s=round(sum(row["cpu_s"] for row in chain(sheets.values(), optional.values())), 6))


if __name__ == "__main__":
    environment(WORK / "tmp")
    [action] = sys.argv[1:]
    if action == "plan":
        plan()
    elif action in {"safety", "control"}:
        run_stage(action)
    else:
        raise SystemExit("Use plan, safety or control")
