"""Run the step 2125 audits using its original functions and task-local output paths."""
from unittest.mock import patch

import eb2125_pool as old_pool
import eb2125_protocol as old_protocol
import eb2125_replay as old_replay

from bv2128_protocol import OUT, PARENT, RESERVE, WORK, begin, checkpoint, environment, pin, read
from bv2128_protocol import verify_parent


def replay():
    stop = begin("STAGE0_REPLAY")
    archive = verify_parent()
    # One helper plus the controller is the lane's two-process limit.
    with (
        patch.multiple(old_protocol, OUT=OUT, WORK=WORK),
        patch.multiple(old_pool, WORK=WORK, WORKERS=1),
        patch.multiple(old_replay, OUT=OUT),
    ):
        old_protocol.toys()
        assert old_replay.replay(archive, stop), "Historical batch replay did not qualify"
    result = OUT / "STAGE0.json"
    receipt = read(result)
    expected = read(PARENT / "STAGE0.json")["original_guard_probe"]
    observed = receipt["original_guard_probe"]
    assert all(observed[field] == expected[field]
               for field in ("status", "proof_horizon", "crib_closure"))
    result.rename(OUT / "STAGE0_BASE_REPLAY.json")
    checkpoint("STAGE0_BASE", status="PASS", reserve_s=RESERVE, parent=pin(PARENT / "FREEZE.json"),
               toy_audit=pin(OUT / "STAGE0_TOYS.json"), warm_replay=pin(OUT / "STAGE0_REPLAY.json"),
               original_guard=pin(OUT / "STAGE0_BASE_REPLAY.json"))


if __name__ == "__main__":
    environment()
    replay()
