"""Extend width-40 tandem subset certificates with W066's two relaxation routes."""

import argparse
import json
import random
import subprocess
import sys
import time
from collections import Counter

import independent
from copies import ORIGINS, qualify_origins
from no_doubles import supports
from palette import TARGET, anchors, replay_supports
from screen import RESULTS, ROOT, WIDTH, dump, pin, read_inputs, read_protocol, utc

SEED = 20273203224
PEER = ROOT / "scripts/work/W066"
WORKER = '''
import json
import random
import sys
sys.path.insert(0, sys.argv[1])
import extend_support as prior
packet = json.load(sys.stdin)
prior.TINY_CASES = 256
small = prior.tiny_controls(random.Random(packet["seed"]))
width, target = packet["width"], packet["target"]
for plant in packet["plants"]:
    support = {int(glyph): set(values) for glyph, values in plant["sets"].items()}
    selected = plant["anchors"]
    _, remaining = prior.split_supports(support, selected)
    locations = {glyph: slot for slot, glyph in enumerate(plant["chart"])}
    for first in (selected[0], selected[-1]):
        slots = {(locations[glyph] - locations[first]) % width for glyph in selected}
        aggregate = {(residue + locations[glyph] - locations[first]) % width
                     for glyph in selected for residue in support[glyph]}
        assert len(aggregate) <= target
        coverage = sum(1 << value for value in aggregate)
        union = prior.extension_union(coverage, sum(1 << slot for slot in slots),
                    [prior.rotation_masks(values, width) for values in remaining], target)
        complement = prior.extension_absence(((1 << width) - 1) ^ coverage, slots,
                    [prior.absence_masks(values, width) for values in remaining], width - target)
        assert union == complement == "compatible"
results = []
for job in packet["jobs"]:
    sets = {int(glyph): set(values) for glyph, values in job["sets"].items()}
    anchor_sets, remaining = prior.split_supports(sets, job["labels"])
    union = prior.scan_union(anchor_sets, remaining, width, target)
    sets = {int(glyph): set(values) for glyph, values in job["reference"].items()}
    anchor_sets, remaining = prior.split_supports(sets, job["labels"])
    absence = prior.scan_absence(anchor_sets, remaining, width, target)
    verdicts = {union["status"], absence["status"]}
    assert len(verdicts) == 1 or "capped" in verdicts
    if verdicts == {"rejected"}:
        assert union["anchor_leaves"] == absence["anchor_leaves"]
    results.append({"origin": job["origin"], "status": "capped" if "capped" in verdicts else verdicts.pop(),
                    "union": union, "absence": absence})
print(json.dumps({"tiny_oracle": small, "supplied_chart_controls": len(packet["plants"]), "origins": results}))
'''


def serial_support(mapping):
    return {glyph: sorted(values) for glyph, values in mapping.items()}


def plants():
    rng = random.Random(SEED)
    lengths = (98, 102, 117, 101, 136, 123, 118, 119, 113)
    result = []
    for sign, h, k in rng.sample(ORIGINS, 8):
        phase = [independent.displacement(t, 1, sign, h, k) for t in range(max(lengths))]
        chart = rng.sample(range(WIDTH), WIDTH)
        allowed = rng.sample(range(WIDTH), TARGET)
        plaintext = [allowed[t % TARGET] for t in range(max(lengths))]
        raw = [[124] + [chart[(p + offset) % WIDTH] for p, offset in zip(plaintext, phase)][:length]
               for length in lengths]
        found = supports(raw, phase, 0)
        result.append({"sets": serial_support(found), "anchors": anchors(found), "chart": chart})
    return result


def run():
    timer = time.perf_counter()
    started = utc()
    protocol = read_protocol(b"### Follow-up 12 ")
    earlier = json.loads((RESULTS / "palette.json").read_bytes())
    cases = [row for row in earlier["origins"] if row["outcome"] == "subset_compatible"]
    assert len(cases) == 12
    _, raw, panels, inputs = read_inputs()
    assert inputs == earlier["inputs"]
    phases = qualify_origins(max(map(len, raw)) - 1)
    jobs = []
    for case in cases:
        origin = tuple(case["origin"])
        mapping = supports(raw, phases[origin], 0)
        sign, h, k = origin
        direct = [independent.displacement(t, 1, sign, h, k) for t in range(len(phases[origin]))]
        reference = replay_supports(panels, direct)
        assert mapping == reference and anchors(reference) == case["labels"]
        jobs.append({"origin": origin, "labels": case["labels"], "sets": serial_support(mapping),
                     "reference": serial_support(reference)})
    packet = {"seed": SEED, "width": WIDTH, "target": TARGET, "plants": plants(), "jobs": jobs}
    peer_pins = {name: pin((PEER / name).read_bytes()) for name in ("extend_support.py", "unknown_chart.py")}
    try:
        process = subprocess.run([sys.executable, "-B", "-c", WORKER, str(PEER)],
                                 input=json.dumps(packet), capture_output=True, text=True, timeout=360)
    except subprocess.TimeoutExpired:
        outcome = {"status": "UNKNOWN: worker timeout", "origins": []}
    else:
        if process.returncode:
            raise RuntimeError(process.stderr)
        outcome = {"status": "complete", **json.loads(process.stdout)}
    statuses = Counter(row["status"] for row in outcome["origins"])
    print(dump(RESULTS / "palette_extend.json", {"started": started, "ended": utc(),
               "seconds": time.perf_counter() - timer, "protocol": pin(protocol), "inputs": inputs,
               "reused_sources": peer_pins, "outcomes": dict(statuses), **outcome}))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("run",))
    parser.parse_args()
    run()
