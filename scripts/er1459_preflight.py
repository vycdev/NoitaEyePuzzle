"""Supervise each independent input and baseline replay."""
from er1459_inputs import NULL, PLANTS, SHUFFLED
from er1459_watch import OUT, WORK, checkpoint, children, ensure_time, setup
from sc1409_replay_io import pin, read


def main():
    setup()
    ensure_time("0")
    if not (OUT / "STAGE0_START.json").exists():
        checkpoint("STAGE0_START", status="VERIFYING")
    if not (WORK / "outputs" / "preflight_code.json").exists():
        child = children([("preflight_pins", 420, ["scripts/er1459_inputs.py", "pins"])])
        assert child["preflight_pins"]["returncode"] == 0
    tags = (*PLANTS, NULL, SHUFFLED)
    timings = {}
    for i in range(0, len(tags), 2):
        timings.update(children([
            (tag, 240, ["scripts/er1459_inputs.py", "replay", tag]) for tag in tags[i:i + 2]
        ]))
    assert all(t["returncode"] == 0 for t in timings.values())
    cases = {tag: read(WORK / "outputs" / f"preflight_{tag}.json") for tag in tags}
    assert sum(c["pass_98"] for c in cases.values()) == 2
    assert all(cases[tag]["c1"] is None for tag in (NULL, SHUFFLED))
    retry = WORK / "outputs" / "preflight_pins_syntax.timing.json"
    checkpoint("STAGE0", status="PASS", cases=cases, timings=timings,
               code=read(WORK / "outputs" / "preflight_code.json"),
               copied=read(WORK / "outputs" / "preflight_pins.json"),
               pin_child=read(WORK / "outputs" / "preflight_pins.timing.json"),
               setup_retry=pin(retry) if retry.exists() else None)


if __name__ == "__main__":
    main()
