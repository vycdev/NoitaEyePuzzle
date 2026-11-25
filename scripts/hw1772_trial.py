"""Predeclare, score and follow up on the opened W4 hidden-letter comparison."""
from math import ceil
import sys

from hw1772_packets import OPENED, ORDER, SEALED, download_books, opened_draw, prepare_packet, sealed_draw
from hw1772_run import file, propose, read_panels
from hw1772_runtime import (CUTS, OUT, ROOT, STARTS, V4W, WIDTH, begin, checked,
                            checkpoint, configure, confirm_pushed, frozen, pin, publish, read)


def receipt(row):
    return checked(row["packet"]), checked(row["root"]), checked(row["proposal_packet"])


def code_pins():
    return [pin(path) for path in sorted((ROOT / "scripts").glob("hw1772_*.py"))]


def freeze_opened():
    from nj1606_common import CUTS_960
    from sp1710_search import ROW_BOUND
    from w83_1758_common import READERS

    assert read(OUT / "STAGE0.json")["status"] == "PASS"
    begin("STAGE1")
    precheck = confirm_pushed(OUT / "PASS_RULE.json")
    book_path = OUT / "OPEN_BOOKS.json"
    sources = read(book_path) or checkpoint("OPEN_BOOKS", status="AUDITED", **download_books(OPENED))
    rule_path = OUT / "OPENED_PROTOCOL.json"
    rule = checkpoint(
        "OPENED_PROTOCOL", status="FROZEN_BEFORE_DRAW", scope="Synthetic practice only",
        cards=83, readers=READERS, cases=["en-A", "en-B", "fi-A", "fi-B", "en-shuffle-B"],
        pass_rule=pin(OUT / "PASS_RULE.json"), pass_rule_commit=precheck, books=sources["books"],
        code=code_pins(), assets=read(OUT / "PINS.json")["assets"], regressions=pin(OUT / "STAGE0.json"),
        v4w=pin(V4W / "V4W_FREEZE.json"), w4=pin(WIDTH / "FREEZE.json"), cuts=CUTS,
        arms={"A": "Frozen v4w narrow rows and roots", "B": "W4 root, width predicate and factors, and the "
              "1758 log-weight ordering over the W4 bank (including L1249 rows), at most 128 per letter"},
        narrow_root_unsat="If the narrow root proves inconsistency, report its exact stop and run its "
                          "unchanged proposer on the W4 root solely to measure narrow-menu coverage.",
        diagnostics="Grade only after decisions. For each used row record planted menu membership and selected "
                    "equality, with and without reranking when available. Compare wrong used rows to the exact "
                    "repair radius and check reset-only completion with planted move rows.",
        shuffle="1758 shuffle on 840 supplied cuts, preserving the background and each message's glyph counts. "
                "Reuse the plant proposal only if complete prefix-proposal and root size/hash pairs agree. "
                "Read the actual shuffle with the full CPU budget. Ignore the report-only pre-read cutoff.",
        starts=STARTS, work_counts=read(V4W / "V4W_FREEZE.json")["work_counts"],
        reader_cpu=frozen.READ_CPU, phases=frozen.PHASE_CAPS, exact_repair_radius=ROW_BOUND,
        footprint_bytes=5 << 30, ranked_footprint_bytes=9 << 29, min_free_bytes=6 << 30, workers=2,
        bracket=dict(cuts=CUTS_960, first_miss_order=["en", "fi"], budget="Same as the 840-letter test."))
    files = [checked(spec) for spec in rule["code"]] + [
        OUT / f"{tag}.json" for tag in ("STAGE0_START", "STAGE0_REGRESSION_START", "STAGE0", "PINS", "ROUND_TRIP",
                                         "STAGE1_START", "OPEN_BOOKS", "OPENED_PROTOCOL")]
    publish("Freeze the opened W4 hidden-letter comparison", files)
    return rule, confirm_pushed(rule_path)


