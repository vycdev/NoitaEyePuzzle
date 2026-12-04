"""Enumerate the two-bit projected neighborhoods of sealed, capped proposals."""

import argparse
from collections import Counter, defaultdict
from itertools import combinations
from math import comb, prod
from pathlib import Path
import subprocess
import tempfile
from time import perf_counter, process_time

import mod3_316 as companion
from packets316 import (
    ANCHOR, ANSWERS, CHOICES, COMMIT, GEN, LABELS, METHODS, NOTE, RESULTS, ROOT,
    digest, dump, inputs, prior, read, utc,
)
from full_links import assemble_links, witness as link_witness
from lift_benchmark import solve
from run316 import PACKET_CAP, choose_candidates
from verify316 import literal, profiles_for, replay_full, streaming_tapes

BINARY = GEN / "radius_search"
DIRECTORY = GEN / "radius"
RUN = DIRECTORY / "freeze.json"
CAP = 15


def native(tapes, centers, size, anchor):
    lines = [f"{size} {len(tapes)} {anchor} {len(centers)}"]
    for panel in tapes:
        lines.append(str(len(panel)))
        for _, triples in panel:
            lines.append(str(len(triples)))
            lines.extend(" ".join(map(str, triple)) for triple in triples)
    for center in centers:
        lines.append(" ".join(map(str, (len(center), *center))))
    job = subprocess.run([BINARY], input="\n".join(lines) + "\n", text=True, capture_output=True,
                         check=True, timeout=30)
    survivors, rows = [], []
    for line in job.stdout.splitlines():
        tag, *numbers = line.split()
        count, *rest = map(int, numbers)
        if tag == "S":
            if count > 2 or len(rest) != count + len(tapes):
                raise ValueError("the native radius output left the menu")
            survivors.append((tuple(rest[:count]), tuple(rest[count:])))
        elif tag == "N":
            expected = 1 + size - 1 + comb(size - 1, 2)
            if count != expected or rest:
                raise ValueError("the native radius did not exhaust the menu")
            rows.append(survivors)
            survivors = []
        else:
            raise ValueError("unexpected native radius result")
    if survivors or len(rows) != len(centers):
        raise ValueError("the native radius missed a proposal center")
    return rows


def incidence(tapes):
    rows = []
    for panel in tapes:
        options = []
        for _, triples in panel:
            tape = []
            for triple in triples:
                counts = Counter(triple)
                tape.append(tuple(sum(1 << g for g, n in counts.items() if n >= level)
                                  for level in (1, 2, 3)))
            options.append(tape)
        rows.append(options)
    return rows


def feasible(tape, chart):
    # State 0 or 1 is represented by bit 0 or 1 of each reachability mask.
    continuous, reset = 3, 0
    for i, (one, two, three) in enumerate(tape):
        count = (chart & one).bit_count() + (chart & two).bit_count() + (chart & three).bit_count()
        if i and continuous:
            reset = 3
        if count == 0:
            continuous, reset = (continuous & 1) << 1, (reset & 1) << 1
        elif count == 2:
            continuous, reset = continuous >> 1, reset >> 1
        elif count == 3:
            return False
        if not (continuous or reset):
            return False
    return True


def python_radius(options, center, size, anchor):
    labels = [g for g in range(size) if g != anchor]
    origin = sum(1 << g for g in center)
    rows = []
    for distance in (0, 1, 2):
        for flips in combinations(labels, distance):
            chart = origin ^ sum(1 << g for g in flips)
            masks = []
            for panel in options:
                mask = sum(1 << i for i, tape in enumerate(panel) if feasible(tape, chart))
                if not mask:
                    break
                masks.append(mask)
            else:
                rows.append((flips, tuple(masks)))
    return rows


def fixed(masks, pair):
    return int(bool(masks[1] & (1 << pair[0]))) * int(bool(masks[2] & (1 << pair[1])))


