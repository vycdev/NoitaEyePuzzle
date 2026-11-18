"""Freeze and run the exact 1393 Noita practice engine at three-eighths known."""
import argparse
from array import array
from functools import lru_cache
from hashlib import sha256
from itertools import combinations
from pathlib import Path
import json
import math
import subprocess

from lb1394_common import FLOOR, GIB, LENGTHS, READERS, ROOT, load, pin, rows, select_r2, verify_pin, write
from pt1436_gate import PUBLISHED, gate_files, need, physical, unpack, verified
from pt1436_watch import OUT, WORK, checkpoint, children, setup

PRACTICE = ROOT / "generated/gf1430/inputs"
PRACTICE_PINS = ROOT / "results/gapfill_1430_20261118/INPUTS.json"
LANE2 = ROOT.with_name("NoitaEyePuzzle-lane2")
CASES = ("EN_a", "EN_c", "en1", "fi0")
NULL = "gate_null"
PREFIXES = (37, 38, 44, 38, 51, 46, 44, 45, 42)
BASE_WIDTH, STAGE1_CAP, STAGE2_CAP, PILOT_CAP = 20000, 1200, 2400, 120
MIN_CORRECT = 1007
FACTORS = (4, 8, 16)
SELECTOR = ROOT / "results/multicert_1383_20261117/RULE_FREEZE.json"
GUARD = ROOT / "results/guard38_1404_20261118/GUARD_THRESHOLDS.json"
BINARY = WORK / "assets/refill"
PLAN = OUT / "PROTOCOL.json"
SIZEOF_BEAM_STATE_AND_OVERHEAD = 56 + 128


def path(tag, suffix=""):
    return WORK / "runs" / f"{tag}.json{suffix}"


def body_graph(case):
    known = {(): 0}
    edges, observations = [], []
    for ct, crib, limit in zip(case["ciphertext"], case["crib"], PREFIXES, strict=True):
        need(len(ct) == len(crib) and all(0 <= x < 29 for x in ct), "Bad practice cards")
        need(all(0 <= x < 27 for x in crib[:limit]) and all(x == -1 for x in crib[limit:]),
             "Bad practice prefix")
        parent = ()
        for i, x in enumerate(crib[:limit]):
            observations.append((known[parent], READERS[x], ct[i]))
            if i < limit-1:
                child = parent + (x,)
                if child not in known:
                    known[child] = len(known)
                    edges.append((known[parent], known[child], x))
                parent = child
    return len(known), edges, observations


def packet(tag, case, budget, width=BASE_WIDTH, *, key=None, observer=None,
           enum_limit=0, node_limit=0):
    lang = case["language"]
    n, alphabet = 29, 27
    blank = [-1] * n
    q, moves = (blank, [blank] * alphabet) if key is None else (key["q"], key["T"])
    states, edges, observations = body_graph(case)
    fields = [[n, alphabet, 4, budget, enum_limit, 1436, 0], q, *moves,
              [states, len(edges), len(observations)], *edges, *observations, [0], [9]]
    for ct, known in zip(case["ciphertext"], case["crib"], strict=True):
        fields.extend([[len(ct)], ct, known])
    fields.extend([[WORK / "assets" / f"lm_{lang}.bin"], [0], ["-"],
                   [WORK / "assets" / f"S_{lang}.bin"], [width],
                   [observer or "-", node_limit, "frequent"]])
    output = WORK / "inputs" / f"{tag}.txt"
    output.write_text("".join(" ".join(map(str, line)) + "\n" for line in fields))
    return output


def call(tag, inp, budget, binary=BINARY):
    return (tag, [binary, inp, path(tag)], budget + 18)


def matches_prefix(case, key):
    for ct, crib, limit in zip(case["ciphertext"], case["crib"], PREFIXES, strict=True):
        deck = key["q"][:]
        for x, observed in zip(crib[:limit], ct[:limit], strict=True):
            if deck[READERS[x]] != observed:
                return False
            deck = [deck[(s + 1) % 29] for s in key["T"][x]]
    return True


