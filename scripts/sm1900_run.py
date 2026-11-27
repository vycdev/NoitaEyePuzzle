"""Run the unchanged 1887 W4 search on shortest-message-first puzzle clues."""

from collections import Counter
from dataclasses import replace
from functools import partial
from pathlib import Path
import sys
from unittest.mock import patch

import cp1876_pilot as ties
import fl1887_intake as ladder
import fl1887_run as paired
from ft1578_runtime import ROOT, environment, pin, read, verify
import lw1780_layout as layout
from rc1879_moves import row_grades
from se1731_panel import checked, confirm_pushed
import sm1900_inputs as inputs
from sm1900_inputs import WORK, OUT, begin, checkpoint, local, receipt, remaining
import ss1686_moves as scoring
import wr1784_rule as rule
import wr1784_run as runner
import wr1784_runtime as runtime

SCRIPT = Path(__file__).resolve()
TOTAL = 12000
PROPOSAL = 1100
READER = 1500
ROOT_CPU = 100
CPU_RESERVE = 90
SETUP_RETRY_UPPER = 15
FORMAT = ("The frozen proposal smoother only accepts nonempty prefixes. Serialize only nonempty "
          "prefix observations at its adapter and scorer. Empty prefixes contribute no "
          "emission, card transition or reset constraint. Keep the full nine-message tied "
          "packet for root propagation, adjacent-pair ranking and exact reading.")


def nonempty(crib, cipher):
    return [(row, glyphs) for row, glyphs in zip(crib, cipher, strict=True)
            if row and row[0] is not None]


def adapted_score(packet, frozen_scoring):
    pairs = nonempty(packet["crib"], packet["ciphertext"])
    if len(pairs) == len(packet["crib"]):
        return frozen_scoring(packet)
    layout.check_packet(packet)
    assert all(row[0] is not None or all(x is None for x in row) for row in packet["crib"])
    crib, cipher = map(list, zip(*pairs, strict=True))
    # The nine complete messages were validated above. The scorer below only
    # needs the nonempty prefixes and retains its original slicing and scoring.
    with patch.object(scoring, "check_packet", lambda _: None):
        return frozen_scoring(packet | {"crib": crib, "ciphertext": cipher})


def worker(*args):
    ties.WORK = WORK
    if args[1] != "proposal":
        return ties.worker(*args)
    import wt1694_solver as proposer

    install = layout.install

    def install_proposal_layout():
        install()
        adapt = proposer.adapt

        def adapt_nonempty(case):
            pairs = nonempty(case.crib, case.ciphertext)
            if len(pairs) == len(case.crib):
                return adapt(case)
            assert all(row[0] is not None or all(x is None for x in row) for row in case.crib)
            crib, cipher = map(list, zip(*pairs, strict=True))
            return adapt(replace(case, crib=crib, ciphertext=cipher))

        proposer.adapt = adapt_nonempty

    with patch.object(layout, "install", install_proposal_layout), patch.object(
        scoring, "adapter", partial(adapted_score, frozen_scoring=scoring.adapter)
    ):
        return ties.worker(*args)


def configure():
    for module in (runner, runtime, rule, paired, ladder):
        module.WORK, module.OUT = WORK, OUT
    runtime.ASSETS = rule.ASSETS = WORK / "assets"
    runtime.SOUND_ROOT = rule.SOUND_ROOT = rule.ASSETS / "sound-root.dylib"
    paired.remaining = ladder.remaining = runner.remaining = runtime.remaining = remaining
    paired.AWAKE_RESERVE = runner.RESERVE = runtime.RESERVE = inputs.RESERVE
    paired.PROPOSAL, paired.READER = PROPOSAL, READER
    paired.checkpoint = checkpoint
    runtime.setup()
    command = runtime.stock.frozen.command

    def enter_worker(phase, cap, *args):
        argv = command(phase, cap, *args)
        entry = argv.index(str(ROOT / "scripts/wr1784_worker.py"))
        argv[entry:entry + 1] = [str(SCRIPT), "worker"]
        return argv

    runtime.stock.frozen.command = enter_worker


