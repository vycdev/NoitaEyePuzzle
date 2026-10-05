import itertools
import json
import random
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
BIT_U_OUT, BIT_U_IN, BIT_V_OUT, BIT_V_IN = 1, 2, 4, 8


def interval_q(m, width, offset, add_zero=False):
    q = {(offset + j) % m for j in range(width)}
    if add_zero:
        q.add(0)
    return frozenset(q)


def can_match(domains):
    """Exact augmenting-path matching from witness labels into residues."""
    order = sorted(range(len(domains)), key=lambda i: domains[i].bit_count())
    owner = {}
    def augment(i, seen):
        mask = domains[i]
        while mask:
            bit = mask & -mask
            mask -= bit
            y = bit.bit_length() - 1
            if y in seen:
                continue
            seen.add(y)
            if y not in owner or augment(owner[y], seen):
                owner[y] = i
                return True
        return False
    return all(augment(i, set()) for i in order)


def pair_possible(m, q, edges, u, v):
    # Each edge incident to either anchor contributes one exact interval
    # translate restriction to a witness coordinate y=x[w]-x[u].
    witnesses = {}
    uv = (u, v) in edges
    vu = (v, u) in edges
    for a, b in edges:
        if a == u and b not in (u, v):
            witnesses.setdefault(b, 0); witnesses[b] |= BIT_U_OUT
        if b == u and a not in (u, v):
            witnesses.setdefault(a, 0); witnesses[a] |= BIT_U_IN
        if a == v and b not in (u, v):
            witnesses.setdefault(b, 0); witnesses[b] |= BIT_V_OUT
        if b == v and a not in (u, v):
            witnesses.setdefault(a, 0); witnesses[a] |= BIT_V_IN
    patterns = list(witnesses.values())
    for d in range(1, m):
        if uv and d not in q:
            continue
        if vu and (-d) % m not in q:
            continue
        domains = []
        for pattern in patterns:
            mask = 0
            for y in range(m):
                if y in (0, d):
                    continue  # injectivity from both anchor labels
                good = True
                if pattern & BIT_U_OUT and y not in q: good = False
                if pattern & BIT_U_IN and (-y) % m not in q: good = False
                if pattern & BIT_V_OUT and (y-d) % m not in q: good = False
                if pattern & BIT_V_IN and (d-y) % m not in q: good = False
                if good: mask |= 1 << y
            if not mask:
                break
            domains.append(mask)
        else:
            if can_match(domains):
                return True
    return False


def offset_survives(m, q, edges, n):
    # Every unordered anchor pair must admit some relative coordinate offset d.
    # Pairs with no incident edges are vacuous and omitted.
    active = set()
    for a, b in edges:
        for anchor, other in ((a, b), (b, a)):
            active.add(anchor)
    active = sorted(active)
    for i, u in enumerate(active):
        for v in active[i+1:]:
            involved = any((a == u or b == u or a == v or b == v) for a, b in edges)
            if involved and not pair_possible(m, q, edges, u, v):
                return False
    return True


def screen_all_offsets(m, width, edges, n, add_zero=False):
    return [a for a in range(m) if offset_survives(m, interval_q(m, width, a, add_zero), edges, n)]


def exact_assignment_exists(m, width, edges, n, offset, add_zero=False):
    q = interval_q(m, width, offset, add_zero)
    for coords in itertools.permutations(range(m), n):
        if coords[0] != 0:
            continue
        if all((coords[v] - coords[u]) % m in q for u, v in edges):
            return coords
    return None


def exact_any_interval(m, width, edges, n, add_zero=False):
    return [a for a in range(m) if exact_assignment_exists(m, width, edges, n, a, add_zero) is not None]


def full_plant(seed, interval_offset, add_zero):
    m, width, n = 83, 30, 83
    rng = random.Random(seed)
    coords = list(range(m)); rng.shuffle(coords)
    label_at = {x: i for i, x in enumerate(coords)}
    q = interval_q(m, width, interval_offset, add_zero)
    steps = [x for x in q if x != 0]
    edges = set()
    for u in range(n):
        for step in rng.sample(steps, 2):
            v = label_at[(coords[u] + step) % m]
            edges.add((u, v))
    return {"seed": seed, "coords": coords, "edges": sorted([list(e) for e in edges]), "q": sorted(q), "interval_offset": interval_offset, "add_zero": add_zero}