def report_guess(packet, guess, truth):
    from fp1737_checks import pre_read
    from fp1737_opened import partial_accuracy

    use = sorted({x for body in truth["plaintext"] for x in body[:-1]} - dict(packet["moves"]).keys())
    precount = pre_read(packet, guess)
    rows = {}
    for x in use:
        target = truth["T"][x]
        ranks = guess["rankings"][x]
        rows[str(x)] = dict(selected=target == guess["T"][x],
                            rank=ranks.index(target) + 1 if target in ranks else None,
                            planted_support=sum(site != src for site, src in enumerate(target)))
    return dict(supplied_hits=guess["prefix_hits"],
                wrong_reset_names=sum(x != y for x, y in zip(guess["q"], truth["q"], strict=True)),
                wrong_used_rows=sum(not row["selected"] for row in rows.values()), used_rows=len(rows),
                planted_used_rows_in_menu=sum(row["rank"] is not None for row in rows.values()),
                all_used_rows_in_menu=all(row["rank"] is not None for row in rows.values()),
                hidden_total=precount["hidden_total"], rows=rows, **partial_accuracy(
                    packet, guess, truth, precount["hidden_lengths"]))


def score(tag, inputs, selection, decision, answer):
    from ch1704_inputs import audit_domains
    from fp1737_checks import pre_read
    from w83_1758_common import grade
    from wt1694_solver import stock

    path = checked(inputs["packet"])
    packet = read(path)
    guess = read(checked(selection["selected"]["proposal"]))
    key = read(checked(decision["witness"])) if decision["witness"] else None
    truth = read(checked(answer)) if answer else None
    result = dict(selection, **decision, supplied_replay=guess["prefix_hits"], packet=inputs["packet"],
                  total_cpu_seconds=selection["cpu_seconds"] + decision["read_cpu_seconds"],
                  pre_read=pre_read(packet, guess), correct=None, qualifies=False)
    if not truth:
        result.update(yielded_key=bool(key), full_allowance_or_proof=bool(
            decision["status"] == "PROVED_KEYLESS" or decision["read_cpu_seconds"] >= frozen.READ_CPU - .05))
    else:
        result["proposal_grade"] = report_guess(packet, guess, truth)
        if tag.endswith("-B"):
            result["w4_root_masks_allowing_planted_key"] = audit_domains(
                stock.load_case(path), read(checked(inputs["root"])), truth)
        used = set(map(int, result["proposal_grade"]["rows"]))
        seen, complete = set(), []
        for index, start in read(checked(selection["work_receipt"])).items():
            menus = read(checked(start["proposal"]))["rankings"]
            included = {x for x in used if truth["T"][x] in menus[x]}
            seen.update(included)
            if included == used:
                complete.append(int(index))
        result["any_start_menu"] = dict(included=sorted(seen), absent=sorted(used - seen),
                                        complete_start_indices=sorted(complete))
        for phase in decision["trials"]:
            if "reranked" in phase:
                reranked = read(checked(phase["reranked"]))
                result["reranked_grade"] = report_guess(packet, reranked, truth)
        if key:
            certificate = grade(packet, key, truth, 4)
            result.update(correct=certificate["correct"], qualifies=certificate["qualifies"],
                          certificate=certificate,
                          final_wrong_used_rows=sum(key["T"][x] != truth["T"][x] for x in used),
                          final_wrong_reset_names=sum(x != y for x, y in zip(key["q"], truth["q"], strict=True)))
    return checkpoint(f"DECISION_{tag}", **result)


