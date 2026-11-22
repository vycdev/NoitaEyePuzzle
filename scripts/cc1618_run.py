"""Frozen COPYCYCLES83 stages. Synthetic data stays in the process."""

import datetime as dt
import hashlib
import json
import os
from pathlib import Path
from random import Random
import resource
import shutil
import signal
import time

from cc1618_cycles import (
    Branch, Budget, Capped, RSS_GUARD, check_memory, compose, group_charts,
    inverse, oracle_possible, peak_rss, shared_cycles, split_chart, verify_result,
)
from cc1618_verify import run_tiny, walk_type

ROOT = Path(__file__).resolve().parents[1]
RESULTS = ROOT / "results/copycycles83_1618_20261122"
START = dt.datetime.fromisoformat("2026-11-22T16:39:23+00:00")
HARD_SECONDS = 7200
MEMORY = 3 * 2**30
MIN_DISK = 6 * 2**30
N = 83
LENGTHS = (98, 102, 117, 101, 136, 123, 118, 119, 113)
READERS = tuple(3 * a for a in range(27))
ENTRANCES = ((0, 49, 1, 62, 24), (2, 53, 3, 66, 32))
WORD_LEN = 13
ROTATION = 5
LAWS = ("free", "W4")
SEEDS = {"pilot": 1618001000, "confirmation": 1618002000}
SEARCH_NODES = 250_000
SEARCH_SECONDS = 3
ROW_DRAWS = 2048
PUBLIC = "results/editcells_1267_20261110/REPAIRED_CONTRACT.json"
PUBLIC_BLOB = "f48fde014a16ffc962e411c857d60796d29a3a9f"
GLOBALS_GUARD = ("Common 83-card reset deck at the start of each body; "
                 "same A27 reader per letter; emit before the update; "
                 "one fixed right-action permutation per letter across bodies; "
                 "all equalities in the single chosen source branch; "
                 "literal copies at the listed aligned runs and their pinned chart arrows.")


def write(name, data):
    path = RESULTS / (name + ".json")
    path.write_text(json.dumps(data, sort_keys=True, indent=2) + "\n")


def now_row(stage):
    now = dt.datetime.now(dt.timezone.utc)
    return {"stage": stage, "utc": now.isoformat(), "elapsed_awake_seconds":
            round((now - START).total_seconds(), 3),
            "runner_cpu_seconds": round(time.process_time(), 6),
            "disk_free_bytes": shutil.disk_usage(ROOT).free, "peak_rss_bytes": peak_rss()}


def checkpoint(stage, **extra):
    check_memory()
    row = dict(now_row(stage), **extra)
    with (RESULTS / "CLOCK.jsonl").open("a") as log:
        log.write(json.dumps(row, sort_keys=True) + "\n")
    print(json.dumps(row, sort_keys=True), flush=True)
    return row


def start_stage(stage, seconds):
    row = checkpoint(stage + "_before", stage_alarm_seconds=seconds)
    if row["disk_free_bytes"] < MIN_DISK:
        raise RuntimeError("disk under frozen 6 GiB floor")
    room = int(HARD_SECONDS - row["elapsed_awake_seconds"])
    if room < seconds + 60:
        raise RuntimeError("insufficient remaining awake time for stage and closeout")
    signal.alarm(seconds)


def end_stage(stage, **details):
    signal.alarm(0)
    checkpoint(stage + "_after", **details)


