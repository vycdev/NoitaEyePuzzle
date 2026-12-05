"""Ceilings for same-offset evidence transferred across separated short windows."""

import json
import time
from collections import Counter, defaultdict
from itertools import combinations, product

import audit
from screen import GENERATED, RESULTS, WIDTHS, free_runs, write_json

CAP_CPU_SECONDS = 750


def geometry(tapes, cuts, masks):
    lengths = list(map(len, tapes))
    menus = {w: audit.allowed(masks, lengths, w) for w in WIDTHS}
    plans = []
    total_alignments = 0
    all_offsets = 0
    for a, b in combinations(range(len(tapes)), 2):
        aligned = defaultdict(list)
        for width, starts_by_panel in menus.items():
            for i, j in product(starts_by_panel[a], starts_by_panel[b]):
                aligned[j - i].append((i, width))
        all_offsets += len(aligned)
        total_alignments += sum(map(len, aligned.values()))
        for offset, windows in sorted(aligned.items()):
            rows = sorted(windows)
            feasible = []
            for side, panel in enumerate((a, b)):
                for cut in cuts[panel]:
                    coordinate = cut if side == 0 else cut - offset
                    before = [k for k, (i, w) in enumerate(rows) if i + w <= coordinate]
                    after = [k for k, (i, _) in enumerate(rows) if i >= coordinate]
                    for training, other in ((before, after), (after, before)):
                        if other and pack(training, rows, 3) is not None:
                            feasible.append((side, panel, cut, training, other))
            if feasible:
                plans.append((a, b, offset, rows, feasible))
    return plans, {"start_pairs": total_alignments, "offset_groups": all_offsets,
                   "geometry_groups": len(plans),
                   "geometry_training_choices": sum(len(x[-1]) for x in plans)}


def pack(indices, windows, required):
    end = -1
    selected = []
    for k in sorted(indices, key=lambda x: sum(windows[x])):
        i, w = windows[k]
        if i >= end:
            selected.append(k)
            end = i + w
            if len(selected) == required:
                return selected
    return None


def map_windows(left, right, offset, windows):
    result = {}
    for k, (i, w) in enumerate(windows):
        pairs = set(zip(left[i:i + w], right[i + offset:i + offset + w]))
        direct, reverse = dict(pairs), {b: a for a, b in pairs}
        if len(pairs) == len(direct) == len(reverse):
            result[k] = (direct, reverse)
    return result


def nonoverlap(a, b):
    i, w = a
    j, z = b
    return i + w <= j or j + z <= i


def sharing_graph(maps, windows):
    arc_index = defaultdict(list)
    for idx, (forward, _) in maps.items():
        for arc in forward.items():
            arc_index[arc].append(idx)
    common = Counter(pair for indices in arc_index.values() for pair in combinations(indices, 2))
    graph = defaultdict(set)
    for (a, b), n in common.items():
        if n < 2 or not nonoverlap(windows[a], windows[b]):
            continue
        direct, reverse = maps[a]
        d2, r2 = maps[b]
        if (all(x not in direct or direct[x] == y for x, y in d2.items())
                and all(y not in reverse or reverse[y] == x for y, x in r2.items())):
            graph[a].add(b)
            graph[b].add(a)
    return graph


def pooled(tapes, plans):
    transferred, cut_conflicts = {}, {}
    for a, b, offset, windows, options in plans:
        maps = map_windows(tapes[a], tapes[b], offset, windows)
        graph = sharing_graph(maps, windows)
        if not graph:
            continue
        for side, panel, cut, training, other in options:
            key = (panel, cut)
            if key in cut_conflicts:
                continue
            train_set = set(training)
            for teacher in training:
                neighbors = graph.get(teacher, set()) & train_set
                confirm = pack(neighbors, windows, 2)
                if confirm is None:
                    continue
                teacher_map = maps[teacher][side]
                transferred.setdefault(key, [a, b, offset, windows[teacher],
                                             *(windows[k] for k in confirm)])
                for k in other:
                    if k not in maps:
                        continue
                    shared = teacher_map.keys() & maps[k][side].keys()
                    if len(shared) >= 2 and any(teacher_map[x] != maps[k][side][x] for x in shared):
                        cut_conflicts[key] = [a, b, offset, windows[teacher],
                                              *(windows[j] for j in confirm), windows[k]]
                        break
                if key in cut_conflicts:
                    break
    return transferred, cut_conflicts