def full_lift(tapes, center, surviving):
    started = process_time()
    deadline = started + CAP
    attempts = []
    selected = surviving[:3]
    for i, (flips, masks) in enumerate(selected):
        limit = process_time() + max(0, deadline - process_time()) / (len(selected) - i)
        framed = [tuple(option for j, option in enumerate(panel) if mask & (1 << j))
                  for panel, mask in zip(tapes, masks, strict=True)]
        reference = set(center) ^ set(flips)
        chart = {g: 0 if g in reference else -1 for g in LABELS}
        formula = assemble_links(framed)
        assumptions = [bits[0] if chart[g] == 0 else -bits[0] for g, bits in formula.glyphs.items()]
        model, cpu, status = solve(formula.clauses, assumptions, limit)
        attempts.append({"flips": flips, "cpu": cpu, "status": status})
        if model is not None:
            witness = link_witness(formula, model, framed)
            if {g for g, c in witness["chart"] if c == 0} != reference:
                raise ValueError("the free-phase lift left its supplied membership chart")
            evidence = replay_full(tapes, witness)
            if process_time() <= deadline:
                return {"attempts": attempts, "witness": witness, "evidence": evidence,
                        "cpu": process_time() - started}
    return {"attempts": attempts, "cpu": process_time() - started}


def source_paths():
    return (ROOT / "scripts/work/W236/witness.cpp", Path(__file__).with_suffix(".cpp"), Path(__file__))


def create():
    if RUN.exists():
        raise FileExistsError("radius follow-up is frozen")
    DIRECTORY.mkdir(parents=True, exist_ok=True)
    protocol = DIRECTORY / "protocol.md"
    protocol.write_bytes(NOTE.read_bytes())
    dump(RUN, {"utc": utc(), "source_sha256": {str(p.resolve().relative_to(ROOT)): digest(p) for p in source_paths()},
               "needle_sha256": digest(BINARY), "note_sha256": digest(protocol),
               "main_commitment_sha256": digest(COMMIT), "mod3_commitment_sha256": digest(companion.FREEZE)})


def verify_freeze():
    freeze = read(RUN)
    for file, key in ((BINARY, "needle_sha256"), (DIRECTORY / "protocol.md", "note_sha256"),
                      (COMMIT, "main_commitment_sha256"), (companion.FREEZE, "mod3_commitment_sha256")):
        if digest(file) != freeze[key]:
            raise ValueError(f"sealed radius input changed: {file.name}")
    for path, sha in {**read(COMMIT)["source_sha256"], **freeze["source_sha256"]}.items():
        if digest(ROOT / path) != sha:
            raise ValueError(f"sealed radius source changed: {path}")


def qualify():
    size, anchor = 6, 0
    choices = ((0,), (0, 1, 2), (0, 1, 2))
    controls = [
        ([[0, 1, 0, 1, 0, 1] * 3, [0, 2, 4] * 5, [3, 1, 5] * 5], [0, 3]),
        ([[0, 2, 4, 0, 1, 2, 1, 0, 2], [4, 3, 1, 5, 0, 2] * 2,
          [5, 1, 0, 2, 4, 3] * 2], [0, 5]),
    ]
    count = Counter()
    for bodies, center in controls:
        tapes = streaming_tapes(bodies, choices, trim=0)
        expected = []
        for distance in (0, 1, 2):
            for flips in combinations(range(1, size), distance):
                labels = set(center) ^ set(flips)
                chart = {g: 0 if g in labels else -1 for g in range(size)}
                masks = tuple(sum(1 << p for p, tape in panel if literal(profiles_for(tape, chart, 1), 1))
                              for panel in tapes)
                if all(masks):
                    expected.append((flips, masks))
                count["literal_memberships"] += 1
        if native(tapes, [center], size, anchor) != [expected]:
            raise ValueError("the native radius missed a tiny explicit membership")
        if python_radius(incidence(tapes), center, size, anchor) != expected:
            raise ValueError("the reachability radius missed a tiny explicit membership")
        count["viable_memberships"] += len(expected)
    if not count["viable_memberships"] or count["viable_memberships"] >= count["literal_memberships"]:
        raise ValueError("the tiny controls did not exercise both radius outcomes")
    return count


