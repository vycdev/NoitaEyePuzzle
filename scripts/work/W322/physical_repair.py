"""Minimum shared physical erasures for a nominated pointwise-fixed pool."""

import argparse
from collections import defaultdict, deque
from functools import lru_cache
from itertools import product
import json
import random
import resource
import time
import warnings

from minimax import Bounds, LinearConstraint, linprog, matrix, milp, np
from screen import ANCHOR, RESULTS, SIZE, eyes, save, utc
from stationary import labels, popcount

CAP = 90
BLOCK = 12
DENOMINATOR = 1_000_000
SEED = 2026120432211


def physical_geometry(catalogue):
    record = {}
    for entry in catalogue:
        for cell in entry["cells"]:
            key = cell["panel"], cell["body"]
            value = cell["label"], cell["trigram"], cell["eyes"], cell["digits"]
            assert record.setdefault(key, value) == value
    positions = sorted(record)
    by_address = {key: i for i, key in enumerate(positions)}
    tokens = [record[k][0] for k in positions]
    rows = defaultdict(list)
    for entry in catalogue:
        u, v = (by_address[c["panel"], c["body"]] for c in entry["cells"])
        rows[entry["row"]].append((entry["offset"], u, v))
    edges = sorted({tuple(sorted((u, v))) for row in rows.values()
                    for _, u, v in row if tokens[u] != tokens[v]})
    assert all(u != v for u, v in edges)
    return positions, tokens, dict(rows), edges


def connected(count, edges):
    nbor = [[] for _ in range(count)]
    for u, v in edges:
        nbor[u].append(v)
        nbor[v].append(u)
    visited = set()
    for start in range(count):
        if start in visited or not nbor[start]:
            continue
        queue = deque([start])
        visited.add(start)
        vertices = []
        while queue:
            u = queue.popleft()
            vertices.append(u)
            for v in sorted(nbor[u]):
                if v not in visited:
                    visited.add(v)
                    queue.append(v)
        yield tuple(vertices)


def minimum_marks(tokens, edges, pool):
    fixed = set(pool)
    required = [(u, v) for u, v in edges if tokens[u] in fixed or tokens[v] in fixed]
    answer = set()
    for component in connected(len(tokens), required):
        index = {x: i for i, x in enumerate(component)}
        local = [(index[u], index[v]) for u, v in required if u in index]
        cover = [0] * len(component)
        for i, (u, v) in enumerate(local):
            cover[u] |= 1 << i
            cover[v] |= 1 << i

        @lru_cache(maxsize=None)
        def branch(pending):
            if not pending:
                return ()
            u, v = max((local[i] for i in labels(pending)),
                       key=lambda e: popcount((cover[e[0]] | cover[e[1]]) & pending))
            options = ((component[x], *branch(pending & ~cover[x])) for x in (u, v))
            return min(options, key=lambda a: (len(a), a))

        answer.update(branch((1 << len(local)) - 1))
    assert all(u in answer or v in answer for u, v in required)
    return answer


def optimize_upper(tokens, edges, size, need, anchor, cap, seconds):
    count = len(tokens)
    columns = size + count
    spec = [[(i, 1) for i in range(size)], [(size + i, 1) for i in range(count)]]
    lower = [need, -np.inf]
    upper = [need, cap]
    if anchor is not None:
        spec.append([(anchor, 1)])
        lower.append(1)
        upper.append(1)
    for u, v in edges:
        for label in (tokens[u], tokens[v]):
            spec.append([(label, 1), (size + u, -1), (size + v, -1)])
            lower.append(-np.inf)
            upper.append(0)
    objective = np.concatenate((np.zeros(size), np.ones(count)))
    options = {"time_limit": seconds, "mip_rel_gap": 0.0, "threads": 1}
    with warnings.catch_warnings():
        warnings.filterwarnings("ignore", message="Unrecognized options detected")
        result = milp(objective, integrality=np.ones(columns),
                      constraints=LinearConstraint(matrix(spec, columns), lower, upper),
                      bounds=Bounds(np.zeros(columns), np.ones(columns)), options=options)
    pool = None
    if result.x is not None:
        pool = {i for i in range(size) if result.x[i] > .5}
        assert len(pool) == need and (anchor is None or anchor in pool)
    return pool, {"status": int(result.status), "message": str(result.message),
                  "reported_objective": result.fun, "reported_dual_bound": result.get("mip_dual_bound")}


