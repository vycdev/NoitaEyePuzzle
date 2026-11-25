"""Build the 1773 private draw and export only the puzzle inputs."""
from collections import Counter
import secrets
from unittest.mock import patch

import cs1767_packets as allocation
from ft1578_runtime import ROOT, environment, free_disk, read, write
from nj1606_common import LENGTHS, check_packet, replay
from sc1773_gate import OUT, WORK, check_clock, checkpoint, packet_pair
from s83_1739_panel import MATCH, ORDER, PLANTS
from s83_1749_inputs import locked_write
from sd1716_packets import READERS, plant
from se1731_panel import checked, confirm_pushed
from sh1723_run import lock_check

PROTOCOL = OUT / "FREEZE.json"
INTAKE = OUT / "SEALED_INPUTS.json"
EVALUATOR = WORK / "evaluator"
SUPPLIED = 720
CUTS = allocation.allocations(LENGTHS)["720"]
QUALIFICATION = dict(correct_min=1007, total=1027, plants_required=3, plants_total=4,
                     legal_messages=9, shuffles_without_key=2)


def draw():
    environment(WORK / "tmp")
    check_clock()
    free_disk()
    rule = read(PROTOCOL)
    commit = confirm_pushed(PROTOCOL)
    assert rule["qualification"] == QUALIFICATION and rule["cuts"] == CUTS
    assert not INTAKE.exists()
    EVALUATOR.mkdir(mode=0o700)
    seeds = {tag: dict(text=secrets.randbits(63), key=secrets.randbits(64)) for tag in PLANTS}
    seeds.update({tag: dict(shuffle=secrets.randbits(64)) for tag in MATCH})
    seed_spec = locked_write(EVALUATOR / "draw-seeds.json", seeds)
    inputs, answers, shuffles = {}, {}, {}
    for tag in PLANTS:
        check_clock()
        packet, answer = plant(tag, checked(rule["books"][tag]["source"]), seeds[tag]["text"], seeds[tag]["key"])
        check_packet(packet, 83)
        assert packet["sites"] == READERS and packet["names"] == [] and packet["moves"] == [[0, list(range(83))]]
        packet = allocation.allocate(packet, answer["plaintext"], CUTS["C"])
        replay(packet, answer, "L1249")
        inferred = allocation.prefix_lengths(packet)
        spec = packet_pair(tag, packet, "solver")
        spec.update(effective_cuts=inferred, supplied=SUPPLIED, inferred=sum(inferred) - SUPPLIED)
        inputs[tag] = spec
        answers[tag] = locked_write(EVALUATOR / f"{tag}.answer.json", answer)
        del answer
        for control, parent in MATCH.items():
            if parent != tag:
                continue
            with patch.object(allocation, "SHUFFLE_SEED", seeds[control]["shuffle"]):
                null, receipt = allocation.matched_shuffle(packet)
            assert all(Counter(a) == Counter(b) for a, b in zip(packet["ciphertext"], null["ciphertext"], strict=True))
            spec = packet_pair(control, null, "solver")
            assert spec["proposal_signature"] == inputs[tag]["proposal_signature"]
            assert spec["packet"]["sha256"] != inputs[tag]["packet"]["sha256"]
            inputs[control] = spec | dict(effective_cuts=inferred, supplied=SUPPLIED, inferred=sum(inferred) - SUPPLIED)
            receipt.pop("seed")
            shuffles[control] = dict(parent=tag, **receipt)
    lock_check(answers | {"seeds": seed_spec})
    assert set(inputs) == set(ORDER)
    checkpoint(INTAKE.stem, status="SEALED_BEFORE_SEARCH", freeze_commit=commit,
               inputs=inputs, answer_commitments=answers, private_seed_commitment=seed_spec,
               shuffle_construction=shuffles, solver_runs=0, evaluator_answer_reopens=0)


if __name__ == "__main__":
    draw()
