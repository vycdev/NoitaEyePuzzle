"""Run the frozen W441 screen, verify every packet and save compact receipts."""

import argparse
import hashlib
import json
import random
import subprocess
import sys
from collections import Counter
from pathlib import Path
from statistics import median
from time import perf_counter, process_time

import plants
import replay
import screen

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
SCRIPTS = ROOT / "scripts"
RESULTS = ROOT / "results/work/W441"
REPORT = ROOT / "notes/work/WORK_W441.md"
ATLAS = ROOT / "results/eye_passage_context_atlas_20261029/ATLAS.json"
ATLAS_TABLE = ROOT / "notes/EYE_PASSAGE_CONTEXT_ATLAS_20261029.md"
MESSAGES = ROOT / "data/derived/messages.json"
CSV = ROOT / "data/derived/trigrams.csv"
PREFIX = 24
REPLICATES = 399
EMPTY_MASK = (frozenset(),) * len(screen.PANELS)
PEERS = (SCRIPTS / "corpus.py", SCRIPTS / "lag4_isomorph_precision.py",
         SCRIPTS / "class_xgak.py", SCRIPTS / "work/W227/screen.py", SCRIPTS / "tier1_morse.py")

sys.path.insert(0, str(SCRIPTS))
from corpus import NAMES, load, triangles
from lag4_isomorph_precision import EulerSampler
from work.W227.screen import restricted_shuffle


def now():
    return subprocess.check_output(["date", "-u", "+%Y-%m-%dT%H:%M:%SZ"], text=True).strip()


def digest(payload):
    return hashlib.sha256(payload).hexdigest()


def packet_digest(body):
    return digest(b"\xff".join(body))


def canonical_json(value):
    return json.dumps(value, separators=(",", ":"), sort_keys=True).encode("ascii")


def save(name, value):
    RESULTS.mkdir(parents=True, exist_ok=True)
    path = RESULTS / name
    raw = canonical_json(value) + b"\n"
    assert len(raw) < 1024**2
    with path.open("xb") as out:
        out.write(raw)
    return path


def commitments():
    protocol = REPORT.read_bytes().split(b"## Test as fixed before running\n", 1)[1]
    protocol = protocol.split(b"\n### Follow-up", 1)[0].split(b"## What was run\n", 1)[0].rstrip()
    modules = [HERE / name for name in ("run.py", "screen.py", "replay.py", "plants.py")]
    return {"protocol_sha256": digest(protocol),
            "sources_sha256": {str(path.relative_to(ROOT)): digest(path.read_bytes()) for path in [*modules, *PEERS]}}


def tick():
    return {"utc": now(), "wall": perf_counter(), "cpu": process_time()}


def elapsed(initial):
    return {"start_utc": initial["utc"], "end_utc": now(),
            "wall_seconds": perf_counter() - initial["wall"], "cpu_seconds": process_time() - initial["cpu"]}


def leg_tuple(leg):
    return leg.reference, leg.start, leg.panel, leg.target


def check_packet(body, mask, **kwargs):
    got = screen.scan(body, mask, **kwargs)
    summaries, selections, exact, trained, permitted = replay.audit_menu(body, mask, **kwargs)
    assert [got["unmasked"], got["masked"]] == summaries
    assert [got["selected"], got["masked_selected"]] == selections
    assert [set(map(leg_tuple, got[name])) for name in ("exact", "masked_exact")] == exact
    assert set(map(leg_tuple, got["trained"])) == trained
    got["atlas_clear_menu_legs"] = permitted
    for row in exact[0]:
        replay.chart_witness(body, row, minimum=kwargs.get("minimum", screen.MIN_FORECASTS))
    return got


