"""Run and grade the frozen synthetic W4 letter-floor ladder."""

import json
from random import Random
import subprocess
import sys

from dw1923_run import brute, projected_key, toy
from lf1927_inputs import (
    ARMS, BASE, BUILD, CAPS, ENGINE, ENGLISH, GEOMETRY, GROUPS, OUT, PAIR_ENGINE,
    PAIR_SOURCE, PATCH, PLANTS, PREVIOUS, ROOT, RUNGS, SEEDS, SOURCE, WIDE, WORK,
    audit, awake, begin, case_id, checkpoint, compile_engine, compile_two_keys,
    configure_local_writes, direct_cells, import_case, materials, pin, placement, policy_for,
    prepare_wires, read, reduce_crib, same_bytes, shuffle, support, wire, write,
)


def run_path(label):
    return WORK / "runs" / label


def start_native(label, wire_path, cap, deadline, *, engine=ENGINE, mode="first"):
    directory = run_path(label)
    directory.mkdir(parents=True, exist_ok=True)
    keys, stats, pilot = [directory / name for name in ("keys.jsonl", "search.json", "pilot.json")]
    if stats.exists():
        return None
    assert awake() < deadline, label
    command = [str(engine), mode, str(wire_path), str(keys), str(stats),
               str(cap), "0", repr(deadline), str(pilot)]
    with (directory / "native.log").open("w") as log:
        return subprocess.Popen(command, cwd=ROOT, stdout=log, stderr=log)


def finish_native(label, child, wire_path, cap, deadline):
    if child is not None:
        try:
            child.wait(timeout=max(0.1, deadline - awake() + 2))
        except subprocess.TimeoutExpired:
            child.kill()
            child.wait()
            raise TimeoutError(label) from None
        if child.returncode:
            raise RuntimeError(f"{label} native exit {child.returncode}")
    directory = run_path(label)
    keys_path = directory / "keys.jsonl"
    stats_path = directory / "search.json"
    stats = read(stats_path)
    keys = [json.loads(line) for line in keys_path.read_text().splitlines()]
    assert len(keys) == stats["keys"], label
    assert stats["solver_cpu_seconds"] <= cap + 0.25, label
    fields = ("status", "keys", "nodes", "solver_cpu_seconds", "awake_seconds",
              "witness_bound_slots", "peak_bound_slots", "max_reads", "unique_reads",
              "supplied_slots", "static_routes", "letter_trials")
    attempt = {field: stats[field] for field in fields} | dict(
        cpu_cap=cap, wire=pin(wire_path), stats=pin(stats_path), witnesses=pin(keys_path)
    )
    return attempt, keys


def native(label, wire_path, cap, deadline, *, engine=ENGINE, mode="first"):
    child = start_native(label, wire_path, cap, deadline, engine=engine, mode=mode)
    return finish_native(label, child, wire_path, cap, deadline)


def grade(packet, truth, policy, key):
    replay = audit(packet, key)
    assert all(mode == -1 or (support(key["T"][x]) == values if mode == 0 else key["T"][x] == values)
               for x, (mode, values) in enumerate(policy))
    partial = key["q_partial"]
    assert [p for p, glyph in enumerate(partial) if glyph >= 0] == replay["replay_starting_slots"]
    assert all(x < 0 or x == y for x, y in zip(partial, key["q"], strict=True))
    differences = [[b, t] for b, (actual, planted) in enumerate(
        zip(key["plaintext"], truth["plaintext"], strict=True))
        for t, (x, y) in enumerate(zip(actual, planted, strict=True)) if x != y]
    letters = replay["letters"]
    correct = letters - len(differences)
    return dict(status="READ" if 100 * correct >= 98 * letters else "WRONG_KEY",
                correct_letters=correct, total_letters=letters, messages_replayed=replay["messages"],
                bound_slots=len(replay["replay_starting_slots"]),
                matching_planted_reset_slots=sum(x == y for x, y in zip(key["q"], truth["q"], strict=True)),
                replay_equivalent_differences=differences if 100 * correct >= 98 * letters else None)


