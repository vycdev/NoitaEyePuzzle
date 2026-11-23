"""Freeze and compare answer-free full-row cube searches on opened puzzles."""

from itertools import combinations
from pathlib import Path
import sys

from fc1684_common import LANE3, OUT, ROOT, WORK, awake, checkpoint, pin, read
from fc1684_run import CASES, START, case_inputs, child, update_census
from fc1684_worker import DERANGEMENTS, frequency

from cl1466_engine import LayoutCase
from fm1577_common import replay
from fm1577_encoding import opening_root

ANSWERS = {
    "en770": LANE3 / "generated/singleton770_1652/keys/trial-en0.answer.json",
    "en780": LANE3 / "generated/lift840_1672/keys/en0.answer.json",
    "en31": ROOT / "generated/lengthstaged1649/answers/W4-31-EN1649-floor.answer.json",
    "fi780": LANE3 / "generated/lift840_1672/keys/fi0.answer.json",
}


def freeze():
    census = update_census(True)
    inputs = case_inputs()
    cases = {label: row["sizes"] for label, row in census["cases"].items()}
    assert set(cases) == set(inputs)
    assert any(sizes["one_row"]["count"] > 20_000 for sizes in cases.values())
    stop_for_size = all(sizes.get("two_rows", {}).get("count", 0) >= 200001
                        for sizes in cases.values())
    comparisons = {}
    for label, row in census["cases"].items():
        old = read(ROOT / inputs[label]["baseline"]["path"])
        expected = old["prefix"]["initial_cnf"] if label == "en31" else old["cnf"]
        actual = [record["result"]["initial_cnf"] for record in row["runs"].values()
                  if "initial_cnf" in record["result"]]
        assert actual and all(cnf == expected for cnf in actual), (label, actual, expected)
        comparisons[label] = expected
    plan = checkpoint(
        "FREEZE", depth=2, depth_trigger="Observed more than 20,000 one-row arms.",
        ordering="For the most frequent supplied letter first, then the second, order by the "
                 "unsigned displaced-site mask with site zero as the high bit, then by the "
                 "full relative permutation lexicographically. Drop only stock UP-refuted arms.",
        frequency="Descending frequency within supplied letters, tie by letter index.",
        rank="Report the exact position among root-domain legal arms in the frozen order, "
             "and the viable rank from the visited stream if reached or a lower bound if the cap "
             "leaves it after the visited stream. Opened answers are used after the pilot output seal.",
        conflict_ladder=[8, 16, 32, 64, 128, 256, 512, 1024, 2048], rungs_per_initial_visit=3,
        retry="Give each UP-surviving arm 8, 16 and 32 conflicts or until resolved. "
              "After reaching the end of the catalogue, revisit deferred arms in the same order "
              "for each remaining rung. Leave any still open at 2048 unresolved.",
        decision_budget="max(12000, 2 * formula variables) per dispatch", seed=1409,
        count_method="Complete positive row arcs, or their UP-equivalent support-first prefix trie. "
                     "No SAT calls or answers in the Stage 0 census. Stop depth-two counting at "
                     "200,001 distinct survivors where reached.",
        cases=inputs, cnf=comparisons, stage0_counts=cases,
        stage0_awake_seconds=1200, stage2_awake_seconds=3600, hard_awake_seconds=12600,
        pilot_caps_seconds={label: spec["stock_verified_seconds"] * (2 if label == "fi780" else .5)
                            for label, spec in inputs.items()},
        pilot_rule="At least 2 of 3 English verified at or below half logged stock time, "
                   "and Finnish verified at or below twice logged stock time.",
        sealed_caps_seconds={"plant": 2700, "shuffle": 1800}, memory_gib=5, disk_floor_gib=6,
        sealed_rule="Freeze before generation. Both fresh, matched 33-card floor plants must recover "
                    "at least 98% correct, certify every residual through legal ciphertext equivalence, "
                    "and exactly re-encrypt all nine bodies. Both shuffles must exhaust silently.",
        ending="Unchanged step 1662 eager ending with stock C1/R2 pick.",
        stock_implementations=[pin(ROOT/"scripts"/name) for name in (
            "br1619_prefix.py", "cf1583_worker.py", "fm1577_encoding.py", "ls1649_prefix.py",
            "cb1654_worker.py", "ef1662_ending.py")],
        implementation=[pin(OUT/name) for name in (
            "fc1684_up.cpp", "fc1684_search.py", "fc1684_checks.py", "fc1684_census.py", "fc1684_worker.py")])
    return checkpoint("STAGE0", status="STOP_ARMS" if stop_for_size else "FROZEN_WITH_CENSUS_CAPS",
                      elapsed_awake_seconds=awake()-START["start_awake"],
                      threshold_proven_all=stop_for_size, freeze=pin(OUT/"FREEZE.json"),
                      counts=cases, stock_cnf_checks=len(plan["cnf"]))