def chunks(tokens, edges):
    partitions = [component[i:i + BLOCK] for component in connected(len(tokens), edges)
                  for i in range(0, len(component), BLOCK)]
    contained = {}
    for j, part in enumerate(partitions):
        for v in part:
            assert v not in contained
            contained[v] = j
    local = [[] for _ in partitions]
    omitted = 0
    for u, v in edges:
        if contained[u] != contained[v]:
            omitted += 1
        else:
            local[contained[u]].append((u, v))
    return list(zip(partitions, local)), omitted


def mark_options(tokens, block, edges, forced):
    local_index = {v: i for i, v in enumerate(block)}
    all_labels = set(tokens[v] for v in block)
    local_tokens = sum(1 << x for x in all_labels)
    edge_types = [((1 << local_index[u]) | (1 << local_index[v]),
                   (1 << tokens[u]) | (1 << tokens[v])) for u, v in edges]
    options = {}
    for mark in range(1 << len(block)):
        banned = 0
        for physical, glyph in edge_types:
            if not mark & physical:
                banned |= glyph
        if banned & forced:
            continue
        allowed = local_tokens & ~banned
        cost = popcount(mark)
        options[allowed] = min(options.get(allowed, cost), cost)
    return options, sorted(all_labels)


def lower_certificate(tokens, edges, size, need, anchor, *, included=(), omitted=(), advise=False):
    selected = set(included) | ({anchor} if anchor is not None else set())
    eligible = set(range(size)) - selected - set(omitted)
    forced = sum(1 << x for x in selected)
    assert not selected.intersection(omitted) and 0 <= need - len(selected) <= len(eligible)
    parts, ignored = chunks(tokens, edges)
    cols = size
    objective = [0] * size
    equalities = [[(x, 1) for x in sorted(eligible)]]
    equality_rhs = [need - len(selected)]
    inequalities = []
    charge_refs = []
    for block, local_edges in parts:
        opts, local_labels = mark_options(tokens, block, local_edges, forced)
        option_columns = []
        for mask, cost in opts.items():
            option_columns.append((mask, cols))
            objective.append(cost)
            cols += 1
        equalities.append([(i, 1) for _, i in option_columns])
        equality_rhs.append(1)
        refs = {}
        for label in local_labels:
            if label not in eligible:
                continue
            mask = 1 << label
            refs[label] = len(inequalities)
            inequalities.append([(label, 1)] + [(c, -1) for m, c in option_columns if m & mask])
        charge_refs.append(refs)
    with warnings.catch_warnings():
        warnings.filterwarnings("ignore", message="Unrecognized options detected")
        inequalities_matrix = matrix(inequalities, cols) if inequalities else None
        result = linprog(objective, A_eq=matrix(equalities, cols), b_eq=equality_rhs,
                         A_ub=inequalities_matrix, b_ub=np.zeros(len(inequalities)) if inequalities else None,
                         bounds=(0, 1), method="highs", options={"threads": 1})
    assert result.success, result.message

    certificate = []
    for (block, _), refs in zip(parts, charge_refs):
        charges = {}
        for label, i in refs.items():
            allocation = max(0, int(-result.ineqlin.marginals[i] * DENOMINATOR))
            if allocation:
                charges[label] = allocation
        certificate.append({"physical_indices": block,
                            "charges": [[v, w] for v, w in sorted(charges.items())]})
    output = {"partition": certificate, "ignored_cross_chunk_edges": ignored,
              "continuous_lp_objective": float(result.fun)}
    if advise:
        return output, {x: float(result.x[x]) for x in eligible}
    return output


