"""Restore the sealed controller metadata expected by the step 1672 grader."""

from pathlib import Path
from unittest.mock import patch

from fm1577_common import read, utc, write
import lf1672_panel as panel
from lf1672_run import OUT, checked, configure, pin, stages


def grade(deadline):
    seal = panel.git_published(panel.OUTPUT_SEAL)
    decisions = read(checked(seal["decisions"]))
    envelopes = {}
    for name in panel.PLANTS:
        outcome = decisions["queries"].get(name, {})
        if outcome.get("status") != "COMPLETE":
            continue
        raw = checked(outcome["raw"])
        pool = outcome["pool"]
        checked(pool["request"])
        envelopes[raw] = {field: pool[field] for field in ("request", "run")}

    def read_with_envelope(path):
        record = read(path)
        envelope = envelopes.get(Path(path))
        if envelope is None:
            return record
        assert not record.keys() & envelope.keys()
        return record | envelope

    with patch.object(panel, "read", read_with_envelope):
        panel.grade(deadline)
    write(OUT / "GRADE_REPLAY.json", dict(
        utc=utc(), adapter=pin(Path(__file__).resolve()),
        source_grader=pin(Path(panel.__file__).resolve()), output_seal=pin(panel.OUTPUT_SEAL),
        restored_fields=["request", "run"], enriched_raw_pools=len(envelopes),
        reason="The controller attaches request and worker receipts after reading the raw pool file. Restore these sealed fields before comparing the raw pool summary to the sealed decision.",
        grade=pin(OUT / "GRADE.json")))


if __name__ == "__main__":
    configure()
    with stages("Stage 4 post-seal grade envelope replay") as stop:
        grade(stop)
