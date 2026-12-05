"""Locate the first relaxed menu that admits a physically verified full lift."""

import argparse
from collections import Counter
from itertools import combinations
from math import comb
from pathlib import Path
from random import Random
import subprocess
import tempfile
from time import perf_counter, process_time

from cohort import GEN, NOTE, RESULTS, ROOT
from full_links import assemble_links, witness as link_witness
from lift import reference
from lift_benchmark import solve
from packets316 import ANCHOR, LABELS, digest, dump, read, utc
from radius316 import feasible, incidence
from run316 import choose_candidates
from verify316 import replay_full, streaming_tapes

# Import these after the legacy helpers, which modify sys.path on import.
import importlib.util


def load_local(name):
    spec = importlib.util.spec_from_file_location(f"w334_{name}", Path(__file__).with_name(f"{name}.py"))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


primary = load_local("run")
followup = load_local("followup")
DIRECTORY = GEN / "widen"
NATIVE = GEN / "radius3_search"
BUCKETS = ("radius2_fixed", "radius2_released", "radius3_fixed", "radius3_released")
CAP = 12


def native(tapes, centers, size, anchor):
    lines = [f"{size} {len(tapes)} {anchor} {len(centers)}"]
    for options in tapes:
        lines.append(str(len(options)))
        for _, tape in options:
            lines.append(str(len(tape)))
            lines.extend(" ".join(map(str, triple)) for triple in tape)
    for members in centers:
        lines.append(" ".join(map(str, (len(members), *sorted(members)))))
    job = subprocess.run([NATIVE], input="\n".join(lines) + "\n", text=True, capture_output=True,
                         check=True, timeout=60)
    result, current = [], []
    expected = sum(comb(size - 1, distance) for distance in range(4))
    for line in job.stdout.splitlines():
        tag, *items = line.split()
        count, *rest = map(int, items)
        if tag == "S" and count <= 3 and len(rest) == count + len(tapes):
            current.append((tuple(rest[:count]), tuple(rest[count:])))
        elif tag == "N" and count == expected and not rest:
            result.append(current)
            current = []
        else:
            raise ValueError("unexpected three-flip census row or count")
    if current or len(result) != len(centers):
        raise ValueError("the three-flip census did not fully close")
    return result


def direct(options, origin, size, anchor):
    movable = [g for g in range(size) if g != anchor]
    before = sum(1 << g for g in origin)
    records = []
    for count in range(4):
        for flips in combinations(movable, count):
            members = before ^ sum(1 << g for g in flips)
            masks = []
            for panel in options:
                mask = sum(1 << i for i, tape in enumerate(panel) if feasible(tape, members))
                if not mask:
                    break
                masks.append(mask)
            else:
                records.append((flips, tuple(masks)))
    return records


def qualify():
    path = RESULTS / "widen_qualification.json"
    primary.require_absent(path)
    rng = Random(334003)
    counts = Counter()
    for _ in range(12):
        bodies = []
        for _ in range(3):
            body = [rng.randrange(6)]
            for _ in range(12):
                body.append(rng.choice([g for g in range(6) if g != body[-1]]))
            bodies.append(body)
        tapes = streaming_tapes(bodies, ((0,), (0, 1, 2), (0, 1, 2)), trim=0)
        centers = [{0, *subset} for subset in combinations(range(1, 6), 2)]
        found = native(tapes, centers, 6, 0)
        options = incidence(tapes)
        for records, center in zip(found, centers, strict=True):
            if records != direct(options, center, 6, 0):
                raise ValueError("tiny widened census disagreed with independent state reachability")
            counts["memberships"] += 26
            counts["survivors"] += len(records)
            counts["centers"] += 1
    dump(path, {"utc": utc(), "seed": 334003, "counts": counts})
    print(dict(counts), flush=True)


def sealed_sources():
    main_packets, main_rows, main_seal = primary.sealed()
    nat_packets, nat_rows, nat_seal = followup.outcomes("natural")
    return [("main", main_packets, main_rows), ("natural", nat_packets, nat_rows)], [main_seal, nat_seal]


def freeze():
    DIRECTORY.mkdir(exist_ok=True)
    path = DIRECTORY / "seal.json"
    primary.require_absent(path)
    _, source_seals = sealed_sources()
    protocol = DIRECTORY / "protocol.md"
    protocol.write_bytes(NOTE.read_bytes())
    dump(path, {"utc": utc(), "protocol": digest(protocol), "source_seals": source_seals,
                "native": digest(NATIVE), "source": digest(Path(__file__)),
                "native_source": digest(Path(__file__).with_name("radius3.cpp")),
                "qualification": digest(RESULTS / "widen_qualification.json")})


