"""Finish evaluation from the sealed FRONTENTRY panel after fixing answer-file creation."""
from hashlib import sha256
import json
from pathlib import Path

import ld1460_grade
from lb1394_common import parse_packet
from rv1454_grade import verify

import fe1469_panel as panel

run = panel.run


def recreate_answers(plan, input_rows):
    framing = run.load(panel.GATE / "GENERATION_FREEZE.json")["framing"]
    model = panel.gate.model_source(framing)
    answers = {}
    for row in plan["cases"]:
        case = row["case"]
        readers = row["layout"]["readers"]
        body = run.ROOT / run.verify_pin(row["body"])["path"]
        text, provenance = panel.pick_passages(body.read_text(), row, model)
        assert provenance == input_rows[case]["provenance"]
        scope = panel.make_context(readers)
        key, tries = scope["keygen"](row["key_seed"], 29)
        witness = dict(key, plaintext=text, readers=readers, source_id=row["id"],
                       draw_offsets=provenance["new_offsets"], row_rejections=tries)
        packet = run.ROOT / input_rows[case]["packet"]["path"]
        assert len(verify(witness, parse_packet(packet), "clamped")) == panel.SIZE
        data = (json.dumps(witness, sort_keys=True, separators=(",", ":")) + "\n").encode()
        assert sha256(data).hexdigest() == input_rows[case]["answer_sha256"]
        answers[case] = data
    return answers


def reveal():
    run.setup()
    inputs_path = run.OUT / "PANEL_INPUTS.json"
    outputs_path = run.OUT / "PANEL_OUTPUTS.json"
    output = run.load(outputs_path)
    inputs = run.load(inputs_path)
    run.verify_pin(output["inputs"])
    plan = run.load(run.ROOT / run.verify_pin(inputs["plan"])["path"])
    frozen = run.load(run.OUT / "FREEZE.json")
    for artifact in [*frozen["pins"], frozen["build"]["binary"]]:
        run.verify_pin(artifact)
    input_rows = {row["case"]: row for row in inputs["rows"]}
    assert set(output["cases"]) == set(inputs["scheduled"]) and not output["answers_released"]
    for row in input_rows.values():
        for kind in ("packet", "runtime", "readers"):
            run.verify_pin(row[kind])
    for case, sealed in output["cases"].items():
        for artifact in [*sealed["streams"], sealed["blind_grade"]]:
            run.verify_pin(artifact)
        assert not (panel.EVALUATOR / f"{case}.json").exists()

    run.guard.checkpoint(
        "PANEL_REVEAL_CORRECTION", inputs=run.pin(inputs_path), outputs=run.pin(outputs_path),
        correction="The output seal completed. Path.open does not accept an opener callback. The evaluator recreates the answers in memory, checks every answer digest against the input seal, and creates files with built-in open and the original 0600 callback.",
        offline_driver=run.pin(Path(__file__).resolve()))
    answers = recreate_answers(plan, input_rows)
    ld1460_grade.PACKETS = panel.PANEL / "packets"
    ld1460_grade.ANSWERS = panel.EVALUATOR
    result = {}
    for case in inputs["scheduled"]:
        sealed = output["cases"][case]
        directory = panel.SOLVER / case
        child = run.load(directory / "child.json")
        run.prior.check_child(child)
        assert child["reaped"] and child["returncode"] == 0
        if case in answers:
            with open(panel.EVALUATOR / f"{case}.json", "xb", opener=panel.secure_open) as stream:
                stream.write(answers[case])
        native = directory / "native.json"
        sites = list(map(int, (directory / "readers.txt").read_text().split()))
        graded = panel.EVALUATOR / f"{case}.graded.json"
        if not graded.exists():
            ld1460_grade.grade(case, "fg", native, sites, run.CAP, graded)
        summary = run.load(graded)["summary"]
        assert panel.selection(summary) == (sealed["C1"], sealed["selected_sha256"])
        stats = run.load(native)
        result[case] = dict(layout=input_rows[case]["layout"], grade=summary, child=child,
                            index=run.pin(graded),
                            native={key: stats[key] for key in ("status", "expanded", "elapsed_seconds",
                                                                "shallow_expansions", "beam_pruned")})
    passed = sum(row["grade"]["passes"] for case, row in result.items() if case != "null_en0")
    null = result["null_en0"]["grade"]
    clean = null["C1"] == "abstain" and null["selected"] is None
    handoff = len(result) == 5 and passed >= 3 and clean
    arm = output["arm"]
    run.guard.checkpoint("STAGE3", status="PASS" if handoff else "COMPLETE_BELOW_TARGET",
                         arm=arm, plants_passed=passed, plants_attempted=len(result)-1, clean_null=clean,
                         cases=result, handoff=handoff, omitted=[case for case in panel.ORDER if case not in result])
    if handoff:
        (run.OUT / "HANDOFF.md").write_text(
            "# Structured-reader 7/16 gate handoff\n\n"
            f"Arm {arm} passed {passed}/4 new L1249 practice plants with a clean matched null. "
            "The fresh sample covered floor-02-rev and floor-03-rev. "
            "Use the frozen frontier and C1, 29 cards, unknown names, family F except floor-00, "
            "the true reader layout supplied, and 1,200 awake seconds per case. "
            "Use new passages and keys, freeze the packet and settings, and seal outputs before answer reveal. "
            "Require 3/4 at 1,007/1,027 with legal exact re-encryption and no readable null. "
            "This handoff records practice evidence for lane 3.\n")


if __name__ == "__main__":
    reveal()