def wrong_row(case, key):
    for letter in range(1, 27):
        for i, j, k in combinations(range(29), 3):
            row = list(range(29))
            row[i], row[j], row[k] = j, k, i
            if row == key["T"][letter] or any((row[p]+1) % 29 == READERS[letter] for p in READERS):
                continue
            moves = key["T"][:]
            moves[letter] = row
            changed = dict(key, T=moves)
            if not matches_prefix(case, changed):
                return changed, dict(letter=letter, sites=[i, j, k], legal_three_cycle=True)
    raise RuntimeError("No legal wrong-row prefix counterexample")


def prep():
    checkpoint("STAGE0_PRACTICE_START")
    freeze, assets, _, _ = gate_files()
    pins = load(PRACTICE_PINS)["cases"]
    specs, calls = {}, []
    for tag in (*CASES, NULL):
        spec = pins[tag]
        original = verified(spec["local"])
        case = load(original)
        need(tuple(map(len, case["ciphertext"])) == tuple(map(len, case["crib"])) == LENGTHS,
             f"{tag} unexpected framing")
        need(case["language"] == spec["language"], f"{tag} unexpected language")
        if "packet_source" in spec:
            external = Path(spec["packet_source"]["path"])
            need(external == LANE2 / "generated/bp1400/inputs" / f"{tag}_original.txt",
                 f"{tag} outside source allowlist")
            upstream = unpack(verified(spec["packet_source"]))
            need(all(upstream[k] == case[k] for k in ("ciphertext", "crib")),
                 f"{tag} port packet differs")
        witness, trace_key = None, None
        if tag != NULL:
            witness = PRACTICE / f"{tag}.witness.json"
            key = load(witness)
            physical(key, case)
            trace_key = WORK / "inputs" / f"{tag}.trace_key.txt"
            trace_key.write_text("".join(" ".join(map(str, line))+"\n"
                                         for line in [key["q"], *key["T"]]))
            inp = packet(f"round_{tag}", case, 30, key=key, enum_limit=1)
            calls.append(call(f"round_{tag}", inp, 30))
        base = packet(f"S1_{tag}", case, STAGE1_CAP, observer=trace_key)
        unpacked = unpack(base)
        blank = [-1]*(29*28)
        need(unpacked["declarations"] == blank and
             all(unpacked[k] == case[k] for k in ("ciphertext", "crib")), "Adapter changed puzzle")
        specs[tag] = dict(source=pin(original), provenance=spec, input=pin(base), language=case["language"],
                          witness=pin(witness) if witness else None,
                          tracker=pin(trace_key) if trace_key else None,
                          graph_states=unpacked["graph"][0],
                          state_bytes=(27+unpacked["graph"][0])*2*29*4+SIZEOF_BEAM_STATE_AND_OVERHEAD)
    case = load(verified(specs["EN_a"]["source"]))
    mutation, altered = wrong_row(case, load(verified(specs["EN_a"]["witness"])))
    wrong = packet("wrong_row", case, 30, key=mutation, enum_limit=1)
    calls.append(call("wrong_row", wrong, 30))
    for job in calls:   # The independent gate replay can use the second worker during preflight.
        children([job])
    controls = {}
    for tag in CASES:
        run = f"round_{tag}"
        source = load(verified(specs[tag]["source"]))
        expected = physical(load(verified(specs[tag]["witness"])), source)
        certified = list(rows(path(run, ".texts.jsonl")))
        need(len(certified) == 1 and physical(certified[0]["witness"], source) == expected,
             f"{tag} native fixed-key control differs")
        controls[tag] = dict(correct=len(expected), messages=9, status=load(path(run))["status"],
                             timing=load(WORK / "runs" / f"{run}.child.json"), native=pin(path(run)))
    bad = load(path("wrong_row"))
    need(bad["status"] == "UNSAT" and bad["distinct_texts"] == 0, "Wrong row not rejected")
    checkpoint("STAGE0_PRACTICE", status="PASS", cases=specs, fixed_key=controls,
               wrong_row=dict(altered, status=bad["status"], input=pin(wrong), native=pin(path("wrong_row")),
                              timing=load(WORK / "runs/wrong_row.child.json")),
               prefixes=list(PREFIXES), known=sum(PREFIXES), bounded_gaps=0,
               assets={name: pin(p) for name, p in assets.items()},
               engine_freeze=pin(PUBLISHED / "RUN_FREEZE.json"),
               engine_mode=freeze["interpretation"])