def verify_freeze():
    meta = read(DIRECTORY / "seal.json")
    for path, key in ((NATIVE, "native"), (Path(__file__), "source"),
                      (Path(__file__).with_name("radius3.cpp"), "native_source"),
                      (DIRECTORY / "protocol.md", "protocol"),
                      (RESULTS / "widen_qualification.json", "qualification")):
        primary.check_digest(path, meta[key])
    sources, proof = sealed_sources()
    if proof != meta["source_seals"]:
        raise ValueError("widened census is using a different proposal source")
    return sources, meta


def choose(row):
    ranked = choose_candidates(row["proposals"])
    if ranked:
        return [(slot, pair, chart, True) for slot, pair, chart in ranked]
    alternatives = [r for r in row["proposals"] if r.get("candidate")]
    if not alternatives:
        return []
    selected = min(alternatives, key=lambda x: (x["score"], x["slot"]))
    chart = selected["candidate"]
    return [(selected["slot"], tuple(chart["phases"][1:3]), chart, False)]


def phase_menu(tapes, masks):
    return [tuple(option for i, option in enumerate(panel) if (1 << i) & mask)
            for panel, mask in zip(tapes, masks, strict=True)]


def fixed_fit(tapes, masks, members, pair, released, deadline):
    framed = phase_menu(tapes, masks)
    if not released:
        framed = [tuple((phase, tape) for phase, tape in options if i not in (1, 2) or phase == pair[i - 1])
                  for i, options in enumerate(framed)]
    formula = assemble_links(framed)
    clauses = list(formula.clauses)
    if released:
        first = [opt for opt in formula.panels[1] if opt.phase == pair[0]]
        second = [opt for opt in formula.panels[2] if opt.phase == pair[1]]
        if first and second:
            clauses.append(tuple(-opt.gate for opt in (first[0], second[0]) if opt.gate is not None))
    assumptions = [bits[0] if g in members else -bits[0] for g, bits in formula.glyphs.items()]
    model, cpu, status = solve(clauses, assumptions, deadline)
    if model is not None:
        found = link_witness(formula, model, framed)
        limits = tuple(found["phases"][1:3]) == pair
        if reference(found) != members or limits == released:
            raise ValueError("a widened witness escaped its registered membership/phase bucket")
        evidence = replay_full(tapes, found)
        if process_time() <= deadline:
            return {"status": status, "cpu": cpu, "witness": found, "replay": evidence}
        status = "LATE_WITNESS"
    return {"status": status, "cpu": cpu}


def probe(tapes, center, survivors):
    slot, pair, proposal, ranked = center
    members = reference(proposal)
    menus = {key: [] for key in BUCKETS}
    finite = Counter()
    for flips, masks in survivors:
        touch = len(flips)
        fixed = bool(masks[1] & (1 << pair[0]) and masks[2] & (1 << pair[1]))
        alternative = masks[1].bit_count() * masks[2].bit_count() > int(fixed)
        if touch <= 2:
            finite["radius2_all"] += 1
            finite["radius2_fixed"] += fixed
        finite["radius3_all"] += 1
        finite["radius3_fixed"] += fixed
        key = "radius2" if touch <= 2 else "radius3"
        if fixed:
            menus[f"{key}_fixed"].append((flips, masks))
        if alternative:
            menus[f"{key}_released"].append((flips, masks))
    started = process_time()
    end = started + CAP
    attempts = {}
    nonempty = [key for key, candidates in menus.items() if candidates]
    for j, key in enumerate(nonempty):
        remaining = max(0, end - process_time()) / (len(nonempty) - j)
        until = process_time() + remaining
        visits = menus[key][:3]
        attempts[key] = []
        for i, (flips, masks) in enumerate(visits):
            limit = process_time() + max(0, until - process_time()) / (len(visits) - i)
            found = fixed_fit(tapes, masks, members ^ set(flips), pair, key.endswith("released"), limit)
            attempts[key].append({"flips": flips, "masks": masks, **found})
            if "witness" in found:
                break
    return {"slot": slot, "ranked": ranked, "pair": pair, "center": sorted(members),
            "counts": finite, "attempts": attempts, "cpu": process_time() - started,
            "all_survivors": survivors}


