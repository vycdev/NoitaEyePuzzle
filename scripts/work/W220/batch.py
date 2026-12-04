"""Audit field elimination certificates across the finite third-deletion menu."""

import argparse
from collections import Counter
import json
import os
import subprocess
from time import monotonic

from augmented import agreement_triangles
from certificates import mask_for, path, tiny_oracle, validate_chart
from inputs import GENERATED, HERE, IDS, RESULTS, Packet, f83_packets, input_csv, tiny_packets
from repair import Budget, Native
from w220 import save


def encode(identifier, packet, base, extra, triangle, inferred=(), profiles=(), start=0):
    retained = [j for j in range(len(packet.types)) if j not in base]
    positions = dict(zip(retained, range(len(retained))))
    tokens = [(identifier, packet.p, len(retained), len(extra), int(triangle), len(profiles), start)]
    tokens.extend((x, y, IDS.index(i), j) for j in retained for i, x, y in (packet.types[j],))
    tokens.extend((-1 if j < 0 else positions[j], int(j in inferred)) for j in extra)
    tokens.extend(profiles)
    return "\n".join(" ".join(map(str, row)) for row in tokens) + "\n"


def decode(text, packet_by_case):
    out = {}
    for line in text.splitlines():
        kind, key, *data = line.split()
        if kind == "B":
            visited, eligible, proofs = map(int, data[:3])
            start = int(data[3]) if len(data) == 4 else 0
            assert 0 <= start <= start + visited <= eligible
            out[key] = {"visited": visited, "eligible": eligible, "collision_proofs": proofs,
                        "start": start, "choices": {}}
            continue
        if kind == "D":
            dependencies, = map(int, data)
            out[key]["dependency_proofs"] = dependencies
            continue
        case, cut = key.rsplit("_", 1)
        packet, base = packet_by_case[case]
        cut = int(cut)
        omit = tuple(sorted((*base, cut))) if cut >= 0 else base
        if kind == "R":
            proof, literal, capped, witnesses = map(int, data[:4])
            own_proof = int(data[4]) if len(data) == 5 else 0
            scanned = proof + literal + capped + witnesses + own_proof
            assert 0 <= scanned <= out[case]["visited"]
            assert scanned == out[case]["visited"] or witnesses
            assert witnesses in (0, 1)
            disposition = ("witness" if witnesses else "unknown" if
                           capped or scanned < out[case]["eligible"] else "excluded")
            out[case]["choices"][cut] = {"omitted": omit, "status": disposition,
                                       "proof_cells": proof, "literal_cells": literal,
                "capped_cells": capped, "visited": scanned, "own_collision_cells": own_proof}
        elif kind == "W":
            family, route, *numbers = data
            assert family == "AGL"
            slopes = list(map(int, numbers[:4]))
            width = int(numbers[4])
            labels = list(map(int, numbers[5::2]))
            coords = list(map(int, numbers[6::2]))
            assert len(labels) == len(coords) == width
            compressed = dict(zip(labels, coords))
            unused = iter(sorted(set(range(packet.p)) - set(compressed.values())))
            chart = [compressed[x] if x in compressed else next(unused) for x in range(packet.p)]
            params = {}
            for i, a in zip(IDS, slopes):
                pairs = [(x, y) for j, (m, x, y) in enumerate(packet.types)
                         if m == i and j not in omit]
                x, y = pairs[0] if pairs else (0, 0)
                params[i] = (a, (chart[y] - a * chart[x]) % packet.p if pairs else 0)
            witness = {"chart": chart, "params": params}
            proof = validate_chart(packet, set(omit), witness)
            out[case]["choices"][cut].update(witness=witness, replay=proof, route=route)
        else:
            raise AssertionError(line)
    assert set(out) == set(packet_by_case)
    for result in out.values():
        for option in result["choices"].values():
            assert ("witness" in option) == (option["status"] == "witness")
    return out


class Batch:
    def __init__(self, budget, row_dependencies=False):
        self.budget = budget
        self.binary = GENERATED / "batch"
        flags = ["-DW220_DEPENDENCY_REPLAY"] if row_dependencies else []
        subprocess.run(["clang++", "-std=c++17", "-O3", "-Wall", "-Wextra", *flags,
                        str(HERE / "batch.cpp"), "-o", str(self.binary)],
                       check=True, env={**os.environ, "TMPDIR": str(GENERATED)},
                       preexec_fn=Native.watchdog(20))

    def solve(self, token_lines, by_case, limit):
        cap = min(max(0.01, self.budget.remaining - 2), limit)
        out = subprocess.run([str(self.binary), str(cap)], input=token_lines, text=True,
                             capture_output=True, preexec_fn=Native.watchdog(cap))
        if out.returncode:
            raise RuntimeError(f"batch native {out.returncode}: {out.stderr}")
        return decode(out.stdout, by_case)


