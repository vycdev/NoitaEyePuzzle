"""Lift the finished synthetic panels and certify W4 practice replay."""

from math import floor
from time import process_time
from unittest.mock import patch
import sys

import jm1896_run as joint
from jm1896_solver import Capped, FrameSAT, filtered, inspect_candidate, propagate_prefix
from pysat.solvers import Cadical195
from rc1879_moves import equivalent_row, row_grades
import sj1902_intake as intake
import sj1902_run as blind
from ft1578_runtime import ROOT, environment, pin, read, verify
from se1731_panel import checked, confirm_pushed
from wr1784_rule import bans

receipt, checkpoint = intake.receipt, intake.checkpoint


class DistanceFrame(FrameSAT):
    """Track the planted-letter selector at each unsupplied encoded position."""

    def __init__(self, solver, packet, rows, reset, planted):
        super().__init__(solver, packet, rows, reset)
        self.planted = planted
        self.matches = {}

    def extend(self, message, length):
        while self.lengths[message] < length:
            position = self.lengths[message]
            super().extend(message, position + 1)
            selector, _ = self.previous[message]
            if selector is not None:
                self.matches[message, position] = selector[self.planted[message][position]]


def distance_search(packet, rows, planted, allowance):
    """Opened exact threshold search with lazy disagreement constraints."""
    started = process_time()
    max_errors = floor(sum(map(len, planted)) * 2 / 100)
    attempts = 0

    def guard():
        if process_time() - started >= allowance or intake.remaining() <= blind.RESERVE:
            raise Capped

    def extend(circuit, message, end):
        while circuit.lengths[message] < end:
            guard()
            circuit.extend(message, circuit.lengths[message] + 1)

    try:
        choices, reset, _ = propagate_prefix(packet, filtered(packet, rows), guard=guard)
        if choices is None:
            return dict(status="NO_QUALIFYING_KEY", method="prefix refutation", attempts=0)
        with Cadical195() as sat:
            circuit = DistanceFrame(sat, packet, choices, reset, planted)
            for message, crib in enumerate(packet["crib"]):
                initial = next((i for i, value in enumerate(crib) if value is None), len(crib))
                extend(circuit, message, initial)
            while True:
                guard()
                sat.conf_budget(2000)
                state = sat.solve_limited()
                if state is None:
                    continue
                if state is False:
                    return dict(status="NO_QUALIFYING_KEY", method="distance SAT refutation",
                                attempts=attempts)
                attempts += 1
                q, moves = circuit.candidate()
                text, failed = inspect_candidate(packet, q, moves)
                if any(position is not None for position in failed):
                    for message, position in enumerate(failed):
                        if position is not None:
                            assert position >= circuit.lengths[message]
                            extend(circuit, message, min(position + 8, len(planted[message])))
                    continue
                edits = [(m, i) for m, line in enumerate(text)
                         for i, value in enumerate(line) if value != planted[m][i]]
                if len(edits) <= max_errors:
                    return dict(status="QUALIFYING_KEY", attempts=attempts,
                                key=dict(q=q, T=moves, plaintext=text))
                must_match_one = edits[:max_errors + 1]
                for message, position in must_match_one:
                    extend(circuit, message, position + 1)
                circuit.add([circuit.matches[coord] for coord in must_match_one])
    except Capped:
        return dict(status="UNKNOWN_AT_OPENED_CAP", attempts=attempts)


def check_a(packet, truth, key):
    with patch.object(intake.ladder, "remaining", intake.remaining):
        return intake.ladder.certify(packet, truth, key)


def lift(panel):
    stage = "STAGE1" if panel == "finnish" else "STAGE3_BLIND"
    frozen = blind.trusted_protocol(panel)
    lifted = receipt("LIFT_" + panel.upper())
    decisions = read(receipt(stage))["decisions"]
    pushed = read(receipt(stage + "_PUSH"))
    assert set(decisions) == set(frozen["stage1_cases"] if panel == "finnish" else frozen["english"]["cases"])
    assert pushed["decisions"] == decisions
    assert all(confirm_pushed(checked(spec)) == pushed["commit"] for spec in decisions.values())
    assert confirm_pushed(receipt(stage)) == pushed["commit"]
    spec = frozen["vaults"][panel]
    vault = ROOT / spec["path"]
    blind.locked(vault)
    vault.chmod(0o400)
    try:
        verify(spec)
        answers = read(vault)
    except ValueError:
        checkpoint(lifted.stem, "VOID_DIGEST_MISMATCH", decision_commit=pushed["commit"], vault=spec)
        raise
    finally:
        vault.chmod(0)
    blind.locked(vault)
    checkpoint(lifted.stem, "DIGEST_VERIFIED_AND_RELOCKED",
               decision_commit=pushed["commit"], vault=spec,
               decision_digests={case: spec["sha256"] for case, spec in decisions.items()})
    return frozen, decisions, answers


