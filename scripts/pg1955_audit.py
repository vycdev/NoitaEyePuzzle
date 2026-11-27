"""Independently check the step 1955 receipts without loading Eye glyphs."""

from collections import Counter
from fractions import Fraction

from ft1578_runtime import read, verify
from pg1955_practice import LAWS
from pg1955_run import table_path, verify_protocol
from pg1955_runtime import OUT, WORK, checkpoint, start
from pw1953_test import band


def audit():
    start("CLOSEOUT")
    verify_protocol()
    validated, stage1, pilot, eye = [read(OUT / f"{name}.json") for name in
                                     ("VALIDATION", "STAGE1", "STAGE2", "STAGE3")]
    access = read(OUT / "EYE_ACCESS.json")
    assert (access is None) == (eye is None)
    if eye is not None:
        assert pilot is not None and pilot["status"] == "PASS"
    if pilot is not None:
        assert validated["status"] == "PASS" and stage1["status"] == "FROZEN"
    if stage1["status"] == "FROZEN":
        for spec in stage1["frozen_files"]:
            verify(spec)

    pilot_by_law = {}
    if pilot is not None:
        verify(pilot["pilot_pin"])
        tables = {law: read(table_path(law)) for law in LAWS}
        for law, rows in read(OUT / "PILOT_DECKS.json").items():
            assert len(rows) == 20
            values = []
            ties, denominators = Counter(), Counter()
            for row in rows:
                if row["counts"] is None:
                    values.append(None)
                    continue
                s, m = row["counts"]
                assert len(row["links"]) == pilot["n"]
                assert [sum(x[i] for x in row["links"]) for i in (0, 1)] == [s, m]
                assert 0 <= s <= m and row["band"] == band(m)
                ties[s] += 1
                denominators[band(m)] += 1
                values.append((Fraction(s, m), row["band"]) if m else None)
            for model, table in tables.items():
                tested = excluded = 0
                for point in values:
                    if point is None:
                        continue
                    fraction, lower = point
                    entry = table["primary"].get(str(lower), table["default"])
                    if entry["interval"] is not None:
                        low, high = map(Fraction, entry["interval"])
                        excluded += fraction < low or fraction > high
                        tested += 1
                assert pilot["matrix"][law][model] == dict(scored=tested, excluded=excluded)
            pilot_by_law[law] = dict(complete=sum(v is not None for v in values),
                                     counts_by_surviving_images=dict(ties),
                                     denominators_by_band=dict(denominators))

    cpu_stages = ("STAGE0", "DEV", "PRACTICE_FREEZE", "STAGE1", "STAGE2", "STAGE3")
    cpu = {label: row["cpu_seconds"] for label in cpu_stages
           if (row := read(OUT / f"{label}.json")) is not None}
    if (OUT / "CALIBRATION_REPAIR.json").exists():
        cpu["VALIDATION"] = validated["cpu_seconds"]
    scratch = sum(path.stat().st_size for path in WORK.rglob("*") if path.is_file())
    assert scratch < 1 << 30
    checkpoint("CLOSEOUT", status="PASS", stage_cpu_seconds=cpu,
               total_stage_cpu_seconds=round(sum(cpu.values()), 6),
               matrix_cells_verified=81 if pilot else 0, pilot_by_law=pilot_by_law,
               ignored_scratch_bytes=scratch, raw_eye_reads=int(eye is not None))


if __name__ == "__main__":
    audit()