def scalar_plan(tapes, cuts, masks):
    """Independently enumerate each pair/offset from overlapping free runs."""
    run_sets = [free_runs(len(tape), mask) for tape, mask in zip(tapes, masks)]
    results = {}
    for a, b in combinations(range(len(tapes)), 2):
        for offset in range(1 - len(tapes[a]), len(tapes[b])):
            available = []
            for (p, q), (r, s) in product(run_sets[a], run_sets[b]):
                start, stop = max(p, r - offset), min(q, s - offset)
                for w in WIDTHS:
                    available.extend((i, w) for i in range(start, stop - w + 1))
            options = []
            for side, panel in enumerate((a, b)):
                shift = offset if side else 0
                for cut in cuts[panel]:
                    left = {(i, w) for i, w in available if i + w + shift <= cut}
                    right = {(i, w) for i, w in available if i + shift >= cut}
                    for before, after in ((left, right), (right, left)):
                        if not after or not before:
                            continue
                        reached = 0
                        for i, w in sorted(before, key=lambda v: v[0] + v[1]):
                            if reached == 0 or i >= end:
                                reached += 1
                                end = i + w
                                if reached == 3:
                                    options.append((side, panel, cut, sorted(before), sorted(after)))
                                    break
            if options:
                results[a, b, offset] = options
    return results


def slow_compatibility(left, right):
    """Require a single injective union, then count distinct shared source labels."""
    if len(left | right) != len({x for x, _ in left | right}):
        return False
    if len(left | right) != len({y for _, y in left | right}):
        return False
    return len(left & right) >= 2


def scalar(tapes, independent_geometry):
    transfer = set()
    conflict = set()
    for (a, b, offset), cases in independent_geometry.items():
        window_set = {window for _, _, _, before, after in cases for window in before + after}
        local = {}
        for start, w in window_set:
            cells = set((tapes[a][i], tapes[b][i + offset]) for i in range(start, start + w))
            if len(cells) == len({x for x, _ in cells}) == len({y for _, y in cells}):
                local[start, w] = cells
        edges = defaultdict(list)
        for u, v in combinations(sorted(local), 2):
            if u[0] + u[1] <= v[0] and slow_compatibility(local[u], local[v]):
                edges[u].append(v)
                edges[v].append(u)
        for side, panel, cut, before, after in cases:
            if (panel, cut) in conflict:
                continue
            flank = set(before)
            for lead in before:
                confirmations = flank.intersection(edges[lead])
                if not any(nonoverlap(u, v) for u, v in combinations(confirmations, 2)):
                    continue
                transfer.add((panel, cut))
                for other in after:
                    if other not in local:
                        continue
                    dom_a = {arc[side] for arc in local[lead]}
                    dom_b = {arc[side] for arc in local[other]}
                    shared = len(dom_a & dom_b)
                    if shared >= 2 and len(local[lead] & local[other]) < shared:
                        conflict.add((panel, cut))
                        break
                if (panel, cut) in conflict:
                    break
    return transfer, conflict


def replay_witnesses(tapes, masks, result, want_conflict):
    for (panel, cut), witness in result.items():
        a, b, offset, teacher, *heldout = witness
        assert panel in (a, b)
        side = 0 if panel == a else 1
        windows = [teacher, *heldout]
        assert all(nonoverlap(x, y) for x, y in combinations(windows, 2))
        oriented = [i + (offset if side else 0) for i, _ in windows]
        before = oriented[0] + teacher[1] <= cut
        for rank, (i, (_, w)) in enumerate(zip(oriented, windows)):
            assert i + w <= cut if before ^ (rank == 3) else i >= cut
        observed = []
        for i, w in windows:
            assert masks[a].isdisjoint(range(i, i + w)) and masks[b].isdisjoint(range(i + offset, i + offset + w))
            pairs = set(zip(tapes[a][i:i + w], tapes[b][i + offset:i + offset + w]))
            assert len(pairs) == len({x for x, _ in pairs}) == len({y for _, y in pairs})
            observed.append(pairs)
        training, first, second = observed[:3]
        assert slow_compatibility(training, first) and slow_compatibility(training, second)
        if want_conflict:
            opposite = observed[-1]
            overlap = len({x[side] for x in training} & {x[side] for x in opposite})
            assert overlap >= 2 and len(training & opposite) < overlap


