"""Freeze and run the opened W4 practice panel with ordered reader sites."""
from collections import deque
import os
from pathlib import Path
import secrets
import sys
from time import sleep

from ft1578_runtime import ROOT, awake, pin, read, write
from hw1772_packets import matched_shuffle
from hw1772_runtime import CUTS, STARTS
from hw1772_trial import report_guess
import lw1780_data as data
from lw1780_layout import OUT, WORK, physical
from lw1780_run import (ARCHIVE, INPUTS, ORDER, ORACLE_CPU, PLANTS, PROTOCOL, RESERVE, V4W,
                        begin, checkpoint, export_root, oracle, query, remaining, setup)
from s83_1739_work import proposal_inputs, proposal_signature
from se1731_panel import checked, confirm_pushed, publish
from sp1710_search import ROW_BOUND
import sw1777_panel as stocks

SEEDS = WORK / "evaluator/plant-seeds.json"
RULE = OUT / "PROTOCOL.json"
INTAKE = OUT / "INTAKE.json"


def freeze():
    assert read(OUT / "STAGE0.json")["status"] == "PASS"
    begin("STAGE1")
    if not SEEDS.exists():
        write(SEEDS, {tag: secrets.randbits(128) for tag in ORDER})
        SEEDS.chmod(0o600)
    specs = sorted((ROOT / "scripts").glob("lw1780_*.py"))
    code = [pin(path) for path in specs]
    ancestor = read(PROTOCOL)
    checkpoint(
        "PROTOCOL", status="FROZEN_BEFORE_PANEL_DRAW", study="LAYOUTW4_1780",
        scope="Opened synthetic practice only, no Eye input or recovery-gate credit",
        parent_protocol=pin(PROTOCOL), inheritance=pin(OUT / "PINS.json"), prechecks=pin(OUT / "STAGE0.json"),
        predicate="Frozen W4 (including per-row universal no-double and identity for symbol 0).",
        layout="Explicit 27 ordered reader sites from the uniform cyclic non-adjacent generator on 83 cards.",
        plant_prior="Unconditioned 1775 W4 rows. Keep the first whole deck with zero observed doubles. "
                    "Do not reject or repair individual rows. Record any planted row excluded by the solver.",
        books=read(OUT / "BOOKS.json")["books"], framing=pin(data.FRAME),
        private_seeds=pin(SEEDS), seed_expansion="SHA-256 LAYOUTW4_1780 label namespace, 129-bit derived seeds",
        maximum_draw_attempts=data.ATTEMPTS, code=code, workers=2, order=ORDER, cuts=CUTS,
        start_order=STARTS, work_counts=read(V4W)["work_counts"], phases=ancestor["phases"],
        reader_cpu=ancestor["reader_cpu"], exact_repair_radius=ROW_BOUND, no_pre_read_stop=True,
        shuffle="1777 within-message glyph shuffle on the hidden tails, with protected positions and "
                "ciphertext counts unchanged. Reuse EN-A proposal only on equal complete prefix and root hashes. "
                "Grant the full frozen reader allowance.",
        pass_rule="At least 1007/1027 correct, including all 840 known letters. A legal W4 key under the supplied "
                  "sites must independently decrypt and re-encrypt all nine messages. Record each residual and "
                  "verify equality with the planted ciphertext. A null is silent with no key at a full cap or an "
                  "exact unrestricted contradiction.",
        outcomes={"A": "Both plants qualify and shuffle is silent. Next seal a supplied-layout 840 panel; "
                       "joint layout search follows if it passes.",
                  "B": "One plant qualifies. Locate the failing part and propose one fix.",
                  "C": "Neither plant qualifies. Report the gap.",
                  "null_override": "Two plants qualify with a failed control: outcome A is not awarded."},
        miss_split="Run exact reader with all true rows and sites fixed and no supplied names; inspect the union "
                   "of all 19 menus against 1777 and independently recompute supplied-prefix agreement.",
        optional_diagnostic="If at least 2700 awake seconds remain, run the frozen EN1 exact repair branch with "
                            "both archived incorrect rows released. Allow 1500 CPU seconds. Diagnostic only.")
    files = [*specs, ROOT / "generated/layoutw4_1780/.gitignore",
             *(OUT / f"{name}.json" for name in ("START", "STAGE0_START", "PINS", "FLOOR_REPLAY",
                                                 "BOOKS", "ROUND_TRIPS", "CONTROL_ORACLE", "STAGE0",
                                                 "STAGE1_START", "PROTOCOL"))]
    files.extend(OUT / name for name in ("SOURCE_FETCH_RETRY.json", "SOURCE_HEADER_RETRY.json")
                 if (OUT / name).exists())
    publish("Freeze the W4 supplied-layout practice comparison", files)
    revision = confirm_pushed(RULE)
    checkpoint("STAGE1", status="FROZEN_AND_PUSHED", protocol_commit=revision, proposals_run=0)
    publish("Record the pushed W4 layout freeze", [OUT / "STAGE1.json"])


