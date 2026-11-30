"""Use the qualified early proof, delegating every other case to the frozen checker."""

import bv2128_worker as original
from ctr2129_native import Closure
from ctr2129_protocol import RANGES, REFUTED
from ctr2129_tree import unpack

frozen_evaluate = original.evaluate
last_sheet = None


def evaluate(case, variant):
    global last_sheet
    if case["ciphertext"] is None:
        assert last_sheet is not None
        case["ciphertext"] = last_sheet
    else:
        last_sheet = case["ciphertext"]
    pattern = bytes.fromhex(case["pattern"])
    if case["n"] == 83 and case["reader_count"] == 27:
        reason = closure.reason(case["ciphertext"], pattern)
        if reason is not None:
            return dict(status=REFUTED, reason=reason, ranges={
                f"{lo}-{hi}": dict(status=REFUTED, reason=reason, proof_horizon=None)
                for lo, hi in RANGES[variant]})
    return frozen_evaluate(dict(case, pattern=unpack(pattern)), variant)


if __name__ == "__main__":
    closure = Closure()
    original.evaluate = evaluate
    original.main()