def replay_lower(tokens, edges, size, need, anchor, certificate, *, included=(), omitted=()):
    selected = set(included) | ({anchor} if anchor is not None else set())
    available = set(range(size)) - selected - set(omitted)
    assert not selected.intersection(omitted) and 0 <= need - len(selected) <= len(available)
    occupied = set()
    label_charges = [0] * size
    potentials = []
    scope = set()
    enumerated = 0
    for item in certificate["partition"]:
        part = item["physical_indices"]
        assert 1 <= len(part) <= BLOCK and len(set(part)) == len(part)
        assert all(0 <= v < len(tokens) for v in part) and not occupied.intersection(part)
        occupied.update(part)
        local = [(u, v) for u, v in edges if u in part and v in part]
        scope.update(local)
        charges = dict(item["charges"])
        assert len(charges) == len(item["charges"])
        assert set(charges) <= {tokens[v] for v in part} & available
        for label, g in charges.items():
            assert type(g) is int and g >= 0
            label_charges[label] += g
        best = None
        for mask in range(1 << len(part)):
            marked = {v for i, v in enumerate(part) if mask & (1 << i)}
            unallowed = set()
            for u, v in local:
                if u not in marked and v not in marked:
                    unallowed.update((tokens[u], tokens[v]))
            if selected & unallowed:
                continue
            score = DENOMINATOR * len(marked) - sum(g for l, g in charges.items() if l not in unallowed)
            if best is None or score < best:
                best = score
            enumerated += 1
        assert best is not None
        potentials.append(best)
    assert len(edges) - len(scope) == certificate["ignored_cross_chunk_edges"]
    assert occupied == {i for e in edges for i in e}
    eligible = sorted(g for l, g in enumerate(label_charges) if l in available)
    numerator = sum(potentials) + sum(eligible[:need - len(selected)])
    lower = (numerator + DENOMINATOR - 1) // DENOMINATOR
    return {"numerator": numerator, "denominator": DENOMINATOR, "lower": lower,
            "certified_components": len(potentials), "largest_chunk": max(
                (len(i["physical_indices"]) for i in certificate["partition"]), default=0),
            "enumerated_local_options": enumerated, "potentials": potentials}


def replay_maps(tokens, rows, size, fixed, marks):
    outcome = {}
    for row_id, row in rows.items():
        p = {x: x for x in fixed}
        dropped = []
        for offset, u, v in row:
            if u in marks or v in marks:
                dropped.append(offset)
            else:
                assert p.setdefault(tokens[u], tokens[v]) == tokens[v]
        assert len(p) == len(set(p.values()))
        missing = sorted(set(range(size)) - p.keys())
        remaining = sorted(set(range(size)) - set(p.values()))
        p.update(zip(missing, remaining))
        perm = [p[x] for x in range(size)]
        assert sorted(perm) == list(range(size)) and all(perm[x] == x for x in fixed)
        assert all(perm[tokens[u]] == tokens[v] for i, u, v in row if i not in dropped)
        outcome[row_id] = {"erased_offsets": dropped, "permutation": perm}
    return outcome


def exact_oracle(tokens, edges, size, need, anchor):
    best = len(tokens)
    for selected in range(1 << size):
        if popcount(selected) != need or (anchor is not None and not selected & (1 << anchor)):
            continue
        fixed = set(labels(selected))
        for mask in range(1 << len(tokens)):
            count = popcount(mask)
            if count >= best:
                continue
            if all(tokens[u] not in fixed and tokens[v] not in fixed or
                   mask & ((1 << u) | (1 << v)) for u, v in edges):
                best = count
    return best


