"""Replay the archived frontier and decide the distinct-translation cap."""

import argparse
from collections import Counter
from hashlib import sha256
import resource
from time import monotonic, process_time

from bank import (CAP, GENERATED, PRIME, RESULTS, ROOT, SEED, chart_seed, check_clique,
                  clique, conflict_graph, independent_projection, literal_witness, load,
                  model, pair_certificate, projected, save, value)
from branch import search, verify
from classify import RESULTS as ARCHIVE
from frontier_replay import decisions as replay_decisions, frontier as replay_frontier
from qualify_bank import qualify
from repair_audit import archive_eye
from replay import grouped_replay


def ledger():
    return load(RESULTS / "frontier.json")["cases"]


def spec(ordinal, ceiling=7):
    assert 0 <= ordinal < ceiling
    mask = tuple(load(ARCHIVE / "frontier.json")["combined_masks"][ordinal])
    old = next(row for row in load(ARCHIVE / "classification.json")["decisions"]
               if tuple(row["deletions"]) == mask)
    assert old["status"] == "FEASIBLE"
    return mask, old


def setup_case(ordinal):
    menu, _, _ = model.eye_problem()
    audit, _ = archive_eye()
    assert menu.rows == audit.rows and menu.columns == audit.columns
    mask, old = spec(ordinal)
    kept = set(menu.columns) - set(mask)
    return menu, audit, mask, kept, old["witness"]


def input_to_native(ordinal, glyphs, actions, seed):
    variables = sorted({i for row in (*glyphs.values(), *actions.values()) for i in row})
    index = {column: i for i, column in enumerate(variables)}
    forms = [*((p, row) for (p, _), row in sorted(glyphs.items())),
             *((9, row) for _, row in sorted(actions.items()))]
    lines = [f"{PRIME} {CAP} {len(variables)} {len(forms)}",
             " ".join(str(seed.get(column, 0)) for column in variables)]
    for group, row in forms:
        terms = " ".join(f"{index[column]} {slope}" for column, slope in sorted(row.items()))
        lines.append(f"{group} {len(row)} {terms}".rstrip())
    path = GENERATED / f"case{ordinal}.txt"
    data = "\n".join(lines) + "\n"
    path.write_text(data)
    save(GENERATED / f"variables{ordinal}.json", variables)
    return sha256(data.encode()).hexdigest()


def stage_frontier():
    started = process_time()
    load(RESULTS / "controls.json")
    archived = load(ARCHIVE / "frontier.json")
    validation = replay_frontier(process_time() + 120)
    assert [list(m) for m in validation["combined_masks"]] == archived["combined_masks"]
    old_replay = replay_decisions(process_time() + 80)
    assert len(old_replay["decisions"]) == 7
    assert all(r["status"] == "FEASIBLE" for r in old_replay["decisions"])
    menu, _, keys = model.eye_problem()
    audit, independent_keys = archive_eye()
    assert keys == independent_keys and menu.rows == audit.rows and menu.columns == audit.columns
    replay_cpu = process_time() - started
    search_cpu = 0.0
    cases = []
    for ordinal in range(7):
        begin = process_time()
        mask, old = spec(ordinal)
        kept = set(menu.columns) - set(mask)
        primary = projected(menu, kept, PRIME, begin + 15)
        words, glyphs, actions, rank, first_only = primary
        assert all(glyphs[a] != glyphs[b] for a, b in (
            (a, b) for a in glyphs for b in glyphs if a[0] == b[0] and a < b))
        seed = chart_seed(menu, old["witness"], actions, PRIME)
        shifts = dict(old["witness"]["action_scalars"])
        post = set(shifts) - first_only
        assert post
        preferred = Counter(shifts[a] for a in post).most_common(1)[0][0]
        for action in first_only:
            seed[-1 - action] = preferred
        representatives, adjacency, separations = conflict_graph(glyphs, actions, PRIME)
        group, maximum, nodes = clique(adjacency, process_time() + 10)
        chosen = [representatives[i] for i in group]
        proof = pair_certificate(chosen, glyphs, actions, separations, PRIME)
        graph_hash = sha256(json_bytes([representatives, adjacency])).hexdigest()
        search_cpu += process_time() - begin

        begin = process_time()
        _, ig, ia = independent_projection(menu, audit, kept, PRIME, primary, begin + 25)
        pairs = check_clique(chosen, proof, ig, ia, PRIME)
        optimized = literal_witness(audit.rows, words, glyphs, actions, seed, PRIME, sorted(audit.alphabet))
        optimized_replay = grouped_replay(audit, {"deletions": mask, "witness": optimized})
        assert optimized_replay["distinct_physical_maps"] == len({shifts[a] for a in post})
        assert old_replay["decisions"][ordinal]["independent"]["distinct_physical_maps"] == len(
            set(shifts.values()))
        replay_cpu += process_time() - begin
        digest = input_to_native(ordinal, glyphs, actions, seed)
        payload = {"ordinal": ordinal, "mask": mask, "action_classes": len(actions),
                   "first_step_only": sorted(first_only), "identical_forms": len(actions) - len(representatives),
                   "chart_rank": rank, "variables": len({i for form in (*glyphs.values(), *actions.values())
                                                        for i in form}),
                   "projective_glyph_separations": len(separations),
                   "conflict_edges": sum(bin(row).count("1") for row in adjacency) // 2,
                   "clique": chosen, "clique_edges": proof, "replayed_pairs": pairs,
                   "maximum_claim_from_search": maximum, "clique_search_nodes": nodes,
                   "graph_sha256": graph_hash, "archived_repertoire": len(set(shifts.values())),
                   "first_step_optimized": len({shifts[a] for a in post}),
                   "archived_replay": old_replay["decisions"][ordinal]["independent"],
                   "native_input_sha256": digest}
        cases.append(payload)
        print(ordinal, {"mask": mask, "classes": len(actions), "variables": payload["variables"],
                        "clique": len(chosen), "edges": payload["conflict_edges"],
                        "archived": payload["archived_repertoire"]}, flush=True)
    save(RESULTS / "frontier.json", {"cases": cases, "archived_frontier": validation,
                                    "search_cpu": search_cpu, "replay_cpu": replay_cpu,
                                    "cap": CAP, "prime": PRIME})


