"""Run one frozen width change and the BANKFINISH opened development panel."""
from bf1396_builder import *
from bf1396_preflight import toy
from bf1396_selection import grade_decode, freeze_selection
from concurrent.futures import wait, FIRST_COMPLETED

ORDER = ("gate_null", "FI_c", "EN_b", "EN_c", "FI_b")
REBUILDS = ORDER[3:]
DECODE_CAP = 1200
BINARY = G / "refill"


def decode_inputs(tag):
    if tag in ("EN_a", "FI0"):
        return (FB / "inputs" / f"DECODE_MAIN_{tag}.txt",
                NG / "outputs" / f"MAIN_{tag}.domains")
    source = OLD / "inputs" / f"DECODE_{tag}.txt"
    return source, OLD / "outputs" / f"{tag}_CONT_PROBE.domains"


def decode(tag, label, *, rule, cap=DECODE_CAP, source=None, domains=None):
    graded = R / f"GRADE_{label}.json"
    if graded.exists():
        return read(graded)
    width = read(R / "SEARCH_FREEZE.json")["nominal_width"]
    if source is None:
        source, domains = decode_inputs(tag)
    inp = inputcopy(source, G / "inputs" / (label + ".txt"), cap, width=width)
    out = G / "outputs" / (label + ".json")
    checkpoint("INPUT_" + label, input=pin(inp), domains=pin(domains), binary=pin(BINARY),
               seconds=cap, rule=rule)
    if out.exists() and child_completed(label):
        outcome = read(out)
    else:
        if cap_remaining() < cap + 20:
            raise TimeoutError(f"{label}: full {cap}s decode does not fit before closeout")
        outcome = native(BINARY, inp, out, cap, "--freq-order", "--domains", domains)
    return grade_decode(tag, label, inp, out, outcome, cap, rule)


def paired_decode(tags, prefix, rule):
    with ThreadPoolExecutor(max_workers=2) as workers:
        futures = [workers.submit(decode, tag, prefix + tag, rule=rule) for tag in tags]
        return [future.result() for future in futures]


def freeze_search(width, description):
    assert read(R / "STAGE1.json")["status"] == "PASS"
    assert not (R / "SEARCH_FREEZE.json").exists()
    trace = read(R / "TRACE_FI_c.json")
    checkpoint("SEARCH_FREEZE", status="FROZEN_BEFORE_SEARCH", nominal_width=width,
               max_estimated_frontier_bytes=256 << 20,
               state_layout="Store only root non-singletons when they are under half the domain array.",
               hypothesis=description,
               priority="Frozen partial mean plus progress weight times decided_unknown / total_unknown.",
               progress_weight=dict(compact_root=.75, dense_root=.35),
               decode_cap_seconds=DECODE_CAP,
               optional_second_FI_c_rung_seconds=3600,
               trace=pin(R / "TRACE_FI_c.json"), trace_loss=trace["loss"],
               lean_diagnostics="Serial/depth hash in the new solver; the frozen trace uses the full domain hash.",
               source=pin(ROOT / "scripts/bf1396_refill.cpp"), early_stop_on_readability=False,
               known_prefix_shortcut="Only if every earlier crib action and Q are fixed and observations match.",
               nogoods=False, frequency_order=True)


def stage2():
    clock("STAGE2_BEGIN")
    plan = read(R / "SEARCH_FREEZE.json")
    check_pin(plan["source"])
    if not BINARY.exists():
        timed(["clang++", "-std=c++17", "-O3", "-DNDEBUG", "scripts/bf1396_refill.cpp",
               "-o", BINARY], "COMPILE_SEARCH", 90)
    finite_path = R / "STAGE2_FINITE.json"
    if finite_path.exists():
        finite = read(finite_path)
    else:
        finite = toy(BINARY, "TOY_SEARCH")
        checkpoint("STAGE2_FINITE", **finite)
    controls = paired_decode(("EN_a", "FI0"), "CONTROL_", "R0")
    preserved = read(RB / "RULE_CHOICE.json")["regrades"]
    replay = []
    for row in controls:
        prior = next(old["rules"]["R0"] for old in preserved if old["tag"] == "DECODE_MAIN_" + row["tag"])
        actual = row["rules"]["R0"]
        replay.append(dict(tag=row["tag"], historical_correct=prior["correct"], current_correct=actual["correct"],
                           exact_same_return=prior["text_sha256"] == actual["text_sha256"],
                           same_grade=prior["correct"] == actual["correct"], pass98=row["pass98"],
                           selected_rule="R0", R2_correct=row["rules"]["R2"]["correct"]))
    checkpoint("STAGE2_CONTROLS", status="DONE", returns=replay,
               all_identical=all(row["exact_same_return"] for row in replay))
    targets = paired_decode(("FI_c", "EN_b"), "SEARCH_", "R2R0")
    main = targets[0]
    second = None
    skip = None
    if (main["best_correct"] or 0) < MIN_CORRECT:
        # Preserve time for the three required primary-cap Stage 4 decodes and
        # at least one rebuilt-bank case. The optional diagnostic rung cannot
        # substitute for the Stage 4 gate conditions.
        if cap_remaining() > 3600 + 2400 + 3000 + 1350:
            second = decode("FI_c", "SEARCH_FI_c_3600", rule="R2R0", cap=3600)
        else:
            skip = "3,600 s diagnostic rung would displace the primary panel or first frozen rebuild"
    checkpoint("STAGE2", status="DONE", finite=finite, historical_controls=replay,
               search_cases=targets, FI_c_certificate_98=bool((main["best_correct"] or 0) >= MIN_CORRECT),
               second_rung=second, optional_second_rung_skip=skip)


