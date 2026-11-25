"""Rebuild all 19 EN0 floor proposals with explicit reader sites."""
from hashlib import sha256
import json

from ft1578_runtime import environment, interruptible, pin, read
from lv1779_runtime import ARCHIVE, FLOOR, WORK, build_assets, checkpoint, configure, export, prior, propose, stage
from fp1737_compare import CLOCK_FIELDS


def restore_clocks(actual, archived):
    if isinstance(actual, dict):
        return {key: archived[key] if key in CLOCK_FIELDS else restore_clocks(value, archived[key])
                for key, value in actual.items()}
    if isinstance(actual, list):
        return [restore_clocks(value, old) for value, old in zip(actual, archived, strict=True)]
    return actual


def replay():
    intake = read(ARCHIVE / "SEALED_INPUTS.json")["inputs"]["en0"]
    archive = read(ARCHIVE / "PROPOSALS_en0.json")
    archived_rows = {row["index"]: row for row in archive["starts"]}
    assert len(archived_rows) == 19
    full = read(prior(intake["packet"]))
    assert full["sites"] == FLOOR
    pair, proposal_pair = export("floor-en0", full | {"sites": FLOOR})
    for path, field in zip((*pair, proposal_pair[0]), ("packet", "root", "proposal_packet"), strict=True):
        assert path.read_bytes() == prior(intake[field]).read_bytes(), field
    matches = []

    def check_start(actual):
        index = actual["index"]
        expected = archived_rows[index]
        assert (actual["hits"], actual["loss"]) == (expected["hits"], expected["loss"]), index
        assert actual["soft"]["sha256"] == expected["soft"]["sha256"], index
        row = WORK / "workers" / f"floor-en0-v4-start{index:02}-native-work"
        for field, dest in (("proposal", row.with_suffix(".json")), ("trace", row.with_suffix(".trace.json"))):
            if field not in actual:
                assert field not in expected, index
                continue
            original = prior(expected[field])
            normalized = restore_clocks(read(dest), read(original))
            payload = (json.dumps(normalized, indent=2, sort_keys=True, allow_nan=False) + "\n").encode()
            assert payload == original.read_bytes(), (index, field, sha256(payload).hexdigest())
        matches.append(dict(index=index, supplied_replay=actual["hits"], loss=actual["loss"],
                            ordered_proposal_sha256=expected["proposal"]["sha256"],
                            weights_sha256=expected["soft"]["sha256"],
                            worker_cpu_seconds=actual["timing"]["cpu_seconds"]))

    result = propose("floor-en0", proposal_pair, check_start)
    assert result["input_signature"] == archive["input_signature"]
    assert result["selection"]["index"] == archive["selection"]["index"] == 18
    assert len(result["starts"]) == 19
    # Recheck persisted rows as well when resuming an interrupted replay.
    if len(matches) != 19:
        matches.clear()
        for row in result["starts"]:
            check_start(row)
    return dict(status="PASS", matches=matches, starts=19, selected_start=18,
                selected_prefix_hits=result["selection"]["hits"], cpu_seconds=result["cpu_seconds"],
                source_receipt=pin(ARCHIVE / "PROPOSALS_en0.json"),
                comparison="Full packet, prefix packet, root and weights byte-identical. "
                           "Ordered proposal and trace bytes match with archived timing fields restored.")


def main():
    environment(WORK / "tmp")
    interruptible()
    stage("STAGE0_FLOOR")
    assets = build_assets()
    checkpoint("PINS", status="PASS", **assets)
    configure()
    checkpoint("FLOOR", **replay())


if __name__ == "__main__":
    main()