def transport_control():
    from ds1484_packets import encrypt

    stage0 = read(receipt("STAGE0"))
    original = scoring.adapter
    checks = {}
    for key, arm in read(receipt("STAGE1"))["cases"].items():
        deck = stage0["decks"][key.split("-")[0]]
        planted = read(checked(deck["answer"]))
        packet = ties.clean_prefix(read(checked(arm["packet"])))
        reduced = adapted_score(packet, original)
        expected = [(row[:cut], glyphs[:cut]) for row, glyphs, cut in zip(
            packet["crib"], packet["ciphertext"], ties.cuts(packet["crib"]), strict=True) if cut]
        assert list(zip(reduced["crib"], reduced["ciphertext"], strict=True)) == expected
        for reset in (planted["q"], planted["q"][1:] + planted["q"][:1]):
            key_data = {"q": reset, "T": planted["T"]}
            decoded = encrypt([row[:k] for row, k in zip(packet["crib"], ties.cuts(packet["crib"]), strict=True)],
                              reset, planted["T"], packet["sites"])
            expected_hits = sum(x == y for left, right in zip(decoded, packet["ciphertext"], strict=True)
                                for x, y in zip(left, right))
            with patch.object(scoring, "adapter", partial(adapted_score, frozen_scoring=original)):
                assert scoring.prefix_hits(packet, key_data) == expected_hits
        checks[key] = dict(full_messages=len(packet["crib"]), smoother_messages=len(reduced["crib"]),
                           observations=sum(map(len, reduced["crib"])), score_checks=2)
    return checks


def freeze():
    begin("FREEZE")
    stage0 = read(receipt("STAGE0"))
    prior = read(checked(stage0["prior_freeze"]))
    assert tuple(prior["starts"]) == runner.STARTS
    assert prior["budgets"]["proposal_cpu_per_deck"] == PROPOSAL
    assert prior["budgets"]["reader_cpu_per_deck"] == READER
    assert prior["reader_commit"] == "5abe84da8baecad047673c88c349cb37cb382535"
    for archived_spec in (*prior["code"], *prior["historical_protocols"], prior["reader_freeze"]):
        verify(archived_spec)
    checks = transport_control()
    checkpoint("FREEZE", status="FROZEN_BEFORE_PROPOSALS_OR_READERS", previous=stage0["prior_freeze"],
               intake=pin(receipt("STAGE0")), inputs=pin(receipt("STAGE1")),
               code=[pin(SCRIPT), pin(Path(inputs.__file__))], reader=prior["reader_commit"],
               start_order=runner.STARTS, selection=prior["selection"], sites="All 27 supplied",
               allocation=inputs.RULE_C, empty_prefix_transport=FORMAT, transport_controls=checks,
               order=("FA-600", "FB-600 only if FA-600 misses", "FA-480", "FB-480",
                      "FA-480-shuffle if FA reads", "FB-480-shuffle if FB reads",
                      "FA-360 and FB-360 only if both 480s read", "EN1-600 if full budget remains"),
               pilot_stop="Stop reader work when both 600 pilots miss. Advance if either reads.",
               shuffle="1887 within-message shuffle, same deck-derived seed rule, protecting tied crib, "
                       "window geometry and boundary glyphs. Reuse proposals only with identical root, "
                       "prefix and evidence. Any key fails the shuffle. A cap is unresolved.",
               verdict=prior["verdict"].replace(" A rung needs both reads.", ""),
               budgets=dict(proposal_cpu=PROPOSAL, reader_cpu=READER, root_cpu=ROOT_CPU, total_cpu=TOTAL,
                            awake_seconds=12600, awake_closeout_reserve=inputs.RESERVE,
                            cpu_closeout_reserve=CPU_RESERVE, workers=2, per_worker_threads=1),
               admission="Sequential starts/cases. Admit full per-case allowances only. Before the "
                         "two 480s, check paired root/input equality. Reserve each potential shuffle "
                         "before its 480 run and keep any earned shuffle's allowance reserved across "
                         "the next 480 run.",
               scope="Opened synthetic practices, no owner-gate credit.")
    file_paths = [receipt("FREEZE"), SCRIPT, Path(inputs.__file__), *sorted(OUT.glob("sm1900_*.json")),
                  ROOT / "notes/IDEAS.md"]
    fold = read(receipt("FOLD")) or {}
    file_paths.extend(ROOT / x["path"] for x in fold.get("handoffs", []))
    file_paths = list(dict.fromkeys(file_paths))
    result = runtime.push("Freeze shortest-message-first W4 practice comparison", file_paths)
    print("Protocol pushed", result, flush=True)