def export(tag, packet):
    raw = WORK / "inputs" / f"{tag}.packet.json"
    write(raw, packet)
    domains, timing = export_root(tag, raw)
    prefix, _ = proposal_inputs((raw, domains), WORK / "inputs" / f"{tag}.prefix.packet.json")
    return dict(packet=pin(raw), root=pin(domains), proposal_packet=pin(prefix), root_timing=timing,
                proposal_signature=proposal_signature((prefix, domains)))


def intake(protocol):
    seed_path = checked(protocol["private_seeds"])
    seeds = read(seed_path)
    assert len(set(seeds.values())) == len(ORDER)
    practice = data.practice(protocol["books"])
    inputs, answers = {}, {}
    for tag in PLANTS:
        packet, answer, stats = data.draw(practice, protocol["books"][tag[:2]], seeds[tag], CUTS)
        path = WORK / "evaluator" / f"{tag}.answer.json"
        write(path, answer)
        path.chmod(0o600)
        answers[tag] = pin(path)
        inputs[tag] = export(tag, packet) | {"draw": stats}
        if tag == "en-A":
            null = tag + "-shuffle"
            control, evidence = matched_shuffle(packet, CUTS, data.derive(seeds[null], "shuffle"))
            evidence.pop("seed")
            inputs[null] = export(null, control) | {"shuffle": evidence}
            assert inputs[null]["proposal_signature"] == inputs[tag]["proposal_signature"]
    checkpoint("INTAKE", status="DRAWN", protocol_commit=confirm_pushed(RULE), inputs=inputs, answers=answers)
    publish("Pin three opened W4 layout practice packets", [INTAKE])
    return read(INTAKE)


class Packet(stocks.Packet):
    def __init__(self, tag, protocol, inputs):
        super().__init__(tag, protocol, inputs)
        self.root_consistent = read(self.root)["root_consistent"]

    def advance(self):
        if not self.root_consistent:
            self.finish("PROVED_KEYLESS")
            return
        super().advance()

    def seal(self):
        if self.state["selection"]:
            return super().seal()
        root = read(self.root)
        assert root["root_complete"] and not root["root_consistent"]
        checkpoint(f"DECISION_{self.tag}", **self.state["finish"], packet_tag=self.tag,
                   packet=self.entry["packet"], fixed_starts_completed=0, selection=None, pre_read=None,
                   read_cpu_seconds=0, proposal_cpu_seconds=0, full_reader_allowance=False,
                   proof_source="Unrestricted native prefix root", state=pin(self.state_path))
        publish(f"Record W4 layout root decision for {self.tag}", [stocks.result_path(self.tag)])


def decide(protocol, inputs):
    stocks.WORK, stocks.OUT, stocks.checkpoint = WORK, OUT, checkpoint
    stocks.remaining = remaining
    waiting = deque(tag for tag in ORDER if not stocks.result_path(tag).exists())
    active = {}
    try:
        while waiting or active:
            if remaining() <= RESERVE:
                raise TimeoutError("Awake reserve reached during the opened practice panel")
            while waiting and len(active) < protocol["workers"]:
                tag = waiting[0]
                if tag.endswith("-shuffle") and not stocks.result_path("en-A").exists():
                    break
                waiting.popleft()
                active[tag] = Packet(tag, protocol, inputs)
            assert active
            for tag, runner in list(active.items()):
                if runner.job:
                    runner.reap()
                if runner.state["finish"]:
                    runner.seal()
                    del active[tag]
            for runner in active.values():
                if not runner.job:
                    runner.advance()
            if active:
                sleep(.5)
    finally:
        for runner in active.values():
            runner.stop()
    return {tag: confirm_pushed(stocks.result_path(tag)) for tag in ORDER}


def menu_split(packet, truth, decision):
    from ss1686_moves import prefix_hits
    from sw1777_grade import oracle as menu_audit

    if not decision["selection"]:
        return {}
    guess = read(checked(decision["selection"]["proposal"]))
    proposal = report_guess(packet, guess, truth)
    reranked = next((report_guess(packet, read(checked(trial["reranked"])), truth)
                     for trial in reversed(decision["phased_trials"]) if "reranked" in trial), None)
    state = read(checked(decision["state"]))
    audit = menu_audit(truth, decision, state, proposal, reranked)
    audit.pop("qualifying_repair_returned")
    if decision["witness"]:
        audit.pop("obstruction")
    used = proposal["used_rows"]
    baseline = {}
    for prior_tag in ("en0", "fi0", "en1", "fi1"):
        prior = read(ARCHIVE / f"GRADE_{prior_tag}.json")
        baseline[prior_tag] = dict(used=prior["proposed"]["used_rows"],
                                   selected_menu=prior["proposed"]["planted_used_rows_in_menu"])
        if prior["oracle"]:
            baseline[prior_tag]["absent_from_all_starts"] = prior["oracle"]["absent_from_all_starts"]
    return dict(supplied_hits=prefix_hits(packet, guess), proposed=proposal, reranked=reranked,
                menu=audit, menu_union_count=used-len(audit["absent_from_all_starts"]),
                floor_reference=baseline)


