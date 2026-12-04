"""Verify the stored compact proofs from a clean scratch directory without searching."""

from collections import Counter
from contextlib import ExitStack
import json
import time

from membership import Membership, Premises, build_formula
from origins import BULK, CEILINGS, LENGTHS, ROOT, LiteralOrigins, eye_frame, load_literal_library, prior
from proof_files import build_checker, file_pin, run_checker, write_cnf
from run import RESULTS, cpu, inherited_projection, load_offsets, seed_rows, write_receipt


def receipt(name):
    return json.loads((RESULTS / f"{name}.json").read_text())


def replay_compact(binary, model, keys, cnf_pin, expected, proof_path, proof_pin, deadline):
    if file_pin(proof_path) != {key: proof_pin[key] for key in ("bytes", "sha256")}:
        raise ValueError(f"Compact proof changed: {proof_path.name}")
    formula = build_formula(model, keys, CEILINGS)
    cnf = BULK / "verify_only.cnf"
    write_cnf(cnf, formula.clauses, formula.top)
    if file_pin(cnf) != cnf_pin:
        raise ValueError(f"Rebuilt Boolean premises changed: {proof_path.name}")
    audit = run_checker(binary, cnf, proof_path, timeout=min(20, prior.guard(deadline)))
    if audit["additions"] != expected:
        raise ValueError(f"Unexpected number of additions: {proof_path.name}")
    return {"proof": proof_path.name, "additions": audit["additions"],
            "base_clauses": len(formula.clauses), "proof_bytes": proof_pin["bytes"]}


def main():
    begun_cpu, begun_wall = cpu(), time.monotonic()
    deadline = time.process_time() + 210
    binary = build_checker("check_rup_verify")
    engine = load_literal_library("literal_origins_verify")
    offsets = load_offsets()
    demands, _, _ = eye_frame()
    labels = sorted(demands)
    ticks = [demands[label] for label in labels]
    indices = {label: index for index, label in enumerate(labels)}
    checked = []
    with ExitStack() as stack:
        model = Membership(ticks, LENGTHS, offsets, stack, deadline)
        orbits = [stack.enter_context(LiteralOrigins(engine, ticks, length, cap))
                  for length, cap in zip(LENGTHS, CEILINGS, strict=True)]
        base, _, _ = inherited_projection(model, prior.read("split_0"), deadline)
        all_cuts = seed_rows(orbits, indices)

        def rekey(seed):
            return ("quint", LENGTHS.index(seed["length"]), *(indices[x] for x in seed["labels"]))

        floor = receipt("floor_audit")["primary_proof"]
        checked.append(replay_compact(binary, model, base + list(all_cuts), floor["base_cnf"],
                                      floor["full_additions"], RESULTS / "closure.rup",
                                      floor["compact_proof"], deadline))
        ablation = receipt("ablation")
        for arm in ablation["arms"]:
            if arm["status"] == "CUT_REDUNDANT":
                keys = base + [rekey(seed) for seed in arm["remaining_cuts"]]
                checked.append(replay_compact(binary, model, keys, arm["cnf"], arm["proof_additions"],
                                              ROOT / arm["proof"]["path"], arm["proof"], deadline))
        minimal = [rekey(seed) for seed in ablation["retained_cuts"]]
        marginal_base = [key for key in base if key[0] not in ("disjoint", "box") and key[1] == 0]
        marginal = receipt("attribution")["arms"][0]
        checked.append(replay_compact(binary, model, marginal_base + minimal, marginal["cnf"],
                                      marginal["proof_additions"], ROOT / marginal["proof"]["path"],
                                      marginal["proof"], deadline))
        quartet_path = RESULTS / "quartet_scope.json"
        if quartet_path.is_file():
            groups = {index for cut in minimal for index in cut[2:]}
            predicates = {"marginal_triples": lambda _: False,
                          "marginal_touching": lambda quartet: not groups.isdisjoint(quartet),
                          "marginal_disjoint": groups.isdisjoint}
            for arm in receipt("quartet_scope")["arms"]:
                if arm["status"] != "EXCLUDED":
                    continue
                predicate = predicates[arm["kind"]]
                keys = [key for key in marginal_base if key[0] != "quartet_block"
                        and (key[0] != "quartet" or predicate(key[2:]))] + minimal
                checked.append(replay_compact(binary, model, keys, arm["cnf"], arm["proof_additions"],
                                              ROOT / arm["proof"]["path"], arm["proof"], deadline))
        weighted = receipt("weighted")
        weighted_path = ROOT / weighted["proof"]["path"]
        if file_pin(weighted_path) != {key: weighted["proof"][key] for key in ("bytes", "sha256")}:
            raise ValueError("Weighted certificate bytes changed")
        proof = json.loads(weighted_path.read_text())
        verifier = Premises(demands, labels, CEILINGS, orbits, all_cuts, deadline)
        counts = Counter()
        verifier.verify(proof, {}, counts)
        if dict(counts) != weighted["proof_counts"]:
            raise ValueError("Independent weighted certificate census changed")
    write_receipt("artifact_replay", {"status": "CHECKED", "boolean_proofs": checked,
                                     "weighted_counts": dict(counts), "cpu_seconds": cpu() - begun_cpu,
                                     "wall_seconds": time.monotonic() - begun_wall,
                                     "utc": prior.placement.stamp()})


if __name__ == "__main__":
    main()