def charged():
    setup = read(receipt("FREEZE"))["invocation_cpu_seconds"] + read(receipt("STAGE1"))["invocation_cpu_seconds"]
    return setup + inputs.cpu() + SETUP_RETRY_UPPER


def budget_fits(cpu_needed):
    return TOTAL - charged() >= cpu_needed + CPU_RESERVE and remaining() >= cpu_needed + inputs.RESERVE


def status_of(decision):
    if decision.get("witness"):
        return "KEY_FOUND"
    if decision["status"] == "PROVED_KEYLESS":
        return "PROVED_KEYLESS"
    if "CAP" in decision["status"].upper() or decision["status"] == "SESSION_LIMIT":
        return "CAPPED_UNRESOLVED"
    return "UNRESOLVED"


def key_delta(truth, key, witness, certificate):
    from ex1890_exposure import reconstruct

    record = dict(reset_override=key["q"] if key["q"] != truth["q"] else None,
                  move_edits=[[letter, [[i, new] for i, (old, new) in enumerate(zip(left, right, strict=True))
                                        if old != new]]
                              for letter, (left, right) in enumerate(zip(truth["T"], key["T"], strict=True))
                              if left != right],
                  text_edits=certificate["differences"], recovered_key_sha256=witness["sha256"])
    assert reconstruct(truth, record) == key
    return record


def prepare(key, spec):
    return paired.prepare(key, checked(spec["packet"]))


def run_case(key, entry, *, control=False, reused=None):
    begin("CASE_" + key, charged_cpu_seconds=round(charged(), 6), shuffle=control)
    if reused is None:
        menu = paired.proposals({key: entry}, key)[key]
        checkpoint("PROPOSALS_" + key, status=menu["status"], selected=menu["selection"],
                   proposal_cpu_seconds=menu["cpu_seconds"], starts_completed=menu["completed"],
                   starts=[{field: row[field] for field in ("index", "hits", "loss", "proposal", "soft", "timing")}
                           for row in menu["rows"]])
    else:
        menu = reused
    if menu["status"] == "COMPLETE":
        decision = paired.readers({key: entry}, {key: menu}, [key], "CASE")[key]
    else:
        decision = dict(status="NOT_RUN_INCOMPLETE_PROPOSALS", reader_cpu_seconds=0, witness=None)
        checkpoint("CASE_DECISION_" + key, **decision)
    details = dict(decision=pin(receipt("CASE_DECISION_" + key)), reader_status=decision["status"],
                   proposal_cpu_seconds=menu["cpu_seconds"] if reused is None else 0,
                   proposals_reused=reused is not None, starts_completed=menu["completed"],
                   reader_cpu_seconds=decision["reader_cpu_seconds"],
                   root_cpu_seconds=entry["root_timing"]["cpu_seconds"])
    if control:
        outcome = dict(status=status_of(decision), witness=decision["witness"], **details)
    else:
        packet = read(checked(entry["packet"]))
        truth = read(checked(read(receipt("STAGE0"))["decks"][key.split("-")[0]]["answer"]))
        witness = decision["witness"]
        cert = candidate_rows = edits = None
        if witness:
            candidate = read(checked(witness))
            cert = ladder.certify(packet, truth, candidate)
            edits = key_delta(truth, candidate, witness, cert)
            candidate_rows = row_grades(packet, truth, candidate["T"])
        selected = menu["selection"]
        selected_score = row_grades(packet, truth, read(checked(selected["proposal"]))["T"]) if selected else None
        outcome = dict(status="READ" if cert and cert["read"] else "MISS", certificate=cert,
                       reconstructible_key=edits, recovered_rows=candidate_rows,
                       selected_rows=selected_score, selected_start=selected["index"] if selected else None,
                       selected_hits=selected["hits"] if selected else None, **details)
    return checkpoint("GRADE_" + key, charged_cpu_seconds=round(charged(), 6), **outcome), menu


