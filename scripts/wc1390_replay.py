"""Run the pinned 7/16 en0 fixed-node regression without using the answer."""
from wc1390_run import BULK, FG_RECEIPTS, ROOT, digest, load, native, save, stamp
from pathlib import Path

if __name__ == "__main__":
    stamp("stage0_start")
    freeze = load(FG_RECEIPTS / "GATE_FREEZE.json")
    rule = load(ROOT / freeze["rule"]["path"])
    pinned = next(row for row in rule["inputs"] if row["path"].endswith("/DECODE_en0.txt"))
    source = Path(pinned["path"])
    assert digest(source)["sha256"] == pinned["sha256"]
    expected = load(FG_RECEIPTS / "OFF_REPLAY.json")
    path = BULK / "en0_replay.txt"
    lines = source.read_text().splitlines()
    settings = lines[0].split()
    settings[3] = "1800"
    lines[0] = " ".join(settings)
    # Use the GATE_FREEZE scoring pins even if the old packet names another copy.
    lines[-6] = str(ROOT.parent / "NoitaEyePuzzle" / freeze["tables"][0]["path"])
    lines[-1] = f"- {expected['observation']['expanded']} frequent"
    path.write_text("\n".join(lines) + "\n")
    out, receipt = native(path, "en0_replay", 1805)
    observed = load(Path(str(out) + ".observation.json"))
    assert observed == expected["observation"], observed
    assert load(out)["status"] == "NODE_LIMIT"
    save(BULK / "REPLAY_SEAL.json", receipt)