def read_atlas(body):
    rows = json.loads(ATLAS.read_text(encoding="utf-8"))["rows"]
    assert [row["id"] for row in rows] == [f"P{i:02}" for i in range(1, 19)]
    masks = [set() for _ in body]
    records = []
    for row in rows:
        endpoints = tuple(map(tuple, row["coordinates"]))
        rec = row["id"], tuple(row["bodies"]), endpoints
        records.append(rec)
        blocks = []
        for name, (lo, hi) in zip(rec[1], rec[2]):
            p = screen.PANELS.index(name)
            assert 0 <= lo < hi <= len(body[p]) and hi - lo == row["length"]
            masks[p].update(range(lo, hi))
            blocks.append(body[p][lo:hi])
        assert replay.bits_by_label(blocks[0]) == replay.bits_by_label(blocks[1])
    assert records == replay.atlas_markdown(ATLAS_TABLE)
    return tuple(map(frozenset, masks)), records


def read_eyes():
    payload = load()
    primary = tuple(bytes(payload[name]["values"][1:]) for name in NAMES)
    body, physical = replay.verify_inputs(payload, CSV)
    assert primary == body and tuple(map(len, body)) == screen.LENGTHS
    assert set(b"".join(body)) == set(range(83)) and all(plants.no_double(row) for row in body)
    for name in NAMES:
        assert triangles(payload[name]["rows"]) == payload[name]["trigrams"]
    return body, physical


def tail(observed, controls):
    numerator = 1 + sum(value >= observed for value in controls)
    denominator = len(controls) + 1
    return {"at_least_observed": numerator - 1, "numerator": numerator, "denominator": denominator,
            "p": numerator / denominator}


def stats(res):
    return {key: res[key] for key in ("unmasked", "masked", "atlas_clear_menu_legs")}


def witnesses(body, result, physical=None):
    rows = []
    for leg in sorted(result["exact"]):
        reference, start, panel, target = leg_tuple(leg)
        row = {"reference": screen.PANELS[reference], "start": start, "panel": screen.PANELS[panel],
               "target": target, "displacement": target - start, "atlas_clear": leg in result["masked_exact"],
               **replay.chart_witness(body, leg_tuple(leg))}
        if physical is not None:
            row["physical_start_pupils"] = [physical[reference][start][2], physical[panel][target][2]]
        rows.append(row)
    return rows


def tiny():
    # Six labeled edge orders, of which four are full trails. Both visible
    # trails have exactly two labeled orders because of parallel 0->1 edges.
    from itertools import permutations, product

    template = (0, 1, 0, 2, 0, 1)
    outgoing = {0: ((1, 0), (2, 2), (1, 4)), 1: ((0, 1),), 2: ((0, 3),)}
    good = Counter()
    for orders in product(*(permutations(outgoing[p]) for p in range(3))):
        stacks = [list(order) for order in orders]
        got = [template[0]]
        while stacks[got[-1]]:
            got.append(stacks[got[-1]].pop()[0])
        if not any(stacks):
            good[tuple(got)] += 1
    assert sorted(good.values()) == [2, 2]
    rng = random.Random("W441|tiny|euler")
    sampler = EulerSampler(template)
    samples = Counter(tuple(sampler.draw(rng)) for _ in range(256))
    assert samples.keys() == good.keys()
    return {"visible_trails_and_labelled_multiplicity": [[list(k), n] for k, n in good.items()],
            "draws_by_visible_trail": [[list(k), n] for k, n in samples.items()]}


def qualify():
    start = tick()
    frozen = commitments()
    tests = tiny()
    cases = []
    for case in range(24):
        fixture = plants.generate(case)
        bodies, planted, coordinates = plants.replay_plant(fixture)
        results = {arm: check_packet(body, EMPTY_MASK) for arm, body in bodies.items()}
        hit = results["parallel"]
        crossed = results["crossed"]
        anchor = (fixture["anchor"], fixture["base"])
        assert planted <= crossed["trained"] and planted <= hit["trained"]
        if_crossed = bool(crossed["selected"])
        correct = anchor in hit["selected"] and planted <= hit["exact"]
        cases.append({"case": case, "layout_sha256": digest(canonical_json(fixture)), "anchor": anchor,
                      "starts": [record["start"] for record in fixture["panels"]], "sharing": fixture["sharing"],
                      "physical_start_pupils": coordinates, "planted_legs": len(planted),
                      "retained_true_legs": len(planted.intersection(hit["exact"])),
                      "crossed_true_start_legs": len(planted.intersection(crossed["exact"])),
                      "positive_call": correct, "crossed_call": if_crossed,
                      "arms": {arm: {"body_sha256": packet_digest(bodies[arm]), **stats(res)}
                               for arm, res in results.items()}})
    positives = sum(row["positive_call"] for row in cases)
    crossed = sum(row["crossed_call"] for row in cases)
    result = {"commitments": frozen, "runtime": elapsed(start), "cases": cases, "tiny_euler": tests,
              "positive_calls": positives, "crossed_calls": crossed,
              "qualified": positives >= 18 and crossed <= 2}
    save("qualification.json", result)
    print({"positive_calls": positives, "crossed_calls": crossed, "qualified": result["qualified"],
           "runtime": result["runtime"]}, flush=True)