def intake():
    deadline = begin("STAGE0")
    retention = read(PREVIOUS / "dw1923_RETENTION.json")
    compile_engine(deadline)
    same_bytes(pin(SOURCE), retention["source"])
    same_bytes(pin(ENGINE), retention["binary"])
    inputs = {case: import_case(case) for case in (*PLANTS, ENGLISH)}
    results = {}
    for case in PLANTS:
        packet, mask, truth = materials(case)
        cells = direct_cells(packet, mask, truth, 360)
        round_trip = audit(packet, truth)
        assert round_trip["messages"] == 9 and round_trip["letters"] == 1027
        policy = policy_for(packet, truth, "all")
        label = f"intake_{case}"
        wire_path = WORK / f"{label}.txt"
        wire(wire_path, packet, [-1] * packet["n"], policy)
        attempt, keys = native(label, wire_path, 120, deadline)
        old = read(PREVIOUS / f"dw1923_{case}_all_DECISION.json")
        same_bytes(attempt["wire"], old["wire"])
        same_bytes(attempt["witnesses"], old["witnesses"])
        key, = keys
        scored = grade(packet, truth, policy, key)
        assert scored["correct_letters"] == 1027 and attempt["nodes"] == old["native"]["nodes"]
        results[case] = dict(direct=len(cells), effective=sum(x is not None for body in packet["crib"] for x in body),
                             known_key_round_trip=round_trip, grade=scored, native=attempt)
    checkpoint("STAGE0", status="PASS", cases=results, inputs=inputs,
               original_retention=pin(PREVIOUS / "dw1923_RETENTION.json"),
               frozen_source=pin(SOURCE), frozen_binary=pin(ENGINE), rebuild=BUILD,
               compiler=subprocess.check_output(["clang++", "--version"], text=True).splitlines()[0])


