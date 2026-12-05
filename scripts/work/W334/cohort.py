"""Draw W316-law matched packets and keep answer material outside the solver interface."""

from pathlib import Path
from random import Random
import sys

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "scripts/work/W316"))

from mod3_316 import certificate, layout, stencil
from packets316 import CHOICES, LABELS, NOTE as PRIOR_NOTE, PROPOSALS, TRIM, nominal, phase_sites, prior, swaps_for, valid

GEN = ROOT / "generated/work_W334"
RESULTS = ROOT / "results/work/W334"
NOTE = ROOT / "notes/work/WORK_W334.md"
INPUTS = GEN / "packets.json"
ANSWERS = GEN / "evaluator/answers.json"
COMMIT = GEN / "commitment.json"
TICKETS = 24


def lead_with_66(bodies):
    for body in bodies:
        first = body[0]
        if body[1] == 66:
            body[1] = first if first != body[2] else next(g for g in LABELS if g not in (66, body[2]))
        body[0] = 66
    return bodies


def valid_packet(bodies):
    return valid(bodies) and all(body[0] == 66 for body in bodies)


def generate(seed):
    rng = Random(int(seed, 16))
    packets, truth = [], []
    for index in range(TICKETS):
        phase_mode = "zero" if index % 12 < 6 else "independent"
        plant_type = "continuous" if index < 12 else "reset"
        source_seed = rng.getrandbits(128)
        matching_seed = rng.getrandbits(128)
        slot_seeds = [rng.getrandbits(64) for _ in range(9)]
        ids = {role: f"{rng.getrandbits(64):016x}" for role in ("positive", "negative")}
        known = {"index": index, "ids": ids, "source_seed": source_seed, "matching_seed": matching_seed,
                 "type": plant_type, "phase_mode": phase_mode, "slot_seeds": slot_seeds}
        truth.append(known)
        source, witness = nominal(source_seed, phase_mode, plant_type)
        lead_with_66(source)
        if not valid_packet(source):
            known["missing"] = "leading-66 framing"
            continue
        matched = Random(matching_seed)
        conditioned = None
        chart = dict(witness["chart"])
        for drawn in range(1, PROPOSALS + 1):
            replacement, labels = layout(source[0], chart, matched)
            if replacement is not None and valid_packet([replacement, *source[1:]]):
                conditioned = [replacement, *source[1:]]
                break
        known["conditioning_draws"] = drawn
        if conditioned is None:
            known["missing"] = "conditioning"
            continue
        word = stencil(labels)
        for attempt in range(1, PROPOSALS + 1):
            first = matched.randrange(len(phase_sites(replacement)[0]) - 16 + 1)
            exchanged, swaps = swaps_for(replacement, first, word, matched)
            negative = [exchanged, *source[1:]]
            if valid_packet(negative):
                tape = dict(prior.make_tapes(negative, CHOICES)[0])[0]
                intervals = certificate(tape[first:first + 16])
                known.update(swaps=swaps, first=first, intervals=intervals, labels=labels, witness=witness)
                packets.extend({"id": ids[role], "bodies": bodies, "slot_seeds": slot_seeds}
                               for role, bodies in (("positive", conditioned), ("negative", negative)))
                break
        else:
            known["missing"] = "exchange"
        known["negative_draws"] = attempt
    rng.shuffle(packets)
    if len({identifier for row in truth for identifier in row["ids"].values()}) != 2 * TICKETS:
        raise ValueError("a ticket repeated an opaque identifier")
    return packets, {"seed": seed, "sets": truth}
