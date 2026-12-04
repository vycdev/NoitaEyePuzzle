"""Seek a separate exact weighted proof, with arithmetic leaves and no SAT auxiliaries."""

from collections import Counter
from contextlib import ExitStack
import json
import time

from membership import Membership, Premises
from origins import BULK, CEILINGS, LENGTHS, LiteralOrigins, eye_frame, load_literal_library, prior
from proof_files import file_pin
from run import RESULTS, cpu, inherited_projection, load_offsets, seed_rows, write_receipt
from branch_projection import BranchProjection

SCALES = (*(1 << exponent for exponent in range(20)), 1_000_000)


def smaller_leaves(node, verifier, fixes, used_scales):
    if "cut" not in node:
        column = node["column"]
        return {"column": column, "children": [
            smaller_leaves(child, verifier, {**fixes, column: bit}, used_scales)
            for bit, child in enumerate(node["children"])]}
    weighted_rows = node["cut"]["rows"]
    premises = [verifier.row(row, fixes) for _, row in weighted_rows]
    for scale in SCALES:
        weights = [weight * scale // 1_000_000 for weight, _ in weighted_rows]
        terms = Counter()
        rhs = 0
        for weight, (columns, bound) in zip(weights, premises, strict=True):
            rhs += weight * bound
            for column, coefficient in columns.items():
                terms[column] += weight * coefficient
        lhs = sum(min(0, score) for score in terms.values())
        if lhs > rhs:
            used_scales[scale] += 1
            return {"cut": {"rows": [[weight, key] for weight, (_, key) in
                                     zip(weights, weighted_rows, strict=True) if weight],
                            "box_lower": lhs, "integer_upper": rhs}}
    raise ValueError("No exact scaling preserved an already replayed weighted leaf")


def main():
    begun_cpu, begun_wall = cpu(), time.monotonic()
    deadline = time.process_time() + 430
    result = {"status": "UNKNOWN"}
    native = load_offsets()
    literal = load_literal_library("literal_origins_weighted")
    demands, _, _ = eye_frame()
    labels = sorted(demands)
    ticks = [demands[label] for label in labels]
    with ExitStack() as stack:
        model = Membership(ticks, LENGTHS, native, stack, deadline)
        orbits = [stack.enter_context(LiteralOrigins(literal, ticks, length, cap))
                  for length, cap in zip(LENGTHS, CEILINGS, strict=True)]
        inherited_projection(model, prior.read("split_0"), deadline)
        cuts = seed_rows(orbits, {label: index for index, label in enumerate(labels)})
        model.extra.update(cuts)
        replay = Premises(demands, labels, CEILINGS, orbits, cuts, deadline)
        engine = BranchProjection(model, CEILINGS, deadline - 25)
        try:
            witness, proof = engine.solve_node({})
            if witness is not None or not proof:
                raise ValueError("Weighted route found a counterexample to the Boolean proof")
            original = Counter()
            replay.verify(proof, {}, original)
            scales = Counter()
            compact = smaller_leaves(proof, replay, {}, scales)
            checked = Counter()
            replay.verify(compact, {}, checked)
            encoded = json.dumps(compact, separators=(",", ":")) + "\n"
            target = (RESULTS if len(encoded.encode()) < 1_048_576 else BULK) / "weighted_proof.json"
            target.write_text(encoded)
            result.update(status="CHECKED", original_counts=dict(original), proof_counts=dict(checked),
                          scales=dict(scales), proof={"path": str(target.relative_to(prior.ROOT)),
                                                      **file_pin(target)})
        except TimeoutError as error:
            result["reason"] = str(error)
        result["search"] = dict(engine.stats)
    result.update(cpu_seconds=cpu() - begun_cpu, wall_seconds=time.monotonic() - begun_wall,
                  utc=prior.placement.stamp())
    write_receipt("weighted", result)


if __name__ == "__main__":
    main()
