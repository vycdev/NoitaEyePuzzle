"""Fresh natural/conditioned positives and histogram-matched mod-3 negatives."""

import argparse
from collections import Counter, defaultdict
from itertools import product
import json
from pathlib import Path
from random import Random
import secrets
import subprocess
import sys
import tempfile
from time import perf_counter, process_time

from packets316 import (
    ANCHOR, CHOICES, COMMIT, GEN, LABELS, METHODS, NATIVE, NOTE, PHASES, PROPOSALS, RESULTS, ROOT,
    TRIM, digest, dump, nominal, phase_sites, prior, read, swaps_for, utc, valid,
)
from run316 import search
from verify316 import (
    check_rejection, check_witness_arm, compact, literal, profiles_for, replay_full, streaming_tapes,
)

DIRECTORY = GEN / "mod3"
FREEZE = DIRECTORY / "freeze.json"
INPUTS = DIRECTORY / "packets.json"
ANSWERS = DIRECTORY / "evaluator/answers.json"
NUMBER = 16
ROLES = ("natural", "conditioned", "negative")


def layout(body, chart, rng):
    slots = phase_sites(body)
    supply = [Counter(chart[body[i]] for i in col) for col in slots]
    capacities = {c: min(counts[c] for counts in supply) for c in PHASES}
    if sum(capacities.values()) < 16:
        return None, None
    groups = {c: [g for g in LABELS if g != ANCHOR and chart[g] == c] for c in PHASES}
    for group in groups.values():
        rng.shuffle(group)
        group.sort(key=lambda g: -sum(any(body[i] == g for i in col) for col in slots))
    labels = []
    for _ in range(16):
        color = rng.choice([c for c in PHASES if capacities[c]])
        capacities[color] -= 1
        labels.append(groups[color].pop(0))
    result = body.copy()
    for col in slots:
        for glyph in labels:
            if any(result[i] == glyph for i in col):
                continue
            donors = [i for i in col if chart[result[i]] == chart[glyph] and result[i] not in labels
                      and glyph not in (result[i - 1], result[i + 1])]
            if not donors:
                return None, None
            result[rng.choice(donors)] = glyph
    return result, labels


def stencil(labels):
    if len(set(labels)) != 16:
        raise ValueError("the obstruction needs exactly 16 distinct glyphs")
    return [labels[block + (j + k) % 4] for block in (0, 4, 8, 12) for j in range(4) for k in range(3)]


def certificate(tape):
    words = [tuple(sorted(triple)) for triple in tape]
    if len(words) != 16 or len(set(words)) != 16 or any(len(set(t)) != 3 for t in tape):
        raise ValueError("the mod-3 obstruction repeated a glyph within a triple or its unordered profile")
    block_counts = [Counter(g for triple in tape[i:i + 4] for g in triple) for i in range(0, 16, 4)]
    if not all(sorted(counts.values()) == [3] * 4 for counts in block_counts):
        raise ValueError("a four-triplet block lost the divisibility premise")
    if len({g for counts in block_counts for g in counts}) != 16:
        raise ValueError("subblocks must use disjoint glyphs")
    if any(len({triple[c] for triple in tape[i:i + 4]}) != 4 for i in range(0, 16, 4) for c in PHASES):
        raise ValueError("a four-triplet block lost its phase-column counts")
    possible_counts = [x for x in range(3, 6) if x % 3 == 0]
    if possible_counts != [3] or 2 * possible_counts[0] >= 7:
        raise ValueError("an uninterrupted eight-triplet window escaped the count contradiction")
    return [(1, 7), (9, 15)]


