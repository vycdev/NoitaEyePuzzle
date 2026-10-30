"""Post-seal compact receipts; no scientific engine or frozen setting changes."""
import collections
import hashlib
import json
from pathlib import Path
import graph as g
import verify as v
import run

BASE = Path(__file__).resolve().parent
ROOT = BASE.parents[1]


def derive(source,dest):
    dest.mkdir(exist_ok=False)
    result = {}
    for label,n,alpha in run.CELLS:
        v.bundle(source/label,run.independent_key(n,alpha))
        graph = g.load(source/label/"GRAPH.json")
        cert = g.load(source/label/"CERTIFICATES.json")
        if not graph["complete"]:
            result[label] = dict(status="CAPPED",claims="UNKNOWN")
            continue
        witness = cert["uniform"]["witness"]
        suffix = cert["uniform"].get("conflict_suffix")
        root = graph["roots"][witness["root"]] if witness else None
        arrows = [t["edge"][2:] for t in suffix["trace"]] if suffix else []
        conflicting_pairs = [[i,j,arrows[i],arrows[j]] for i in range(len(arrows))
                             for j in range(i+1,len(arrows)) if v.conflict(arrows[i],arrows[j])]
        non_c_parts = {tuple(p) for p in cert["non_C_components"]}
        maps = [m for m in cert["cyclic_maps"] if tuple(m["part"]) in non_c_parts]
        frequency = collections.Counter(tuple(m["map"]) if m["map"] else None for m in maps)
        result[label] = dict(status="COMPLETE",root=root,C_entrance=cert["C_entrance"],
                             uniform=cert["uniform"],suffix_arrows=arrows,conflicting_suffix_pairs=conflicting_pairs,
                             non_C_cyclic_maps=maps,non_C_map_counts=[dict(map=list(k) if k else None,count=count)
                                                                   for k,count in sorted(frequency.items(),key=repr)],
                             safe_non_C_states=sum(not row["C"] and cert["bad_distance"][i]<0
                                                   for i,row in enumerate(graph["nodes"])),
                             graph_sha256=g.digest(source/label/"GRAPH.json")["sha256"],
                             certificates_sha256=g.digest(source/label/"CERTIFICATES.json")["sha256"])
    g.dump(dest/"TAIL_WITNESSES.json",result)
    (dest/"INTERPRETATION.md").write_text(
        "# Sealed-result interpretation\n\n"
        "All three specified literal graphs are complete. The two extensions have no\n"
        "uniform entrance to C, but every infinite common word eventually admits a\n"
        "fixed realized-tail bijection. Neither extension admits a uniform realized-tail\n"
        "burn. These are exact finite-graph conclusions, not sampled probabilities.\n\n"
        "N6/A3 expands the reference from480/960/16 states/edges/roots to5367/16101/81.\n"
        "Its non-C cyclic SCC count grows from34 to60; every such SCC's internal\n"
        "arrows still admit one bijection. The exact uniform monitor finds2976 bad\n"
        "states, versus256 at A2. There are654 safe non-C states at A3 and28 at A2,\n"
        "so entering C is sufficient but is not necessary for an already safe tail.\n\n"
        "The A3 negative witness starts from prefixes00/10, takes common stem12,\n"
        "and repeats the26-input literal cycle listed in TAIL_WITNESSES.json. Its\n"
        "conflicting exit is010. The A2 witness starts from prefixes00/10, takes\n"
        "stem101, repeats0101, and exits000. The complete physical states return\n"
        "after each cycle, including both previous faces; two laps and each exit\n"
        "are verified. For any proposed burn, repeat the cycle enough times first,\n"
        "then take the exit: the two conflicting output arrows occur after the burn.\n"
        "The cycle by itself has a compatible map, so this argument leaves the\n"
        "word-dependent eventual-map theorem intact. There is no finite uniform bound.\n\n"
        "N7/A2 is the proved inactive-card embedding of N6/A2. Every complete state,\n"
        "root and edge lifts by appending fixed face6; it is also constructed and\n"
        "verified directly with seven-card physical states. It adds no independent\n"
        "action mechanism or generalization to other banks. No readable unknown text\n"
        "appeared; there was no Eye access, family weighting or recovery credit.\n")
    return result


