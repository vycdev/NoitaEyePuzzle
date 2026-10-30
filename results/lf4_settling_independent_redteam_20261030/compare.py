#!/usr/bin/env python3
"""POST-SEAL carrier comparison; imports only our frozen independent engine."""
import sys
sys.dont_write_bytecode = True
import argparse
from pathlib import Path
import redteam as rt

PRODUCER = rt.BASE.parent / "lf4_settling_graph_extension_20261030"


def compare(own, out):
    rt.check_clock("post_seal_canonical_comparison")
    assert rt.sha(rt.BASE/"redteam.py") == rt.read(rt.BASE/"FREEZE.json")["code_sha256"]
    assert rt.sha(own/"SCIENCE_SEAL.json") == rt.sha(rt.BASE/"OWN_SCIENCE_SEAL.json")
    listed = rt.read(PRODUCER/"GENERATED_MANIFEST.json")["files"]
    accessed = {}

    def carrier(relative):
        assert relative in listed
        path = PRODUCER/relative
        record = dict(bytes=path.stat().st_size, sha256=rt.sha(path))
        assert record == listed[relative]
        accessed[relative] = record
        return rt.read(path)

    comparisons = {}
    for n, a in rt.CELLS:
        name = f"N{n}_A{a}"
        graph = rt.read(own/name/"GRAPH.json")
        ours = rt.read(own/name/"CERTIFICATE.json")
        summary = rt.verify_bundle(own/name)
        other = carrier(f"generated/main/{name}/GRAPH.json")
        cert = carrier(f"generated/main/{name}/CERTIFICATES.json")
        report = carrier(f"generated/main/{name}/SUMMARY.json")
        assert other["complete"] is True and other["stop"] is None
        assert other["key"]["N"] == n and other["key"]["A"] == a
        assert other["key"]["guard"] is True and other["key"]["mode"] == "LF4"
        assert other["key"]["U"] == [list(rt.inv(u)) for u in rt.location_actions(n, a)]
        index = {rt.frozen(s): v for v, s in enumerate(graph["states"])}
        other_states = [rt.frozen(node["state"]) for node in other["nodes"]]
        assert len(other_states) == len(set(other_states)) == len(index)
        assert set(other_states) == set(index)
        renumber = {v: index[s] for v, s in enumerate(other_states)}
        roots = [renumber[r["node"]] for r in other["roots"]]
        assert roots == graph["roots"]
        words = list(__import__("itertools").product(range(a), repeat=2))
        assert [(tuple(r["left"]), tuple(r["right"])) for r in other["roots"]] == [
            (left, right) for left in words for right in words]
        own_edges = set(tuple(e) for e in graph["edges"])
        other_edges = []
        for v, node in enumerate(other["nodes"]):
            assert type(node["C"]) is bool
            assert node["C"] == rt.compatible(other_states[v])
            assert sorted(e[0] for e in node["edges"]) == list(range(a))
            for letter, target, x, y in node["edges"]:
                other_edges.append((renumber[v], letter, renumber[target], x, y))
        assert len(other_edges) == len(set(other_edges)) == len(own_edges)
        assert set(other_edges) == own_edges
        canonical_parts = lambda parts: sorted(sorted(renumber[v] for v in c) for c in parts)
        assert canonical_parts(cert["components"]) == ours["components"]
        adj = rt.rows(graph)
        flags = rt.c_flags(graph)
        assert canonical_parts(cert["non_C_components"]) == rt.kosaraju(
            adj, [v for v in range(len(adj)) if not flags[v]])
        own_maps = {tuple(x["component"]): x["mapping"] for x in ours["cyclic_maps"]}
        assert len(cert["cyclic_maps"]) == len(own_maps)
        for entry in cert["cyclic_maps"]:
            part = tuple(sorted(renumber[v] for v in entry["part"]))
            assert part in own_maps
            full_map, partial = entry["map"], own_maps[part]
            assert sorted(full_map) == list(range(n))
            assert all(y == -1 or full_map[x] == y for x, y in enumerate(partial))
            inside = set(part)
            assert all(full_map[e[3]] == e[4] for v in part for e in adj[v] if e[2] in inside)
        assert cert["status"] == summary["status"] == "COMPLETE"
        assert cert["C_entrance"]["holds"] == summary["C_entrance"]
        assert cert["eventual"]["holds"] == summary["eventual"]
        assert cert["uniform"]["holds"] == summary["uniform"]
        for key in ("C_bound", "C_entrance", "C_states", "components",
                    "conflicting_cyclic_components", "cyclic_non_C", "edges", "eventual",
                    "expanded", "roots", "states", "status", "uniform", "uniform_bound"):
            assert report[key] == summary[key]

        def witness_check(witness, non_c=False):
            w = {key: witness[key] for key in ("root", "stem", "entry", "cycle")}
            w["root"], w["entry"] = renumber[w["root"]], renumber[w["entry"]]
            assert rt.frozen(witness["entry_state"]) == rt.frozen(graph["states"][w["entry"]])
            rt.validate_lasso(graph, w, non_c=non_c)
            for field, word in (("stem_trace", w["stem"]), ("two_laps", w["cycle"]*2)):
                trace = witness[field]
                assert len(trace) == len(word)
                v = w["root"] if field == "stem_trace" else w["entry"]
                for letter, record in zip(word, trace):
                    assert renumber[record["node"]] == v
                    assert rt.frozen(record["state"]) == rt.frozen(graph["states"][v])
                    edge = adj[v][letter]
                    assert record["edge"] == [letter, witness_target(other, v, letter, renumber), *edge[3:]]
                    v = edge[2]
            return w

        c_lasso = witness_check(cert["C_entrance"]["witness"], True)
        u_lasso = witness_check(cert["uniform"]["witness"])
        exit_word = cert["uniform"]["conflict_suffix"]["word"]
        exit_receipts = []
        for k in (0, 1, 2, 5):
            v, _, _ = rt.replay(graph, u_lasso["root"], u_lasso["stem"] + u_lasso["cycle"]*k, True)
            assert v == u_lasso["entry"]
            _, arrows, _ = rt.replay(graph, v, exit_word, True)
            assert any((x == z) != (y == w) for x, y in arrows for z, w in arrows)
            exit_receipts.append(dict(k=k, exit_arrows=arrows))
        # Distinct cross-branch question: compute reachable-arrow unions per root.
        # This is explicitly post-seal supplementary comparison, never a substitute
        # for eventual-SCC or uniform-product reasoning.
        branch_maps, branch_conflicts = [], []
        for root in graph["roots"]:
            reached, todo = {root}, [root]
            while todo:
                for edge in adj[todo.pop()]:
                    if edge[2] not in reached:
                        reached.add(edge[2])
                        todo.append(edge[2])
            edges = [e for v in sorted(reached) for e in adj[v]]
            mapping, conflict = rt.injection(edges, n)
            branch_maps.append(mapping is not None)
            if conflict and not branch_conflicts:
                paths = []
                for edge in conflict:
                    _, stem = rt.shortest(adj, [root], edge[0])
                    word = stem + [edge[1]]
                    _, output, _ = rt.replay(graph, root, word, True)
                    assert output[-1] == edge[3:]
                    paths.append(dict(word=word, arrow=edge[3:]))
                branch_conflicts.append(dict(root=root, paths=paths))
        comparisons[name] = dict(states_equal=len(index), labelled_edges_equal=len(own_edges),
            ordered_roots_equal=len(roots), SCCs_equal=len(ours["components"]),
            cyclic_SCC_maps_checked=len(own_maps), all_C_flags_equal=True,
            all_three_verdicts_equal=True, producer_counterexamples_physically_verified=True,
            producer_C_witness_equal_to_ours=c_lasso == ours["C_lasso"],
            producer_uniform_witness_equal_to_ours=u_lasso == ours["uniform_lasso"] and exit_word == ours["uniform_exit"],
            uniform_exit_replays=exit_receipts,
            roots_admitting_one_map_across_all_branches=sum(branch_maps),
            branch_conflict_example=branch_conflicts)

    out.mkdir(parents=True, exist_ok=False)
    result = dict(status="REPLICATED_FINITE", producer_code_imported=False,
                  own_frozen_code_sha256=rt.sha(rt.BASE/"redteam.py"),
                  own_scientific_seal_sha256=rt.sha(own/"SCIENCE_SEAL.json"),
                  producer_manifest_sha256=rt.sha(PRODUCER/"GENERATED_MANIFEST.json"),
                  producer_reconstruction_sha256=rt.sha(PRODUCER/"RECONSTRUCTION.json"),
                  exact_producer_files_read=accessed, comparisons=comparisons)
    rt.write(out/"COMPARISON.json", result)
    lines = ["Independent sealed literal reconstruction: REPLICATED_FINITE.\n"]
    for name, item in comparisons.items():
        lines.append(f"{name}: {item['states_equal']} canonical states, {item['labelled_edges_equal']} "
                     f"labelled transitions, {item['ordered_roots_equal']} ordered roots, "
                     f"{item['SCCs_equal']} SCCs and {item['cyclic_SCC_maps_checked']} cyclic SCC maps agree. "
                     f"All three verdicts and physical counterexamples agree. "
                     f"{item['roots_admitting_one_map_across_all_branches']} roots admit one map across all branches.\n")
    (out/"COMPARISON_PROSE.txt").write_text("".join(lines))
    rt.write(out/"COMPARE_SEAL.json", rt.manifest(out))
    return result


def witness_target(other, own_source, letter, renumber):
    source = next(v for v, u in renumber.items() if u == own_source)
    return next(e[1] for e in other["nodes"][source]["edges"] if e[0] == letter)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--own", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--compare-first", type=Path)
    args = parser.parse_args()
    result = compare(args.own, args.out)
    if args.compare_first:
        assert rt.manifest(args.out) == rt.manifest(args.compare_first)
        rt.write(rt.BASE/"COMPARISON_RECONSTRUCTION.json", dict(
            all_comparison_bytes_identical=True, files=len(rt.manifest(args.out)),
            comparison_code_sha256=rt.sha(Path(__file__)),
            comparison_seal_sha256=rt.sha(args.out/"COMPARE_SEAL.json")))
    print(rt.json.dumps(dict(status=result["status"], cells={k: dict(states=v["states_equal"],
          edges=v["labelled_edges_equal"], branch_map_roots=v["roots_admitting_one_map_across_all_branches"])
          for k, v in result["comparisons"].items()})), flush=True)