def freeze():
    deadline = begin("STAGE1")
    compile_two_keys(deadline)
    geometry = read(GEOMETRY)
    prior = ROOT.with_name("NoitaEyePuzzle") / "results/menuseed_1921_20261127"
    frozen = {"placement": {}, "wires": {}, "support": {}}
    for index, case in enumerate((*PLANTS, ENGLISH)):
        packet, mask, truth = materials(case)
        cells = direct_cells(packet, mask, truth, int(case[-3:]))
        arms, groups = (ARMS, GROUPS) if case in PLANTS else (ARMS[:2], GROUPS[:1])
        policies = {group: policy_for(packet, truth, group) for group in groups}
        if case in PLANTS:
            expected = read(prior / f"ms1921_{case}-20_DECISION.json")["supplied_rows"]
            assert [x for x, (mode, _) in enumerate(policies["top20"]) if mode == 0 and x] == sorted(expected)
        placed, pool_counts = placement(packet, cells, geometry)
        order = {arm: Random(SEEDS[arm] + 100 * index).sample(cells, len(cells)) for arm in arms if arm != "P"}
        if "P" in arms:
            order["P"] = placed
        frozen["placement"][case] = dict(pool_groups=pool_counts, cell_order=order)
        frozen["support"][case] = {group: [x for x, (mode, _) in enumerate(policy) if mode == 0]
                                   for group, policy in policies.items()}
        for arm, ranking in order.items():
            rungs = RUNGS if case in PLANTS else (100, 60, 30, 0)
            for rung in rungs:
                reduced = reduce_crib(packet, ranking[:rung])
                seed = SEEDS["shuffle"] + 1000 * index + rung
                control, changed = shuffle(reduced, seed)
                for group, policy in policies.items():
                    tag = case_id(case, arm, group, rung)
                    frozen["wires"][tag] = dict(files=prepare_wires(tag, reduced, control, policy),
                                                shuffle_changed=changed, shuffle_seed=seed,
                                                candidate_prefix_cells=sum(t <= 24 for _, t in ranking[:rung]))
    checkpoint(
        "FREEZE", status="FROZEN", **frozen,
        version="dw1923-v1", schema="lf1927-v1", panel="opened synthetic practice, zero owner-gate credit",
        source=pin(SOURCE), binary=pin(ENGINE), pair_source=pin(PAIR_SOURCE), pair_binary=pin(PAIR_ENGINE),
        code=[pin(ROOT / "scripts" / f) for f in (
            "lf1927_inputs.py", "lf1927_run.py", "dw1923_run.py", "cd1917_intake.py", "cd1917_run.py",
            "cd1917_search.cpp", "dw1923_search.patch")],
        geometry=pin(GEOMETRY), input_pin_receipt=pin(WIDE), stage0=pin(OUT / "STAGE0.json"),
        schedule=dict(rungs=RUNGS, decision_cpu_ladder=CAPS, null_cpu=300, max_native_workers=2,
                      hard_awake_seconds=10800),
        seeds=SEEDS,
        source_selection="Use only the original direct cells (mask 1); drop all archived tie-only cells "
                         "(mask 2) at every ladder rung, including 360. Do not reapply ties.",
        random_rule="Two seeded uniform permutations of direct cells in body/time order per deck.",
        placement_rule="Within the same direct-cell pool, use cells inside actual practice shared "
                       "prefixes, other cells through clock 24 inclusive, 1886 trimmed-window cells "
                       "at published coordinates, then remaining cells. Sort each block by clock then body.",
        rows_rule="All 27 positions or the same 20 mutable rows as step 1923, ranked by original "
                  "effective-crib frequency (lower row ID breaks ties). The fixed identity row is always given.",
        null_rule="For each reading case, run the frozen matched glyph shuffle once at 300 CPU s. "
                  "Keep every supplied glyph, the opening through each body's last fork, body "
                  "histograms and zero adjacent doubles. A null must be keyless or capped.",
        success_rule="Score the first legal key only. Require all nine exact physical re-encryptions "
                     "and at least 98% correct letters. Each difference is certified by that replay. "
                     "A legal key below 98% counts as wrong. A paired read requires the null to pass.",
        second_key_rule="At 160 or below, after any legal first key, ask the all-key traversal for alternatives "
                        "at the same terminal first-key CPU budget, stopping after two emitted keys. "
                        "Compare the full keys and plaintexts to the first answer. If an unread-slot "
                        "completion permits a second key, certify that separately. A capped search "
                        "does not establish uniqueness.",
        pilot_rule="FA R1 all positions, top down, stop after two consecutive terminal caps/wrong keys or "
                   "a failed 240 gate. If 240 fails, use only FB R1 all positions at 240 as follow-up. "
                   "Stop at 0 if reached.",
        main_rule="Pair both Finnish decks at 360 and 240 for each arm and position variant. Continue "
                  "through the first failed joint rung below a qualifying 240. Include any deeper "
                  "pilot outcomes as already measured. Reuse identical inputs at the same budget.",
        readout_rule="Report per-deck lowest observed paired reads and joint floors on the tested ladder. "
                     "Compare P against the better of both random draws on each deck and variant. "
                     "If a joint all-position R floor is 100 or below, use the lower qualifying R "
                     "floor, tie R1, for EN1-600 and its shuffle.",
        toys_rule="32 inherited toy generators with independently thinned or emptied cribs, two "
                  "position policies and reset masks, compared with complete physical brute force. "
                  "Check the two-key companion emits exactly the first up to two all-mode witnesses.",
    )
    checkpoint("STAGE1", status="READY_TO_PUSH", protocol=pin(OUT / "FREEZE.json"))


def load_frozen():
    frozen = read(OUT / "FREEZE.json")
    push = read(OUT / "FREEZE_PUSHED.json")
    assert push["status"] == "ON_ORIGIN_MAIN" and pin(OUT / "FREEZE.json") == push["protocol"]
    for spec in (frozen["source"], frozen["binary"], frozen["pair_binary"], *frozen["code"]):
        same_bytes(pin(ROOT / spec["path"]), spec)
    return frozen