def check():
    stage0 = read(OUT/"STAGE0.json")
    assert not stage0["threshold_proven_all"]
    began = awake()
    stop = began + 180
    checkpoint("STAGE1_START", hard_stop=stop)
    run, result = child("tiny", OUT/"fc1684_checks.py", stop)
    return checkpoint("STAGE1", status=run["status"], run=run, cases=result.get("cases", []),
                      elapsed_awake_seconds=awake()-began)


def row_order(row):
    return sum(1 << (len(row)-i-1) for i, old in enumerate(row) if i != old), tuple(row)


def static_index(masks, planted):
    """Exact ordinal in the same catalogue built by the native trie."""
    n = len(planted)
    target = row_order(planted)
    identity = tuple(range(n))
    required = {i for i in identity if not masks[i] & (1 << ((i+1) % n))}
    preceding, total, present = 0, 0, False
    for k, routes in DERANGEMENTS.items():
        for sites in combinations(identity, k):
            if not required.issubset(sites):
                continue
            mask = sum(1 << (n-i-1) for i in sites)
            for route in routes:
                if any(not masks[i] & (1 << ((sites[j]+1) % n))
                       for i, j in zip(sites, route, strict=True)):
                    continue
                total += 1
                if mask != target[0]:
                    preceding += mask < target[0]
                    continue
                candidate = list(identity)
                for i, j in zip(sites, route, strict=True):
                    candidate[i] = sites[j]
                preceding += tuple(candidate) < target[1]
                present |= tuple(candidate) == target[1]
    assert present
    return preceding+1, total


def ranks(label, visited, output, marginal_path):
    packet = read(CASES[label][0])
    planted = read(ANSWERS[label])
    crop_key = planted | {"plaintext": packet["crib"]}
    assert replay(packet, crop_key, "W4") == len(packet["crib"])
    letters = [x for x, _ in frequency(packet)]
    case = LayoutCase(**(packet | {field: dict(packet[field]) for field in ("names", "moves")}))
    domains = opening_root(case, "W4")["root_domains"]
    rows = [planted["T"][x] for x in letters]
    n = packet["n"]
    parts = [static_index(domains[x*n:(x+1)*n], row)
             for x, row in zip(letters, rows, strict=True)]
    first, second = [r for r, _ in parts]
    rank = (first-1)*parts[1][1]+second
    eligible = None
    streamed = 0
    if visited.exists():
        preceding = None
        target = tuple(row_order(row) for row in rows)
        for line in visited.read_text().splitlines():
            r, r1, r2 = line.split()
            sig = tuple(row_order(bytes.fromhex(encoded)) for encoded in (r1, r2))
            assert preceding is None or preceding < sig
            preceding = sig
            if sig >= target:
                ordinal = int(r) + (sig > target)
                assert sig == target, (label, ordinal, "legal planted arm skipped")
                eligible = ordinal
                break
            streamed = int(r)
    marginal = None
    upper = rank
    if marginal_path.exists():
        choices = sorted(row_order(row_list[0]) for row_list, _ in read(marginal_path))
        marginal = choices.index(row_order(rows[0])) + 1
        upper = (marginal-1) * parts[1][1] + second
    return dict(static_rank=rank, component_ranks=[first, second],
                static_arms=parts[0][1]*parts[1][1], static_component_sizes=[p[1] for p in parts],
                surviving_rank=eligible, surviving_rank_lower=eligible if eligible else streamed+1,
                surviving_rank_upper=eligible if eligible else upper, surviving_first_row_rank=marginal,
                found_by_search=eligible == output.get("solved_arm") if eligible else False)


