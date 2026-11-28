"""Search and score exact window constraints under the step 2007 protocol."""

from itertools import combinations
import subprocess
import time

from wd2007_model import (N, affine_distance, any_replay_at_move, charts_for, inverse,
                          observed_arrows, position_cells, replay_sites, score, space_schedule)

ORACLE_CPU = 3
PROOF_SECONDS = 45
CEILING_CPU = 120
WITHHELD_CPU = 450
READER_CPU = 900


def node_schedule(rows, schedules, count):
    flags = [None] * count
    for cells, spaces in zip(rows, schedules, strict=True):
        for ix, flag in zip(cells, spaces, strict=True):
            assert flags[ix] is None or flags[ix] == int(flag)
            flags[ix] = int(flag)
    assert None not in flags
    return flags


def native_packet(packet, mode, seed, budget, deadline, known=None):
    cipher, windows = (packet[k] for k in ("ciphertext", "windows"))
    rows, count = position_cells(cipher)
    arrows = observed_arrows(cipher, windows)
    lines = [[mode, seed, budget, deadline], [len(rows), count, len(windows)]]
    lines += [[len(row), *row] for row in rows]
    for window, edges in zip(windows, arrows, strict=True):
        lines.append([*window[:4], len(edges)])
        lines.extend(edges)
    if known is not None:
        positions, move, schedules = known
        lines.extend((positions, move, node_schedule(rows, schedules, count)))
    wire = "".join(" ".join(map(str, values)) + "\n" for values in lines)
    return wire


def unpack_native(text, packet):
    header, pos_row, move_row, bits_row = text.splitlines()
    matches, total, cpu, proposals = header.split()
    positions, move, bits = (list(map(int, row.split())) for row in (pos_row, move_row, bits_row))
    cipher, windows = (packet[k] for k in ("ciphertext", "windows"))
    rows, count = position_cells(cipher)
    schedule = [[bool(bits[ix]) for ix in row] for row in rows]
    assert len(bits) == count and sorted(positions) == sorted(move) == list(range(N))
    assert sum(a != b for a, b in enumerate(move)) == 16 and set(bits) <= {0, 1}
    arrows = observed_arrows(cipher, windows)
    assert int(total) == sum(map(len, arrows))
    assert int(matches) == score(positions, charts_for(move, schedule, windows), arrows)
    return dict(deck=inverse(positions), move=move, schedule=schedule, matches=int(matches),
                opportunities=int(total), cpu_s=float(cpu), proposals=int(proposals))


def run_native(exe, packet, mode, seed, budget, deadline, known=None):
    wire = native_packet(packet, mode, seed, budget, deadline, known)
    from ft1578_runtime import awake

    result = subprocess.run([str(exe)], input=wire, text=True, check=True,
                            capture_output=True, timeout=max(1, deadline - awake() + 2))
    return unpack_native(result.stdout, packet)


def swap_records(positions, charts, arrows):
    """Exhaustively score all 3,403 one-transposition deck neighbours."""
    tests = [(chart, a, b) for chart, edges in zip(charts, arrows, strict=True) for a, b in edges]
    incident = [set() for _ in positions]
    correct = []
    for index, (chart, a, b) in enumerate(tests):
        incident[a].add(index)
        incident[b].add(index)
        correct.append(chart[positions[a]] == positions[b])
    parent = sum(correct)
    candidates = []
    for a, b in combinations(range(len(positions)), 2):
        positions[a], positions[b] = positions[b], positions[a]
        delta = sum((tests[ix][0][positions[tests[ix][1]]] == positions[tests[ix][2]]) -
                    correct[ix] for ix in incident[a] | incident[b])
        positions[a], positions[b] = positions[b], positions[a]
        candidates.append((parent + delta, a, b))
    return sorted(candidates, key=lambda item: (-item[0], *item[1:]))