def protocol():
    checkpoint("FREEZE_START")
    audit = load(OUT / "STAGE0_AUDIT.json")
    replay = load(OUT / "STAGE0_REPLAY.json")
    controls = load(OUT / "STAGE0_PRACTICE.json")
    need(all(x["status"] == "PASS" for x in (audit, replay, controls)), "Stage 0 did not agree")
    rule = load(SELECTOR)
    need((rule["chosen_rule"], rule["k"], rule["readability_floor"], rule["R2_agreement"]) ==
         ("R2", 20, FLOOR, .98), "R2 pins disagree")
    write(PLAN, dict(
        status="FROZEN_BEFORE_ANY_3_8_UNKNOWN_KEY_DECODE",
        engine=controls["assets"]["refill"], engine_freeze=controls["engine_freeze"],
        assets=controls["assets"], runtime_flags=[],
        stage0=[pin(OUT / f"STAGE0_{x}.json") for x in ("AUDIT", "REPLAY", "PRACTICE")],
        scripts=[pin(ROOT / "scripts" / f"pt1436_{name}.py") for name in ("practice", "gate", "watch")],
        cases=controls["cases"], roster=[*CASES, NULL], prefixes=list(PREFIXES),
        selector=dict(r2=pin(SELECTOR), floor=FLOOR, k=20, agreement=.98, r0_margin=rule["margin_R0"],
                      guard=pin(GUARD), worst_message=load(GUARD)["cutoffs"]["worst_message"],
                      c1="R2 if it returns, else guarded R0 using packet language"),
        stage1=dict(seconds=STAGE1_CAP, width=BASE_WIDTH),
        trace=("Use the hash-pinned binary's native observational tracker on practice plants. "
               "It logs compatible domains and scans the frontier without changing ranking. "
               "Count matching text separately from compatible unresolved key. "
               "Decisions are native expansion, row, cell, orientation and search depth. "
               "At the cap use the last complete trace, and disclose any interrupted branch."),
        witness_audit=("Use the unchanged primary outputs for decisions and the inclusive time cutoff. "
                       "If the native top-1000 retention hides any witness needed for decisions or "
                       "a maximum, replay only the original certificate ordinal prefix with the same "
                       "binary and its retain-all flag. Require rank, digest and scores to match each "
                       "original ordinal before using a witness. Keep all extra replay output ungraded."),
        stage2=dict(seconds=STAGE2_CAP, null_seconds=STAGE1_CAP, pilot_seconds=PILOT_CAP,
                    factors=list(FACTORS), memory_projection_bytes=3*GIB,
                    rule=("Retry every plant below 1007 under C1. If its planted branch was pruned, "
                          "run a 120 s pilot at 4x nominal width. Choose the largest factor with "
                          "projected RSS below 3 GiB, using max sampled/native RSS plus "
                          "the candidate effective frontier slots beyond observed peak times "
                          "the engine's estimated state bytes. If none qualifies, keep the frozen width. "
                          "Unpruned branches are retried at frozen width. Rerun the null at the widest "
                          "chosen main-run width, or frozen width if none widens."),
                    effective_cap="Native width ceiling: 256 MiB up through 20000 nominal, 1 GiB above it.",
                    no_other_change=True),
        criteria=dict(c1_correct=MIN_CORRECT, plants=3, legal_all_nine=True,
                      residuals_must_reencrypt=True,
                      clean_null="C1 and R2 abstain and no in-budget certificate at the fixed old4 floor"),
        accounting=dict(workers=2, minimum_disk_bytes=6*GIB, watchdog_rss_bytes=4*GIB,
                        caps_inclusive=True, material_is_revealed_practice=True),
    ))
    checkpoint("FREEZE_READY", protocol=pin(PLAN))


def frozen():
    p = PLAN.relative_to(ROOT)
    content = subprocess.check_output(["git", "show", f"origin/main:{p}"], timeout=15)
    need(content == PLAN.read_bytes(), "Publish the freeze before unknown-key decoding")
    plan = load(PLAN)
    for spec in [*plan["scripts"], *plan["assets"].values(), *plan["stage0"],
                 plan["selector"]["r2"], plan["selector"]["guard"], plan["engine_freeze"]]:
        verified(spec)
    return plan


@lru_cache(maxsize=2)
def old4_table(language):
    values = array("d")
    with (WORK / "assets" / f"lm_{language}.bin").open("rb") as stream:
        values.fromfile(stream, sum(27**n for n in range(1, 5)))
    return values