def grade(case, inputs, answers):
    decision = read(stocks.result_path(case))
    packet = read(checked(inputs[case]["packet"]))
    witness = read(checked(decision["witness"])) if decision["witness"] else None
    timing = {k: decision[k] for k in ("read_cpu_seconds", "proposal_cpu_seconds", "fixed_starts_completed")}
    if case not in answers:
        assert witness is None or physical(packet, witness)["messages"] == 9
        silent = witness is None and (decision["full_reader_allowance"] or decision["status"] == "PROVED_KEYLESS")
        return checkpoint(f"GRADE_{case}", status="SILENT" if silent else "FAILED_CONTROL", legal_key=bool(witness),
                          reader_status=decision["status"], **timing)
    truth = read(checked(answers[case]))
    certificate = data.grade(packet, witness, truth) if witness else None
    qualifies = bool(certificate and certificate["qualifies"])
    split = menu_split(packet, truth, decision)
    excluded = inputs[case]["draw"]["rows_excluded_by_frozen_no_double_predicate"]
    split["planted_rows_outside_frozen_law"] = excluded
    if not qualifies:
        split["true_rows"] = oracle(case, packet, truth, excluded)
    return checkpoint(f"GRADE_{case}", status="PASS" if qualifies else "MISS", reader_status=decision["status"],
                      correct=certificate["correct"] if certificate else None, certificate=certificate,
                      **timing, **split)


def stage2():
    begin("STAGE2")
    protocol = read(RULE)
    assert confirm_pushed(RULE) == read(OUT / "STAGE1.json")["protocol_commit"]
    for spec in protocol["code"]:
        checked(spec)
    opened = read(INTAKE) if INTAKE.exists() else intake(protocol)
    assert confirm_pushed(INTAKE)
    commits = decide(protocol, opened["inputs"])
    grades = {case: grade(case, opened["inputs"], opened["answers"]) for case in ORDER}
    qualified = sum(grades[case]["status"] == "PASS" for case in PLANTS)
    silent = grades["en-A-shuffle"]["status"] == "SILENT"
    outcome = ["C", "B", "A" if silent else "CONTROL_FAILURE"][qualified]
    checkpoint("STAGE2", status="COMPLETE", outcome=outcome, plants_qualified=qualified, shuffle_silent=silent,
               decision_commits=commits, grades={tag: pin(OUT / f"GRADE_{tag}.json") for tag in ORDER})
    publish("Grade the opened W4 supplied-layout decisions",
            [OUT / (f"GRADE_{tag}.json") for tag in ORDER] + [OUT / "STAGE2_START.json", OUT / "STAGE2.json"])


def stage3():
    if remaining() < 2700:
        return checkpoint("STAGE3", status="SKIPPED", reason="Fewer than 45 awake minutes remained.")
    begin("STAGE3")
    original = read(ARCHIVE / "DECISION_en1.json")
    split = read(ARCHIVE / "GRADE_en1.json")["oracle"]
    absent, unselected = split["absent_from_all_starts"], split["selected"]["present_not_selected"]
    assert len(absent) == len(unselected) == 1 and absent != unselected
    freed = sorted(absent + unselected)
    packet = checked(original["packet"])
    root, root_timing = export_root("diagnostic-en1", packet)
    archived_root = checked(read(INPUTS)["inputs"]["en1"]["root"])
    assert root.read_bytes() == archived_root.read_bytes()
    result, receipt = query("diagnostic-en1", packet, root, checked(original["selection"]["proposal"]), freed)
    certificate = None
    if result["key"]:
        from sw1777_grade import reveal
        spec = read(INPUTS)["evaluator_commitments"]["en1"]
        truth = read(checked(spec)) if os.access(ROOT / spec["path"], os.R_OK) else reveal(spec)
        certificate = data.grade(read(packet), result["key"], truth)
    checkpoint("STAGE3", **receipt, tracked=False, certificate=certificate, root_timing=root_timing,
               reads=bool(certificate and certificate["qualifies"]))


if __name__ == "__main__":
    setup()
    for stage in sys.argv[1:]:
        {"freeze": freeze, "panel": stage2, "diagnostic": stage3}[stage]()