def freeze():
    # Only source-code files are opened here. The target pin is Git tree metadata.
    pins = {}
    for source in ("cc1618_cycles.py", "cc1618_verify.py", "cc1618_run.py"):
        pins["scripts/" + source] = hashlib.sha256((ROOT / "scripts" / source).read_bytes()).hexdigest()
    protocol = {
        "scope": "Tier 1 synthetic calibration of a guarded copy consequence. Zero key fitting.",
        "start_utc": START.isoformat(), "hard_awake_seconds": HARD_SECONDS,
        "source_code_sha256": pins, "memory_envelope_bytes": MEMORY, "disk_launch_min_bytes": MIN_DISK,
        "memory": ("Try RLIMIT_AS. If the platform rejects it, enforce a 512 MiB peak-RSS "
                   "stop at stages and at most every 256 bounded search nodes. Input size, "
                   "card count, launch count, and search table size are capped independently."),
        "memory_guard_bytes": RSS_GUARD,
        "worker_processes": 1, "worker_threads": 1, "row_draw_limit": ROW_DRAWS,
        "cards": N, "readers": READERS, "body_lengths": LENGTHS,
        "geometry": ENTRANCES, "coordinate_masks": [list(range(r[-1])) for r in ENTRANCES],
        "coordinate_convention": "0-based, header stripped, chart origins are before emission",
        "source": ("Independent uniform A27 filler and two frozen copied passages. Within each "
                   "pair the target starts with the source's entire prefix, then a length-13 "
                   "block. The second block is the first rotated left by five in true "
                   "plants; the matching control replaces the second target block by the "
                   "remaining disjoint 13 nonzero action rows, in independently sampled order. "
                   "Letters 1..26 are split at random into those blocks. Two pair contexts "
                   "are sampled independently. Same reset, key rows, source entrances and "
                   "source copy content in paired arms."),
        "law": {"free": "C0nd, independent uniform U rows conditioned on all no-double checks",
                "W4": ("T0 identity, each other T is uniform on support-four permutations "
                       "conditioned on legal no doubles, and U(p)=(T(p)+1) mod 83")},
        "same_test_premise": ("Same guarded entrance equality and literal-copy hypotheses are "
                              "given to both arms. Actual controls retain each literal copy "
                              "and break only the planted shared entrance-word relation."),
        "matching": ("Within a pair the source body, both coordinate masks, the same exact "
                     "ordered source glyph list, and hence the number of arrows and the "
                     "domain mask are unchanged. Target images come from physical copy "
                     "emissions and must be injective. No outcome/shape-based draw rejection."),
        "panels": {panel: [{"law": LAWS[i % 2], "seed": root + i} for i in range(8)]
                   for panel, root in SEEDS.items()},
        "seed_streams": "Random(seed); key Random(seed+10000); no replacement seeds",
        "stop_rule": ("Each panel requires 8/8 verified feasible plants, 16/16 feasible "
                      "individual charts per arm, and >=6/8 verified "
                      "impossible joined controls. Both laws have four slots. Caps count "
                      "against the denominators. Stop at the first missed panel."),
        "grouping": ("Use only fixed branch equalities for letter classes. Reduce full signed "
                     "prefix difference. Merge equal full reduced words, or inverse full "
                     "words after arrow reversal; union their arrows. Group distinct full "
                     "transports via the cyclic reduction up to rotation and inversion. "
                     "Zero cores are identities and are ineligible."),
        "comparison": ("Exact individual completion space and cycle-count range per chart. "
                       "Require a common cycle type in the group. Compare exact joined range "
                       "to intersection of the individual count ranges and check whether "
                       "each separate-closure type survives the join."),
        "per_join_and_independent_verifier": {"nodes": SEARCH_NODES, "seconds": SEARCH_SECONDS},
        "public_guard": GLOBALS_GUARD,
        "public_pin": {"path": PUBLIC, "git_blob": PUBLIC_BLOB, "selection": "S3",
                       "edits": [[6, 70], [7, 83]]},
        "public_match": ("A nonidentity group of exactly two distinct transports, one pinned "
                         "dense run per transport, with the same signed-core profile up to "
                         "inversion (13 distinct same-sign generators). Relative offset masks "
                         "and paired per-map arrow counts must equal a profile present in both "
                         "synthetic panels under each law. Geometry is matched locally, by "
                         "chart shape of the coordinate footprint and reduced-word profile, "
                         "without fitting glyph labels. Pinned closure arrows are consumed as "
                         "given, so charts with uncalibrated exposure stay ineligible."),
        "stage_alarms_seconds": {"tiny": 120, "freeze": 15, "pilot": 150,
                                 "confirmation": 150, "public": 240},
    }
    write("FREEZE", protocol)
    return protocol


def draw_moves(law, seed):
    rng = Random(seed)
    moves, perturbations, counts = [], [], []
    for letter, reader in enumerate(READERS):
        for attempt in range(1, ROW_DRAWS + 1):
            row = list(range(N))
            if law == "free":
                rng.shuffle(row)
                move = tuple(row)
            else:
                if letter:
                    support = sorted(rng.sample(range(N), 4))
                    images = support[:]
                    rng.shuffle(images)
                    if any(a == b for a, b in zip(support, images)):
                        continue
                    for a, b in zip(support, images):
                        row[a] = b
                move = tuple((p + 1) % N for p in row)
            if all(move[r] != reader for r in READERS):
                moves.append(move)
                perturbations.append(tuple(row))
                counts.append(attempt)
                break
        else:
            raise Capped
    deck = list(range(N))
    rng.shuffle(deck)
    return tuple(deck), moves, perturbations, counts