def decode_rebuild(tag, components, rule):
    saved_bank = R / f"BANK_{tag}.json"
    bank = ROOT / check_pin(read(saved_bank)["bank"])["path"] if saved_bank.exists() else expand(tag, components)
    saved_probe = R / f"PROBE_SEAL_{tag}_PROBE.json"
    if saved_probe.exists():
        probe = read(saved_probe)
        final = ROOT / check_pin(probe["bank"])["path"]
        domains = ROOT / check_pin(probe["domains"])["path"]
    else:
        final, domains = condition_bank(tag, bank)
    source = serialize(read(OLD / "inputs" / (tag + ".json")), tag + "_CASE", DECODE_CAP, final)
    return decode(tag, "DEV_" + tag, rule=rule, source=source, domains=domains)


def stage4():
    clock("STAGE4_BEGIN")
    rule = read(R / "STAGE3.json")["chosen"]
    checkpoint("STAGE4_PLAN", order=ORDER, rule=rule, primary_decode_seconds=DECODE_CAP,
               builder_pool_seconds=POOL_CAPS, builders_worker_seconds=5400,
               drop_priority=["EN_c", "FI_b"], workers=2,
               scheduling="Mandatory decode launches in stated order. Fill idle slots with EN_c pools, "
                          "then FI_b pools when both projected builds fit. When the projection "
                          "can support one rebuild, drop EN_c first and run FI_b.",
               search_freeze=pin(R / "SEARCH_FREEZE.json"), seal_before_eval=True,
               actual_input=False)
    active = {}
    rows = {tag: read(R / f"GRADE_DEV_{tag}.json") for tag in ORDER
            if (R / f"GRADE_DEV_{tag}.json").exists()}
    pending_primary = [tag for tag in ORDER[:3] if tag not in rows]
    pool_remaining = {tag: [i for i in range(6) if not (R / f"POOL_{tag}_{i}.json").exists()]
                      for tag in REBUILDS if tag not in rows}
    components = {tag: [read(R / f"POOL_{tag}_{i}.json") for i in range(6)
                        if (R / f"POOL_{tag}_{i}.json").exists()] for tag in REBUILDS}
    dropped = {}
    complete_fit = {}
    rebuild_priority = None

    def submit(executor, kind, tag, fn, *args, **kwargs):
        fut = executor.submit(fn, *args, **kwargs)
        active[fut] = (kind, tag)

    def projection(tag):
        remaining = sum(POOL_CAPS[i] for i in pool_remaining[tag])
        in_progress = sum(POOL_CAPS[i] for i in range(6)
                          if i not in pool_remaining[tag] and not any(row["seed"] ==
                          read(RB / "FROZEN_BUILDER_PINS.json")["pool_seeds"][tag][i] for row in components[tag]))
        sides = sum(1 for kind, label in active.values() if kind != "pool" or label != tag)
        return (remaining + in_progress) / 2 + 1450 + (600 if sides else 0)

    with ThreadPoolExecutor(max_workers=2) as executor:
        while True:
            while len(active) < 2:
                if pending_primary:
                    tag = pending_primary.pop(0)
                    submit(executor, "decode", tag, decode, tag, "DEV_" + tag, rule=rule)
                    # Record actual launch order before submitting the next case.
                    while not any(row["label"] == f"DEV_{tag}" and row["event"] == "launch"
                                  for row in child_rows()) and not any(
                                      fut.done() and item == ("decode", tag) for fut, item in active.items()):
                        time.sleep(.15)
                    continue
                ready = next((tag for tag in REBUILDS if len(components[tag]) == 6 and
                              tag not in rows and tag not in dropped and
                              ("finish", tag) not in active.values()), None)
                if ready:
                    ordered = sorted(components[ready], key=lambda item: item["seed"])
                    submit(executor, "finish", ready, decode_rebuild, ready, ordered, rule)
                    continue
                if rebuild_priority is None:
                    # Two complete builders need 5,400 two-slot wall seconds
                    # at minimum, excluding active decode and conditioning.
                    rebuild_priority = REBUILDS if cap_remaining() >= 7100 else tuple(reversed(REBUILDS))
                    checkpoint("REBUILD_PRIORITY", order=rebuild_priority,
                               remaining_after_reserve_seconds=cap_remaining(), both_case_projection_seconds=7100)
                tag = next((t for t in rebuild_priority if pool_remaining.get(t) and t not in dropped), None)
                if tag is None:
                    break
                if tag not in complete_fit:
                    projected = projection(tag)
                    complete_fit[tag] = cap_remaining() > projected
                    checkpoint("TIME_PROJECTION_" + tag, projected_minimum_wall_seconds=projected,
                               remaining_after_reserve_seconds=cap_remaining(), fits=complete_fit[tag])
                if not complete_fit[tag]:
                    dropped[tag] = "Complete frozen builder and decode projected to exceed 3.5-hour cap"
                    continue
                index = pool_remaining[tag].pop(0)
                submit(executor, "pool", tag, launch_pool, tag, index)
            if not active:
                break
            completed, _ = wait(active, return_when=FIRST_COMPLETED)
            for future in completed:
                kind, tag = active.pop(future)
                try:
                    row = future.result()
                except (TimeoutError, RuntimeError, AssertionError) as exc:
                    dropped[tag] = str(exc)
                    checkpoint("CASE_BLOCKER_" + tag, status="INCOMPLETE", stage=kind, reason=str(exc))
                else:
                    if kind == "pool":
                        components[tag].append(row)
                    else:
                        rows[tag] = row
    panel = [rows[tag] if tag in rows else dict(tag=tag, status="INCOMPLETE",
             blocker=dropped.get(tag, "case did not complete")) for tag in ORDER]
    checkpoint("STAGE4", status="DONE", results=panel, rule=rule, missing=dropped,
               pool_restarts={tag: len(v) for tag, v in components.items()})
    handoff(rows)


