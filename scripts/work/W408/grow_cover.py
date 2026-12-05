"""Check compelled-support exact cover against exhaustive and frozen controls."""

from itertools import permutations
import json
from random import Random
import subprocess
import time

from core import RESULTS, WORK, complete, native, replay_rank
from joint import actual_complete_affine_rank, affine_actions
from plants import Q, SEED
from run import restrictions, write


def run_menu(q, batch):
    lines = [f"{q} {len(batch)}"]
    for cap, pairs in batch:
        lines.append(" ".join(map(str, [cap, len(pairs)] + [v for edge in pairs for v in edge])))
    out = subprocess.run([WORK / "grow_cover"], input="\n".join(lines) + "\n", check=True,
                         text=True, capture_output=True)
    results = []
    for (cap, pairs), line in zip(batch, out.stdout.splitlines()):
        status, *raw = line.split()
        nodes, eligible, *rest = map(int, raw)
        record = {"status": status, "nodes": nodes, "eligible_charts": eligible}
        if rest:
            a, b, rank, *p = rest
            assert rank <= cap and complete(q, p) and all(p[x] == y for x, y in pairs)
            record.update(affine=[a, b], rank_upper=rank, permutation=p)
        results.append(record)
    assert len(results) == len(batch)
    return results


def small(q):
    rng = Random(SEED)
    perms = list(permutations(range(q)))
    cases = set()
    for d in range(q + 1):
        for _ in range(12):
            p = rng.choice(perms)
            cases.add(tuple((x, p[x]) for x in sorted(rng.sample(range(q), d))))
    affines = tuple(affine_actions(q))
    exact = {}
    for p in perms:
        if complete(q, p):
            r = actual_complete_affine_rank(q, p, affines)
            for part in restrictions(p):
                if part in cases:
                    exact[part] = min(r, exact.get(part, 2 * q))
    batch = [(cap, p) for p in sorted(cases) for cap in range(3 * q // 2 + 1)]
    results = run_menu(q, batch)
    for (cap, part), result in zip(batch, results):
        assert result["status"] == ("SAT" if exact.get(part, 2 * q) <= cap else "UNSAT")
    return {"q": q, "checks": len(batch), "sat": sum(r["status"] == "SAT" for r in results)}


def proof_replay(rows):
    sats = [r for r in rows if r["status"] == "SAT"]
    maps = [tuple(enumerate(r["permutation"])) for r in sats]
    for row, pairs, score in zip(sats, maps, native(Q, maps, rank_only=True)):
        rank = score["projective"]["rank"]
        assert rank["value"] <= row["rank_upper"]
        row["finite_word"] = replay_rank(Q, pairs, rank)["finite_word"]


def main():
    started = time.monotonic()
    controls_small = [small(q) for q in (5, 7)]
    exposure = json.loads((RESULTS / "exposure.json").read_text())
    frontier = json.loads((RESULTS / "frontier.json").read_text())
    boundary = json.loads((RESULTS / "complete_boundary.json").read_text())
    ordered = {k: v["arrows"] for k, v in exposure["witnesses"].items()}
    controls83 = []
    cases = [(40, ordered[row["order"]][:row["exposure"]]) for row in boundary["targets"]]
    for old, new in zip(boundary["targets"], run_menu(Q, cases)):
        assert old["status"] == new["status"]
        controls83.append({"order": old["order"], "exposure": old["exposure"], **new})
    all_checks = []
    for order, rows in frontier["fixed_orders"].items():
        previous_sat = 4
        for row in rows:
            length = row["length"]
            if not 6 <= length <= 12:
                continue
            lo = max(previous_sat, row["last_proved_sat_exposure"])
            hi = row["first_proved_unsat_exposure"]
            assert lo < hi
            checks = []
            for d in range(hi - 1, max(lo, hi - 3), -1):
                [outcome] = run_menu(Q, [(2 * length, ordered[order][:d])])
                checks.append({"exposure": d, **outcome})
                if outcome["status"] == "SAT":
                    lo = d
                    break
                if outcome["status"] == "UNSAT":
                    hi = min(hi, d)
            previous_sat = lo
            all_checks.append({"order": order, "length": length, "sat_through": lo, "unsat_from": hi,
                               "exact_boundary": hi if hi == lo + 1 else None, "checks": checks})
    proof_replay(controls83 + [r for row in all_checks for r in row["checks"]])
    write("grow_cover.json", {"controls_small": controls_small, "controls83": controls83,
                              "frontier": all_checks, "nodes_per_cell_cap": 1_000_000,
                              "seconds": time.monotonic() - started})


if __name__ == "__main__":
    main()