def trial():
    revision = confirm_pushed(receipt("FREEZE"))
    frozen = read(receipt("FREEZE"))
    for spec in (*frozen["code"], frozen["previous"], frozen["inputs"], frozen["intake"]):
        verify(spec)
    prior = read(checked(frozen["previous"]))
    for spec in (*prior["code"], *prior["historical_protocols"], prior["reader_freeze"]):
        verify(spec)
    intake = read(receipt("STAGE0"))
    for spec in (*intake["assets"].values(), intake["detector"]):
        verify(spec)
    arms = read(receipt("STAGE1"))["cases"]
    for arm in arms.values():
        for spec in (arm["packet"], arm["mask"], *([arm["shuffle"]["packet"]] if "shuffle" in arm else [])):
            verify(spec)
    configure()
    scorer = scoring.adapter
    with patch.object(scoring, "adapter", partial(adapted_score, frozen_scoring=scorer)):
        run_ladder(revision, arms)


def run_ladder(revision, arms):
    begin("STAGE2", freeze=revision, charged_cpu_seconds=round(charged(), 6))
    search = PROPOSAL + READER
    outcomes, controls, prepared, menus, skipped = {}, {}, {}, {}, {}

    def run_plant(key, reserve=0):
        if not budget_fits(search + (0 if key in prepared else ROOT_CPU) + reserve):
            skipped[key] = "Full allowance and reserved controls exceed remaining CPU or awake budget"
            return False
        if key not in prepared:
            prepared[key] = prepare(key, arms[key])
        outcomes[key], menus[key] = run_case(key, prepared[key])
        return outcomes[key]["status"] == "READ"

    pilot = run_plant("FA-600")
    if not pilot:
        pilot = run_plant("FB-600")
    checkpoint("STAGE2", status="PASS" if pilot else "STOP", freeze=revision, outcomes=outcomes,
               skipped=skipped, charged_cpu_seconds=round(charged(), 6))
    control_needs = {}
    earned_controls = []
    if pilot:
        begin("STAGE3", charged_cpu_seconds=round(charged(), 6))
        for deck in ("FA", "FB"):
            key = deck + "-480"
            ctrl = key + "-shuffle"
            if not budget_fits(search + 2 * ROOT_CPU + READER + sum(control_needs[x] for x in earned_controls)):
                skipped[key] = "Full allowance and reserved controls exceed remaining CPU or awake budget"
                continue
            prepared[key] = prepare(key, arms[key])
            prepared[ctrl] = prepare(ctrl, arms[key]["shuffle"])
            reused = ties.has_equal_menus(prepared[key], prepared[ctrl])
            control_needs[key] = READER if reused else search
            checkpoint("WIRING_" + key, plant=prepared[key], shuffle=prepared[ctrl],
                       proposals_reusable=reused, full_control_cpu_seconds=control_needs[key])
            if run_plant(key, control_needs[key] + sum(control_needs[x] for x in earned_controls)):
                earned_controls.append(key)
        for key in earned_controls:
            ctrl = key + "-shuffle"
            if not budget_fits(control_needs[key]):
                skipped[ctrl] = "Full control budget exceeds time remaining"
                continue
            reused = menus[key] if ties.has_equal_menus(prepared[key], prepared[ctrl]) else None
            controls[ctrl], _ = run_case(ctrl, prepared[ctrl], control=True, reused=reused)
        if len(earned_controls) == 2:
            for key in ("FA-360", "FB-360"):
                run_plant(key)
        else:
            skipped.update({key: "Requires both 480 reads" for key in ("FA-360", "FB-360")})
        run_plant("EN1-600")
    else:
        skipped.update({key: "Pilot did not advance" for key in ("FA-480", "FB-480", "FA-360", "FB-360", "EN1-600")})
    checkpoint("STAGE3", status="COMPLETE" if pilot else "PILOT_STOP",
               freeze=revision, cases=outcomes, shuffle_controls=controls, skipped=skipped,
               measured_cpu_seconds=round(charged() - SETUP_RETRY_UPPER, 6),
               conservative_cpu_seconds=round(charged(), 6), intake_retry_reserve=SETUP_RETRY_UPPER)


if __name__ == "__main__":
    action = sys.argv[1]
    if action == "worker":
        worker(*sys.argv[2:])
    else:
        environment(WORK / "tmp")
        for folder in ("assets", "inputs", "solve", "logs", "sources"):
            (WORK / folder).mkdir(exist_ok=True)
        {"intake": inputs.intake, "build": inputs.build, "freeze": freeze, "trial": trial}[action]()