def synthetic_sources(seed):
    rng = Random(seed)
    symbols = rng.sample(range(1, 27), 26)
    word, independent = symbols[:WORD_LEN], symbols[WORD_LEN:]
    rotated = word[ROTATION:] + word[:ROTATION]
    bodies = [[rng.randrange(27) for _ in range(length)] for length in LENGTHS]
    edges = []
    for k, (i, p, j, q, length) in enumerate(ENTRANCES):
        block = word if k == 0 else rotated
        bodies[j][:q + length] = bodies[i][:p] + block + bodies[i][p:p + length]
        edges.extend(((i, t), (j, t)) for t in range(p))
        edges.extend(((i, p + t), (j, q + t)) for t in range(length))
    _, p, j, q, _ = ENTRANCES[0]
    _, p2, j2, q2, _ = ENTRANCES[1]
    edges.extend(((j, p + (r + ROTATION) % WORD_LEN), (j2, p2 + r))
                 for r in range(q - p))
    control = [body[:] for body in bodies]
    control[j2][p2:q2] = independent
    assert all(bodies[i][p] == bodies[j][q] for (i, p), (j, q) in edges)
    branch = Branch(LENGTHS, edges)
    return bodies, control, branch


def trace(bodies, deck, moves):
    glyphs, states = [], []
    for body in bodies:
        current = deck
        values, before = [], []
        for letter in body:
            before.append(current)
            values.append(current[READERS[letter]])
            current = tuple(current[p] for p in moves[letter])
        glyphs.append(values)
        states.append(before + [current])
    return glyphs, states


def physical_replay(law, bodies, deck, moves, rows, glyphs, states):
    if law == "free":
        pushes = [{p: k for k, p in enumerate(move)} for move in moves]
    else:
        pushes = [{p: k for k, p in enumerate(row)} for row in rows]
    start = [deck.index(glyph) for glyph in range(N)]
    assert all(sorted(move) == list(range(N)) for move in moves)
    assert all(moves[a][r] != READERS[a] for a in range(27) for r in READERS)
    if law == "W4":
        assert all(sum(p != v for p, v in enumerate(row)) == (4 if a else 0)
                   for a, row in enumerate(rows))
    for body, output, snapshots in zip(bodies, glyphs, states):
        places = start[:]
        previous = None
        for k, a in enumerate(body):
            actual = places.index(READERS[a])
            assert output[k] == actual and previous != actual
            assert all(snapshots[k][site] == name for name, site in enumerate(places))
            previous = actual
            if law == "free":
                places = [pushes[a][site] for site in places]
            else:
                places = [pushes[a][(site - 1) % N] for site in places]
        assert all(snapshots[-1][site] == name for name, site in enumerate(places))
    return sum(map(len, bodies))


def new_budget():
    return Budget(SEARCH_NODES, SEARCH_SECONDS)


def compare_group(group):
    arrows = [chart["arrows"] for chart in group]
    charts = [split_chart(N, pairs) for pairs in arrows]
    budget = new_budget()
    result = shared_cycles(charts, budget)
    result["search_nodes"] = budget.nodes
    check = new_budget()
    result["verification"] = verify_result(charts, arrows, result, check)
    result["verification_nodes"] = check.nodes
    result["individual_types"] = [
        {"closed": chart.fixed_lengths, "paths": tuple(map(len, chart.paths)),
         "unused": len(chart.unused), "separate_closure_type": chart.loose_type}
        for chart in charts]
    if result["verification"] == "VERIFIED":
        # Report a concrete type lost, if the canonical individual upper witness is lost.
        result["separate_closure_type_survives"] = []
        for chart in charts:
            joint_budget = new_budget()
            try:
                survives = all(oracle_possible(other, chart.loose_type, joint_budget)
                               for other in charts)
            except Capped:
                survives = "UNKNOWN"
            result["separate_closure_type_survives"].append(survives)
    return result