def toy_checks():
    load_frozen()
    deadline = begin("TOYS")
    random = Random(SEEDS["toys"])
    masks = Random(SEEDS["toys"] + 1)
    results = []
    for index in range(32):
        packet, reset, policy = toy(random, index)
        original_count = sum(x is not None for line in packet["crib"] for x in line)
        if index % 3 == 0:
            packet["crib"] = [[None] * len(line) for line in packet["crib"]]
        elif index % 3 == 1:
            packet["crib"] = [[x if masks.random() < 0.5 else None for x in line] for line in packet["crib"]]
        expected, trials = brute(packet, reset, policy)
        label = f"toy_{index:02d}"
        wire_path = WORK / "toys" / f"{label}.txt"
        wire_path.parent.mkdir(exist_ok=True)
        wire(wire_path, packet, reset, policy)
        native_full, keys = native(label, wire_path, 10, deadline, mode="all")
        native_pair, limited = native(label + "_two", wire_path, 10, deadline, engine=PAIR_ENGINE, mode="all")
        assert native_full["status"] == ("ENUMERATED" if expected else "KEYLESS"), label
        assert native_pair["status"] == ("TWO_KEYS" if len(expected) >= 2 else native_full["status"]), label
        assert limited == keys[:2], label
        observed = set()
        for key in keys:
            replay = audit(packet, key)
            projected = key["q_partial"]
            used = set(replay["replay_starting_slots"]) | {p for p, g in enumerate(reset) if g >= 0}
            assert {p for p, g in enumerate(projected) if g >= 0} == used
            assert all(g < 0 or g == key["q"][p] for p, g in enumerate(projected))
            assert all(g < 0 or g == key["q"][p] for p, g in enumerate(reset))
            observed.add(projected_key(projected, key["T"], key["plaintext"]))
        assert len(keys) == len(observed) and expected == observed, label
        results.append(dict(case=label, supplied_letters=sum(x is not None for line in packet["crib"] for x in line),
                            original_letters=original_count, keys=len(keys), complete_tuples=trials,
                            all_solver_cpu=native_full["solver_cpu_seconds"],
                            pair_solver_cpu=native_pair["solver_cpu_seconds"], wire=native_full["wire"]))
    assert any(x["supplied_letters"] == 0 and x["keys"] > 0 for x in results)
    assert any(x["keys"] == 0 for x in results)
    assert any(x["keys"] > 1 for x in results)
    checkpoint("TOYS", status="PASS", cases=results,
               cpu_seconds=sum(x["all_solver_cpu"] + x["pair_solver_cpu"] for x in results),
               complete_tuples=sum(x["complete_tuples"] for x in results),
               zero_letter_cases=sum(x["supplied_letters"] == 0 for x in results),
               keyless_cases=sum(x["keys"] == 0 for x in results))


def execution_path(tag):
    return WORK / "cases" / f"{tag}.json"


def solver_budget_met(attempt):
    return attempt["status"] != "CAPPED" or attempt["solver_cpu_seconds"] >= attempt["cpu_cap"] - 0.25


def second_key_results(packet, truth, policy, first, keys):
    expected = (first["q"], first["T"])
    alternatives = []
    seen = []
    for option in keys:
        signature = (option["q"], option["T"])
        assert signature not in seen
        seen.append(signature)
        if signature != expected:
            alternatives.append((option, "all_keys"))
    if not alternatives:
        holes = [i for i, glyph in enumerate(first["q_partial"]) if glyph == -1]
        if len(holes) >= 2:
            a, b = holes[:2]
            other = first["q"].copy()
            other[a], other[b] = other[b], other[a]
            alternatives.append((first | {"q": other}, "unread_slot_completion"))
    return [
        grade(packet, truth, policy, option) | dict(
            source=source, plaintext_differs=option["plaintext"] != first["plaintext"])
        for option, source in alternatives
    ]