def control_batch(native):
    tiny = {}
    records = []
    for index, packet in enumerate(tiny_packets()):
        name = f"F5_{index}"
        tiny[name] = (packet, ())
        records.append(encode(name, packet, (), (-1, *range(len(packet.types))), False))
    tiny_decisions = native.solve("".join(records), tiny, 60)
    quantities = Counter()
    for name, result in tiny_decisions.items():
        packet, _ = tiny[name]
        oracle = tiny_oracle(packet, 1)
        for option in result["choices"].values():
            omitted = mask_for(option["omitted"])
            sat = any(mask & omitted == mask for mask in oracle)
            assert option["status"] == ("witness" if sat else "excluded")
            quantities[option["status"]] += 1
            quantities["verified_profile_proofs"] += option["proof_cells"]
    facts = {}
    records = []
    for clean, corrupt, supplied, injected, record in f83_packets():
        cuts = tuple(sorted(corrupt.by_arrow[arrow] for arrow in injected))
        for mode, packet, omitted in (("clean", clean, ()), ("repaired", corrupt, cuts)):
            name = f"F83_{record['index']}_{mode}"
            facts[name] = (packet, omitted)
            validate_chart(packet, set(omitted), supplied)
            slopes = tuple(supplied["params"][i][0] for i in IDS)
            records.append(encode(name, packet, omitted, (-1,), True, profiles=(slopes,)))
    f83_decisions = native.solve("".join(records), facts, 60)
    control = Counter()
    for result in f83_decisions.values():
        option = result["choices"][-1]
        assert option["status"] in ("witness", "unknown")
        assert option["proof_cells"] == 0
        control[option["status"]] += 1
    return {"F5_cases": len(tiny), "F5_options": quantities, "F83_supplied": control}


def justified_inferences(packet, base, cuts):
    kept = set(range(len(packet.types))).difference(base)
    triangles = agreement_triangles(packet, kept)
    assert len(triangles) >= 3
    assert len({j for tri in triangles for j in tri}) == 3 * len(triangles)
    redundant = set()
    proof_count = 0
    for extra in cuts:
        incident = [tri for tri in triangles if extra in tri]
        if not incident:
            continue
        given = kept - {extra}
        surviving = [tri for tri in triangles if extra not in tri]
        anchors = surviving[:2]
        assert len(anchors) == 2
        for first, _, _ in anchors:
            x = packet.types[first][1]
            assert path(packet, given, (8, 14), x)[0] == path(packet, given, (10,), x)[0]
        i, x, y = packet.types[extra]
        word = {8: (10, -14), 14: (-8, 10), 10: (8, 14)}[i]
        assert path(packet, given, word, x)[0] == y
        assert path(packet, given, word, x)[1] <= set(incident[0]) - {extra}
        redundant.add(extra)
        proof_count += 1
    return redundant, proof_count


def grouped_choices():
    structural = json.loads((RESULTS / "composition.json").read_text())
    assert structural["guaranteed_identity_through"] >= 3
    assert structural["minimum_under_composition"] == 2
    base = tuple(sorted(tuple(v["omitted"]) for v in structural["minimum_witnesses"]))
    relevant = [tuple(s) for s in json.loads(
        (GENERATED / "composition_candidates.json").read_text()) if len(s) == 3]
    assert len(relevant) == structural["compatible_counts_by_size_through_four"][3]
    groups = {pair: [] for pair in base}
    for triple in sorted(relevant):
        group = next(pair for pair in base if set(pair) <= set(triple))
        extra, = set(triple) - set(group)
        groups[group].append(extra)
    assert {tuple(sorted((*pair, extra))) for pair, entries in groups.items()
            for extra in entries} == set(relevant)
    return groups


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cpu", required=True, type=float)
    parser.add_argument("--per-base", default=48, type=float)
    parser.add_argument("--only-base", type=int, nargs="*")
    parser.add_argument("--receipt", default="batch")
    parser.add_argument("--resume", nargs="*", default=())
    parser.add_argument("--row-dependencies", action="store_true")
    args = parser.parse_args()
    start = monotonic()
    budget = Budget(args.cpu)
    solver = Batch(budget, args.row_dependencies)
    calibration = control_batch(solver)
    print("Batch controls", calibration, "CPU", round(budget.used, 3), flush=True)
    physical, digest = input_csv()
    packet = Packet(83, physical)
    groups = grouped_choices()
    eye = []
    chosen = set(args.only_base) if args.only_base is not None else set(range(len(groups)))
    resume = {}
    for prev in args.resume:
        for part in json.loads((RESULTS / (prev + ".json")).read_text())["groups"]:
            prior_end = resume.get(part["index"], 0)
            assert part.get("start", 0) == prior_end
            resume[part["index"]] = prior_end + part["visited"]
    for index, (pair, cuts) in enumerate(groups.items()):
        if index not in chosen or budget.remaining < 3:
            continue
        begin = resume.get(index, 0)
        if begin == 82 ** 3:
            continue
        identifier = f"base{index}"
        redundant, checked = justified_inferences(packet, pair, cuts)
        tokens = encode(identifier, packet, pair, (-1, *cuts), True, inferred=redundant,
                        start=begin)
        result = solver.solve(tokens, {identifier: (packet, pair)}, args.per_base)[identifier]
        result.update(base=pair, index=index, redundant=sorted(redundant),
                      inferences_replayed=checked)
        eye.append(result)
        print("Batch base", pair, "profiles", result["visited"], "/", result["eligible"],
              "affine", Counter(o["status"] for o in result["choices"].values()),
              "CPU", round(budget.used, 3), flush=True)
        save(args.receipt, {"csv_hash": digest, "control": calibration, "groups": eye,
                            "per_base_limit": args.per_base, "cpu_ceiling": args.cpu,
                            "row_dependencies": args.row_dependencies,
                            "time_cpu_seconds": budget.used, "time_wall_seconds": monotonic() - start})


if __name__ == "__main__":
    main()
