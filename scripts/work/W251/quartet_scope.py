"""Determine which classes of local quartets are needed alongside the two blocks."""

from contextlib import ExitStack
import json
import time

from local_projection import run_arm
from membership import Membership, Premises
from origins import CEILINGS, LENGTHS, LiteralOrigins, eye_frame, load_literal_library, prior
from proof_files import build_checker
from run import RESULTS, cpu, inherited_projection, load_offsets, seed_rows, write_receipt


def main():
    begun_cpu, begun_wall = cpu(), time.monotonic()
    deadline = time.process_time() + 220
    ablation = json.loads((RESULTS / "ablation.json").read_text())
    attribution = json.loads((RESULTS / "attribution.json").read_text())
    if (ablation["status"] != "INCLUSION_MINIMAL" or attribution["arms"][0]["kind"] != "marginal_35"
            or attribution["arms"][0]["status"] != "EXCLUDED"):
        raise ValueError("Quartet attribution depends on the checked local exclusion")
    binary = build_checker("check_rup_quartets")
    literal = load_literal_library("literal_origins_quartets")
    native = load_offsets()
    demands, _, _ = eye_frame()
    labels = sorted(demands)
    indices = {label: index for index, label in enumerate(labels)}
    original = prior.read("split_0")
    preferred = [(index + 1 + group * len(labels)) * (1 if label in chosen else -1)
                 for group, chosen in enumerate(original["witness"])
                 for index, label in enumerate(labels)]
    result = {"status": "COMPLETE", "arms": []}
    with ExitStack() as stack:
        ticks = [demands[label] for label in labels]
        model = Membership(ticks, LENGTHS, native, stack, deadline)
        orbits = [stack.enter_context(LiteralOrigins(literal, ticks, length, cap))
                  for length, cap in zip(LENGTHS, CEILINGS, strict=True)]
        base, _, _ = inherited_projection(model, original, deadline)
        all_cuts = seed_rows(orbits, indices)
        cuts = [("quint", 0, *(indices[x] for x in cut["labels"])) for cut in ablation["retained_cuts"]]
        blocks = {index for cut in cuts for index in cut[2:]}
        if len(blocks) != 13 or any(cut not in all_cuts for cut in cuts):
            raise ValueError("Unexpected local basis for quartet attribution")
        verifier = Premises(demands, labels, CEILINGS, orbits, all_cuts, deadline)
        marginal = [key for key in base if key[0] not in ("disjoint", "box", "quartet_block") and key[1] == 0]
        predicates = [
            ("marginal_triples", lambda _: False),
            ("marginal_touching", lambda quartet: not blocks.isdisjoint(quartet)),
            ("marginal_disjoint", blocks.isdisjoint),
        ]
        for kind, predicate in predicates:
            started = cpu()
            deadline_arm = min(deadline, time.process_time() + 67)
            verifier.deadline = deadline_arm
            keys = [key for key in marginal if key[0] != "quartet" or predicate(key[2:])] + cuts
            try:
                arm = run_arm(kind, keys, model, labels, orbits, verifier, binary, preferred,
                              deadline_arm, predicate)
            except TimeoutError as error:
                arm = {"status": "UNKNOWN", "reason": str(error)}
                result["status"] = "BOUNDED"
            arm.update(kind=kind, cpu_seconds=cpu() - started,
                       strict_quartet_rows=sum(key[0] == "quartet" for key in keys))
            result["arms"].append(arm)
    result.update(cpu_seconds=cpu() - begun_cpu, wall_seconds=time.monotonic() - begun_wall,
                  utc=prior.placement.stamp())
    write_receipt("quartet_scope", result)


if __name__ == "__main__":
    main()