def generate(seed):
    rng = Random(int(seed, 16))
    packets, truth = [], []
    for index in range(NUMBER):
        phase_mode = "zero" if index % 8 < 4 else "independent"
        type_ = "continuous" if index < 8 else "reset"
        source_seed = rng.getrandbits(128)
        matching_seed = rng.getrandbits(128)
        slot_seeds = [rng.getrandbits(64) for _ in range(9)]
        ids = {role: f"{rng.getrandbits(64):016x}" for role in ROLES}
        source, witness = nominal(source_seed, phase_mode, type_)
        known = {"index": index, "ids": ids, "source_seed": source_seed, "matching_seed": matching_seed,
                 "type": type_, "phase_mode": phase_mode, "slot_seeds": slot_seeds, "witness": witness}
        matched = Random(matching_seed)
        packets.append({"id": ids["natural"], "bodies": source, "slot_seeds": slot_seeds})
        conditioned, negative = None, None
        for drawn in range(1, PROPOSALS + 1):
            replacement, labels = layout(source[0], dict(witness["chart"]), matched)
            if replacement is not None and valid([replacement, *source[1:]]):
                conditioned = [replacement, *source[1:]]
                break
        known["conditioning_draws"] = drawn
        if conditioned is not None:
            word = stencil(labels)
            for attempt in range(1, PROPOSALS + 1):
                first = matched.randrange(len(phase_sites(replacement)[0]) - 16 + 1)
                exchanged, swaps = swaps_for(replacement, first, word, matched)
                candidate = [exchanged, *source[1:]]
                if valid(candidate):
                    tape = dict(prior.make_tapes(candidate, CHOICES)[0])[0]
                    intervals = certificate(tape[first:first + 16])
                    negative = candidate
                    known.update(swaps=swaps, first=first, intervals=intervals, labels=labels)
                    break
            known["negative_draws"] = attempt
            packets.append({"id": ids["conditioned"], "bodies": conditioned, "slot_seeds": slot_seeds})
        if negative is not None:
            packets.append({"id": ids["negative"], "bodies": negative, "slot_seeds": slot_seeds})
        else:
            known["missing"] = "conditioning" if conditioned is None else "negative"
        truth.append(known)
    rng.shuffle(packets)
    return packets, {"seed": seed, "sets": truth}


def create():
    if FREEZE.exists():
        raise FileExistsError("companion cohort is frozen")
    DIRECTORY.mkdir(parents=True, exist_ok=True)
    ANSWERS.parent.mkdir(exist_ok=True)
    protocol = DIRECTORY / "protocol.md"
    protocol.write_bytes(NOTE.read_bytes())
    registered = utc()
    packets, answers = generate(secrets.token_hex(32))
    main_ids = {row["id"] for row in read(GEN / "packets.json")}
    ids = {row["id"] for row in packets}
    if len(ids) != len(packets) or ids & main_ids:
        raise ValueError("opaque packet ID collision")
    dump(INPUTS, packets)
    dump(ANSWERS, answers)
    source = Path(__file__).resolve()
    dump(FREEZE, {"registered_utc": registered, "sealed_utc": utc(),
                  "inputs_sha256": digest(INPUTS), "answers_sha256": digest(ANSWERS),
                  "main_commitment_sha256": digest(COMMIT), "native_sha256": digest(NATIVE),
                  "source_sha256": digest(source), "note_sha256": digest(protocol),
                  "packets": len(packets), "sets": NUMBER})
    print(f"sealed {len(packets)} companion packets", flush=True)


def inputs():
    frozen = read(FREEZE)
    for path, key in ((INPUTS, "inputs_sha256"), (NATIVE, "native_sha256"),
                      (COMMIT, "main_commitment_sha256"), (Path(__file__), "source_sha256"),
                      (DIRECTORY / "protocol.md", "note_sha256")):
        if digest(path) != frozen[key]:
            raise ValueError(f"companion frozen input changed: {path.name}")
    for path, pin in read(COMMIT)["source_sha256"].items():
        if digest(ROOT / path) != pin:
            raise ValueError(f"reused main source changed: {path}")
    return read(INPUTS)