def stage1():
    _, protocol_commit = freeze_opened()
    sources = read(OUT / "OPEN_BOOKS.json")["books"]
    intake = opened_draw(sources)
    cases = {}
    for tag in OPENED:
        for law in ("A", "B"):
            _, domain, prefix = receipt(intake["inputs"][tag][law])
            if law == "A" and not read(domain)["root_consistent"]:
                domain = checked(intake["inputs"][tag]["B"]["root"])
            cases[f"{tag}-{law}"] = law, prefix, domain
    selections = propose(cases)
    checkpoint("STAGE1_PROPOSALS", status="SELECTED", cases=selections)
    selections["en-shuffle-B"] = dict(selections["en-B"], cpu_seconds=0, proposal_reused_from="en-B")
    readers, decisions = {}, {}
    for tag, selected in selections.items():
        label, law = tag.rsplit("-", 1)
        packet, domain, _ = receipt(intake["inputs"][label][law])
        if not read(domain)["root_consistent"]:
            decisions[tag] = dict(status="PROVED_KEYLESS", witness=None, replay=None, trials=[], read_cpu_seconds=0,
                                  proof_source="Native prefix export under the arm's move law")
        else:
            readers[tag] = law, packet, domain, selected["selected"]
    decisions.update(read_panels(readers))
    results = {}
    for tag, selected in selections.items():
        label, law = tag.rsplit("-", 1)
        results[tag] = score(tag, intake["inputs"][label][law], selected,
                             decisions[tag], intake["opened_answers"].get(label))
    null = results["en-shuffle-B"]
    silent = not null["yielded_key"] and null["full_allowance_or_proof"]
    misses = [x for x in OPENED if not results[x + "-B"]["qualifies"]]
    status = "SHUFFLE_FAILED" if not silent else "PLANT_MISS" if misses else "PASS"
    checkpoint("STAGE1", status=status, misses=misses, shuffle_admitted=silent, protocol_commit=protocol_commit,
               decisions={tag: pin(OUT / f"DECISION_{tag}.json") for tag in results})
    return status, misses, results, intake


def oracle_split(tag, result, inputs, answer):
    from rr1702_solver import reset_witness
    from sp1710_search import ROW_BOUND
    from ss1686_moves import prefix_hits
    from w83_1758_common import grade
    from wt1694_solver import stock

    path = checked(inputs["packet"])
    packet, truth = read(path), read(checked(answer))
    case = stock.load_case(path)
    rows = truth["T"]
    patched = reset_witness(case, rows, [[(old + 1) % case.n for old in row] for row in rows])
    reset_only = grade(packet, patched, truth, 4) if patched else None
    proposals = {name: result[name] for name in ("proposal_grade", "reranked_grade") if name in result}
    details = {}
    for name, proposal in proposals.items():
        absent = [int(x) for x, row in proposal["rows"].items() if row["rank"] is None]
        unselected = [int(x) for x, row in proposal["rows"].items() if row["rank"] is not None and not row["selected"]]
        wrong = [int(x) for x, row in proposal["rows"].items() if not row["selected"]]
        details[name] = dict(absent=absent, present_but_not_selected=unselected, wrong_rows=wrong,
                             planted_beyond_exact_repair_radius=len(wrong) > ROW_BOUND)
    repair = {}
    for trial in result["trials"]:
        if trial["phase"].startswith("repair") and trial["output"]:
            data = read(checked(trial["output"]))
            compare = details["reranked_grade" if trial["phase"] == "repair_v2" and
                              "reranked_grade" in details else "proposal_grade"]
            needed = set(compare["wrong_rows"])
            branches = [event for event in data.get("events", []) if event["arm"] == "exact-row-selection"]
            possible = [event["verdict"] for event in branches if needed <= set(event["rows_freed"])]
            repair[trial["phase"]] = dict(status=trial["status"], lower_bound=data.get("lower_bound"),
                                          branches=len(branches), branch_verdicts_freeing_all_wrong_used_rows=possible)
    guess = read(checked(result["selected"]["proposal"]))
    return checkpoint(f"ORACLE_{tag}", status="REPORT_ONLY", split=details, repair=repair, any_start_menu=result["any_start_menu"],
                      supplied_hits_given_true_names=prefix_hits(packet, guess | dict(q=truth["q"])),
                      supplied_hits_given_true_rows=prefix_hits(packet, guess | dict(T=rows)),
                      reset_only_given_true_rows=reset_only, full_planted_used_rows=len(proposals["proposal_grade"]["rows"]))


def bracket(tag, intake):
    from nj1606_common import CUTS_960, mask

    previous = intake["inputs"][tag]["B"]
    answer = intake["opened_answers"][tag]
    packet = read(checked(previous["packet"])) | {"crib": read(checked(answer))["plaintext"]}
    label = f"{tag}-960-B"
    inputs = prepare_packet(label, mask(packet, CUTS_960), "B")
    raw, domains, prefix = receipt(inputs)
    proposals = propose({label: ("B", prefix, domains)})[label]
    result = read_panels({label: ("B", raw, domains, proposals["selected"])})[label]
    return score(label, inputs, proposals, result, answer)


