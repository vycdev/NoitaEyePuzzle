"""Finite Euler-conditioned placement opportunities for W243 control packets."""

import json
import random
from collections import Counter, defaultdict
from itertools import product
from pathlib import Path
from time import perf_counter

import qualify
import replay
import run
import screen
import shuffle_models

SEED = 202612042437
BACKGROUNDS = 192
DIRECT = 16


def connected_to_start(edges, start, end):
    """Degree balance follows from deleting a walk from the original start."""
    adjacency = defaultdict(set)
    for (left, right), count in edges.items():
        if count:
            adjacency[left].add(right)
            adjacency[right].add(left)
    if not adjacency:
        return start == end
    reached = {start}
    pending = [start]
    while pending:
        for next_vertex in adjacency[pending.pop()] - reached:
            reached.add(next_vertex)
            pending.append(next_vertex)
    return end in reached and all(vertex in reached for vertex in adjacency if adjacency[vertex])


def prefixes(observed, depths):
    """Enumerate exactly those suffix prefixes with a legal Euler completion."""
    edges = shuffle_models.bigrams(observed)
    neighbors = defaultdict(list)
    for left, right in sorted(edges):
        neighbors[left].append(right)
    maximum = max(depths)
    results = defaultdict(list)

    def visit(cursor, path):
        depth = len(path)
        if depth in depths and connected_to_start(edges, cursor, observed[-1]):
            results[depth].append(path)
        if depth == maximum:
            return
        for following in neighbors[cursor]:
            edge = cursor, following
            if edges[edge]:
                edges[edge] -= 1
                visit(following, path + (following,))
                edges[edge] += 1

    visit(observed[0], ())
    return results


def complete(observed, fixed_prefix):
    """Complete a prescribed path with a deterministic Hierholzer traversal."""
    counts = shuffle_models.bigrams(observed)
    path = (observed[0], *fixed_prefix)
    for edge in zip(path, path[1:]):
        assert counts[edge] > 0
        counts[edge] -= 1
    outgoing = defaultdict(list)
    for (left, right), count in sorted(counts.items(), reverse=True):
        outgoing[left].extend([right] * count)
    pending = [path[-1]]
    reverse_trail = []
    while pending:
        cursor = pending[-1]
        if outgoing[cursor]:
            pending.append(outgoing[cursor].pop())
        else:
            reverse_trail.append(pending.pop())
    trail = list(reversed(reverse_trail))
    full = [*path, *trail[1:]]
    assert len(full) == len(observed) and full[-1] == observed[-1]
    assert shuffle_models.bigrams(full) == shuffle_models.bigrams(observed)
    return full


def finite_checks():
    cases = 0
    completions = 0
    for width in range(1, 9):
        groups = defaultdict(list)
        for tape in product("012", repeat=width):
            if run.legal(tape):
                signature = (tape[0], tape[-1], tuple(sorted(shuffle_models.bigrams(tape).items())))
                groups[signature].append(tape)
        depths = set(range(1, min(width, 6)))
        for tapes in groups.values():
            for observed in tapes:
                if depths:
                    computed = prefixes(observed, depths)
                    for size in depths:
                        expected = {tape[1:size + 1] for tape in tapes}
                        assert set(computed[size]) == expected
                        for prefix in computed[size]:
                            assert tuple(complete(observed, prefix)) in tapes
                            completions += 1
                cases += 1
    return {"ternary_tapes": cases, "verified_completions": completions}


def changed_windows(bodies, runs):
    candidates = {}
    total_starts = [0, 0, 0]
    for panel, (body, panel_runs) in enumerate(zip(bodies, runs)):
        for run_start, run_end in panel_runs:
            for first in range(run_start + 1, run_end - 4):
                sizes = {4, 5} if first + 5 < run_end else {4}
                observed = body[first - 1:run_end]
                local = prefixes(observed, sizes)
                expected = "".join(body[first:first + 5])
                for size in sorted(sizes):
                    phases = (0,) if size == 4 else (1, 2)
                    for phase in phases:
                        total_starts[phase] += 1
                        start = 3 * first + phase
                        alternatives = {}
                        for sequence in local[size]:
                            raw = "".join(sequence)
                            if raw[:phase] == expected[:phase] and raw[phase:phase + 12] != expected[phase:phase + 12]:
                                alternatives.setdefault(raw[phase:phase + 12], sequence)
                        if alternatives:
                            candidates[(panel, start)] = (run_end, alternatives)
    return candidates, total_starts