def panel_case(law, seed):
    deck, moves, rows, draws = draw_moves(law, seed + 10000)
    bodies, control, branch = synthetic_sources(seed)
    emitted = []
    arms = {}
    for name, sources in (("true", bodies), ("control", control)):
        glyphs, states = trace(sources, deck, moves)
        replayed = physical_replay(law, sources, deck, moves, rows, glyphs, states)
        runs, masks, actual_types = [], [], []
        for i, p, j, q, length in ENTRANCES:
            assert sources[i][p:p + length] == sources[j][q:q + length]
            left = glyphs[i][p:p + length]
            right = glyphs[j][q:q + length]
            arrows = sorted(set(zip(left, right)))
            actual = compose(states[j][q], inverse(states[i][p]))
            assert all(actual[src] == dst for src, dst in arrows)
            split_chart(N, arrows)
            runs.append(dict(i=i, s=p, j=j, t=q, n=length, arrows=arrows))
            masks.append(left)
            actual_types.append(walk_type(actual))
        groups = group_charts(branch, runs)
        assert len(groups) == 1
        core, group = next(iter(groups.items()))
        assert len(core) == WORD_LEN and len(group) == 2
        assert all(len(transport["runs"]) == 1 for transport in group)
        if name == "true":
            assert actual_types[0] == actual_types[1]
        emitted.append(masks)
        arms[name] = {"physical_replay_characters": replayed, "canonical_word": core,
                      "observed_charts": runs, "comparison": compare_group(group),
                      "physical_relative_types": actual_types}
    assert emitted[0] == emitted[1]
    true, null = arms["true"]["observed_charts"], arms["control"]["observed_charts"]
    assert [len(r["arrows"]) for r in true] == [len(r["arrows"]) for r in null]
    for a, b in zip(true, null):
        assert [src for src, _ in a["arrows"]] == [src for src, _ in b["arrows"]]
    return {"law": law, "seed": seed, "move_draws": draws,
            "matched_masks": True, "chart_profile": chart_profile(true), **arms}


def chart_profile(runs):
    return tuple(sorted((r["n"], len(r["arrows"])) for r in runs))


def score_panel(name, slots):
    rows = []
    for slot in slots:
        try:
            rows.append(panel_case(slot["law"], slot["seed"]))
        except Capped:
            rows.append(dict(slot, generation_status="UNKNOWN"))
    stats = {}
    for law in LAWS:
        selected = [r for r in rows if r["law"] == law]
        summaries = {}
        for arm, required in (("true", "FEASIBLE"), ("control", "IMPOSSIBLE")):
            trials = [r[arm]["comparison"] for r in selected if arm in r]
            verified = [r for r in trials if r["verification"] == "VERIFIED"]
            summaries[arm] = {"cases": len(selected),
                              "required_outcomes": sum(r["status"] == required for r in verified),
                              "verified_feasible": sum(r["status"] == "FEASIBLE" for r in verified),
                              "verified_impossible": sum(r["status"] == "IMPOSSIBLE" for r in verified),
                              "unknown": len(selected) - len(verified),
                              "valid_individual_charts": sum(len(r["individual_ranges"]) for r in trials)}
        stats[law] = summaries
    accepted = sum(stats[law]["true"]["required_outcomes"] for law in LAWS)
    excluded = sum(stats[law]["control"]["required_outcomes"] for law in LAWS)
    individual = {arm: sum(stats[law][arm]["valid_individual_charts"] for law in LAWS)
                  for arm in ("true", "control")}
    result = {"panel": name, "per_law": stats, "true_accepted": accepted, "control_excluded": excluded,
              "individual_charts_feasible": individual, "rows": rows,
              "passed": accepted == 8 and excluded >= 6 and set(individual.values()) == {16}}
    write(name.upper(), result)
    return result


