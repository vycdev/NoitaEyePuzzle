"""Verify the independently generated readouts against the prior W275 archive."""

import hashlib
import json
import random
import time

import recheck as current
import trial as prior


def prior_label(new_label):
    side, order, sign, axis = new_label.split("/")
    return "/".join((order, "west-swap" if side == "swap-west" else side, sign, axis))


def compare_outputs(new, old):
    for label, record in new.items():
        assert record["texts"] == old[prior_label(label)]


def main():
    started = current.utc_now()
    begin = time.monotonic()
    previous_receipt = json.loads((current.RESULTS / "trial.json").read_text(encoding="utf-8"))
    current_receipt = json.loads((current.RESULTS / "receipt.json").read_text(encoding="utf-8"))
    eye, chart, geometry, pins = prior.read_inputs()
    assert pins == previous_receipt["input_sha256"]
    assert {name.rsplit("/", 1)[-1]: digest for name, digest in pins.items()} == current_receipt["input_sha256"]
    assert previous_receipt["chart"] == current_receipt["chart"] == chart
    _, old_outputs = prior.run_menu(eye, chart, geometry)
    compare_outputs(current.run_menu(eye, geometry, chart), old_outputs)

    archived_outputs = []
    rng = random.Random(current.NULL_SEED)
    for old_draw, new_draw in zip(previous_receipt["histogram_nulls"], current_receipt["nulls"]):
        seed = rng.getrandbits(64)
        assert seed == old_draw["seed"] == new_draw["seed"]
        old_packet, attempts = prior.histogram_packet(eye, seed)
        new_packet, same_attempts = current.histogram_null(eye, seed)
        assert old_packet == new_packet and attempts == same_attempts == new_draw["attempts"] == old_draw["attempts"]
        old_summaries, old_text = prior.run_menu(old_packet, chart, prior.matched_physical(old_packet, geometry))
        assert old_summaries == old_draw["summaries"]
        compare_outputs(current.run_menu(new_packet, geometry, chart), old_text)
        archived_outputs.append(old_text)

    raw = (json.dumps({"eye": old_outputs, "histogram_nulls": archived_outputs}, ensure_ascii=False, indent=2)
           + "\n").encode("utf-8")
    digest = hashlib.sha256(raw).hexdigest()
    prior_manifest = next(row for row in previous_receipt["generated"] if row["file"].endswith("/outputs.json"))
    assert len(raw) == prior_manifest["bytes"] and digest == prior_manifest["sha256"]
    assert hashlib.sha256((current.RESULTS / "readouts.txt").read_bytes()).hexdigest() == current_receipt[
        "readouts_sha256"
    ]
    current.finish_json(current.RESULTS / "cross_replay.json", {
        "started_utc": started,
        "finished_utc": current.utc_now(),
        "elapsed_seconds": time.monotonic() - begin,
        "original_commit": "39e350557",
        "independently_equal_eye_bodies": len(current.MENU) * len(current.NAMES),
        "independently_equal_null_bodies": len(current.MENU) * len(current.NAMES) * len(archived_outputs),
        "original_outputs_bytes": len(raw),
        "original_outputs_sha256": digest,
    })


if __name__ == "__main__":
    main()
