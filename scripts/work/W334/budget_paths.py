"""Locate sealed witness losses and gains relative to the original search scopes."""

from collections import Counter
from statistics import median

from cohort import GEN, RESULTS
from lift import reference
from packets316 import digest, dump, read, utc
from run316 import choose_candidates

COHORTS = ("prospective", "hybrid")
ARMS = ("wide_direct", "wide_coupled")


def original_scopes(witness, ranked):
    final = reference(witness)
    phases = tuple(witness["phases"][1:3])
    return [(number, slot, sorted(reference(proposal) ^ final))
            for number, (slot, pair, proposal) in enumerate(ranked)
            if pair == phases and len(reference(proposal) ^ final) <= 2]


def find_lost_scope(raw, method, witness, ranked):
    scopes = original_scopes(witness, ranked)
    if not scopes:
        raise ValueError("a verified baseline witness left every original registered scope")
    if raw.get("quick", {}).get("full"):
        raise ValueError("a successful short full lift cannot lose its baseline witness grade")
    rows = {record["slot"]: record for record in raw[method]["centers"]}
    clues = []
    for number, slot, origin in scopes:
        pair = ranked[number][1]
        census = raw["census"][number]
        possible = [flips for flips, masks in census
                    if len(flips) <= 2 and masks[1] & (1 << pair[0]) and masks[2] & (1 << pair[1])]
        if origin not in possible:
            raise ValueError("a verified baseline witness was absent from the independently checked radius")
        rank = possible.index(origin) + 1
        attempts = rows.get(slot, {}).get("attempts", {}).get("radius2_fixed", [])
        visit = next((r for r in attempts if r["flips"] == origin), None)
        clues.append({"slot": slot, "flips": origin, "rank": rank,
                      "query_status": visit["status"] if visit else None})
    if all(r["rank"] > 3 for r in clues):
        cause = "outside_first_three_fixed_memberships"
    elif not any(r["query_status"] is not None for r in clues):
        cause = "budget_before_fixed_membership"
    else:
        cause = "fixed_membership_attempt_without_counted_witness"
    return {"cause": cause, "original_scopes": clues}


def main():
    target = RESULTS / "budget_paths.json"
    if target.exists():
        raise FileExistsError(target)
    results = {}
    for cohort in COHORTS:
        report = read(RESULTS / f"{cohort}.json")
        raw_path = GEN / cohort / "outputs.json"
        if digest(raw_path) != report["outcomes"]["sha256"]:
            raise ValueError("budget diagnostic did not read the sealed outcome")
        raw = read(raw_path)
        totals = {method: Counter() for method in ARMS}
        diagnostics = []
        cpu = [r["census_cpu"] for r in raw if r["census_cpu"] > 0]
        for row in raw:
            packet = report["packets"][row["id"]]
            role = packet["role"]
            if role == "negative":
                continue
            ranked = choose_candidates(row["proposals"])
            baseline = packet["audit"]["baseline"]["grade"] == "WITNESS"
            details = {}
            for method in ARMS:
                added = packet["audit"][method]["grade"] == "WITNESS"
                if baseline and not added:
                    difference = find_lost_scope(row, method, packet["baseline"]["full"]["witness"], ranked)
                    totals[method][f"{role}/loss/{difference['cause']}"] += 1
                    details[method] = difference
                elif added and not baseline:
                    scope = original_scopes(packet[method]["full"]["witness"], ranked)
                    cause = "inside_an_original_scope" if scope else "outside_all_original_scopes"
                    totals[method][f"{role}/gain/{cause}"] += 1
                    details[method] = {"cause": cause, "original_scopes": scope}
            if details:
                diagnostics.append({"id": row["id"], "role": role, "details": details})
        results[cohort] = {"counts": totals, "transitions": diagnostics, "median_nonzero_census_cpu": median(cpu),
                           "census_cpu_total": sum(cpu), "nonzero_censuses": len(cpu),
                           "outcomes_sha256": report["outcomes"]["sha256"]}
    dump(target, {"utc": utc(), "cohorts": results})
    print({name: row["counts"] for name, row in results.items()})


if __name__ == "__main__":
    main()