def run(method):
    packets = inputs()
    path = DIRECTORY / f"{method}.json"
    seal = DIRECTORY / f"{method}_seal.json"
    if seal.exists():
        raise FileExistsError("follow-up arm already sealed")
    rows = read(path) if path.exists() else []
    if [row["id"] for row in rows] != [p["id"] for p in packets[:len(rows)]]:
        raise ValueError("companion checkpoint packet order changed")
    for number, packet in enumerate(packets[len(rows):], start=len(rows) + 1):
        if method == "reject":
            driver = Path(__file__).with_name("run316.py")
            job = subprocess.run([sys.executable, "-B", driver, "reject-packet"], input=json.dumps(packet),
                                 capture_output=True, text=True, check=True)
            row = json.loads(job.stdout)
            outcome = "/".join(r["status"][:2] for r in row["branches"])
        else:
            row = search(packet, method)
            outcome = "full" if row["full"] else "UNKNOWN"
        rows.append(row)
        dump(path, rows)
        print(f"mod3 {method} {number}/{len(packets)} {packet['id']} {outcome} CPU {row['cpu']:.3f}", flush=True)
    dump(seal, {"utc": utc(), "rows": len(rows), "sha256": digest(path), "method": method})


def sealed():
    outputs, seals = {}, {}
    sequence = [p["id"] for p in inputs()]
    for method in METHODS:
        path = DIRECTORY / f"{method}.json"
        seal = read(DIRECTORY / f"{method}_seal.json")
        if digest(path) != seal["sha256"]:
            raise ValueError("companion outcome commitment changed")
        rows = read(path)
        if [row["id"] for row in rows] != sequence or seal["rows"] != len(sequence):
            raise ValueError("companion seals do not cover the opaque packet menu")
        outputs[method] = {r["id"]: r for r in rows}
        seals[method] = seal
    return outputs, seals


def audit():
    start, wall = process_time(), perf_counter()
    outputs, seals = sealed()
    rows = {}
    for packet in inputs():
        name, bodies = packet["id"], packet["bodies"]
        tapes = streaming_tapes(bodies)
        if tapes != prior.make_tapes(bodies, CHOICES):
            raise ValueError("the two physical readers disagreed on a companion packet")
        rows[name] = {method: check_witness_arm(method, tapes, outputs[method][name])
                      for method in METHODS[:2]}
        rows[name]["reject"] = check_rejection(tapes, outputs["reject"][name])
    path = DIRECTORY / "audit.json"
    dump(path, {"utc": utc(), "rows": rows, "seals": seals, "cpu": process_time() - start,
                "wall": perf_counter() - wall})
    dump(DIRECTORY / "audit_seal.json", {"utc": utc(), "sha256": digest(path)})
    print("sealed companion grades", Counter(row["reject"]["grade"] for row in rows.values()), flush=True)


def match(natural, conditioned, negative, known):
    chart = dict(known["witness"]["chart"])
    if natural[1:] != conditioned[1:] or conditioned[1:] != negative[1:]:
        raise ValueError("a companion exchange changed a non-E1 panel")
    before, positive, target = natural[0], conditioned[0], negative[0]
    if [chart[g] for g in before] != [chart[g] for g in positive]:
        raise ValueError("conditioning changed an E1 generating class")
    last = TRIM + 3 * len(phase_sites(positive)[0])
    if before[:TRIM] != positive[:TRIM] or before[last:] != positive[last:]:
        raise ValueError("conditioning left W316's complete triplet tape")
    if target[:TRIM] != positive[:TRIM] or target[last:] != positive[last:]:
        raise ValueError("a mod-3 exchange left W316's complete triplet tape")
    for offset in PHASES:
        if Counter(positive[TRIM + offset:last:3]) != Counter(target[TRIM + offset:last:3]):
            raise ValueError("mod-3 companion did not preserve the phase-column bags")
    literal_copy = positive.copy()
    for i, j in known["swaps"]:
        if not (TRIM <= i < last and TRIM <= j < last and (i - j) % 3 == 0):
            raise ValueError("mod-3 exchange log contains an out-of-phase move")
        literal_copy[i], literal_copy[j] = literal_copy[j], literal_copy[i]
    if literal_copy != target:
        raise ValueError("mod-3 exchange log did not rebuild the matched negative")
    first = known["first"]
    core = dict(streaming_tapes(negative)[0])[0][first:first + 16]
    if [list(r) for r in certificate(core)] != known["intervals"]:
        raise ValueError("the recorded arithmetic reset intervals changed")
    counts = Counter()
    for left in (0, 8):
        window = core[left:left + 8]
        labels = sorted({g for triple in window for g in triple})
        for bits in product((0, -1), repeat=len(labels)):
            cuts = literal(profiles_for(window, dict(zip(labels, bits, strict=True)), 1), 1)
            if None in cuts:
                raise ValueError("a mod-3 window was legal without a reset")
            counts["memberships"] += 1
            counts["reset_checks"] += len(window)
            counts["one_reset_memberships"] += bool(cuts)
    return {"conditioned_cells": sum(a != b for a, b in zip(before, positive, strict=True)),
            "changed_cells": sum(a != b for a, b in zip(positive, target, strict=True)),
            "swaps": len(known["swaps"]), **counts}