def search(cohort):
    verify_freeze()
    started, wall = process_time(), perf_counter()
    packets, directory = (inputs(), GEN) if cohort == "main" else (companion.inputs(), companion.DIRECTORY)
    raw, seals = {}, {}
    for method in METHODS[:2]:
        path = directory / f"{method}.json"
        seal = read(directory / f"{method}_seal.json")
        if digest(path) != seal["sha256"]:
            raise ValueError("radius candidate source was not sealed")
        raw[method] = {r["id"]: r for r in read(path)}
        seals[method] = seal
    rows = []
    qualification = qualify()
    for packet in packets:
        name = packet["id"]
        proposed = []
        for method in METHODS[:2]:
            arm = raw[method][name]
            if arm["full"] and arm["cpu"] <= PACKET_CAP:
                continue
            ranked = choose_candidates(arm["rows"])
            if ranked:
                slot, pair, candidate = ranked[0]
                center = [g for g, c in candidate["chart"] if c == 0]
                proposed.append((method, slot, pair, center))
        if not proposed:
            continue
        tapes = prior.make_tapes(packet["bodies"], CHOICES)
        independent = streaming_tapes(packet["bodies"])
        if independent != tapes:
            raise ValueError("radius physical readers disagree")
        options = incidence(independent)
        narrow = native(tapes, [center for _, _, _, center in proposed], len(LABELS), ANCHOR)
        for (method, slot, pair, center), observed in zip(proposed, narrow, strict=True):
            actual = python_radius(options, center, len(LABELS), ANCHOR)
            if observed != actual:
                raise ValueError("native and state-reachability radius censuses disagree")
            fixed_count = sum(fixed(masks, pair) for _, masks in observed)
            phase_count = sum(prod(mask.bit_count() for mask in masks) for _, masks in observed)
            same_pair = sum(prod(mask.bit_count() for i, mask in enumerate(masks) if i not in (1, 2))
                            for _, masks in observed if fixed(masks, pair))
            row = {"id": name, "method": method, "slot": slot, "pair": pair, "center": center,
                   "memberships": len(observed), "memberships_fixed": fixed_count, "phase_vectors": phase_count,
                   "phase_vectors_fixed": same_pair, "survivors": observed}
            if observed and not fixed_count:
                row["lift"] = full_lift(independent, center, observed)
            rows.append(row)
        print(f"radius {cohort} {name} {len(proposed)} centers", flush=True)
    path = DIRECTORY / f"{cohort}.json"
    dump(path, {"utc": utc(), "qualification": qualification, "rows": rows, "seals": seals,
                "cpu": process_time() - started, "wall": perf_counter() - wall})
    dump(DIRECTORY / f"{cohort}_seal.json", {"utc": utc(), "sha256": digest(path)})


def summarize():
    verify_freeze()
    result = {"freeze": read(RUN), "cohorts": {}}
    for cohort, source, answer, registered in [
        ("main", RESULTS / "benchmark.json", ANSWERS, COMMIT),
        ("mod3", RESULTS / "mod3.json", companion.ANSWERS, companion.FREEZE),
    ]:
        path = DIRECTORY / f"{cohort}.json"
        seal = read(DIRECTORY / f"{cohort}_seal.json")
        if digest(path) != seal["sha256"]:
            raise ValueError("the radius census was not sealed")
        raw = read(path)
        # Compare the graded cohorts' exact arm seals before opening their labels.
        evaluated = read(source)
        if raw["seals"] != {method: evaluated["seals"][method] for method in METHODS[:2]}:
            raise ValueError("the radius census and audited branches do not share the same source")
        if digest(answer) != read(registered)["answers_sha256"]:
            raise ValueError("radius role labels changed after freeze")
        truth = read(answer)
        roles = {}
        if cohort == "main":
            for row in truth["tickets"]:
                a, b = [p["id"] for p in row["packets"]]
                if row.get("missing"):
                    roles[a] = "unmatched"
                else:
                    roles[a] = "positive"
                roles[b] = "negative"
        else:
            for row in truth["sets"]:
                roles.update({identifier: role for role, identifier in row["ids"].items()})
        groups = defaultdict(Counter)
        clean = []
        for row in raw["rows"]:
            role = roles[row["id"]]
            total = groups[f"{row['method']}/{role}"]
            total["centers"] += 1
            total["memberships_screened"] += 3404
            if row["memberships"] == 0:
                total["no_projected_neighbor"] += 1
            elif row["memberships_fixed"] == 0:
                total["only_outside_pair"] += 1
            else:
                total["some_inside_pair"] += 1
            lift = row.get("lift")
            if lift and lift.get("witness"):
                total["phase_release_witness"] += 1
                if role == "negative":
                    raise ValueError("a certified negative produced a full witness")
            clean.append({**row, "role": role})
        result["cohorts"][cohort] = {**raw, "rows": clean, "groups": groups, "seal": seal}
    result["utc"] = utc()
    dump(RESULTS / "radius.json", result)
    print("radius exact census", {k: v["groups"] for k, v in result["cohorts"].items()}, flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("create", "qualify", "main", "mod3", "summarize"))
    args = parser.parse_args()
    tempfile.tempdir = str(GEN)
    if args.stage in ("main", "mod3"):
        search(args.stage)
    else:
        {"create": create, "qualify": lambda: print(qualify()), "summarize": summarize}[args.stage]()


if __name__ == "__main__":
    main()