def pilot():
    assert read(OUT/"STAGE1.json")["status"] == "PASS"
    began = awake()
    plan = read(OUT/"FREEZE.json")
    stop = began + plan["stage2_awake_seconds"]
    rank_caps = {"en770": 220, "en780": 220, "en31": 440, "fi780": 340}
    checkpoint("STAGE2_START", hard_stop=stop, freeze=pin(OUT/"FREEZE.json"),
               rank_control=dict(one_row_catalogue_caps_seconds=rank_caps,
                                 method="After sealing the four power pilot outputs, audit the "
                                        "marginal UP rank and static pair rank. The two Stage 0 "
                                        "partial pair counts may also be bounded in this rank audit.",
                                 case_answers_enter_search=False))
    cases = {}
    for label, (packet, _, _) in CASES.items():
        visited = WORK/"outputs"/f"pilot-{label}.visited"
        cap = plan["pilot_caps_seconds"][label]
        run, output = child("pilot-" + label, OUT/"fc1684_search.py", min(stop, awake()+cap),
                            packet, OUT/"FREEZE.json", visited)
        time = output["verified_at"]-run["started_awake"] if output.get("verified_at") else None
        fields = ("status", "build_seconds", "first_row_arms", "pair_arms", "attempted", "refuted",
                  "deferred", "sat", "solved_arm", "enumerated_all")
        cases[label] = dict(run=run, visited=pin(visited) if visited.exists() else None,
                            verified_seconds=time, qualified=time is not None and time <= cap,
                            cap_seconds=cap, stock_seconds=plan["cases"][label]["stock_verified_seconds"],
                            search={key: output[key] for key in fields if key in output})
    checkpoint("PILOT_OUTPUT_SEAL", cases=cases, answers_read_in_solver=0)
    wins = sum(row["qualified"] for label, row in cases.items() if label.startswith("en"))
    performance_pass = wins >= 2 and cases["fi780"]["qualified"]
    # Keep the budget for the four fresh arms if the pilot qualifies.
    rank_deadline = min(stop, began+1700) if performance_pass else stop
    for label in cases:
        assert awake() < stop
        runs = WORK/"outputs"
        result = runs/f"pilot-{label}.json"
        marginal = runs/f"rank-{label}-top-rows.json"
        if not performance_pass:
            pair_limit = 200001 if label in {"en31", "fi780"} else 0
            audit, scan = child("rank-" + label, OUT/"fc1684_census.py",
                                min(rank_deadline, awake()+rank_caps[label]),
                                CASES[label][0], pair_limit, marginal)
            cases[label]["rank_control"] = dict(run=audit, one=scan.get("sizes", {}).get("one_row"),
                two=scan.get("sizes", {}).get("two_rows") if pair_limit else None,
                spot_check=scan.get("stock_propagation_spot_checks"))
        cases[label]["planted"] = ranks(label, runs/f"pilot-{label}.visited",
                                        read(result) if result.exists() else {}, marginal)
        checkpoint("PILOT_RANK_PROGRESS", cases=cases)
    passes = performance_pass
    checkpoint("STAGE2", status="PASS" if passes else "PILOT_GATE_FAIL", english_wins=wins,
               finnish_qualified=cases["fi780"]["qualified"], stages_run=2,
               elapsed_awake_seconds=awake()-began, cases=cases)


if __name__ == "__main__":
    action = sys.argv[1]
    {"freeze": freeze, "check": check, "pilot": pilot}[action]()