def run():
    target = DIRECTORY / "outputs.json"
    seal = DIRECTORY / "outputs_seal.json"
    primary.require_absent(seal)
    sources, freeze_meta = verify_freeze()
    work = [(group, packet, row) for group, packets, rows in sources
            for packet, row in zip(packets, rows, strict=True) if not row["baseline"]["full"] and not row["coupled"]["full"]]
    rows = read(target) if target.exists() else []
    if [r["id"] for r in rows] != [p["id"] for _, p, _ in work[:len(rows)]]:
        raise ValueError("three-flip census resumed on the wrong input order")
    elapsed = perf_counter()
    size = len(LABELS)
    checks = sum(comb(size - 1, distance) for distance in range(4))
    for i, (group, packet, result) in enumerate(work[len(rows):], start=len(rows) + 1):
        centers = choose(result)
        start, wall = process_time(), perf_counter()
        tapes = streaming_tapes(packet["bodies"])
        roots = [reference(info[2]) for info in centers]
        raw = native(tapes, roots, size, ANCHOR) if roots else []
        native_wall = perf_counter() - wall
        indexed = incidence(tapes)
        for raw_center, root in zip(raw, roots, strict=True):
            if raw_center != direct(indexed, root, size, ANCHOR):
                raise ValueError("three-flip survivors differed between independent implementations")
        census_cpu = process_time() - start
        probes = [probe(tapes, center, survivors) for center, survivors in zip(centers, raw, strict=True)]
        rows.append({"cohort": group, "id": packet["id"], "menu": checks * len(centers),
                     "centers": probes, "census_cpu": census_cpu, "native_wall": native_wall})
        dump(target, rows)
        witnessed = sum("witness" in obs for probe_ in probes for results in probe_["attempts"].values() for obs in results)
        print(f"widen {i}/{len(work)} {group} {packet['id']} centers {len(centers)} witnesses {witnessed}", flush=True)
    dump(seal, {"utc": utc(), "sha256": digest(target), "root": freeze_meta,
                "wall_this_invocation": perf_counter() - elapsed})


def summarize():
    target = RESULTS / "widen.json"
    primary.require_absent(target)
    sources, freeze_meta = verify_freeze()
    seal = read(DIRECTORY / "outputs_seal.json")
    if seal["root"] != freeze_meta:
        raise ValueError("the widened transcript was not sealed against its frozen sources")
    path = DIRECTORY / "outputs.json"
    primary.check_digest(path, seal["sha256"])
    rows = read(path)
    main_truth = read(RESULTS / "benchmark.json")["truth"]
    roles = {value: role for row in main_truth["sets"] for role, value in row["ids"].items()}
    bodies = {p["id"]: p["bodies"] for _, packets, _ in sources for p in packets}
    counts, recovered = Counter(), set()
    for row in rows:
        role = roles[row["id"]] if row["cohort"] == "main" else "positive"
        row["role"] = role
        counts[f"{row['cohort']}/{role}/missed_packets"] += 1
        counts["memberships_replayed"] += row["menu"]
        found = []
        for center in row["centers"]:
            counts["centers"] += 1
            counts["out_of_menu_centers"] += not center["ranked"]
            counts["projected_survivors"] += len(center.pop("all_survivors"))
            for key, attempts in center["attempts"].items():
                counts["full_lift_calls"] += len(attempts)
                for attempt in attempts:
                    if "witness" not in attempt:
                        continue
                    verified = replay_full(streaming_tapes(bodies[row["id"]]), attempt["witness"])
                    if attempt["replay"] != verified or role == "negative":
                        raise ValueError("a widened full witness failed independent verification")
                    found.append(f"{key}/{'ranked' if center['ranked'] else 'unranked'}")
        if found:
            row["rescues"] = sorted(set(found))
            for reason in row["rescues"]:
                counts[reason] += 1
            recovered.add(row["id"])
        if not any(probe["counts"].get("radius3_all", 0) for probe in row["centers"]):
            counts[f"{row['cohort']}/{role}/no_radius3_projection"] += 1
    counts["recovered_packets"] = len(recovered)
    enlarged = sum(any(reason != "radius2_fixed/ranked" for reason in row.get("rescues", [])) for row in rows)
    counts["packets_with_enlarged_witness"] = enlarged
    dump(target, {"utc": utc(), "seal": seal, "counts": counts, "passed": enlarged >= 2, "rows": rows})
    print(dict(counts), flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("qualify", "freeze", "run", "summarize"))
    args = parser.parse_args()
    tempfile.tempdir = str(GEN)
    {"qualify": qualify, "freeze": freeze, "run": run, "summarize": summarize}[args.stage]()


if __name__ == "__main__":
    main()