def handoff(rows):
    null, fi, en = (rows.get(t, {}) for t in ORDER[:3])
    eligibility = dict(null_clean_completed=bool(null.get("clean_null") and null.get("cap_seconds") == 1200),
                       FI_c_returned_98=bool(fi.get("pass98")), EN_b_returned_98=bool(en.get("pass98")),
                       previous_returns_reproduced=read(R / "STAGE2_CONTROLS.json")["all_identical"])
    checkpoint("HANDOFF_DECISION", eligibility=eligibility, write_handoff=all(eligibility.values()))
    if not all(eligibility.values()):
        return
    search = read(R / "SEARCH_FREEZE.json")
    builder = {t: read(R / f"BANK_{t}.json")["builder_worker_seconds"]
               for t in REBUILDS if (R / f"BANK_{t}.json").exists()}
    for tag in ORDER[:3]:
        receipt = read(RB / f"BANK_{tag}.json")
        builder[tag] = receipt["pools"]["worker_seconds"] + receipt["expansion_worker_seconds"]
    probe = {tag: read(R / f"PROBE_SEAL_{tag}_PROBE.json")["worker_seconds"]
             for tag in REBUILDS if (R / f"PROBE_SEAL_{tag}_PROBE.json").exists()}
    for tag in ORDER[:3]:
        p = read(RB / f"CASE_{tag}.json")["probing"]
        probe[tag] = p.get("combined_worker_seconds", p.get("worker_seconds"))
    checkpoint("HANDOFF", status="READY_FOR_FRESH_SEALED_3_OF_8_PRACTICE_GATE",
               owner_gate_rule="At least three of four fresh plants return >=1007/1027, legal all-nine "
                               "re-encryption and certified residual equivalence; matched null has zero "
                               "returns and zero certificates at or above -2.46.",
               freeze_before_plants="Freeze model, framing, code, search budgets, rule, sources and nulls. "
                                    "Generate fresh plants separately. Seal outputs before evaluator reveal.",
               framing=dict(cards=29, law="L1249", known=385, characters=1027,
                            reader_sites="supplied", names="unknown"),
               decoder=dict(search_freeze=pin(R / "SEARCH_FREEZE.json"),
                            solver_source=search["source"], native_seconds=1200),
               selection=pin(R / "STAGE3.json"),
               builder=dict(steps="frozen 1358, input-only 1376 repair and 1381 probing",
                            builder_pin=pin(RB / "FROZEN_BUILDER_PINS.json"),
                            repair_pin=pin(RB / "PRE_DECODE_SETTINGS.json"), pool_budgets=POOL_CAPS,
                            expansion_depth=2, degenerate=True, probing_budget_worker_seconds=1200),
               cost_by_case={t: dict(builder_worker_seconds=builder.get(t), probing_worker_seconds=probe.get(t),
                                     decode_worker_seconds=row["elapsed_seconds"])
                             for t, row in rows.items()},
               scripts=[pin(p) for p in sorted((ROOT/"scripts").glob("bf1396_*.py"))],
               fresh_job_requested=False, actual_input_run_authorized=False)


if __name__ == "__main__":
    if sys.argv[1] == "freeze":
        freeze_search(int(sys.argv[2]), sys.argv[3])
    else:
        {"stage2": stage2, "stage3": freeze_selection, "stage4": stage4}[sys.argv[1]]()