def worst_message(packet, witness):
    table = old4_table(packet["language"])
    offset = sum(27**n for n in range(1, 4))
    modulus = 27**4
    worst = math.inf
    for body, prefix in zip(witness["plaintext"], PREFIXES, strict=True):
        code, total = 0, 0.0
        for i, x in enumerate(body):
            code = (code*27+x) % modulus
            if i >= prefix:
                total += table[offset+code]
        worst = min(worst, total / (len(body)-prefix))
    return worst


def decision(row):
    if row is None:
        return None
    return {k: row[k] for k in ("node", "depth", "letter", "cell", "inverse", "children", "truth")}


def trace_grade(tag, native, found_exact):
    observation = load(path(tag, ".observation.json"))
    pruned = observation["truth_pruned_depth"]
    last_truth, created_by, previous, eviction = None, None, None, None
    last_popped, latest_visible_truth = None, None
    with path(tag, ".expansions.jsonl").open() as stream:
        for line in stream:
            if not line.endswith("\n"):
                break
            row = json.loads(line)
            if row["truth_rank"] > 0:
                last_truth = row
                if previous and previous["truth"] and row["truth_depth"] == pruned:
                    created_by = previous
                latest_visible_truth = dict(rank=row["truth_rank"], depth=row["truth_depth"],
                                            observed_before=row["node"])
            if row["truth"]:
                last_popped = row
            if previous and previous["truth_rank"] > 0 and row["truth_rank"] < 0:
                eviction = previous
            previous = row
    endpoint = dict(sequence_sha256=observation["sequence_sha256"],
                    last_complete_branch=decision(previous), last_truth_expansion=decision(last_popped),
                    last_visible=latest_visible_truth)
    if pruned >= 0:
        if previous is not None and previous["truth_rank"] > 0:
            need(native["expanded"] >= previous["node"], "Branch log exceeds native expansion count")
            eviction = previous if previous["node"] == native["expanded"] else None
        if created_by is None and last_truth and last_truth["truth"] and last_truth["depth"] + 1 == pruned:
            created_by = last_truth
        return dict(endpoint, state="pruned", depth=pruned, creation_decision=decision(created_by),
                    eviction_decision=decision(eviction),
                    interrupted_eviction=eviction is None)
    if found_exact:
        return dict(endpoint, state="exact_text_certified")
    if native["status"] == "CAPPED" and last_truth:
        return dict(endpoint, state="queued_or_in_flight", depth=last_truth["truth_depth"],
                    in_flight_possible=bool(previous and (
                        previous["truth"] or previous["node"] < native["expanded"])))
    return dict(endpoint, state="unresolved")


def recover_witnesses(tag, case, native, width, cap, original):
    """Recover lost witness bytes without admitting certificates from the audit."""
    audit = f"audit_{tag}"
    inp = packet(audit, case, cap, width, enum_limit=len(original))
    timing = children([(audit, [BINARY, inp, path(audit), "--retain-all"], cap+18)])[audit]
    if timing.get("returncode") != 0 or timing.get("watchdog"):
        return {}, dict(timing=timing, status="audit interrupted")
    stream = zip(rows(path(audit, ".certificates.jsonl")), rows(path(audit, ".alltexts.jsonl")),
                 strict=True)
    recovered = {}
    for replay, record in stream:
        rank = replay["rank"]
        need(rank == len(recovered)+1 and rank <= len(original) and
             all(replay[k] == original[rank-1][k] for k in ("rank", "S", "old4", "text_sha256")),
             f"{audit} diverged at ordinal {rank}")
        recovered[rank] = record["witness"]
    details = dict(timing=timing, input=pin(inp), matched=len(recovered),
                   expected=len(original), primary_expanded=native["expanded"],
                   files=[pin(p) for p in (path(audit), path(audit, ".certificates.jsonl"),
                                           path(audit, ".alltexts.jsonl")) if p.is_file()])
    return recovered, details


