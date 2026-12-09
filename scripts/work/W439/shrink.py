"""Verify a compact P05 contradiction and its single-arrow deletions."""

import time

from common import CAP, GENERATED, OUTPUT, Q, cheap, native, read, total_cpu, write
from replay import cover, replay_product
from separate import full_projective, replay_bijection
from core import native as projective_menu
import core


def check(arrows, deadline):
    remaining = int(deadline - total_cpu())
    if remaining < 1:
        return {"status": "UNKNOWN", "reason": "aggregate CPU limit"}
    bounds = cheap(Q, arrows)
    record = {"bounds": bounds}
    if bounds["first_fail"] is None:
        [answer] = native(Q, [(CAP, arrows)], min(20, remaining))
        record["native"] = answer
        if answer["status"] == "SAT":
            replay_product(Q, answer["permutation"], arrows, answer["product"], CAP)
            return {"status": "SAT", **record}
        if answer["status"] == "UNKNOWN":
            return {"status": "UNKNOWN", **record}
    proof = cover(Q, arrows, CAP, min(deadline, total_cpu() + 20))
    assert proof["status"] != "SAT"
    if proof["status"] == "UNSAT":
        assert proof["charts"] == bounds["stages"]
    return {"status": proof["status"], "replay": proof, **record}


def main():
    begun = time.monotonic()
    cpu_begin = total_cpu()
    deadline = cpu_begin + 180
    core.WORK = GENERATED
    cohorts = read(OUTPUT / "controls.json")["cohorts"]
    controls = []
    for tag, identifier, expected in (("short", "P05", "SAT"), ("long", "P07", "UNSAT")):
        [control] = [row for row in cohorts[tag] if row["matched_row"] == identifier]
        pairs = tuple(map(tuple, control["arrows"]))
        answer = check(pairs, deadline)
        assert answer["status"] == expected
        controls.append({"cohort": tag, "matched_row": identifier, "arrows": pairs, **answer})
    [original] = [r for r in read(OUTPUT / "atlas.json")["rows"] if r["id"] == "P05"]
    arrows = tuple(map(tuple, original["arrows"]))
    checked = {}
    attempts = []

    def try_subset(current, removed):
        trial = tuple(pair for pair in current if pair != removed)
        elements = set(trial)
        if trial in checked:
            answer = checked[trial]
        else:
            answer = None
            for known, result in checked.items():
                if result["status"] == "SAT" and elements.issubset(known):
                    proof = result["native"]
                    replay_product(Q, proof["permutation"], trial, proof["product"], CAP)
                    answer = {"status": "SAT", "native": proof, "from_arrows": known}
                    break
                if result["status"] == "UNSAT" and set(known).issubset(elements):
                    answer = {"status": "UNSAT", "from_arrows": known}
                    break
            if answer is None:
                if len(checked) == 60:
                    return trial, {"status": "UNKNOWN", "reason": "target subset limit"}
                answer = check(trial, deadline)
            checked[trial] = answer
        attempts.append({"removed": removed, "arrows": trial, **answer})
        return trial, answer

    for edge in arrows:
        trial, decision = try_subset(arrows, edge)
        if decision["status"] == "UNSAT":
            arrows = trial
    final = {}
    while True:
        final.clear()
        for edge in arrows:
            trial, decision = try_subset(arrows, edge)
            final[edge[0]] = decision["status"]
            if decision["status"] == "UNSAT":
                arrows = trial
                break
        else:
            break
    proof = checked.get(arrows, {"status": original["decision"], "replay": original["replay"]})
    assert proof["status"] == "UNSAT"
    [raw] = projective_menu(Q, [arrows], rank_only=True)
    ordinary = full_projective(Q, raw, arrows)
    ordinary["is_complete"] = replay_bijection(Q, ordinary["permutation"], arrows, ordinary["product"])
    write("compact.json", {"controls": controls, "arrows": arrows, "proof": proof,
                          "ordinary": ordinary, "single_deletions": final,
                          "inclusion_minimal": all(s == "SAT" for s in final.values()),
                          "unique_subsets": len(checked), "attempts": attempts,
                          "cpu_seconds": total_cpu() - cpu_begin,
                          "seconds": time.monotonic() - begun})


if __name__ == "__main__":
    main()