def miss_diagnostic(case, packet, truth, decision, choices):
    if not choices:
        return dict(arm_A="UNKNOWN_NO_COMPLETE_MENU", truly_wrong_unflagged=None)
    started = process_time()
    rows_a, rows_b = (read(checked(choices["arms"][arm]["input"])) for arm in ("A", "B"))
    selected = [row[0] for row in rows_a]
    selected_grade = row_grades(packet, truth, selected)
    flagged = set(choices["weakness"]["flagged"])
    unflagged = [row for row in selected_grade["wrong_letters"] if row not in flagged]
    planted = truth["T"]
    observed = bans(packet["crib"], packet["ciphertext"], packet["a"])
    missing_union = [x for x, row in enumerate(planted) if row not in rows_b[x]]
    no_single_row = [x for x in missing_union if not any(
        equivalent_row(packet, truth, x, row, observed[x]) for row in rows_b[x])]
    membership = joint.evaluator_membership(packet, truth, choices)
    if decision["status"] == "PROVED_KEYLESS":
        assert membership["A"]["status"] != "EXACT_TEXT_WITNESS"
        arm_a = dict(status="NO_QUALIFYING_KEY", method="full-arm blind keylessness")
    elif membership["A"]["status"] == "EXACT_TEXT_WITNESS":
        arm_a = dict(status="QUALIFYING_KEY", method="opened exact-text replay")
    else:
        allowance = min(300, intake.remaining() - blind.RESERVE)
        arm_a = distance_search(packet, rows_a, truth["plaintext"], allowance)
        if (key := arm_a.pop("key", None)) is not None:
            arm_a["certificate"] = check_a(packet, truth, key)
            assert arm_a["certificate"]["read"]
            path = intake.WORK / "witnesses" / f"{case}.opened.json"
            path.parent.mkdir(exist_ok=True)
            blind.write(path, key)
            arm_a["witness"] = pin(path)
        arm_a["cpu_allowance"] = allowance
    return dict(arm_A=arm_a, truly_wrong_unflagged=len(unflagged), unflagged_wrong_rows=unflagged,
                selected_row_grade=selected_grade, membership=membership,
                planted_rows_missing_from_union=missing_union,
                missing_union_without_one_row_replay=no_single_row,
                union_scope="One-row tests use the planted reset, text and remaining rows.",
                cpu_seconds=round(process_time() - started, 6))


def grade_panel(panel):
    stage = "STAGE2" if panel == "finnish" else "STAGE3"
    intake.begin(stage, blind.RESERVE)
    started = intake.cpu()
    frozen, decisions, answers = lift(panel)
    cases, controls = {}, {}
    for case, spec in decisions.items():
        decision = read(checked(spec))
        packet = read(checked(frozen["packets"][case]["packet"]))
        source = frozen["packets"][case].get("matched", case.split("-")[0])
        truth = answers[source]["key"]
        key = read(checked(decision["key"])) if decision["key_found"] else None
        if case.endswith("-shuffle"):
            candidate = None
            if key is not None:
                candidate = check_a(packet, truth, key)
            controls[case] = dict(status=decision["status"], full_allowance=decision["full_allowance"],
                                  qualifying_control=not decision["key_found"] and decision["full_allowance"],
                                  certificate=candidate)
            continue
        assert blind.validate_key(packet, truth)["letters"] == 1027
        certificate = check_a(packet, truth, key) if key is not None else None
        qualified = certificate is not None and certificate["read"]
        diagnostic = None
        if not qualified:
            menu = read(checked(decision["menu"]))
            diagnostic = miss_diagnostic(case, packet, truth, decision, menu["choices"])
        cases[case] = dict(read=qualified, outcome=decision["status"],
                           correct=certificate["correct"] if certificate else None,
                           certificate=certificate, diagnostic=diagnostic)
    reads = sum(case["read"] for case in cases.values())
    status = ("PASS" if reads >= 3 and all(control["qualifying_control"] for control in controls.values())
              else "FAIL") if panel == "finnish" else "DIAGNOSTIC_COMPLETE"
    return checkpoint(stage, status, reads=reads, decks=cases, shuffles=controls,
                      lift=pin(receipt("LIFT_" + panel.upper())), cpu_seconds=round(intake.cpu() - started, 6),
                      owner_eye_run_authorized=False)


if __name__ == "__main__":
    environment(intake.WORK / "tmp")
    grade_panel(sys.argv[1])