def compact(result):
    transfer, conflict = result
    return {"transfer": len(transfer), "conflicts": len(conflict)}


def print_witnesses(result):
    return [{"panel": panel, "cut": cut, "legs": rows} for (panel, cut), rows in sorted(result.items())]


def copy_merges(rows, truth):
    p, d, offset = truth["focal"], truth["main"], truth["offset"]
    required = [(p, i, d, i + offset, 8) if p < d else (d, i + offset, p, i, 8)
                for i in truth["starts"]]
    assert set(required).issubset({tuple(row) for row in rows})
    groups = audit.overlaps(rows)[p]
    aligned = [(a, i, b, j, w) for a, i, b, j, w in rows
               if (a, b, j - i) in ((p, d, offset), (d, p, -offset))]
    same_groups = audit.overlaps(aligned)[p]
    width8_groups = audit.overlaps([r for r in aligned if r[-1] == 8])[p]

    def count(groups):
        return [len({next(k for k, g in enumerate(groups) if g["span"][0] <= i < g["span"][1])
                     for i in truth["starts"][side:side + 3]}) for side in (0, 3)]

    return {"all": count(groups), "same_offset": count(same_groups), "same_offset_width8": count(width8_groups)}


def main():
    begin = time.perf_counter()
    cpu_begin = time.process_time()
    tapes, cuts, masks, _ = audit.read_physical()
    plans, counts = geometry(tapes, cuts, masks)
    independent = scalar_plan(tapes, cuts, masks)
    first = {(a, b, offset): [(side, p, cut, [rows[k] for k in before], [rows[k] for k in after])
                             for side, p, cut, before, after in options]
             for a, b, offset, rows, options in plans}
    assert first == independent
    target = pooled(tapes, plans)
    assert tuple(map(set, target)) == scalar(tapes, independent)
    for outcome, test in zip(target, (False, True)):
        replay_witnesses(tapes, masks, outcome, test)
    aligned_receipt = json.loads((RESULTS / "aligned_inputs.json").read_text())
    aligned_seal = json.loads((RESULTS / "aligned_seal.json").read_text())
    source = audit.read_bulk("aligned_inputs.json", aligned_receipt["sha256"])
    truth = audit.read_bulk("aligned_truth.json", aligned_receipt["truth_commitment"])
    original_scores = audit.read_bulk("aligned_scored.json", aligned_seal["sha256"])
    carriers = []
    for pair, answer, scored in zip(source["packets"], truth, original_scores):
        arms = []
        for arm, expected in zip(pair, scored):
            possible = pooled(arm, plans)
            assert tuple(map(set, possible)) == scalar(arm, independent)
            for outcome, test in zip(possible, (False, True)):
                replay_witnesses(arm, masks, outcome, test)
            arms.append(compact(possible))
        flag = answer["switch_arm"]
        merges = copy_merges(scored[flag]["registry"], answer)
        carriers.append({"case": answer["case"], "positive": arms[flag], "stationary": arms[1 - flag],
                         "merges": merges})
    null_receipt = json.loads((RESULTS / "whole_null.json").read_text())
    shuffled = audit.read_bulk("whole_null_tapes.json", null_receipt["sha256"])
    draws, verified = [], 0
    for i, packet in enumerate(shuffled):
        if time.process_time() - cpu_begin > CAP_CPU_SECONDS:
            break
        pooled_draw = pooled(packet, plans)
        if i < 39:
            assert tuple(map(set, pooled_draw)) == scalar(packet, independent)
            verified += 1
        draws.append(compact(pooled_draw))
        if (i + 1) % 100 == 0:
            print(f"{i + 1} pooled reference packets", flush=True)
    complete = len(draws) == 399
    tail = (1 + sum(row["conflicts"] >= len(target[1]) for row in draws)) / 400 if complete else None
    outcome = {"geometry": counts, "eye": compact(target), "eye_transfer_witnesses": print_witnesses(target[0]),
               "eye_conflict_witnesses": print_witnesses(target[1]), "aligned": carriers,
               "reference_complete": complete, "reference": draws, "replayed_nulls": verified,
               "tail": tail, "seconds": time.perf_counter() - begin, "cpu_seconds": time.process_time() - cpu_begin}
    write_json(RESULTS / "pooled.json", outcome)
    print(json.dumps({key: outcome[key] for key in ("geometry", "eye", "reference_complete", "tail", "seconds")}))


if __name__ == "__main__":
    main()