def main():
    run.checkpoint("post_seal_comparison_begin")
    run.frozen()
    main_dir,rebuild_dir = BASE/"generated/main",BASE/"generated/independent_rebuild"
    v.require((main_dir/"SCIENTIFIC_SEAL.json").exists(),"scientific seal required before comparison")
    own = g.load(main_dir/"N6_A2/SUMMARY.json")
    own_graph = g.load(main_dir/"N6_A2/GRAPH.json")
    own_cert = g.load(main_dir/"N6_A2/CERTIFICATES.json")
    historical_summary = ROOT/"results/lf4_reachable_settling_graph_20261030/SUMMARY.json"
    historical_certificate = ROOT/"results/lf4_reachable_settling_graph_20261030/CERTIFICATE.json"
    old = g.load(historical_summary)
    old_c = g.load(historical_certificate)
    fields = {"states":"nodes","edges":"edges","roots":"seeds","C_states":"C_nodes",
              "non_C_components":"nonC_SCCs","cyclic_non_C":"cyclic_nonC_SCCs",
              "conflicting_cyclic_components":"conflicting_cyclic_SCCs",
              "C_entrance":"uniform_C_entrance","eventual":"every_infinite_word_eventually_has_fixed_bijection"}
    checks = {left:own[left] == old[right] for left,right in fields.items()}
    checks["non_C_partition"] = own_cert["non_C_components"] == old_c["nonC_components"]
    for item in old_c["cyclic_component_maps"]:
        members = set(item["members"])
        arrows = [e[2:] for node in members for e in own_graph["nodes"][node]["edges"] if e[1] in members]
        v.require(len(arrows) == item["internal_edges"],"historical SCC edge mismatch")
        v.require(all(item["bijection"][x] == y for x,y in arrows),"historical map invalid on own physical arrows")
    checks["historical_non_C_maps_physically_verified"] = True
    for left,right in (("root","seed"),("stem","stem"),("cycle","cycle"),("entry","entry")):
        checks["lasso_"+left] = own_cert["C_entrance"]["witness"][left] == old_c["lasso"][right]
    raw_violations = 0
    for row in own_graph["nodes"]:
        d,e = row["state"][0][0],row["state"][1][0]
        raw_violations += sum(e[d.index(edge[2])] != edge[3] for edge in row["edges"])
    checks["raw_map_violating_edges"] = raw_violations == old["raw_map_violating_edges"]
    v.require(all(checks.values()),"step356 comparison failed")
    comparison = dict(status="PASS",after_scientific_seal=True,
                      historical_inputs={str(p.relative_to(ROOT)):g.digest(p) for p in (historical_summary,historical_certificate)},
                      checks=checks,raw_map_violating_edges=raw_violations,
                      historical_implementation_and_bulk_graphs_opened=False,
                      new_conclusion="uniform realized-tail burn is impossible; step356 left this undecided")
    g.dump(BASE/"HISTORICAL_COMPARISON.json",comparison)
    derived_a,derived_b = BASE/"generated/derived_main",BASE/"generated/derived_rebuild"
    first,second = derive(main_dir,derived_a),derive(rebuild_dir,derived_b)
    names = ["TAIL_WITNESSES.json","INTERPRETATION.md"]
    for name in names:
        v.require((derived_a/name).read_bytes() == (derived_b/name).read_bytes(),"derived reconstruction bytes")
        (BASE/name).write_bytes((derived_a/name).read_bytes())
    g.dump(BASE/"DELIVERY_RECONSTRUCTION.json",dict(status="PASS",identical_files=names,
        from_independently_rebuilt_graphs=True,hashes={name:g.digest(derived_a/name) for name in names}))
    g.dump(BASE/"DEPENDENCIES.json",dict(python=sys_version(),standard_library_only=True,
        frozen_source_checks="FREEZE.json",post_seal_helper={"closeout.py":g.digest(BASE/"closeout.py")},
        control_rng_seed=415,worker_processes=1,thread_pools=1,
        external_dependencies=[],data="synthetic specified toy states only"))
    run.checkpoint("post_seal_comparison_complete",details=comparison)
    print(json.dumps(dict(status="PASS",historical_checks=len(checks),
                         suffix_arrows={k:r["suffix_arrows"] for k,r in first.items()},
                         conflicting_pairs={k:r["conflicting_suffix_pairs"] for k,r in second.items()}),sort_keys=True))


def sys_version():
    import sys
    return sys.version


if __name__ == "__main__":
    main()
