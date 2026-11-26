"""Search and certify alternative hidden texts on the step 1843 synthetic decks."""
from collections import Counter
from copy import deepcopy
from math import log2
import statistics
import subprocess
import sys
import time

from ortools.sat.python import cp_model

from ca1843_inputs import (OUT, ROOT, WORK, awake, certify, checkpoint, loads, masked,
                           pin, read, stage, verify, write)
from ft1578_runtime import environment

CAPS = {"narrow": 60, "wide": 120}
TIME_RESERVE = 30
NATIVE = WORK / "ca1843_search"
CONTROL = "floor-en1"
MAX_PRODUCT_BITS = 8
NATIVE_COUNTERS = ("reset_binding_branches", "single_rows", "two_rows", "mixed", "rejoin_seeds", "repairs")


def place(packet, samples, truth):
    fixed_names = dict(packet["names"])
    fixed_rows = dict(packet["moves"])
    lines = [[packet["n"], packet["a"], len(packet["ciphertext"])], packet["sites"], truth["q"],
             [fixed_names.get(i, -1) for i in range(packet["n"])],
             [int(x in fixed_rows) for x in range(packet["a"])], *truth["T"]]
    for cipher, crib, text in zip(packet["ciphertext"], packet["crib"], truth["plaintext"], strict=True):
        lines += [[len(text)], cipher, [x if x is not None else -1 for x in crib], text]
    offsets = message_offsets(packet)
    lines += [[len(samples)], sorted(offsets[m] + p for m, p in samples)]
    return "".join(" ".join(map(str, line)) + "\n" for line in lines)


def message_offsets(packet):
    offsets = [0]
    for row in packet["ciphertext"]:
        offsets.append(offsets[-1] + len(row))
    return offsets


def parse_witness(line, packet, truth):
    marker, *values = line.split()
    assert marker == "W"
    fields = iter(map(int, values))
    reset = [[next(fields), next(fields)] for _ in range(next(fields))]
    count = next(fields)
    rows = {}
    for _ in range(count):
        x = next(fields)
        rows[x] = [next(fields) for _ in range(packet["n"])]
    edits = tuple((next(fields), next(fields)) for _ in range(next(fields)))
    assert next(fields, None) is None and edits
    offsets = message_offsets(packet)
    old_letters = [x for line in truth["plaintext"] for x in line]
    assert all(old_letters[p] != x for p, x in edits)
    changed = [{"message": m, "position": p - offset, "from": old_letters[p], "to": x}
               for m, (offset, end) in enumerate(zip(offsets, offsets[1:]))
               for p, x in edits if offset <= p < end]
    assert len(changed) == len(edits)
    return dict(reset=reset,
                rows={str(x): [[i, v] for i, v in enumerate(row) if v != truth["T"][x][i]]
                      for x, row in sorted(rows.items())},
                changes=changed)


def apply(truth, witnesses):
    key = deepcopy(truth)
    for witness in witnesses:
        for site, glyph in witness["reset"]:
            key["q"][site] = glyph
        for x, row in witness["rows"].items():
            for i, v in row:
                key["T"][int(x)][i] = v
        for edit in witness["changes"]:
            key["plaintext"][edit["message"]][edit["position"]] = edit["to"]
    return key


def run_native(packet, truth, samples, mode, deadline):
    remaining = deadline - awake()
    if remaining <= TIME_RESERVE:
        raise TimeoutError("No stage time left for a complete native launch")
    # The solver's CPU timer is authoritative. The outer measured-awake guard
    # only handles unusually heavy contention near a stage boundary.
    solved = subprocess.run([str(NATIVE), mode, str(CAPS[mode])], input=place(packet, samples, truth),
                            text=True, capture_output=True, timeout=remaining - 2, check=True)
    header, phase, *lines = solved.stdout.splitlines()
    status, cpu, *counts = header.split()
    assert status in {"CAPPED", "COMPLETE"} and len(counts) == len(NATIVE_COUNTERS)
    witnesses = [parse_witness(line, packet, truth) for line in dict.fromkeys(lines)]
    return dict(status=status, cpu_seconds=float(cpu), last_phase=phase,
                counts=dict(zip(NATIVE_COUNTERS, map(int, counts), strict=True))), witnesses


