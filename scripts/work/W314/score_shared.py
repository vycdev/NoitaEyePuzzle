"""Follow-up G companion. Resolve scored alternatives on ambiguous shared heads."""

import time

from check import replay, verify_census
from clock import BULK, OUT, frame, gear, gear_audit, rng_for, search, solve_ticket
from work.W314.shared_head import sample_pair


def main():
    began = gear.utc()
    cpu_start = time.process_time()
    counts = gear_audit.independent_counts(gear_audit.independent_books())
    frozen = gear.read(OUT / "freeze.json")
    assert gear.digest(gear.dumps(counts)) == frozen["counts_sha256"]
    cutoffs = frozen["cutoffs"]
    tables, auditing = search.models(counts), gear_audit.independent_scores(counts)
    books = gear_audit.independent_books()
    joined = gear.read(OUT / "shared_head.json")
    targets = [row for row in joined["rows"] if row["status"] == "complete"
               and row["shared"]["full"]["FI"] > 1]
    assert len(targets) == 12
    outcomes, solutions = {}, {}
    for case in targets:
        language, ordinal, key = case["language"], case["ordinal"], case["key"]
        delta, phases = key
        ticket = f"GS-{language}-{ordinal}-{delta:02d}"
        pair, draws = sample_pair(
            books[language], key, rng_for("shared-head", language, ordinal, delta, "pair"))
        assert sum(draws) == case["total_proposals"] and max(draws) == case["max_component_proposals"]
        packet = pair["shared"]
        truth = gear_audit.inverse([body[1:] for body in packet], dict.fromkeys(phases, delta))
        assert replay(truth, key) == packet
        solution = solve_ticket(packet, tables, cutoffs)
        solutions[ticket] = solution
        receipt = {"language": language, "truth_key": key, "status": solution["status"]}
        outcomes[ticket] = receipt
        if solution["status"] != "complete":
            continue
        verification = verify_census(packet, solution, auditing, cutoffs, truth_key=key)
        assert verification["palette_counts"] == case["shared"]["full"]
        truths = [candidate for candidate in solution["census"] if candidate["key"] == key]
        assert truths and all(candidate["text"] == truth for candidate in truths)
        per_key = {}
        for candidate in solution["census"]:
            other_delta, other_phases = candidate["key"]
            pair_key = (other_delta, tuple(other_phases))
            distance = frame.hamming(candidate["text"], truth)
            if pair_key not in per_key:
                per_key[pair_key] = {
                    "key": candidate["key"], "distance_from_truth": distance,
                    "rotation_rank": candidate["rotation_rank"], "scores": {},
                }
            per_key[pair_key]["scores"][candidate["language"]] = candidate["score"]
        offer = solution["offer"]
        receipt |= verification
        receipt["candidates"] = list(per_key.values())
        receipt["selected"] = None if offer is None else {
            "key": offer["key"], "rotation_rank": offer["rotation_rank"],
            "nomination": offer["language"], "correct": 1018 - frame.hamming(offer["text"], truth),
            "score": offer["score"],
        }
        best_alt = max(candidate["score"] for candidate in solution["census"] if candidate["key"] != key)
        receipt["truth_minus_best_alt"] = max(candidate["score"] for candidate in truths) - best_alt
        print(ticket, receipt["selected"], receipt["truth_minus_best_alt"], flush=True)
    gear.write(OUT / "shared_score.json", {
        "started": began, "finished": gear.utc(), "cpu_seconds": time.process_time() - cpu_start,
        "rows": outcomes, "solutions_sha256": gear.write(BULK / "shared_score_solved.json",
                                                       {"rows": solutions}),
    })


if __name__ == "__main__":
    main()