def joint_oracle_proof(packet, planted_positions, planted_score, max_time):
    """Try to exclude every better tuple and every replay-incompatible tie."""
    import z3

    start = time.monotonic()
    cpu = time.process_time()
    cipher, windows = (packet[k] for k in ("ciphertext", "windows"))
    arrows = observed_arrows(cipher, windows)
    rows, count = position_cells(cipher)
    slot = z3.BitVecSort(7)
    pos = [z3.BitVec(f"position_{g}", 7) for g in range(N)]
    push = z3.Array("space_push", slot, slot)
    pushes = [z3.Select(push, x) for x in range(N)]
    bits = [z3.Bool(f"space_{x}") for x in range(count)]
    solver = z3.Solver()
    solver.add(z3.Distinct(pos), z3.Distinct(pushes), pos[0] == 0)
    solver.add(*(z3.ULE(x, N - 1) for x in pos + pushes))
    solver.add(z3.PbEq([(p != x, 1) for x, p in enumerate(pushes)], 16))
    by_path = {}

    def site(body, t, glyph):
        key = (body, glyph)
        path = by_path.setdefault(key, [pos[glyph]])
        while len(path) <= t:
            at = path[-1]
            rotated = z3.If(at == 0, z3.BitVecVal(N - 1, 7), at - 1)
            path.append(z3.If(bits[rows[body][len(path) - 1]],
                              z3.Select(push, rotated), rotated))
        return path[t]

    hits = [site(i, s, a) == site(j, t, b)
            for (i, s, j, t, _), edges in zip(windows, arrows, strict=True) for a, b in edges]
    inside = z3.Or(*(z3.And(*(pos[g] == (planted_positions[g] - planted_positions[0]) * m % N
                             for g in range(1, N))) for m in range(1, N)))
    weights = [(hit, 1) for hit in hits]
    better = z3.PbGe(weights, planted_score + 1) if weights else z3.BoolVal(False)
    tied_or_better = z3.PbGe(weights, planted_score) if weights else z3.BoolVal(planted_score == 0)
    solver.add(z3.Or(better, z3.And(tied_or_better, z3.Not(inside))))
    replay_equivalents = 0
    result = {}
    while (remaining := max_time - (time.monotonic() - start)) > 0:
        solver.set(timeout=max(1, int(remaining * 1000)))
        decision = solver.check()
        if decision == z3.unsat:
            result = dict(status="PASS", explanation="No better tuple or other non-gauge tie")
            break
        if decision != z3.sat:
            result = dict(status="OPTIMALITY_UNCERTIFIED", reason=solver.reason_unknown())
            break
        model = solver.model()
        open_positions = [model.eval(p).as_long() for p in pos]
        open_push = [model.eval(p).as_long() for p in pushes]
        open_move = inverse(open_push)
        open_schedule = [[z3.is_true(model.eval(bits[ix], model_completion=True)) for ix in row]
                         for row in rows]
        value = score(open_positions, charts_for(open_move, open_schedule, windows), arrows)
        assert value >= planted_score
        other = inverse(open_positions)
        replay = any_replay_at_move(cipher, other, open_move)
        if value > planted_score or not replay:
            result = dict(status="COUNTEREXAMPLE", deck=other, move=open_move,
                          schedule=open_schedule, score=value, any_replay_with_same_move=replay,
                          distance=affine_distance(other, inverse(planted_positions)))
            break
        replay_equivalents += 1
        solver.add(z3.Or(better, *(p != v for p, v in zip(pos + pushes,
                                                 open_positions + open_push, strict=True))))
    if not result:
        result = dict(status="OPTIMALITY_UNCERTIFIED", reason="Proof time limit")
    return result | dict(replay_equivalent_pairs=replay_equivalents, cpu_s=time.process_time() - cpu)


def inspect_oracle(exe, packet, answer, seed, deadline):
    begin = time.process_time()
    cipher, windows = (packet[k] for k in ("ciphertext", "windows"))
    deck, move, plain = (answer[k] for k in ("q", "separator_row", "plaintext"))
    pos = inverse(deck)
    schedule = space_schedule(plain)
    charts = charts_for(move, schedule, windows)
    arrows = observed_arrows(cipher, windows)
    known = (pos, move, schedule)
    native = run_native(exe, packet, 2, seed, 0, deadline, known)
    base = score(pos, charts, arrows)
    assert native["matches"] == base and replay_sites(cipher, deck, move, schedule)
    assert any_replay_at_move(cipher, deck, move)
    catalogue = swap_records(pos, charts, arrows)
    admissible = [item for item in catalogue if item[0] >= base]
    local = None
    for matching, a, b in admissible[:32]:
        swapped = pos.copy()
        swapped[a], swapped[b] = swapped[b], swapped[a]
        assert matching == score(swapped, charts, arrows)
        other = inverse(swapped)
        if any_replay_at_move(cipher, other, move):
            continue
        distance = affine_distance(other, deck)
        assert distance["transpositions"] == 1
        witness = run_native(exe, packet, 2, seed, 0, deadline, (swapped, move, schedule))
        assert witness["matches"] == matching
        local = dict(glyph_swap=[a, b], score=matching, distance=distance,
                     any_replay_with_same_move=False, deck=other, cpu_s=witness["cpu_s"])
        break
    hot = run_native(exe, packet, 1, seed, ORACLE_CPU, deadline, known)
    # This diagnostic searches nuisance parameters too. Grade the replay
    # certificate at the winning move, independently of its search schedule.
    hot_distance = affine_distance(hot["deck"], deck)
    hot_replay = any_replay_at_move(cipher, hot["deck"], hot["move"])
    true_maximum = base == native["opportunities"]
    bad_tie_or_improvement = bool(local) or hot["matches"] > base or (
        hot["matches"] == base and hot_distance["transpositions"] > 0 and not hot_replay)
    proof = None
    if not bad_tie_or_improvement:
        from ft1578_runtime import awake

        proof = joint_oracle_proof(packet, pos, base, min(PROOF_SECONDS, deadline - awake()))
    status = proof["status"] if proof is not None else "COUNTEREXAMPLE"
    return dict(status=status, planted_matches=base, opportunities=native["opportunities"],
                planted_at_absolute_bound=true_maximum, swap_tested=len(catalogue),
                better_swaps=sum(item[0] > base for item in catalogue),
                tied_swaps=sum(item[0] == base for item in catalogue),
                best_swap_matches=catalogue[0][0], fixed_profile_witness=local,
                hot_search=hot | {"distance": hot_distance, "any_replay_with_its_move": hot_replay},
                joint_proof=proof,
                python_cpu_s=time.process_time() - begin, native_check_cpu_s=native["cpu_s"])