def position_sample(packet):
    sample = []
    for m, crib in enumerate(packet["crib"]):
        hidden = [p for p, x in enumerate(crib) if x is None]
        count = min(7, len(hidden))
        if count == 1:
            sample.append((m, hidden[0]))
        elif count > 1:
            sample.extend((m, hidden[i * (len(hidden) - 1) // (count - 1)]) for i in range(count))
    return sample


def witness_point(witness):
    return {(edit["message"], edit["position"]) for edit in witness["changes"]}


def text_fingerprint(witness):
    edits = witness["changes"]
    return tuple((d["message"], d["position"], d["to"]) for d in edits)


def cp_solver(seconds=4):
    solver = cp_model.CpSolver()
    solver.parameters.num_workers = 1
    solver.parameters.random_seed = 1843
    solver.parameters.max_time_in_seconds = seconds
    return solver


def projected_queries(samples, witnesses, complete):
    """CP over the finite key projection, with the same target inequality."""
    model = cp_model.CpModel()
    selector = model.new_int_var(0, len(witnesses), "candidate")
    footprints = [witness_point(w) for w in witnesses]
    results = []
    for m, p in samples:
        options = [i + 1 for i, points in enumerate(footprints) if (m, p) in points]
        options.sort(key=lambda i: (len(witnesses[i-1]["changes"]), i))
        changed = model.new_bool_var(f"different_{m}_{p}")
        model.add_linear_expression_in_domain(
            selector, cp_model.Domain.from_values(options)).only_enforce_if(changed)
        results.append((m, p, changed, options))
    solver = cp_solver()
    rows = []
    for m, p, changed, options in results:
        model.clear_assumptions()
        model.add_assumption(changed)
        if options:
            # Select the shortest certified counterexample available for this query.
            preference = model.new_bool_var(f"preferred_{m}_{p}")
            model.add(selector == options[0]).only_enforce_if(preference)
            model.add_assumption(preference)
        result = solver.solve(model)
        if result in (cp_model.FEASIBLE, cp_model.OPTIMAL):
            chosen = solver.value(selector) - 1
            assert chosen >= 0 and (m, p) in footprints[chosen]
            rows.append(dict(message=m, position=p, status="SAT", witness=chosen,
                             changed_letters=len(witnesses[chosen]["changes"])))
        elif result == cp_model.INFEASIBLE:
            assert not options
            rows.append(dict(message=m, position=p, status="UNSAT" if complete else "CAPPED"))
        elif result == cp_model.UNKNOWN:
            rows.append(dict(message=m, position=p, status="CAPPED"))
        else:
            raise ValueError(solver.response_stats())
    return rows


def independent_product(packet, truth, witnesses):
    """Check every subset, including interactions beyond disjoint key edits."""
    subsets = [()]
    selected = []
    letters, positions, rows, sites = set(), set(), set(), set()
    order = sorted(range(len(witnesses)), key=lambda i: (len(witnesses[i]["changes"]), i))
    fails = 0
    for i in order:
        if len(selected) == MAX_PRODUCT_BITS:
            break
        witness = witnesses[i]
        new_letters = {d[k] for d in witness["changes"] for k in ("from", "to")}
        new_positions = witness_point(witness)
        new_rows = set(witness["rows"])
        new_sites = {site for site, _ in witness["reset"]}
        if letters & new_letters or positions & new_positions or rows & new_rows or sites & new_sites:
            continue
        combined = [subset + (i,) for subset in subsets]
        try:
            for subset in combined:
                certify(packet, apply(truth, [witnesses[j] for j in subset]))
        except (AssertionError, ValueError):
            fails += 1
            continue
        subsets.extend(combined)
        selected.append(i)
        letters |= new_letters
        positions |= new_positions
        rows |= new_rows
        sites |= new_sites
    return dict(bits=len(selected), distinct_hidden_texts=len(subsets), witness_indices=selected,
                independently_replayed_nonempty_subsets=len(subsets) - 1, rejected_extensions=fails)


def source_case(name, rung, source, cuts):
    if name == CONTROL:
        row = source["floor_plants"]["en1"]
        return loads(row["deck"]), loads(row["truth"])
    row = source["plants"][name]
    truth = loads(row["truth"])
    if rung in ("L93", "L50"):
        packet = loads(source["masks"][f'P{840 if rung == "L93" else 450}-{name}'])
    else:
        packet = masked(loads(row["deck"]), truth, cuts[rung])
    return packet, truth


def run_case(name, rung, freeze, source, deadline):
    started = awake()
    cpu_start = time.process_time()
    packet, truth = source_case(name, rung, source, freeze["cuts"])
    certify(packet, truth)
    label = f"{rung}-{name}"
    config = freeze["samples"][label]
    samples = list(map(tuple, config))
    assert samples == position_sample(packet)
    rounds, pool = {}, []
    for mode in ("narrow", "wide"):
        if mode == "wide" and set(samples) <= set().union(*(witness_point(w) for w in pool)):
            break
        checkpoint("ACTIVE", status="RUNNING", deck=name, rung=rung, neighbourhood=mode)
        try:
            result, witnesses = run_native(packet, truth, samples, mode, deadline)
        except (TimeoutError, subprocess.TimeoutExpired):
            rounds[mode] = dict(status="CAPPED", reason="Stage awake limit")
            break
        rounds[mode] = result
        for witness in witnesses:
            certify(packet, apply(truth, [witness]))
            if witness not in pool:
                pool.append(witness)
        write(WORK / f"{label}-partial.json", dict(rounds=rounds, witnesses=pool))
    complete = any(rounds) and all(row["status"] == "COMPLETE" for row in rounds.values())
    queries = projected_queries(samples, pool, complete)
    counts = Counter(row["status"] for row in queries)
    product = independent_product(packet, truth, pool)
    direct_bucket = {text_fingerprint(w) for w in pool}
    direct = 1 + len(direct_bucket)
    # Product and direct sets can overlap. Count their certified union exactly.
    combined = {()}
    for i in product["witness_indices"]:
        edits = text_fingerprint(pool[i])
        combined |= {tuple(sorted(text + edits)) for text in combined}
    distinct = len(combined | direct_bucket)
    median_data = [row["changed_letters"] for row in queries if row["status"] == "SAT"]
    native_cpu = sum(t.get("cpu_seconds", 0) for t in rounds.values())
    result = dict(deck=name, rung=rung, supplied=sum(x is not None for row in packet["crib"] for x in row),
                  sample_size=len(samples), outcomes={k: counts[k] for k in ("SAT", "UNSAT", "CAPPED")},
                  queries=queries, witnessed_fraction=counts["SAT"] / len(samples),
                  median_changes=statistics.median(median_data) if median_data else None,
                  median_changes_distinct_witnesses=(statistics.median(map(len, direct_bucket))
                                                      if direct_bucket else None),
                  all_witnessed_positions=len(set().union(*(witness_point(w) for w in pool))),
                  product=product, direct_distinct_texts=direct, certified_distinct_texts=distinct,
                  certified_bits_lower_bound=log2(distinct), rounds=rounds,
                  native_cpu_seconds=native_cpu,
                  total_cpu_seconds=round(time.process_time() - cpu_start + native_cpu, 5),
                  awake_seconds=round(awake() - started, 3), witnesses=pool)
    write(OUT / f"CASE_{label}.json", result)
    (WORK / f"{label}-partial.json").unlink(missing_ok=True)
    return {key: value for key, value in result.items() if key not in ("queries", "witnesses")}


def read_frozen():
    frozen = read(OUT / "FREEZE.json")
    for spec in frozen["code"]:
        verify(spec)
    verify(frozen["provenance"])
    verify(frozen["controls"])
    verify(frozen["native"])
    pushed = read(OUT / "FREEZE_PUSH.json")
    assert pushed and pushed["status"] == "ON_ORIGIN", "Freeze must be pushed before the pilot"
    frozen_file = str((OUT / "FREEZE.json").relative_to(ROOT))
    published = subprocess.check_output(["git", "show", f'{pushed["commit"]}:{frozen_file}'],
                                        cwd=ROOT)
    assert (OUT / "FREEZE.json").read_bytes() == published
    assert pushed["freeze"] == pin(OUT / "FREEZE.json")
    for mode, cap in CAPS.items():
        assert frozen["neighbourhoods"][mode]["cpu_s"] == cap
    return frozen


def main():
    environment(WORK / "tmp")
    action, = sys.argv[1:]
    source = read(OUT / "STAGE0.json")
    if action == "pilot":
        deadline = stage(2, 2400)
        freeze = read_frozen()
        control = run_case(CONTROL, "floor720", freeze, source, deadline)
        if control["witnessed_fraction"] > freeze["control_stop_fraction"]:
            checkpoint("STAGE2", status="CONTROL_STOP", cases=[control])
            return
        en0 = run_case("en0", "L93", freeze, source, deadline)
        checkpoint("STAGE2", status="COMPLETE", cases=[control, en0],
                   lower_en0_witness_fraction=en0["witnessed_fraction"],
                   near_zero_both=(control["witnessed_fraction"] <= 0.02
                                   and en0["witnessed_fraction"] <= 0.02))
    elif action == "curve":
        pilot = read(OUT / "STAGE2.json")
        assert pilot and pilot["status"] == "COMPLETE"
        deadline = stage(3, 10800)
        freeze = read_frozen()
        finished = []
        for name, rung in freeze["stage3_order"]:
            if awake() >= deadline - TIME_RESERVE:
                break
            finished.append(run_case(name, rung, freeze, source, deadline))
            checkpoint("STAGE3_PROGRESS", status="RUNNING", cases=finished)
        checkpoint("STAGE3", status="COMPLETE" if len(finished) == len(freeze["stage3_order"])
                   else "TIME_LIMIT", cases=finished,
                   shuffle=dict(attempted=False, changed=source["shuffle_changed"],
                                reason="The planted-key neighbourhood requires a planted key."))
    else:
        raise ValueError(action)


if __name__ == "__main__":
    main()