def find_proper_hall_fixture():
    # Search a frozen bounded synthetic menu for two identical singleton
    # witness domains plus a third domain making the total union size >=3.
    # This demonstrates a proper Hall subset missed by union-size alone.
    for m in range(5, 13):
        for width in range(2, min(5, m-1)+1):
            for a in range(m):
                q = interval_q(m, width, a, False)
                for d in range(1, m):
                    all_domains = {}
                    for p in range(1, 16):
                        vals = []
                        for y in range(m):
                            if y in (0, d): continue
                            good = True
                            if p & BIT_U_OUT and y not in q: good = False
                            if p & BIT_U_IN and (-y) % m not in q: good = False
                            if p & BIT_V_OUT and (y-d) % m not in q: good = False
                            if p & BIT_V_IN and (d-y) % m not in q: good = False
                            if good: vals.append(y)
                        all_domains[p] = vals
                    for p, vals in all_domains.items():
                        if len(vals) != 1: continue
                        for r, vals2 in all_domains.items():
                            if len(set(vals + vals2)) < 2: continue
                            if len(vals2) < 2: continue
                            union = set(vals + vals2)
                            if len(union) >= 3:
                                return {"m":m,"width":width,"interval_offset":a,"d":d,"pattern_singleton":p,"pattern_wide":r,"domain_singleton":vals,"domain_wide":vals2,"union_size":len(union)}
    return None


def tiny_exhaustive():
    m, width = 5, 2
    graphs = 0; exact_cases = 0; false_reject_offsets = 0; filters_rejecting_infeasible = 0
    for n in (1, 2, 3):
        arcs = tuple(itertools.product(range(n), repeat=2))
        for mask in range(1 << len(arcs)):
            edges = frozenset(e for i, e in enumerate(arcs) if mask >> i & 1)
            graphs += 1
            for add_zero in (False, True):
                exact = exact_any_interval(m, width, edges, n, add_zero)
                survivors = screen_all_offsets(m, width, edges, n, add_zero)
                exact_cases += bool(exact)
                if set(exact) - set(survivors):
                    false_reject_offsets += 1
                if not exact and not survivors:
                    filters_rejecting_infeasible += 1
    return {"m":m,"width":width,"graphs":graphs,"include_zero_variants":2,"exact_feasible_graph_variants":exact_cases,"false_rejected_exact_offset_sets":false_reject_offsets,"infeasible_variants_rejected_all_offsets":filters_rejecting_infeasible}


def main():
    t0 = time.monotonic()
    tiny = tiny_exhaustive()
    plants = [full_plant(2026100511, 11, False), full_plant(2026100512, 25, True)]
    plant_results = []
    for plant in plants:
        edges = frozenset(tuple(e) for e in plant["edges"])
        survivors = screen_all_offsets(83, 30, edges, 83, plant["add_zero"])
        true_offset_survives = plant["interval_offset"] in survivors
        all_edges_planted = all((plant["coords"][v]-plant["coords"][u]) % 83 in plant["q"] for u,v in edges)
        plant_results.append({"seed":plant["seed"],"edge_count":len(edges),"planted_offset":plant["interval_offset"],"optional_zero":plant["add_zero"],"surviving_offsets":survivors,"true_offset_survives":true_offset_survives,"all_edges_literal_valid":all_edges_planted})
    hall = find_proper_hall_fixture()
    result = {"status":"PASS_SYNTHETIC_ONLY" if tiny["false_rejected_exact_offset_sets"] == 0 and all(p["true_offset_survives"] and p["all_edges_literal_valid"] for p in plant_results) else "FAIL","tiny_exhaustive":tiny,"full_size_plants":plant_results,"proper_hall_fixture":hall,"elapsed_seconds":round(time.monotonic()-t0,3),"interpretation":"The two-anchor matching condition is necessary: every valid injective coordinate map supplies distinct witness residues in the computed domains. It is a local filter only and may retain infeasible graphs; no actual graph was tested."}
    (ROOT/"results"/"wheel_interval_pair_design_v1"/"result.json").write_text(json.dumps(result,indent=2)+"\n",encoding="utf-8")
    print(json.dumps(result,indent=2))
    if result["status"] != "PASS_SYNTHETIC_ONLY": raise SystemExit(1)

if __name__ == "__main__": main()