def trial(tokens, edges, size, need, anchor, fallback, seconds):
    assert len(fallback) == need and (anchor is None or anchor in fallback)
    upper = minimum_marks(tokens, edges, fallback)
    candidate, numeric = optimize_upper(tokens, edges, size, need, anchor, len(upper), seconds)
    pool = fallback
    if candidate is not None:
        marks = minimum_marks(tokens, edges, candidate)
        if len(marks) <= len(upper):
            upper = marks
            pool = candidate
    certificate = lower_certificate(tokens, edges, size, need, anchor)
    proof = replay_lower(tokens, edges, size, need, anchor, certificate)
    assert proof["lower"] <= len(upper)
    return {"upper": len(upper), "pool": sorted(pool), "physical_indices": sorted(upper),
            "rational_replay": proof, "lp_certificate": certificate, "numeric": numeric}


def qualify():
    rng = random.Random(SEED)
    assert minimum_marks([0, 1, 0], [(0, 1), (0, 1), (1, 2)], {1}) == {1}
    assert len(minimum_marks([0, 1, 2], [(0, 1), (1, 2), (0, 2)], {0, 1, 2})) == 2
    exact_lp = 0
    for i in range(64):
        size = 2 + i % 5
        count = size + i % 3
        tokens = list(range(size)) + [rng.randrange(size) for _ in range(count - size)]
        rng.shuffle(tokens)
        edges = [(u, v) for u in range(count) for v in range(u + 1, count)
                 if tokens[u] != tokens[v] and rng.random() < .4]
        need = rng.randint(1, size)
        for anchor in (None, 0):
            truth = exact_oracle(tokens, edges, size, need, anchor)
            answer = trial(tokens, edges, size, need, anchor, set(range(need)), 5)
            assert answer["numeric"]["status"] == 0
            assert round(answer["numeric"]["reported_objective"]) == answer["upper"] == truth
            assert answer["rational_replay"]["lower"] <= truth
            exact_lp += answer["rational_replay"]["lower"] == truth
    return {"grades": 128, "exact_lower": exact_lp, "hand_controls": 2}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("phase", choices=("qualify", "eye"))
    parser.add_argument("--trim", type=int, choices=(0, 4))
    args = parser.parse_args()
    resource.setrlimit(resource.RLIMIT_CPU, (CAP, CAP + 1))
    start, started = time.process_time(), utc()
    out = {"start_utc": started, "status": "RUNNING"}
    if args.phase == "qualify":
        out.update(seed=SEED, qualification=qualify(), status="COMPLETE")
        name = "physical_qualification.json"
    else:
        test = json.loads((RESULTS / "physical_qualification.json").read_text())
        assert test["qualification"]["grades"] == 128
        p, _, _, framing = eyes()
        catalogue = [a for a in framing["incidences_by_id"] if args.trim <= a["offset"] <
                     p[int(a["row"][1:]) - 1].length - args.trim]
        positions, tokens, rows, edges = physical_geometry(catalogue)
        prior = json.loads((RESULTS / f"minimax_trim{args.trim}.json").read_text())
        out.update(trim_per_end=args.trim, positions=positions, labels=tokens, physical_edges=edges,
                   cases={})
        for i, (anchor, need) in enumerate(product((None, ANCHOR), (27, 30))):
            key = f"{'anchor' if anchor is not None else 'free'}_{need}"
            answer = trial(tokens, edges, SIZE, need, anchor, set(prior["cases"][key]["pool"]), 12)
            answer["row_replay"] = replay_maps(tokens, rows, SIZE, set(answer["pool"]),
                                               set(answer["physical_indices"]))
            out["cases"][key] = answer
            print(key, answer["rational_replay"]["lower"], answer["upper"], flush=True)
            if time.process_time() - start > CAP - 16 and i < 3:
                break
        out["status"] = "COMPLETE" if len(out["cases"]) == 4 else "UNKNOWN"
        name = f"physical_trim{args.trim}.json"
    out["end_utc"] = utc()
    out["cpu_s"] = time.process_time() - start
    save(name, out)
    print(out["status"], out.get("qualification"), out["cpu_s"], flush=True)


if __name__ == "__main__":
    main()