def null_packet(body, arm, case, euler):
    rng = random.Random(f"W441|{arm}|{case}")
    packet, attempts = [], []
    for original, sampler in zip(body, euler):
        if arm == "histogram":
            permuted, tries = restricted_shuffle(original, rng)
            attempts.append(tries)
        else:
            permuted = original[:PREFIX - 1] + bytes(sampler.draw(rng))
            assert permuted[-1] == original[-1]
            assert sorted(zip(permuted, permuted[1:])) == sorted(zip(original, original[1:]))
        assert permuted[:PREFIX] == original[:PREFIX] and len(permuted) == len(original)
        assert sorted(permuted) == sorted(original) and plants.no_double(permuted)
        packet.append(permuted)
    return tuple(packet), attempts


def summarize_null(draws, observed):
    result = {}
    for view in ("unmasked", "masked"):
        scores = [draw[view]["score"] for draw in draws]
        result[view] = {"histogram": sorted(Counter(scores).items()), **tail(observed[view]["score"], scores)}
    changes = [draw["changed_cells"] for draw in draws]
    result["changed_cells"] = [min(changes), median(changes), max(changes)]
    result["unique_packets"] = len({draw["sha256"] for draw in draws})
    return result


def eye():
    start = tick()
    qual = json.loads((RESULTS / "qualification.json").read_bytes())
    assert qual["qualified"] and qual["commitments"] == commitments()
    body, physical = read_eyes()
    mask, atlas = read_atlas(body)
    obs = check_packet(body, mask)
    summaries, receipts = {}, {}
    euler = [EulerSampler(row[PREFIX - 1:]) for row in body]
    for arm in ("histogram", "euler"):
        arm_start = tick()
        draws = []
        for case in range(REPLICATES):
            draw, attempts = null_packet(body, arm, case, euler)
            res = check_packet(draw, mask)
            draws.append({"sha256": packet_digest(draw), "changed_cells": sum(a != b for row, other in zip(draw, body)
                                                                           for a, b in zip(row, other)),
                          "histogram_proposals": attempts, **stats(res)})
        summaries[arm] = {"runtime": elapsed(arm_start), **summarize_null(draws, obs)}
        receipts[arm] = draws
        print(arm, summaries[arm], flush=True)
    signals = {view: bool(obs[view]["score"]) and all(arm[view]["p"] <= .05 for arm in summaries.values())
               for view in ("unmasked", "masked")}
    result = {"commitments": qual["commitments"], "runtime": elapsed(start),
              "qualification_receipt_sha256": digest((RESULTS / "qualification.json").read_bytes()),
              "inputs_sha256": {str(path.relative_to(ROOT)): digest(path.read_bytes())
                                for path in (MESSAGES, CSV, ATLAS, ATLAS_TABLE)},
              "body_sha256": packet_digest(body), "raw_physical_trigrams_replayed": sum(screen.LENGTHS) + 9,
              "atlas_records": atlas, "atlas_cells": list(map(len, mask)),
              "eye": stats(obs), "eye_exact_legs": witnesses(body, obs, physical),
              "null_summary": summaries, "lead": signals}
    save("primary.json", result)
    save("null_draws.json", receipts)
    print({"eye": result["eye"], "lead": signals, "runtime": result["runtime"]}, flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("qualify", "eye"))
    stage = parser.parse_args().stage
    {"qualify": qualify, "eye": eye}[stage]()