def ceiling(packet, move, schedules, max_time=CEILING_CPU):
    """Solve the fixed-chart relaxation and bound forced glyph coordinates."""
    from ortools.sat.python import cp_model

    start = time.monotonic()
    cpu = time.process_time()
    cipher, windows = (packet[k] for k in ("ciphertext", "windows"))
    charts = charts_for(move, schedules, windows)
    arrows = observed_arrows(cipher, windows)
    count = sum(map(len, arrows))
    model = cp_model.CpModel()
    positions = [model.new_int_var(0, N - 1, f"position_{g}") for g in range(N)]
    model.add_all_different(positions)
    matches = []
    for index, (chart, edges) in enumerate(zip(charts, arrows, strict=True)):
        for a, b in edges:
            hit = model.new_bool_var(f"match_{index}_{a}_{b}")
            if a == b:
                values = [p for p in range(N) if chart[p] == p]
                model.add_allowed_assignments([positions[a]], [(p,) for p in values]).only_enforce_if(hit)
            else:
                model.add_allowed_assignments([positions[a], positions[b]],
                                              list(enumerate(chart))).only_enforce_if(hit)
            matches.append(hit)
    model.maximize(sum(matches))
    solver = cp_model.CpSolver()
    solver.parameters.num_search_workers = 1
    solver.parameters.max_time_in_seconds = min(max_time * 0.7, max_time - (time.monotonic() - start))
    status = solver.solve(model)
    grade = dict(status=solver.status_name(status), opportunities=count)
    if status not in (cp_model.OPTIMAL, cp_model.FEASIBLE):
        return grade | dict(cpu_s=time.process_time()-cpu)
    first = [solver.value(p) for p in positions]
    best = score(first, charts, arrows)
    assert best == int(solver.objective_value)
    grade.update(deck=inverse(first), matches=best, objective_upper_bound=int(solver.best_objective_bound))
    if status == cp_model.OPTIMAL:
        model.add(sum(matches) == best)
        differs = {}
        for g, p in enumerate(positions):
            changed = model.new_bool_var(f"different_{g}")
            model.add(p != first[g]).only_enforce_if(changed)
            model.add(p == first[g]).only_enforce_if(~changed)
            differs[g] = changed
        alternate = None
        all_found = False
        while max_time - (time.monotonic() - start) > 0.05 and differs:
            model.maximize(sum(differs.values()))
            solver.parameters.max_time_in_seconds = max_time - (time.monotonic() - start)
            finding = solver.solve(model)
            if finding not in (cp_model.OPTIMAL, cp_model.FEASIBLE):
                break
            found = [g for g, changed in differs.items() if solver.value(changed)]
            if not found:
                all_found = finding == cp_model.OPTIMAL
                break
            if alternate is None:
                alt = [solver.value(p) for p in positions]
                assert score(alt, charts, arrows) == best
                alternate = inverse(alt)
            for g in found:
                del differs[g]
        grade.update(forced_values_lower=len(differs) if all_found else 0,
                     forced_values_upper=len(differs), first_alternate=alternate)
    return grade | dict(cpu_s=time.process_time()-cpu)