def json_bytes(data):
    import json
    return json.dumps(data, separators=(",", ":")).encode()


def branch_stage(ordinal, seconds, seed_path):
    began = process_time()
    menu, audit, mask, kept, witness = setup_case(ordinal)
    projection = projected(menu, kept, PRIME, began + 20)
    words, glyphs, actions, _, _ = projection
    base = ledger()[ordinal]
    if len(base["clique"]) > CAP:
        print(ordinal, "CERTIFIED_CLIQUE", len(base["clique"]), flush=True)
        return
    if seed_path:
        warm = read_parameters(ordinal, seed_path)
    else:
        warm = chart_seed(menu, witness, actions, PRIME)
    decision = search(glyphs, actions, PRIME, CAP, warm, began + seconds, max_nodes=200_000,
                      priority=base["clique"])
    cpu = process_time() - began
    check_start = process_time()
    parameters, proof = decision.pop("parameters", None), decision.pop("proof", None)
    if decision["status"] == "FEASIBLE":
        candidate = literal_witness(audit.rows, words, glyphs, actions, parameters, PRIME, sorted(audit.alphabet))
        decision["witness"] = candidate
        decision["replay"] = check_witness(audit, mask, candidate)
    elif decision["status"] == "EXHAUSTED":
        _, ig, ia = independent_projection(menu, audit, kept, PRIME, projection, check_start + 75)
        decision["verified_nodes"] = verify(proof, ig, ia, PRIME, CAP, check_start + 75)
        name = f"branch_proof{ordinal}.json"
        target = RESULTS if len(json_bytes(proof)) < 900_000 else GENERATED
        save(target / name, proof)
        decision["proof"] = str((target / name).relative_to(ROOT))
        decision["proof_sha256"] = sha256((target / name).read_bytes()).hexdigest()
    decision.update(ordinal=ordinal, mask=mask, search_cpu=cpu, replay_cpu=process_time() - check_start)
    save(RESULTS / f"branch{ordinal}.json", decision)
    print(ordinal, decision["status"], decision["nodes"], cpu, flush=True)


def read_parameters(ordinal, path):
    variables = load(GENERATED / f"variables{ordinal}.json")
    lines = path.read_text().splitlines()
    values = list(map(int, lines[-1].split()))
    assert len(variables) == len(values) and all(0 <= v < PRIME for v in values)
    return dict(zip(variables, values))


def check_witness(audit, mask, witness):
    selection = {"deletions": mask, "witness": witness}
    position = audit.witness(selection)
    literal = grouped_replay(audit, selection)
    assert position["observations"] == literal["deck_reads"] == 1027
    assert literal["reachable_orbit_size"] == 83
    return {"position": position, "literal": literal}


def construction_stage(ordinal, candidate_path, output):
    started = process_time()
    menu, audit, mask, kept, _ = setup_case(ordinal)
    words, glyphs, actions, _, _ = projected(menu, kept, PRIME, started + 30)
    parameters = read_parameters(ordinal, candidate_path)
    repertoire = len({value(r, parameters, PRIME) for r in actions.values()})
    cells = Counter((p, value(row, parameters, PRIME)) for (p, _), row in glyphs.items())
    collisions = sum(n * (n - 1) // 2 for n in cells.values())
    parsed = candidate_path.read_text().splitlines()
    expected_size, expected_collisions, cpu, iterations = parsed[0].split()
    assert (repertoire, collisions) == (int(expected_size), int(expected_collisions))
    result = {"mask": mask, "ordinal": ordinal, "repertoire": repertoire, "collisions": collisions,
              "search_cpu": float(cpu), "iterations": int(iterations), "status": "UNKNOWN"}
    if not collisions:
        witness = literal_witness(audit.rows, words, glyphs, actions, parameters, PRIME, sorted(audit.alphabet))
        result["replay"] = check_witness(audit, mask, witness)
        result["witness"] = witness
        if repertoire <= CAP:
            result["status"] = "FEASIBLE"
    result["replay_cpu"] = process_time() - started
    save(RESULTS / output, result)
    print(ordinal, result["status"], repertoire, collisions, flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("controls", "frontier", "branch", "chart"))
    parser.add_argument("--ordinal", type=int)
    parser.add_argument("--seconds", type=int, default=150)
    parser.add_argument("--candidate")
    parser.add_argument("--output")
    args = parser.parse_args()
    if args.stage == "controls":
        began, wall = process_time(), monotonic()
        report = qualify()
        report.update(cpu=process_time() - began, wall=monotonic() - wall)
        save(RESULTS / "controls.json", report)
        print("qualified", report["cpu"], len(report["tiny"]["cases"]), len(report["full_size"]))
    elif args.stage == "frontier":
        stage_frontier()
    elif args.stage == "branch":
        resource.setrlimit(resource.RLIMIT_CPU, (args.seconds + 85, args.seconds + 85))
        branch_stage(args.ordinal, args.seconds, GENERATED / args.candidate if args.candidate else None)
    else:
        construction_stage(args.ordinal, GENERATED / args.candidate, args.output)


if __name__ == "__main__":
    main()
