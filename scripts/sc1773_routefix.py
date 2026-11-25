"""Correct the receipt destination in the frozen 1767 wrapper."""
from datetime import datetime
from pathlib import Path

import cs1767_run as wrapper
from ft1578_runtime import environment, interruptible, pin, read, write
from sc1773_gate import OUT, WORK, checkpoint
from sc1773_packets import INTAKE, PROTOCOL
from sc1773_run import blind
from se1731_panel import confirm_pushed, git, publish


def recover():
    legacy = wrapper.RULE.parent / "PROPOSALS_en0.json"
    path = OUT / legacy.name
    correction = OUT / "RECEIPT_ROUTING_CORRECTION.json"
    archive = WORK / "preflight" / "misrouted-en0-proposal.json"
    if correction.exists():
        confirm_pushed(correction)
        return
    confirm_pushed(PROTOCOL)
    assert not path.exists() and not archive.exists()
    assert git("cat-file", "-e", f"origin/main:{legacy.relative_to(OUT.parents[1])}", check=False).returncode
    old = read(legacy)
    inputs = read(INTAKE)["inputs"]["en0"]
    assert old["status"] == "SELECTED" and old["input_signature"] == inputs["proposal_signature"]
    assert old["starts"] == read(WORK / "workers/en0.starts.json") and len(old["starts"]) == 19
    start = read(OUT / "START.json")
    elapsed = (datetime.fromisoformat(old["utc"]) - datetime.fromisoformat(start["start_utc"])).total_seconds()
    write(path, old | dict(awake_seconds=round(elapsed, 3),
                           remaining_awake_seconds=round(start["hard_awake_seconds"] - elapsed, 3)))
    legacy.replace(archive)
    checkpoint(correction.stem, status="RECEIPT_DESTINATION_CORRECTED",
               misrouted_receipt=pin(archive), restored_receipt=pin(path),
               starts_retained=19, legacy_file_was_untracked=True, solver_inputs_changed=False,
               proposer_or_reader_budget_changed=False, evaluator_answer_reopens=0,
               saved_reader_phases_available=(WORK / "workers/en0.phases.json").is_file())
    publish("Correct the concentrated practice proposal receipt path",
            [Path(__file__).resolve(), correction, path])


if __name__ == "__main__":
    environment(WORK / "tmp")
    interruptible()
    recover()
    wrapper.checkpoint = checkpoint
    blind()