def decision(frozen, case, arm, group, rung, force_control=False):
    tag = case_id(case, arm, group, rung)
    native_tag = case_id(case, "R1" if rung in (0, 360) and case in PLANTS else arm, group, rung)
    info = frozen["wires"][tag]
    for kind, spec in info["files"].items():
        same_bytes(spec, frozen["wires"][native_tag]["files"][kind])
        same_bytes(pin(ROOT / spec["path"]), spec)
    destination = execution_path(native_tag)
    if destination.exists():
        return read(destination) | {"case": tag}
    original, _, truth = materials(case)
    policy = policy_for(original, truth, group)
    ranking = frozen["placement"][case]["cell_order"][arm]
    packet = reduce_crib(original, map(tuple, ranking[:rung]))
    assert len(ranking[:rung]) == rung
    plant_input = ROOT / info["files"]["plant"]["path"]
    shuffle_input = ROOT / info["files"]["shuffle"]["path"]
    attempts = []
    for cap in CAPS:
        native_out, keys = yield native_tag + f"_first_{cap}", plant_input, cap, ENGINE, "first"
        attempts.append(native_out)
        if native_out["status"] != "CAPPED" or not solver_budget_met(native_out):
            break
    result = dict(case=tag, native_case=native_tag, supplied_letters=rung,
                  attempts=attempts, first=None, second=None, control=None, qualified=False)
    if keys:
        first, = keys
        result["first"] = grade(packet, truth, policy, first)
        result["status"] = result["first"]["status"]
        assert native_out["status"] == "KEY"
    else:
        result["status"] = native_out["status"]
    if result["status"] == "READ" or force_control:
        null, null_keys = yield native_tag + "_shuffle_300", shuffle_input, 300, ENGINE, "first"
        result["control"] = dict(attempt=null, glyphs_changed=info["shuffle_changed"],
                                 grade=None, passed=null["status"] in ("KEYLESS", "CAPPED")
                                 and solver_budget_met(null))
        if null_keys:
            control_key, = null_keys
            control, altered = shuffle(packet, info["shuffle_seed"])
            assert altered == info["shuffle_changed"]
            result["control"]["grade"] = grade(control, truth, policy, control_key)
        result["qualified"] = result["status"] == "READ" and result["control"]["passed"]
    if keys and rung <= 160:
        alt_native, alt_keys = yield native_tag + f"_second_{cap}", plant_input, cap, PAIR_ENGINE, "all"
        alternatives = second_key_results(packet, truth, policy, first, alt_keys)
        result["second"] = dict(attempt=alt_native, alternatives=alternatives,
                                distinct_keys_certified=len(alternatives),
                                distinct_plaintext_seen=any(x["plaintext_differs"] for x in alternatives))
    destination.parent.mkdir(exist_ok=True)
    write(destination, result | {"case": native_tag})
    summary = result["first"]["correct_letters"] if result["first"] else None
    print(tag, result["status"], summary, [(a["cpu_cap"], a["status"]) for a in attempts], flush=True)
    return result


def run_batch(generators, deadline):
    """Launch at most two independent native decisions and wait for both."""
    assert 1 <= len(generators) <= 2
    pending = {i: (gen, None) for i, gen in enumerate(generators)}
    results = {}
    while pending:
        children = []
        try:
            for i, (gen, answer) in list(pending.items()):
                try:
                    label, path, cap, engine, mode = gen.send(answer)
                except StopIteration as done:
                    results[i] = done.value
                    del pending[i]
                    continue
                child = start_native(label, path, cap, deadline, engine=engine, mode=mode)
                children.append((i, label, path, cap, child))
            for i, label, path, cap, child in children:
                answer = finish_native(label, child, path, cap, deadline)
                pending[i] = (pending[i][0], answer)
        finally:
            for _, _, _, _, child in children:
                if child is not None and child.poll() is None:
                    child.kill()
                    child.wait()
    return [results[i] for i in range(len(generators))]


def pilot():
    frozen = load_frozen()
    assert read(OUT / "TOYS.json")["status"] == "PASS"
    deadline = begin("STAGE2")
    decisions = []
    consecutive = 0
    opened = False
    follow_up = None
    for rung in RUNGS:
        row, = run_batch([decision(frozen, PLANTS[0], "R1", "all", rung)], deadline)
        decisions.append(row)
        if rung == 240:
            opened = row["qualified"]
            if not opened:
                follow_up, = run_batch([decision(frozen, PLANTS[1], "R1", "all", 240)], deadline)
                break
        consecutive = consecutive + 1 if row["status"] in ("WRONG_KEY", "CAPPED") else 0
        if consecutive >= 2:
            break
    checkpoint("STAGE2", status="OPEN" if opened else "CLOSED_AT_240", cases=decisions, fb_240=follow_up)


