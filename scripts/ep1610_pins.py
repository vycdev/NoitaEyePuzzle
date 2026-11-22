"""Verify the exact archived masks, replay and diagnostic score tables."""
from ep1610_archive import FRESH, FROZEN, HIDDEN, HISTORY, committed, old_packet
from ep1610_runtime import LANE1, OUT, ROOT, WORK, checkpoint
from fm1577_common import read, replay
from hr1604_runtime import checked, pin


def supplement():
    legacy = read(HISTORY / "STAGE0.json")
    records = [committed(HISTORY / "STAGE0.json", ROOT)]
    for tag in ("en0", "en1", "fi1"):
        _, _, _, _, proof = old_packet(tag, 960)
        records.extend(proof)
    for name, archived in legacy["scorer"]["tables"].items():
        found = HIDDEN / "assets" / name
        spec = archived if "sha256" in archived else archived["local"]
        records.append(checked(found, spec))
    seed = "W4-29-EN0-floor"
    seal = read(FROZEN / "SEAL_960.json")
    outcome_spec = seal["outcomes"][seed]
    outcome = LANE1 / outcome_spec["path"]
    records.append(checked(outcome, outcome_spec))
    paths = read(outcome)
    packet = LANE1 / paths["packet"]["path"]
    records.append(checked(packet, paths["packet"]))
    cert = LANE1 / seal["outputs"][seed]["path"]
    records.append(checked(cert, seal["outputs"][seed]))
    assert packet == FRESH / f"inputs/960-{seed}.json"
    assert replay(read(packet), read(cert)["certificate"], "W4") == 9
    toys = read(FROZEN / "RUN_remedy-toys.json")["output"]
    records.append(checked(FRESH / "outputs/remedy-toys.json", toys))
    records.append(checked(WORK / "runs/archive-toys.json", toys))
    checkpoint("ARCHIVE_PINS", status="PASS", verified=records,
               archive_toy_bytes_identical=True, replayed_messages=9,
               stage0=pin(OUT / "STAGE0.json"))


if __name__ == "__main__":
    supplement()