def target_index(tapes, starts, arm):
    targets = defaultdict(list)
    traces, states = zip(*(replay.lookup_timeline(tape, arm) for tape in tapes))
    for panel, positions in enumerate(starts):
        for start in positions:
            motif = traces[panel][start:start + 12]
            if motif.count("1") != motif.count("3") or motif.count("2") != motif.count("4"):
                targets[motif].append((panel, start))
    return targets, states


def find_inverse(tapes, starts, arm, candidates):
    targets, states = target_index(tapes, starts, arm)
    index_by_state = {}
    for entry in {state for panel, start in candidates for state in (states[panel][start],)}:
        first_half = defaultdict(list)
        second_half = defaultdict(list)
        for motif, locations in targets.items():
            raw = replay.inverse(motif, entry, arm)
            first_half[raw[:6]].append((raw, motif, locations))
            second_half[raw[6:]].append((raw, motif, locations))
        index_by_state[entry] = (first_half, second_half)

    hits = []
    for (panel, start), (_, alternatives) in candidates.items():
        first_half, second_half = index_by_state[states[panel][start]]
        for raw in alternatives:
            for lookup in (first_half.get(raw[:6], ()), second_half.get(raw[6:], ())):
                for implied, motif, locations in lookup:
                    differences = [i for i in range(12) if raw[i] != implied[i]]
                    if len(differences) == 1:
                        edit = differences[0]
                        hits.extend((screen.Repair(panel, start, dest, dest_start, edit,
                                                   int(implied[edit]), motif), raw)
                                    for dest, dest_start in locations if panel != dest)
    return sorted(hits)


def find_forward(tapes, starts, arm, candidates):
    table = screen.TABLES[arm]
    targets = defaultdict(list)
    states = []
    for panel, (tape, positions) in enumerate(zip(tapes, starts)):
        trace, entries = screen.timeline(tuple(map(int, tape)), table)
        states.append(entries)
        for start in positions:
            piece = trace[start:start + 12]
            if screen.net_displacement(piece) != (0, 0):
                targets[screen.pack(piece)].append((panel, start))

    hits = []
    for (panel, start), (_, alternatives) in candidates.items():
        for text in alternatives:
            raw = tuple(map(int, text))
            emitted = []
            entries = [states[panel][start]]
            for digit in raw:
                step, state = table[entries[-1]][digit]
                emitted.append(step)
                entries.append(state)
            original = screen.pack(emitted)
            for edit, replacement, revised in screen.variants(raw, entries, original, 0, 12, table):
                for dest, dest_start in targets.get(revised, ()):
                    if panel != dest and revised != original:
                        hits.append((screen.Repair(panel, start, dest, dest_start, edit,
                                                   replacement, screen.unpack(revised, 12)), text))
    return sorted(hits)


def build_witness(bodies, tapes, runs, arm, candidates, hit, raw):
    panel = hit.edited_panel
    first = hit.edited_start // 3
    run_end, alternatives = candidates[(panel, hit.edited_start)]
    sequence = alternatives[raw]
    suffix = complete(bodies[panel][first - 1:run_end], sequence)
    revised = list(bodies)
    revised[panel] = (*bodies[panel][:first - 1], *suffix, *bodies[panel][run_end:])
    run.check_shuffle(bodies, revised, runs)
    assert shuffle_models.bigrams(revised[panel]) == shuffle_models.bigrams(bodies[panel])
    revised_tapes = ["".join(body) for body in revised]
    assert revised_tapes[panel][:hit.edited_start] == tapes[panel][:hit.edited_start]
    assert revised_tapes[panel][hit.edited_start:hit.edited_start + 12] == raw
    proof = replay.verify_repair(revised_tapes, 12, arm, hit)
    return revised[panel], {"repair": hit, "altered_suffix_start": first,
                            "final_trigram": run_end - 1, "local_trigrams": sequence,
                            "completed_suffix": suffix, "proof": proof}