def panel():
    frozen = load_frozen()
    deadline = begin("STAGE3")
    if not (pilot_result := read(OUT / "STAGE2.json"))["status"] == "OPEN":
        checkpoint("STAGE3", status="NOT_OPENED", reason=pilot_result["status"], cases=[])
        return
    decisions = []
    for group in GROUPS:
        for arm in ARMS:
            for rung in RUNGS:
                if deadline - awake() <= 2:
                    checkpoint("STAGE3", status="AWAKE_LIMIT", cases=decisions)
                    return
                variants = [decision(frozen, case, arm, group, rung) for case in PLANTS]
                try:
                    rows = run_batch(variants, deadline)
                except TimeoutError:
                    checkpoint("STAGE3", status="AWAKE_LIMIT", cases=decisions, interrupted=[group, arm, rung])
                    return
                decisions.extend(rows)
                if rung != 360 and not all(row["qualified"] for row in rows):
                    break
    checkpoint("STAGE3", status="COMPLETE", cases=decisions)


def readout():
    frozen = load_frozen()
    deadline = begin("STAGE4")
    pilot_result = read(OUT / "STAGE2.json")
    panel_result = read(OUT / "STAGE3.json")
    rows = {row["case"]: row for row in [*pilot_result["cases"], *panel_result["cases"]]}
    if pilot_result["fb_240"]:
        rows[pilot_result["fb_240"]["case"]] = pilot_result["fb_240"]
    floors = {}
    placement_wins = {}
    for group in GROUPS:
        floors[group] = {}
        for arm in ARMS:
            per_deck = {case: [rung for rung in RUNGS
                               if rows.get(case_id(case, arm, group, rung), {}).get("qualified")]
                        for case in PLANTS}
            common = set.intersection(*(set(values) for values in per_deck.values()))
            floors[group][arm] = dict(
                paired=min(common, default=None),
                per_deck={case: min(values, default=None) for case, values in per_deck.items()},
                tested={case: [rung for rung in RUNGS if case_id(case, arm, group, rung) in rows]
                        for case in PLANTS},
            )
        wins = {}
        for case in PLANTS:
            fs = [floors[group][arm]["per_deck"][case] for arm in ARMS]
            wins[case] = fs[2] < min(fs[:2]) if all(x is not None for x in fs) else None
        placement_wins[group] = wins
    eligible = sorted((floors["all"][arm]["paired"], arm) for arm in ARMS[:2]
                      if floors["all"][arm]["paired"] is not None and floors["all"][arm]["paired"] <= 100)
    english = None
    if eligible:
        rung, arm = eligible[0]
        english, = run_batch([decision(frozen, ENGLISH, arm, "all", rung, force_control=True)], deadline)
        rows[english["case"]] = english
    unique = {row["native_case"]: row for row in rows.values()}
    cpu = 0.0
    for row in unique.values():
        all_attempts = [*row["attempts"]]
        all_attempts += [row[field]["attempt"] for field in ("second", "control") if row[field]]
        cpu += sum(attempt["solver_cpu_seconds"] for attempt in all_attempts)
    checkpoint("STAGE4", status="COMPLETE", floors=floors, strict_placement_win_per_deck=placement_wins,
               english=english, unique_plant_cases=len(unique), ladder_solver_cpu_seconds=round(cpu, 6),
               wrong_keys=sum(row["status"] == "WRONG_KEY" for row in unique.values()),
               ambiguities=sum(bool(row["second"] and row["second"]["distinct_keys_certified"])
                               for row in unique.values()),
               distinct_plaintext_ambiguities=sum(bool(row["second"] and row["second"]["distinct_plaintext_seen"])
                                                  for row in unique.values()),
               controls={status: sum(bool(row["control"] and row["control"]["attempt"]["status"] == status)
                                     for row in unique.values()) for status in ("KEYLESS", "CAPPED", "KEY")})


def main():
    configure_local_writes()
    stages = {"intake": intake, "freeze": freeze, "toys": toy_checks, "pilot": pilot,
              "panel": panel, "readout": readout}
    for name in sys.argv[1:]:
        stages[name]()


if __name__ == "__main__":
    main()
