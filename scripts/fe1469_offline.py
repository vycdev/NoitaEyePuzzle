"""Resume FRONTENTRY grading using the archived evaluator's flat index schema."""
from pathlib import Path

from lb1394_common import rows

import fe1469_stages as pilot

run = pilot.run


def corrected_pilot_trace(label, child, readers, result):
    directory = child[1]
    path = pilot.trace.reconstruct(label, directory, run.BASE / "keypath", readers)
    compatible = {row["serial"] for row in run.load(run.ROOT / path["path"]["path"])
                  if row["generated"]}
    records = run.load(directory / "index.json")["records"]
    exact_ranks = {row["local_rank"] for row in records if row["correct"] == 1027}
    entry = [row for row in rows(directory / "native.json.entry.jsonl") if row["rank"] in exact_ranks]
    result.update(trace=path, exact_entry=entry, planted_state_certified_on_entry=any(
        row["serial"] in compatible for row in entry))


def resume():
    run.setup()
    outputs = run.OUT / "PILOT_OUTPUTS.json"
    sealed = run.load(outputs)
    for artifact in sealed["streams"]:
        run.verify_pin(artifact)
    run.guard.checkpoint(
        "EVALUATOR_CORRECTION", freeze=run.pin(run.OUT / "FREEZE.json"), solver_outputs=run.pin(outputs),
        correction="The frozen pilot path audit expected a nested index field. The pinned C1 evaluator writes records at the top level. Read that field after independent scoring, while reusing every sealed native output and the same C1.",
        offline_driver=run.pin(Path(__file__).resolve()))

    checkpoint = run.guard.checkpoint

    def preserve(stage, **fields):
        if stage == "STAGE2_START":
            return run.load(run.OUT / "STAGE2_START.json")
        if stage == "PILOT_OUTPUTS":
            assert fields["streams"] == sealed["streams"]
            return sealed
        return checkpoint(stage, **fields)

    pilot.pilot_trace = corrected_pilot_trace
    run.guard.checkpoint = preserve
    return pilot.stage2()


if __name__ == "__main__":
    if not resume():
        raise SystemExit("The opened pilot did not advance to the fresh panel")