def analyze(background, runs, starts, direct):
    tapes = ["".join(body) for body in background]
    candidates, total_starts = changed_windows(background, runs)
    moved_starts = Counter(start % 3 for _, start in candidates)
    counts = Counter()
    for (_, start), (_, alternatives) in candidates.items():
        counts[start % 3] += len(alternatives)
    row = {"eligible_starts": total_starts, "variable_starts": [moved_starts[p] for p in range(3)],
           "new_windows": [counts[p] for p in range(3)], "arms": {}}
    for arm in run.ARMS:
        hits = find_inverse(tapes, starts, arm, candidates)
        if direct:
            assert hits == find_forward(tapes, starts, arm, candidates)
        baseline = screen.panel_pairs(replay.scan(tapes, starts, 12, arm)[0])
        chosen = {}
        for hit, raw in hits:
            pair = tuple(sorted((hit.edited_panel, hit.target_panel)))
            if pair not in chosen:
                chosen[pair] = (hit, raw)
        potentials = set(chosen)
        disjoint = screen.disjoint_pairs(potentials)
        new = potentials - baseline
        records = []
        simultaneous = list(background)
        for pair, (hit, raw) in sorted(chosen.items()):
            changed_body, receipt = build_witness(background, tapes, runs, arm, candidates, hit, raw)
            records.append(receipt)
            if pair in disjoint:
                simultaneous[hit.edited_panel] = changed_body
        if disjoint:
            current = ["".join(body) for body in simultaneous]
            realized = replay.scan(current, starts, 12, arm)[0]
            assert all(chosen[pair][0] in realized for pair in disjoint)
        row["arms"][arm] = {"repairs": len(hits), "possible_pairs": run.named_pairs(potentials),
                             "new_pairs": run.named_pairs(new), "simultaneous": run.named_pairs(disjoint),
                             "new_disjoint": run.named_pairs(screen.disjoint_pairs(new)),
                             "witnesses": records}
    return row


def main():
    start = perf_counter()
    protocol = run.REPORT.read_bytes().split(b"### Follow-up D", 1)[1]
    protocol = protocol.split(b"\n## Results", 1)[0].split(b"\n### Follow-up E", 1)[0].rstrip()
    files = ("screen.py", "replay.py", "run.py", "shuffle_models.py", "opportunities.py")
    hashes = {name: run.digest(Path(__file__).with_name(name)) for name in files}
    tests = finite_checks()
    bodies, _, runs, inputs = run.load()
    starts = run.starts_of(runs, 12)
    rng = random.Random(SEED)
    rows = []
    cap = None
    for case in range(BACKGROUNDS):
        try:
            background, diagnostics = shuffle_models.shuffle_euler(bodies, runs, rng)
        except run.ShuffleCap as error:
            cap = str(error)
            break
        row = analyze(background, runs, starts, case < DIRECT)
        row["moved_cells"] = sum(moved for _, moved in diagnostics)
        rows.append(row)
        if (case + 1) % 32 == 0:
            print(f"{case + 1} of {BACKGROUNDS} backgrounds checked", flush=True)

    result = {"source_sha256": hashes, "protocol_sha256": run.w021.sha256(protocol), "input_sha256": inputs,
              "finite_checks": tests, "seed": SEED, "directly_checked_backgrounds": min(DIRECT, len(rows)),
              "cap": cap, "backgrounds": rows, "elapsed_seconds": perf_counter() - start}
    run.save("opportunities.json", result)


if __name__ == "__main__":
    main()