def reveal():
    path = DIRECTORY / "audit.json"
    if digest(path) != read(DIRECTORY / "audit_seal.json")["sha256"]:
        raise ValueError("companion grades must be sealed before reveal")
    evaluator = read(path)
    outputs, seals = sealed()
    if evaluator["seals"] != seals or digest(ANSWERS) != read(FREEZE)["answers_sha256"]:
        raise ValueError("companion outcome or answer commitment changed")
    truth = read(ANSWERS)
    packets, regenerated = generate(truth["seed"])
    if packets != inputs() or json.dumps(regenerated, sort_keys=True) != json.dumps(truth, sort_keys=True):
        raise ValueError("companion seed replay failed")
    bodies = {p["id"]: p["bodies"] for p in packets}
    counts = {method: Counter() for method in METHODS}
    transitions = defaultdict(Counter)
    matches = Counter()
    for row in truth["sets"]:
        names = row["ids"]
        if names["negative"] in bodies:
            row["matched"] = match(*(bodies[names[role]] for role in ROLES), row)
            matches.update(row["matched"])
        else:
            matches["missing"] += 1
        legal = {}
        for role, name in names.items():
            if name not in bodies:
                continue
            if not valid(bodies[name]):
                raise ValueError("companion input did not preserve lengths/no doubles/inventory")
            if role != "negative":
                tapes = streaming_tapes(bodies[name])
                details = replay_full(tapes, row["witness"])
                legal[role] = details
            grades = evaluator["rows"][name]
            for method in METHODS:
                grade = grades[method]["grade"]
                expected = "REJECT" if role == "negative" else "WITNESS"
                if grade in ("REJECT", "WITNESS"):
                    counts[method]["wrong"] += grade != expected
                    if role == "conditioned" and names["negative"] not in bodies:
                        continue
                    counts[method][role] += grade == expected
            if role != "negative" and (role == "natural" or names["negative"] in bodies):
                bits = [int(grades[method]["grade"] == "WITNESS") for method in METHODS[:2]]
                transitions[role]["".join(map(str, bits))] += 1
        row["planted_replays"] = legal
    meta = {k: v for k, v in evaluator.items() if k != "rows"}
    result = {"utc": utc(), "cohort": read(FREEZE), "seals": seals, "audit": meta, "truth": truth,
              "counts": counts, "matched": matches, "transitions": transitions,
              "independent_rows": evaluator["rows"],
              "raw": {method: [compact(r, method) for r in outputs[method].values()] for method in METHODS}}
    result["pass"] = (min(counts["unsplit"]["natural"], counts["unsplit"]["conditioned"],
                          counts["reject"]["negative"]) >= 12 and not any(g["wrong"] for g in counts.values()))
    dump(RESULTS / "mod3.json", result)
    print("companion revealed", counts, transitions, "pass", result["pass"], flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("create", "run", "audit", "reveal"))
    parser.add_argument("--method", choices=METHODS)
    args = parser.parse_args()
    tempfile.tempdir = str(GEN)
    if args.stage == "run":
        if args.method is None:
            parser.error("--method is required for run")
        run(args.method)
    else:
        {"create": create, "audit": audit, "reveal": reveal}[args.stage]()


if __name__ == "__main__":
    main()
