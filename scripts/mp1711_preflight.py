"""Reproduce the graded 37-card misses with the unchanged step 1707 route."""

import shutil

from nj1606_common import replay
from ss1686_moves import prefix_hits

from mp1711_packets import assets
from mp1711_runtime import (
    LABELS, OLD_WORK, OUT, ROOT, RUNS, TMP, at, awake, boundary, checkpoint,
    child, copy, pin, read, setup, success, verify, write,
)
from mp1711_search import portfolio
from mp1711_stock import open_grade, planted_ranks, proposal

PRIOR = ROOT / "results/jointend780_37_1707_20261123"
WORK1707 = ROOT / "generated/jointend780_37_1707"
WORK1696 = ROOT / "generated/letters899_37_1696"
CASE_NAMES = ("dev-en0", "sealed-en0", "old-en0", *("opened-" + tag for tag in LABELS))


def case_inputs():
    previous = read(PRIOR / "STAGE0_PREPARED.json")
    sealed = read(PRIOR / "SEALED_INPUTS.json")
    later = read(OLD_WORK.parent.parent / "results/pinfallback780_37_1703_20261123/SEALED_INPUTS.json")
    results = {}
    tag = "37-opened-en0-780"
    retained = OLD_WORK / "solver/inputs"
    truth = OLD_WORK / "evaluator/37-sealed-en0-840.answer.json"
    expected = previous["dev"]["37-dev-en0-780"]
    results["dev-en0"] = dict(
        packet=verify(expected["packet"], retained / f"{tag}.packet.json"),
        root=verify(expected["root"], retained / f"{tag}.root.json"),
        answer=verify(expected["answer"], truth), language="en",
    )
    tag = "37-sealed-en0-780"
    results["sealed-en0"] = sealed["inputs"][tag] | dict(answer=sealed["answer_commitments"][tag])
    for label in LABELS:
        earlier = f"37-sealed-{label}-810"
        newer = f"37-opened-{label}-780"
        expected = previous["opened"][newer]
        # Step 1707 discarded its copies. The 810-letter answers are byte-identical.
        results["opened-" + label] = dict(answer=verify(expected["answer"], at(later["answer_commitments"][earlier])),
                                          language=label[:2])
        results["opened-" + label]["recrop_from"] = {k: later["inputs"][earlier][k] for k in ("packet", "root")}
        results["opened-" + label]["expected"] = {k: expected[k] for k in ("packet", "root")}
    old_packet = WORK1696 / "solver/inputs/37-en0-899.packet.json"
    old_root = WORK1696 / "solver/inputs/37-en0-899.root.json"
    old_answer = WORK1696 / "evaluator/37-en0-960.answer.json"
    if all(path.is_file() for path in (old_packet, old_root, old_answer)):
        results["old-en0"] = dict(packet=pin(old_packet), root=pin(old_root), answer=pin(old_answer), language="en")
    return results


def known(case, tag, end):
    packet, root, truth = (at(case[k]) for k in ("packet", "root", "answer"))
    physical = replay(read(packet), read(truth), "L1249")
    target = TMP / f"mp1711_{tag}.known.json"
    timing = child("pf1703_worker.py", ("known", target, packet, root, truth),
                   f"mp1711_known-{tag}", min(150, end - awake()))
    success(timing)
    check = read(target)
    assert all(check[k] for k in ("planted_prefix_sat", "changed_prefix_unsat",
                                  "single_supplied_cell_change_rejected"))
    return check | dict(replay=physical, timing=timing)


def reproduce(case, tag, end):
    packet, root, truth_path = (at(case[k]) for k in ("packet", "root", "answer"))
    run = RUNS / f"mp1711_preflight-{tag}"
    run.mkdir(exist_ok=True)
    if tag == "dev-en0":
        retained = OLD_WORK / "solver/runs/37-opened-en0-780"
        expected = read(PRIOR / "STAGE0_PREPARED.json")["dev"]["37-dev-en0-780"]["proposal"]
        guess = copy(retained / "proposal.json", run / "proposal.json", expected)
        shutil.copy2(retained / "soft.txt", run / "soft.txt")
        proposal_record = dict(proposal=guess, prefix_hits=prefix_hits(read(packet), read(at(guess))),
                               source="retained hash-matched proposal")
    else:
        proposal_record = proposal(packet, run, end)
        expected = read(PRIOR / "STAGE4.json")["cases"]["37-sealed-en0-780"]["proposal"]
        assert proposal_record["prefix_hits"] == expected["prefix_hits"]
        # The proposal embeds the measured smoother time, so compare the pin margins and order.
        from mp1711_stock import fallback_order
        order = read(PRIOR / "STAGE4.json")["cases"]["37-sealed-en0-780"]["decision"]["order"]
        assert fallback_order(read(at(proposal_record["proposal"]))) == order
    truth = read(truth_path)
    guess_path = at(proposal_record["proposal"])
    ranks = planted_ranks(packet, run, truth, guess_path, end)
    result = portfolio(packet, root, guess_path, run, case["language"], end)
    return dict(proposal=proposal_record, planted=ranks,
                wrong_pins={row: rank for row, rank in ranks["pin_ranks"].items() if rank != 1},
                decision=result, grade=open_grade(result, packet, truth))


def stage0():
    end = boundary("mp1711_stage0", awake() + 900)
    inherited = assets()
    cases = case_inputs()
    checks = {}
    for tag, case in cases.items():
        if "packet" in case:
            checks[tag] = replay(read(at(case["packet"])), read(at(case["answer"])), "L1249")
        else:
            checks[tag] = replay(read(at(case["recrop_from"]["packet"])), read(at(case["answer"])), "L1249")
    checkpoint("mp1711_stage0_prepared", status="PASS", cases=cases, physical=checks, inherited=inherited)
    # Check the exact solver's known-key path before any unknown-key runs.
    controls = {tag: known(cases[tag], tag, end) for tag in ("dev-en0", "sealed-en0")}
    rest = {}
    for tag in ("sealed-en0", "dev-en0"):
        rest[tag] = reproduce(cases[tag], tag, end)
        checkpoint("mp1711_stage0_progress", status="RUNNING", known=controls, cases=rest)
    passed = len(rest) == 2 and all(row["decision"]["status"] == "RESTRICTED_EXHAUSTED" for row in rest.values())
    checkpoint("mp1711_stage0", status="PASS" if passed else "INCOMPLETE", known=controls,
               cases=rest, old_case_retained="old-en0" in cases)


if __name__ == "__main__":
    setup()
    try:
        stage0()
    except Exception as exc:
        checkpoint("mp1711_stage0_error", status="ERROR", error=repr(exc))
        raise
