"""Replay the exact two-coordinate warm-chart neighborhood."""

import argparse
from itertools import product
from math import comb
from random import Random
from subprocess import run
from time import process_time

from bank import CAP, GENERATED, PRIME, RESULTS, SEED, chart_seed, load, projected, save, value
from companions import shared_variables
from qualify_bank import rejects
from run_bank import setup_case


def packet(prime, charts, actions):
    variables = sorted(charts)
    index = {v: i for i, v in enumerate(variables)}
    forms = [f"{len(expr)} " + " ".join(f"{index[v]} {c}" for v, c in sorted(expr.items()))
             for expr in actions]
    return "\n".join([f"{prime} {len(variables)} {len(actions)}",
                      " ".join(str(charts[v]) for v in variables), *forms]) + "\n"


def count(prime, parameters, actions):
    return len({value(expr, parameters, prime) for expr in actions})


def native(prime, charts, actions, mode, seconds):
    trial = run([str(GENERATED / "radius"), mode, str(seconds)], text=True,
                input=packet(prime, charts, actions), capture_output=True, check=True,
                timeout=seconds * 4 + 10)
    complete, minimum, i, j, a, b, assessed, skipped, cpu = trial.stdout.split()
    edited = dict(charts)
    variables = sorted(charts)
    for k, shift in ((int(i), int(a)), (int(j), int(b))):
        if k >= 0:
            column = variables[k]
            edited[column] = (edited[column] + shift) % prime
        else:
            assert shift == 0
    edits = {v: z for v, z in edited.items() if z != charts[v]}
    assert len(edits) <= 2 and int(minimum) == count(prime, edited, actions)
    feasible_assignments = 1 + len(charts) * (prime - 1) + comb(len(charts), 2) * (prime - 1) ** 2
    if int(complete):
        assert int(assessed) + int(skipped) + 1 == feasible_assignments
    return {"complete": bool(int(complete)), "minimum": int(minimum), "edits": edits,
            "assessed": int(assessed), "invariant_skips": int(skipped), "cpu": float(cpu)}


def qualify():
    began = process_time()
    rng = Random(SEED + 2000)
    rows = []
    for p in (3, 5):
        for case in range(16):
            n = 3 + case % 3
            start = {i: rng.randrange(p) for i in range(n)}
            actions = [{i: val for i in range(n) if (val := rng.randrange(p))}
                       for _ in range(3 + 2 * case)]
            reference = min(count(p, dict(enumerate(trial)), actions)
                            for trial in product(range(p), repeat=n)
                            if sum(v != start[i] for i, v in enumerate(trial)) <= 2)
            runs = [native(p, start, actions, mode, 2) for mode in ("grouped", "histogram")]
            assert all(candidate["complete"] and candidate["minimum"] == reference for candidate in runs)
            rows.append({"prime": p, "case": case, "literal_minimum": reference, "runs": runs})
    rejects(lambda: match_minima(rows[0]["runs"][0], {"complete": True,
                                                     "minimum": rows[0]["literal_minimum"] + 1}))
    save(RESULTS / "radius_controls.json", {"controls": rows, "damaged_count_rejected": True,
                                          "controller_cpu": process_time() - began})


def match_minima(first, other):
    assert first["complete"] and other["complete"] and first["minimum"] == other["minimum"]


def test(ordinal, seconds):
    began = process_time()
    qualification = load(RESULTS / "radius_controls.json")
    assert qualification["damaged_count_rejected"]
    menu, _, mask, kept, _ = setup_case(ordinal)
    _, glyphs, actions, _, _ = projected(menu, kept, PRIME, process_time() + 15)
    shared = shared_variables(glyphs)
    core = {a: expr for a, expr in actions.items() if expr.keys() <= shared}
    action_forms = [dict(items) for items in sorted({tuple(sorted(r.items())) for r in core.values()})]
    record = min((load(RESULTS / f"{label}{ordinal}.json")["repertoire"], label)
                 for label in ("chart", "coupled"))
    label = record[1]
    candidate = load(RESULTS / f"{label}{ordinal}.json")
    params = chart_seed(menu, candidate["witness"], actions, PRIME)
    selected = {v: params[v] for v in sorted(shared)}
    actual = {delta for action, delta in candidate["witness"]["action_scalars"] if action in core}
    assert actual == {value(expr, selected, PRIME) for expr in action_forms}
    main = native(PRIME, selected, action_forms, "grouped", seconds)
    replay = native(PRIME, selected, action_forms, "histogram", seconds)
    if main["complete"] and replay["complete"]:
        match_minima(main, replay)
        status = "NEIGHBORHOOD_EXCLUDED" if main["minimum"] > CAP else "NEIGHBORHOOD_ADMITTED"
    else:
        status = "UNKNOWN"
    output = {"ordinal": ordinal, "mask": mask, "starting_chart": label,
              "cap": CAP, "status": status, "variables": len(selected), "forms": len(action_forms),
              "original_core_repertoire": len(actual), "search": main, "replay": replay,
              "controller_cpu": process_time() - began}
    save(RESULTS / f"radius{ordinal}.json", output)
    print(ordinal, status, len(actual), main["minimum"], replay["minimum"],
          main["cpu"], replay["cpu"], flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--ordinal", type=int)
    parser.add_argument("--seconds", type=int, default=20)
    args = parser.parse_args()
    if args.ordinal is None:
        qualify()
    else:
        test(args.ordinal, args.seconds)
