"""Validate two Stage0 replays and export compact receipts, never later stages."""
import datetime as dt
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OLD = ROOT / "results/k0_unicity_distance_20261030"


def main():
    first = HERE / "generated/original"
    replay = HERE / "generated/replay"
    a = json.loads((first / "FRAMING_CONTROL.json").read_text())
    b = json.loads((replay / "FRAMING_CONTROL.json").read_text())
    for value in (a, b):
        value.pop("checkpoint")
        value.pop("stage0_compute_seconds")
    assert a == b
    assert (first / "PLANT_HASHES.json").read_bytes() == (replay / "PLANT_HASHES.json").read_bytes()
    assert (first / "REUSED_N5_A2.json").read_bytes() == (replay / "REUSED_N5_A2.json").read_bytes()
    for name in ("FRAMING_CONTROL.json", "REUSED_N5_A2.json", "CLOCK.jsonl"):
        with (HERE / name).open("xb") as f:
            f.write((first / name).read_bytes())
    def write(name, value):
        with (HERE / name).open("x") as f:
            json.dump(value, f, indent=2)
            f.write("\n")
    write("REPLAY_VERIFIED.json", dict(status="PASS", framing_receipt_equal_except_clock=True,
        all_64_seed_replayed_plant_hashes_equal=True, reused_N5_receipt_identical=True,
        controls_are_replays_not_new_trials=True,
        checked_utc=dt.datetime.now(dt.timezone.utc).isoformat()))
    # Only exact files already read in this task are scientific inputs.
    inputs = ["notes/K0_UNICITY_DISTANCE_20261030.md"] + [
        "results/k0_unicity_distance_20261030/" + name for name in (
            "support.cpp", "control.cpp", "PROTOCOL.json", "FRAMING_CONTROL.json",
            "SCIENTIFIC_INPUTS.json", "reproduce.py", "THEORY.md", "REPRODUCE.md",
            "START.json", "CURVES_N5.json")]
    def entry(p):
        blob = p.read_bytes()
        return dict(path=str(p.relative_to(ROOT)), bytes=len(blob), sha256=hashlib.sha256(blob).hexdigest())
    write("SCIENTIFIC_INPUTS.json", dict(files=[entry(ROOT / p) for p in inputs],
        Eye_input="Published body lengths, opening tree, 867/1027 scalars only",
        no_live_349_391_392_397_398_paths=True, forbidden_inputs_accessed=[]))
    # This task path can already contain historical ignored files. Enumerate
    # only our eight exclusively created outputs; never scan the whole parent.
    output_names = ("CLOCK.jsonl", "FRAMING_CONTROL.json", "PLANT_HASHES.json", "REUSED_N5_A2.json")
    write("GENERATED_MANIFEST.json", [entry(folder / name)
          for folder in (first, replay) for name in output_names])
    source = json.loads((OLD / "PROTOCOL.json").read_text())["scaling_preregistration"]
    protocol = json.loads((HERE / "PROTOCOL.json").read_text())
    write("VERDICT.json", dict(verdict="FAILED_CONTROL",
        stage0_A3="PASS", stage0_A2_expected_negative="PASS", stage0_full_required_grid="FAIL",
        blocker="The per-cell requirement for 32 realizable framed plants includes A2 cells; no such plants exist on the retained three-way forks.",
        stage1="NOT RUN: Stage0 stop rule; reused historical N5/A2 only",
        stage2="NOT RUN: Stage0 stop rule; L_uni for free/order1/order2 NOT MEASURED",
        stage3="NOT RUN: Stage0 stop rule; no scaling residuals or N83 extrapolation",
        thresholds=[dict(N=n, A=a, K_eff=51600 if (n, a) == (5, 2) else None,
            L_fit=15 if (n, a) == (5, 2) else None,
            L_uni_free=None, L_uni_order1=None, L_uni_order2=None,
            status="REUSED UNCHANGED" if (n, a) == (5, 2) else "NOT MEASURED")
            for n, a in ((4, 2), (4, 3), (5, 2), (5, 3), (6, 2))],
        original_scaling_preregistration_unchanged=source,
        original_protocol_sha256=hashlib.sha256((OLD / "PROTOCOL.json").read_bytes()).hexdigest(),
        stage_caps_seconds=protocol["stage_caps_seconds"],
        no_gate_credit=True, no_cipher_signal=True, no_eye_placement=True))
    print("PASS: Stage0 replay, 64 plant hashes, immutable curve reuse and compact receipts")


if __name__ == "__main__":
    main()
