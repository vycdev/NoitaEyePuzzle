"""Convert the verified root proofs into small exact inequalities on occupancy."""

from collections import Counter
import hashlib
import json
import time

from common import LENGTHS, MENU, ROOT, digest, guard, placement, read, write

from closeout import invert_csv, reject
from replay import QuartetAccess

ORIGINAL_SCALE = 1_000_000


def capacity_row(key, count):
    kind, group, *labels = key
    if kind == "disjoint":
        label, = labels
        return (label, label + count), 1
    limits = {"pair": 1, "clique": 1, "quartet_block": 3}
    return tuple(group * count + label for label in labels), limits[kind]


def small_inequality(label_count, proof, scale):
    weighted_rows = []
    terms = [0] * (2 * label_count)
    weights_on_sizes = [0, 0]
    bound = 0
    for saved, key in proof["cut"]["rows"]:
        kind, group, *_ = key
        weight = (scale * saved + ORIGINAL_SCALE // 2) // ORIGINAL_SCALE
        if not weight or kind == "box":
            continue
        weighted_rows.append([weight, key])
        if kind == "size":
            weights_on_sizes[group] -= weight * key[2]
        else:
            columns, upper = capacity_row(key, label_count)
            bound += weight * upper
            for column in columns:
                terms[column] += weight
    lower = sum(min(0, score - weights_on_sizes[column // label_count]) for column, score in enumerate(terms))
    maximum = bound - lower
    needed = sum(weight * length for weight, length in zip(weights_on_sizes, LENGTHS, strict=True))
    if maximum >= needed or min(weights_on_sizes) <= 0:
        return None
    return {"scale": scale, "size_weights": weights_on_sizes, "box_lower_after_size": lower,
            "summed_capacity_upper": bound, "weighted_occupancy_upper": maximum, "required": needed,
            "rows": weighted_rows, "row_types": dict(Counter(key[0] for _, key in weighted_rows))}


def inherited_central_proofs(times, deadline):
    source = ROOT / "results/work/W157/joint_frontier.json"
    archive = json.loads(source.read_text())
    checks = []
    for budgets in MENU[1:3]:
        row, = (record for record in archive["rows"] if record["budgets"] == list(budgets))
        proof = row["proof"]
        encoded = json.dumps(proof, separators=(",", ":")).encode()
        sha = hashlib.sha256(encoded).hexdigest()
        if row["status"] != "INFEASIBLE_PROJECTION" or sha != row["rounds"][-1]["proof_sha256"]:
            raise ValueError("Archived triple proof is missing or altered")
        audit = QuartetAccess(times, sorted(times), budgets, deadline)
        counts = Counter()
        audit.verify(proof, {}, counts)
        if audit.checked or counts["terminal_cuts"] != row["rounds"][-1]["replay"]["terminal_cuts"]:
            raise ValueError("Archived proof left the triple-only projection")
        checks.append({"ceilings": [10, *budgets], "archive_sha256": placement.sha(source),
                       "proof_sha256": sha, "replay": dict(counts)})
    guard(deadline)
    return checks


def main():
    start = time.process_time()
    closeout = read("closeout")
    if closeout["status"] != "COMPLETE":
        raise ValueError("Exact source proofs must already have been independently replayed")
    # This serial reduction uses the CPU allowance still available after all receipts.
    attribution = read("attribution")
    census = read("census")
    used = (closeout["quartet_cpu_before_replay"] + closeout["cpu_seconds"]
            + attribution["cpu_seconds"] + census["cpu_seconds"] + read("triple_retry")["cpu_seconds"])
    deadline = start + min(60, 2400 - used)
    guard(deadline)
    times, _ = invert_csv()
    _, _, references = placement.eye_inputs()
    prior_budget, witness, _ = references[0]
    audit = QuartetAccess(times, sorted(times), prior_budget, deadline)
    duplicate = [list(group) for group in witness]
    duplicate[0][0] = duplicate[0][1]
    duplicate_rejected = reject(lambda: audit.witness(duplicate))
    certificates = []
    for index, budgets in enumerate(MENU):
        primary = read(f"split_{index}")
        source = primary["integer_replay"]
        if (primary["status"] != "INFEASIBLE_PROJECTION"
                or closeout["splits"][index]["rows"] != source["rows"]
                or digest(source["proof"]) != source["sha256"]
                or "cut" not in source["proof"]):
            raise ValueError("Missing or altered root proof")
        # Replay new integer weights using only rows already inspected by closeout.
        for scale in (*range(1, 129), ORIGINAL_SCALE):
            guard(deadline)
            certificate = small_inequality(len(times), source["proof"], scale)
            if certificate is not None:
                certificates.append({"ceilings": [10, *budgets], "root_sha256": source["sha256"],
                                     **certificate})
                break
        else:
            raise ValueError("Weighted certificate did not yield an occupancy bound")
    inherited = inherited_central_proofs(times, deadline)
    write("capacity", {"utc": placement.stamp(), "certificates": certificates,
                       "inherited_central_triple_proofs": inherited,
                       "duplicate_label_rejected": duplicate_rejected,
                       "cpu_seconds": time.process_time() - start})


if __name__ == "__main__":
    main()
