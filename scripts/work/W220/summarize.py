"""Reconcile independently verified branch coverage without promoting caps."""

from collections import Counter, defaultdict
import argparse
import hashlib
import json
import math

from augmented import audit_augmented
from batch import grouped_choices, justified_inferences
from certificates import mask_for, omission_menu, replay_core, validate_chart
from inputs import GENERATED, RESULTS, Packet, input_csv, input_json
from w220 import save


def read(name, optional=False):
    file = RESULTS / (name + ".json")
    if optional and not file.exists():
        return None
    return json.loads(file.read_text())


def batch_coverage(files, packet):
    covered = defaultdict(list)
    affirm = {}
    diagnostics = Counter()
    for name in files:
        stage = read(name)
        for group in stage["groups"]:
            start = group.get("start", 0)
            end = start + group["visited"]
            assert 0 <= start <= end <= group["eligible"] == 82 ** 3
            diagnostics["base_profiles"] += end - start
            diagnostics["replayed_shared_certificates"] += group["collision_proofs"]
            diagnostics["replayed_row_dependencies"] += group.get("dependency_proofs", 0)
            for record in group["choices"].values():
                choice = tuple(record["omitted"])
                proof_cells = record["proof_cells"]
                proof_cells += record.get("own_collision_cells", 0)
                diagnostics["choice_profile_certificates"] += proof_cells
                diagnostics["choice_profile_literal_exhaustions"] += record["literal_cells"]
                if record["status"] == "witness":
                    witness = record["witness"]
                    witness["params"] = {int(i): a for i, a in witness["params"].items()}
                    validate_chart(packet, choice, witness)
                    affirm[choice] = witness
                elif record["capped_cells"] == 0:
                    assert proof_cells + record["literal_cells"] == group["visited"]
                    covered[choice].append((start, end))
    exclusions = set()
    for choice, intervals in covered.items():
        progress = 0
        for start, end in sorted(intervals):
            if start <= progress:
                progress = max(progress, end)
            else:
                break
        if progress == 82 ** 3:
            exclusions.add(choice)
    assert not (exclusions & affirm.keys())
    return affirm, exclusions, diagnostics


def reconcile(batch_files):
    physical, csv_hash = input_csv()
    from_json, _ = input_json()
    assert from_json == physical
    packet = Packet(83, physical)
    records = read("composition")
    assert records["guaranteed_identity_through"] >= 3
    manifest = records["candidate_manifest"]
    file = GENERATED / "composition_candidates.json"
    detail = file.read_bytes()
    assert hashlib.sha256(detail).hexdigest() == manifest["sha256"]
    structural = {
        tuple(choice) for choice in json.loads(detail) if len(choice) <= 3
    }
    groups = grouped_choices()
    assert structural == {v for pair, cuts in groups.items()
                          for v in (pair, *(tuple(sorted((*pair, k))) for k in cuts))}
    comp_masks = [mask_for(core) for core in records["core_triples"]]
    affirm, excluded, diagnostics = batch_coverage(batch_files, packet)
    core_masks = []
    augmented = read("augmented", optional=True)
    primary = read("eyes", optional=True)
    if augmented:
        assert augmented["csv_hash"] == csv_hash
        for proof in augmented["proofs"]:
            audit_augmented(packet, proof, native=True)
            core_masks.append(mask_for(proof["core"]))
    if primary:
        assert primary["input_hashes"]["csv"] == csv_hash
        for proof in primary["proofs"]:
            replay_core(packet, proof, native=True)
            core_masks.append(mask_for(proof["core"]))
        for node in primary["nodes"]:
            if "witness" in node:
                witness = node["witness"]
                witness["params"] = {int(i): a for i, a in witness["params"].items()}
                omitted = tuple(node["omitted"])
                validate_chart(packet, omitted, witness)
                affirm[omitted] = witness

    def core_excluded(omitted):
        code = mask_for(omitted)
        return any(not code & mask for mask in core_masks)

    redundant = set()
    inference_replays = 0
    for pair in groups:
        if pair not in excluded and not core_excluded(pair):
            continue
        cuts = sorted({next(iter(set(choice) - set(pair))) for choice in structural
                       if len(choice) == 3 and set(pair) <= set(choice)})
        compatible_by_inference, checked = justified_inferences(packet, pair, cuts)
        inference_replays += checked
        redundant.update(tuple(sorted((*pair, j))) for j in compatible_by_inference)

    counts = [Counter() for _ in range(4)]
    unknown, witnessed, exact = [], [], []
    certified_choices = excluded | redundant
    for choice in omission_menu(len(packet.types), 3):
        code = mask_for(choice)
        possible = all(code & core for core in comp_masks)
        assert possible == (choice in structural)
        yes = any(set(known) <= set(choice) for known in affirm)
        no = not possible or core_excluded(choice) or choice in certified_choices
        assert not (yes and no)
        state = "witnessed" if yes else "excluded" if no else "unknown"
        counts[len(choice)][state] += 1
        if yes:
            witnessed.append(choice)
        elif not no:
            unknown.append(choice)
        elif possible:
            exact.append(choice)
    assert sum(map(sum, (row.values() for row in counts))) == sum(
        math.comb(len(packet.types), k) for k in range(4))
    return {
        "csv_hash": csv_hash, "counts": counts, "types": len(packet.types),
        "aligned_rows": sum(map(len, packet.physical.values())),
        "boundary_types": [packet.types[j] for j in sorted(packet.boundary)],
        "base_exact_exclusions": [choice for choice in exact if len(choice) == 2],
        "exact_beyond_structural": exact,
        "unknown": unknown, "witnessed": witnessed, "profiles": diagnostics,
        "redundant_replays": inference_replays, "batch_receipts": batch_files,
        "primary_available": primary is not None,
        "enforced_identity_through": records["guaranteed_identity_through"],
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--batch", nargs="*", default=("batch",))
    args = parser.parse_args()
    report = reconcile(args.batch)
    save("coverage", report)
    print("Independently reconciled omission menu", report["counts"], flush=True)


if __name__ == "__main__":
    main()
