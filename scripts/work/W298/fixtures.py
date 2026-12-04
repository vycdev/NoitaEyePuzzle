"""Generate packet-only solver inputs and keep the evaluator record separate."""

from hashlib import sha256
from itertools import combinations, pairwise
import json
from pathlib import Path
from random import Random
import secrets
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[3]
GENERATED = ROOT / "generated/work_W298"
RESULTS = ROOT / "results/work/W298"
sys.path.insert(0, str(ROOT / "scripts/work/W274"))

import qualify_split
import split_reset as split

prior = split.prior
w252 = split.w252
LABELS, PHASES, ANCHOR = split.LABELS, split.PHASES, split.ANCHOR
TRIM = prior.TRIM
CHOICES = split.CHOICES
W1, E2 = 1, 2
MENU = ("baseline", "two_phase")
ARM_SECONDS = 30


def utc():
    return subprocess.check_output(["date", "-u", "+%Y-%m-%dT%H:%M:%SZ"], text=True).strip()


def init():
    for path in (GENERATED, RESULTS, GENERATED / "evaluator", GENERATED / "proofs"):
        path.mkdir(parents=True, exist_ok=True)
    tempfile.tempdir = str(GENERATED)


def dump(path, data):
    temporary = path.with_suffix(path.suffix + ".tmp")
    temporary.write_text(json.dumps(data, sort_keys=True, separators=(",", ":")) + "\n")
    temporary.replace(path)


def read(path):
    return json.loads(path.read_bytes())


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def check_bodies(bodies, lengths):
    if tuple(map(len, bodies)) != tuple(lengths):
        raise ValueError("fixture changed a panel length")
    if set().union(*map(set, bodies)) != set(LABELS):
        raise ValueError("fixture did not preserve the exact chart inventory")
    if any(left == right for body in bodies for left, right in pairwise(body)):
        raise ValueError("fixture added an adjacent duplicate")


def planted_packet(seed, phase_mode, plant_type):
    """W252's source law, using the W274 implementation of its paired panels."""
    rng = Random(seed)
    generator = prior.w049()
    inventory = list(LABELS)
    rng.shuffle(inventory)
    groups = [inventory[:28], inventory[28:56], inventory[56:]]
    anchored = next(i for i, group in enumerate(groups) if ANCHOR in group)
    groups[0], groups[anchored] = groups[anchored], groups[0]
    chart = {g: c for c, group in enumerate(groups) for g in group}
    phases = (0,) * len(CHOICES)
    if phase_mode == "independent":
        phases = (0, *(rng.randrange(3) for _ in CHOICES[1:]))
        if not any(phases):
            phases = (0, 1, *phases[2:])
    panels = [qualify_split.paired_panel(rng, generator, groups, phase, length, None)
              for phase, length in zip(phases, generator.LENGTHS, strict=True)]
    cuts, continuous, reset = map(list, zip(*panels, strict=True))
    bodies = continuous if plant_type == "continuous" else reset
    check_bodies(bodies, generator.LENGTHS)
    return bodies, {"chart": sorted(chart.items()), "phases": phases,
                    "cuts": [None] * len(phases) if plant_type == "continuous" else cuts}


def negative_word(kind, labels):
    if kind == "two_glyph":
        a, b = labels
        return [a, b, a, b, a, b] * 3
    cells = []
    for group in combinations(labels, 3):
        triple = list(group)
        if cells and triple[0] == cells[-1]:
            triple = triple[1:] + triple[:1]
        cells.extend(triple * 3)
    return cells


def paired_negative(bodies, seed, kind):
    rng = Random(seed)
    panel = bodies[0]
    count = (len(panel) - TRIM) // 3
    width = 6 if kind == "two_glyph" else 12
    first = rng.randint(count // 3, 2 * count // 3 - width // 2)
    start, end = TRIM + 3 * first, TRIM + 3 * (first + width)
    eligible = [g for g in LABELS if g not in (ANCHOR, panel[start - 1], panel[end])]
    labels = rng.sample(eligible, 2 if kind == "two_glyph" else 4)
    changed = panel[:start] + negative_word(kind, labels) + panel[end:]
    negative = [changed, *bodies[1:]]
    check_bodies(negative, map(len, bodies))
    return negative, {"kind": kind, "first": first, "width": width, "labels": labels}


def create():
    init()
    commitment_file = GENERATED / "commitment.json"
    if commitment_file.exists():
        raise FileExistsError("packet cohort is frozen")
    freeze_files = [ROOT / "notes/work/WORK_W298.md", *sorted(Path(__file__).parent.glob("*.py"))]
    sources = {str(path.relative_to(ROOT)): digest(path) for path in freeze_files}
    registered = utc()
    master = secrets.token_bytes(32)
    rng = Random(int.from_bytes(master))
    tickets, inputs = [], {}
    for index in range(24):
        phase_mode = "zero" if index % 12 < 6 else "independent"
        plant_type = "continuous" if index < 12 else "reset"
        negative_type = ("two_glyph", "four_glyph")[index % 2]
        seed, negative_seed = rng.getrandbits(128), rng.getrandbits(128)
        bodies, witness = planted_packet(seed, phase_mode, plant_type)
        negative, corruption = paired_negative(bodies, negative_seed, negative_type)
        positive_id, negative_id = (f"{rng.getrandbits(64):016x}" for _ in range(2))
        inputs[positive_id] = bodies
        inputs[negative_id] = negative
        tickets.append({"index": index, "plant_type": plant_type, "phase_mode": phase_mode,
                        "seed": seed, "negative_seed": negative_seed, "plant": positive_id,
                        "negative": negative_id, "witness": witness, "corruption": corruption})
    ids = list(inputs)
    rng.shuffle(ids)
    packet_path = GENERATED / "packets.json"
    answer_path = GENERATED / "evaluator" / "answers.json"
    dump(packet_path, [{"id": name, "bodies": inputs[name]} for name in ids])
    dump(answer_path, {"master": master.hex(), "tickets": tickets})
    dump(commitment_file, {"protocol_frozen_utc": registered, "packets_sealed_utc": utc(),
                           "packets_sha256": digest(packet_path), "answers_sha256": digest(answer_path),
                           "sources": sources, "packets": len(inputs)})
    print(f"sealed {len(inputs)} opaque packets")


if __name__ == "__main__":
    create()