def public_search(pilot, confirmation):
    # This is the only call site that opens the public branch. It follows both passes.
    path = ROOT / PUBLIC
    assert path.stat().st_size <= 2**20
    raw = path.read_bytes()
    git_digest = hashlib.sha1(f"blob {len(raw)}\0".encode() + raw).hexdigest()
    assert git_digest == PUBLIC_BLOB
    contract = json.loads(raw)
    branch = contract["selections"]["S3"]
    assert branch["best_edit_cells"] == [[6, 70], [7, 83]]
    source = Branch(LENGTHS, branch["background"] + branch["source_equalities"])
    runs = branch["full_closure_runs"]
    grouped = group_charts(source, runs)
    observed = [set(r["chart_profile"] for r in panel["rows"] if r["law"] == law and "true" in r)
                for panel in (pilot, confirmation) for law in LAWS]
    profiles = set.intersection(*observed)
    candidates, eligible, incremental = [], 0, 0
    for core, group in grouped.items():
        if not core or len(group) < 2:
            continue
        row = {"core": core, "transports": group, "status": "OUTSIDE_MATCHED_GEOMETRY"}
        candidates.append(row)
        if (len(group) != 2 or any(len(g["runs"]) != 1 for g in group)
                or len(core) != WORD_LEN or len(set(map(abs, core))) != WORD_LEN
                or len({x > 0 for x in core}) != 1):
            continue
        profile = chart_profile([g["runs"][0] for g in group])
        row["profile"] = profile
        if profile not in profiles:
            continue
        eligible += 1
        result = compare_group(group)
        row.update(status=result["status"], comparison=result)
        if result["verification"] == "VERIFIED":
            stronger = (result["status"] == "IMPOSSIBLE" or
                        result["count_range"] != result["baseline_intersection"])
            incremental += stronger
            row["incremental_bound_or_conflict"] = stronger
        else:
            row["status"] = "UNKNOWN"
    result = {"status": "EVALUATED", "source_git_blob": git_digest,
              "coordinates": contract["coordinates"], "guard": GLOBALS_GUARD,
              "fixed_background": branch["background"], "source_equalities": branch["source_equalities"],
              "edits": branch["best_edit_cells"], "input_runs": len(runs),
              "individual_chart_baseline": [
                  {"run": [r[k] for k in ("i", "s", "j", "t", "n")],
                   "cycle_count_range": (c.individual_min, c.individual_max),
                   "closed": c.fixed_lengths, "paths": tuple(map(len, c.paths)), "unused": len(c.unused)}
                  for r in runs for c in (split_chart(N, r["arrows"]),)],
              "calibrated_profiles": sorted(profiles),
              "distinct_eligible_groups": eligible, "verified_incremental_groups": incremental,
              "candidates": candidates}
    write("PUBLIC", result)
    return result


def timed_out(_sig, _frame):
    raise RuntimeError("frozen stage alarm")


def run():
    assert os.getcwd() == str(ROOT)
    assert RESULTS.is_dir()
    try:
        resource.setrlimit(resource.RLIMIT_AS, (MEMORY, MEMORY))
        memory_limit = "RLIMIT_AS and RSS guard"
    except (OSError, ValueError):
        memory_limit = "bounded search with RSS guard; RLIMIT_AS rejected"
    signal.signal(signal.SIGALRM, timed_out)
    checkpoint("runner_start", memory_limit=memory_limit, memory_guard_bytes=RSS_GUARD)
    start_stage("tiny", 120)
    tiny = run_tiny()
    write("TINY", tiny)
    end_stage("tiny", status=tiny["status"], joined_checks=tiny["joined_oracle_checks"])

    start_stage("freeze", 15)
    protocol = freeze()
    end_stage("freeze", sha256=hashlib.sha256((RESULTS / "FREEZE.json").read_bytes()).hexdigest())
    outcomes = {}
    for panel in ("pilot", "confirmation"):
        start_stage(panel, 150)
        result = score_panel(panel, protocol["panels"][panel])
        outcomes[panel] = result
        end_stage(panel, passed=result["passed"], true_accepted=result["true_accepted"],
                  control_excluded=result["control_excluded"])
        if not result["passed"]:
            statuses = {"gate": "STOPPED_UNPOWERED", "stopped_at": panel,
                        "confirmation": outcomes.get("confirmation", {}).get("passed", "NOT_RUN"),
                        "public": "NOT_RUN", "public_file_reads": 0,
                        "distinct_eligible_groups": None, "verified_incremental_groups": None}
            write("GATE", statuses)
            checkpoint("gate_after", **statuses)
            return
    start_stage("public", 240)
    result = public_search(outcomes["pilot"], outcomes["confirmation"])
    statuses = {"gate": "PASSED", "public": result["status"], "public_file_reads": 1,
                "distinct_eligible_groups": result["distinct_eligible_groups"],
                "verified_incremental_groups": result["verified_incremental_groups"]}
    write("GATE", statuses)
    end_stage("public", **statuses)


if __name__ == "__main__":
    run()