def freeze_panel(results):
    path = OUT / "SEALED_PROTOCOL.json"
    sources = download_books(SEALED)
    proposals = [results[tag + "-B"]["cpu_seconds"] for tag in OPENED]
    reads = [results[tag + "-B"]["read_cpu_seconds"] for tag in OPENED]
    expected = ceil(4 * max(proposals) + 4 * max(reads) + 2 * frozen.READ_CPU)
    full = ceil(4 * max(proposals) + 6 * frozen.READ_CPU)
    rule = checkpoint("SEALED_PROTOCOL", status="FROZEN_BEFORE_DRAW", step=1772, cards=83, width=4, cuts=CUTS,
                      order=ORDER, books=sources["books"], freshness_receipts=sources["compared"],
                      seed_rule="Independent private 63-bit text seeds and 64-bit key and shuffle seeds.",
                      inherited=pin(OUT / "OPENED_PROTOCOL.json"), code=code_pins(),
                      qualification=dict(correct_minimum=1007, total=1027, plants_required=3, plant_count=4,
                                         replay_messages=9, require_certified_equivalence=True,
                                         require_both_shuffles_keyless=True),
                      assets=read(OUT / "PINS.json")["assets"], start_order=STARTS, reader_cpu=frozen.READ_CPU,
                      phases=frozen.PHASE_CAPS, workers=2, no_pre_read_stop=True, reuse="Match both canonical hashes",
                      order_of_evidence="Push protocol before draw, push the locked packet and evaluator hashes "
                                        "before any search, then push all six decisions before grading.",
                      forecast=dict(expected_worker_cpu_seconds=expected, all_read_caps_worker_cpu_seconds=full,
                                    expected_two_worker_floor_awake_seconds=ceil(expected / 2),
                                    full_two_worker_floor_awake_seconds=ceil(full / 2),
                                    measured_opened_proposal_cpu=proposals, measured_opened_read_cpu=reads))
    publish("Freeze a sealed 83-card W4 panel at 840 supplied letters", [path])
    commit = confirm_pushed(path)
    intake = sealed_draw(rule, commit)
    publish("Commit the six locked W4 hidden-letter practice packets", [OUT / "SEALED_INPUTS.json"])
    return rule, intake, confirm_pushed(OUT / "SEALED_INPUTS.json")


def stage2(status, misses, results, intake):
    begin("STAGE2")
    if status == "SHUFFLE_FAILED":
        return checkpoint("STAGE2", status="STOPPED_SHUFFLE", null=pin(OUT / "DECISION_en-shuffle-B.json"))
    if status == "PASS":
        rule, _, commit = freeze_panel(results)
        return checkpoint("STAGE2", status="SEALED_AND_PUSHED", solver_runs=0, evaluator_answer_reopens=0,
                          protocol=pin(OUT / "SEALED_PROTOCOL.json"), intake=pin(OUT / "SEALED_INPUTS.json"),
                          intake_commit=commit, forecast=rule["forecast"])
    assert misses
    for tag in misses:
        oracle_split(tag, results[tag + "-B"], intake["inputs"][tag]["B"], intake["opened_answers"][tag])
    chosen = misses[0]
    bracket_result = bracket(chosen, intake)
    return checkpoint("STAGE2", status="BRACKET_COMPLETE", plant=chosen, correct=bracket_result["correct"],
                      bracket=pin(OUT / f"DECISION_{chosen}-960-B.json"),
                      oracle={tag: pin(OUT / f"ORACLE_{tag}.json") for tag in misses})


if __name__ == "__main__":
    configure()
    assert sys.argv[1:] == ["opened"]
    stage = "STAGE1"
    try:
        study = stage1()
        stage = "STAGE2"
        stage2(*study)
    except Exception as error:
        checkpoint(stage, status="INCOMPLETE", reason=repr(error))
        raise