def grade(tag, truth_case, spec, cap, width, receipt, selectors):
    case = load(verified(spec["source"]))
    native = load(path(tag)) if path(tag).is_file() else {}
    native_stop = native.get("status")
    native_fields = ("expanded", "frontier_cap", "frontier_peak", "maximum_depth", "beam_pruned",
                     "enqueued", "elapsed_seconds", "distinct_texts", "root_consistent", "root_seconds",
                     "peak_rss_bytes")
    native_info = {key: native.get(key) for key in native_fields}
    if receipt.get("returncode") != 0 or receipt.get("watchdog"):
        return dict(status="CHILD_INCOMPLETE", timing=receipt, width=width, case=truth_case,
                    budget=cap, certificates=None, best_correct=None, C1=None, R2=None,
                    link="external watchdog", **native_info)
    if cap == PILOT_CAP:
        return dict(native_info, status=native_stop, timing=receipt, width=width, case=truth_case)
    need(native_stop in ("CAPPED", "BEAM_EXHAUSTED", "UNSAT", "ALL"),
         f"{tag} unexpected status {native_stop}")
    all_meta = list(rows(path(tag, ".certificates.jsonl")))
    need(len(all_meta) == native["distinct_texts"] and
         all(row["rank"] == i for i, row in enumerate(all_meta, 1)), f"{tag} certificate log differs")
    meta = {row["rank"]: row for row in all_meta if row["seconds"] <= cap}
    target = physical(load(verified(spec["witness"])), case) if spec["witness"] else None
    retained = {row["rank"]: row["witness"] for row in rows(path(tag, ".texts.jsonl"))}
    ordered = sorted(meta.values(), key=lambda row: (-row["S"], row["rank"]))
    top = ordered[:20]
    target_digest = sha256(target).hexdigest() if target is not None else None
    exact_in_retained = any(row["text_sha256"] == target_digest and row["rank"] in retained
                            for row in meta.values())
    audit = None
    if any(row["rank"] not in retained for row in top) or (
            target is not None and not exact_in_retained and meta.keys() - retained.keys()):
        through = max(meta)
        replayed, audit = recover_witnesses(tag, case, native, width, cap, all_meta[:through])
        retained.update(replayed)
    certified, plaintexts = {}, {}
    for rank in retained.keys() & meta.keys():
        witness = retained[rank]
        text = physical(witness, case)
        row = meta[rank]
        need(sha256(text).hexdigest() == row["text_sha256"] and witness["S_unknown_mean"] == row["S"],
             f"{tag} invalid witness at rank {rank}")
        correct = sum(a == b for a, b in zip(target, text, strict=True)) if target is not None else None
        certified[rank] = dict(row, correct=correct, legal_all_nine=True,
                               ciphertext_equivalent=target is not None)
        plaintexts[rank] = text
    selectable = all(row["rank"] in certified for row in top)
    r2 = select_r2([(certified[row["rank"]], plaintexts[row["rank"]]) for row in top]) if selectable else None
    r0 = certified.get(top[0]["rank"]) if top else None
    if r0:
        score = worst_message(case, retained[r0["rank"]])
        r0.update(worst_message=score, worst_message_floor=selectors["worst_message"][case["language"]])
        if (r0["old4"] < FLOOR or score < r0["worst_message_floor"] or
                (len(top) > 1 and r0["S"]-top[1]["S"] <= selectors["r0_margin"])):
            r0 = None
    c1 = r2 or r0
    for rank in {row["rank"] for row in (c1, r2, r0) if row}:
        witness_file = path(tag, f".selected_{rank}.json")
        write(witness_file, retained[rank])
        certified[rank]["witness"] = pin(witness_file)
    best = max((r["correct"] for r in certified.values()), default=None) if target is not None else None
    reached = best is not None and best >= MIN_CORRECT
    success = selectable and c1 is not None and c1["correct"] is not None and c1["correct"] >= MIN_CORRECT
    readable = sum(row["old4"] >= FLOOR for row in meta.values())
    trace = trace_grade(tag, native, best == 1027) if target is not None else None
    link = ("witness audit incomplete" if not selectable else
            "passed" if success else "selection" if reached else
            "pruning" if trace and trace["state"] == "pruned" else
            "time" if trace and trace["state"] == "queued_or_in_flight" else "unresolved")
    files = [pin(p) for p in sorted(path(tag).parent.glob(path(tag).name+"*"))
             if p.is_file() and not p.name.endswith(".tmp")]
    return dict(native_info, status=native_stop, timing=receipt, width=width, case=truth_case,
                budget=cap, certificates=len(meta), independently_replayed=len(certified),
                best_correct=best, best_is_exact_max=(len(meta) == len(certified) or best == 1027),
                readable_certificates=readable, C1=c1, R2=r2, guarded_R0=r0,
                C1_rule="R2" if r2 else "guarded R0" if r0 else None, selection_evaluable=selectable,
                trace=trace, link=link if truth_case != NULL else None, success=success,
                null_clean=(selectable and not readable and c1 is None and r2 is None)
                if truth_case == NULL else None, witness_audit=audit, files=files)


