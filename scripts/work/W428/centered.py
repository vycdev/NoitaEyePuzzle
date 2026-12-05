"""Fresh sparse cohort testing role-standardized early selection."""

import argparse
import hashlib
import json
import time
from collections import Counter
from pathlib import Path

import followups
import screen


CASES = 48
DOSE = 16
DRAWS = 3999
MAX_ATTEMPTS = 128
METHODS = ("raw", "centered", "balanced")


def choices(early, late, ranks):
    train_ranks, test_ranks = ranks
    train = tuple(train_ranks[r][early[r]] for r in range(3))
    test = tuple(test_ranks[r][late[r]] for r in range(3))
    raw = screen.selection(early)
    centered = screen.selection(train)
    both = tuple(min(a, b) for a, b in zip(train, test))
    balanced = screen.selection(both)
    return ((raw, late[raw]), (centered, test[centered]), (balanced, both[balanced]))


def compare(graph, roles, ranks, ordered, seed, draws):
    n = len(roles[0])
    shift = max(map(len, graph)).bit_length()
    table = screen.score_table(roles, shift)
    observed = screen.scores(graph, range(n), table, shift)
    selected = choices(*observed, ranks)
    frequencies = [Counter() for _ in METHODS]
    hits = [1] * len(METHODS)
    digest = hashlib.sha256()
    for permutation in screen.draws(n, seed, draws):
        early, late = screen.scores(graph, permutation, table, shift)
        for i, (role, test) in enumerate(choices(early, late, ranks)):
            frequencies[i][role] += 1
            hits[i] += test >= selected[i][1]
        digest.update(("%d,%d,%d,%d,%d,%d\n" % (early + late)).encode())

    metrics = {}
    for i, name in enumerate(METHODS):
        role, value = selected[i]
        z = [ordered[ranks[g][role][observed[g][role]]] for g in range(2)]
        metrics[name] = {
            "selected": role, "score": value if name == "raw" else str(ordered[value]),
            "tail_numerator": hits[i], "role_frequencies": [frequencies[i][r] for r in range(3)],
            "called": min(map(len, graph)) >= 8 and min(z) > 0 and 20*hits[i] <= draws+1,
        }
    return {
        "counts": observed, "seed": seed, "draws": draws, "metrics": metrics,
        "all_draw_score_sha256": digest.hexdigest(),
    }


def run(utc):
    start = time.perf_counter()
    palette, graph, _, _ = screen.digraph()
    roles = tuple(zip(*(screen.digits(x) for x in palette)))
    eye_path = screen.RESULTS / "eye.json"
    primary = json.loads(eye_path.read_bytes())
    ranks, ordered = followups.rank_table(list(map(len, graph)), primary["moments"])
    eye = compare(graph, roles, ranks, ordered, 42813001, screen.DRAWS)
    cases = []
    for i in range(CASES):
        role = i % 3
        case = {"index": i, "plant_role": role}
        for a in range(MAX_ATTEMPTS):
            positive, null, locked = followups.sparse_transport(graph, roles[role], DOSE, 42820000 + 1000*i + a)
            if positive is not None:
                case.update({"attempts": a+1, "locked": locked})
                for arm, naming, seed in (("positive", positive, 42871000), ("null", null, 42872000)):
                    case[arm+"_naming"] = naming
                    case[arm] = compare(screen.rename_graph(graph, naming), roles, ranks, ordered, seed+i, DRAWS)
                break
        cases.append(case)

    eligible = [case for case in cases if "attempts" in case]
    summary = {}
    for method in METHODS:
        pos = [0] * 3
        null = [0] * 3
        role_recovered = [0] * 3
        for case in eligible:
            r = case["plant_role"]
            pos[r] += case["positive"]["metrics"][method]["called"]
            null[r] += case["null"]["metrics"][method]["called"]
            role_recovered[r] += case["positive"]["metrics"][method]["selected"] == r
        summary[method] = {
            "positive_by_plant_role": pos, "null_by_plant_role": null, "selected_plant_role": role_recovered,
            "qualified": len(eligible) == CASES and sum(pos) >= 36 and sum(null) <= 3,
            "all_roles_at_least_twelve": min(pos) >= 12,
        }
    print(f"Eye centered: {eye['metrics']['centered']}", flush=True)
    print(f"Fresh sparse cohort: {summary}", flush=True)
    screen.write_receipt("centered", {
        "utc_start": utc, "eye": eye, "cases": cases, "eligible": len(eligible), "summary": summary,
        "dose": DOSE, "controls_draws": DRAWS, "max_attempts": MAX_ATTEMPTS,
        "primary_sha256": screen.sha(eye_path), "script_sha256": screen.sha(Path(__file__)),
    }, start)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--utc", required=True, help="timestamp from date -u")
    run(parser.parse_args().utc)