def jobs(label, requested, plan):
    scheduled, solver_calls = {}, []
    for case, cap, width in requested:
        tag = f"{label}_{case}"
        spec = plan["cases"][case]
        source = load(verified(spec["source"]))
        tracker = verified(spec["tracker"]) if spec["tracker"] else None
        inp = verified(spec["input"]) if label == "S1" else packet(tag, source, cap, width, observer=tracker)
        scheduled[tag] = (case, spec, cap, width, inp)
        solver_calls.append(call(tag, inp, cap))
    times = children(solver_calls)
    results = {}
    for tag, (case, spec, cap, width, inp) in scheduled.items():
        results[case] = grade(tag, case, spec, cap, width, times[tag], plan["selector"])
        results[case]["input"] = pin(inp)
        write(WORK / "runs" / f"{tag}.grade.json", results[case])
    return results


def stage1():
    checkpoint("STAGE1_START")
    plan = frozen()
    decision = jobs("S1", [(tag, STAGE1_CAP, BASE_WIDTH) for tag in (*CASES, NULL)], plan)
    checkpoint("STAGE1", results=decision, c1_passes=sum(decision[t]["success"] for t in CASES
                                                          if "success" in decision[t]))


def stage2():
    checkpoint("STAGE2_START")
    plan = frozen()
    first = load(OUT / "STAGE1.json")["results"]
    need_retry = [tag for tag in CASES if not first[tag].get("success")]
    pruned = [tag for tag in need_retry if (first[tag].get("trace") or {}).get("state") == "pruned"]
    pilots = jobs("Pilot", [(tag, PILOT_CAP, BASE_WIDTH*FACTORS[0]) for tag in pruned], plan)
    widths, projections = dict.fromkeys(need_retry, BASE_WIDTH), {}
    for tag, pilot in pilots.items():
        if pilot.get("frontier_cap") is None or pilot["timing"].get("returncode") != 0:
            projections[tag] = dict(reason="pilot did not yield an evaluable RSS sample")
            continue
        state_bytes = plan["cases"][tag]["state_bytes"]
        need(pilot["frontier_cap"] == (1*GIB)//state_bytes, "Native frontier estimate differs")
        measured = max(pilot["peak_rss_bytes"], pilot["timing"]["sampled_peak_rss"])
        projection = {}
        for factor in FACTORS:
            nominal = BASE_WIDTH*factor
            effective = min(nominal, GIB//state_bytes)
            peak = measured + max(0, effective-pilot["frontier_peak"])*state_bytes
            projection[factor] = dict(nominal=nominal, effective=effective, projected_rss=peak)
            if peak < 3*GIB:
                widths[tag] = nominal
        projections[tag] = dict(measured_rss=measured, measured_frontier=pilot["frontier_peak"],
                                state_bytes=state_bytes, factors=projection)
    null_width = max(widths.values(), default=BASE_WIDTH)
    checkpoint("STAGE2_PILOTS", pilots=pilots, projections=projections,
               widths=widths, null_width=null_width)
    second = jobs("S2", [(tag, STAGE2_CAP, widths[tag]) for tag in need_retry] +
                  [(NULL, STAGE1_CAP, null_width)], plan)
    merged = {tag: second.get(tag, first[tag]) for tag in CASES}
    passed = sum(bool(row.get("success")) for row in merged.values())
    checkpoint("STAGE2", results=second, carried=[tag for tag in CASES if tag not in need_retry],
               combined_passes=passed, clean_null=second[NULL].get("null_clean"),
               ready=passed >= 3 and second[NULL].get("null_clean") is True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("prep", "freeze", "stage1", "stage2"))
    action = parser.parse_args().action
    setup()
    dict(prep=prep, freeze=protocol, stage1=stage1, stage2=stage2)[action]()
