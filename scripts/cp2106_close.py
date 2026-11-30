"""Audit step 2106 totals and pin retained proof artifacts."""

from collections import Counter

from cp2106_intake import OUT, ROOT, WORK, begin, checkpoint
from cp2106_run import MAIN, SIZES, TRUTH
from ft1578_runtime import pin, read, verify, write


def check_sheet(sheet, nominal_cap):
    rows = sheet["rows"]
    assert [row["width"] for row in rows] == list(SIZES)
    assert abs(sheet["cpu_s"] - sum(row["cpu_s"] for row in rows)) < 0.000010
    assert sheet["cpu_s"] + sheet.get("prior_cpu_charge_s", 0) <= nominal_cap
    for row in rows:
        if row["status"] != "KEYLESS":
            continue
        cert = row["certificate"]
        if "packed_drat" in cert:
            verify(cert["packed_drat"])
        else:
            verify(cert["drat"])
        log = ROOT / verify(cert["checker_log"])["path"]
        assert "s VERIFIED" in log.read_text(errors="replace")
    return Counter(row["status"] for row in rows)


def summarize():
    begin("CLOSEOUT")
    truth = read(OUT / "STAGE1.json")
    controls = read(OUT / "STAGE2.json")
    assert list(sorted(truth["sheets"])) == sorted(TRUTH)
    assert list(sorted(controls["sheets"])) == sorted(MAIN)
    counts = Counter()
    for sheet in truth["sheets"].values():
        counts.update(check_sheet(sheet, 300))
        correct = next(row for row in sheet["rows"] if row["width"] == sheet["known_size"])
        assert correct["status"] != "KEYLESS"
    for sheet in controls["sheets"].values():
        check_sheet(sheet, 2400)
    for sheet in controls["optional"].values():
        check_sheet(sheet, 2400)
    for item in read(OUT / "PREREG.json")["sources"]:
        verify(item)
    reset = read(OUT / "STAGE0B.json")
    assert reset["status"] in {"HOLDS", "FAILS"}
    if reset["status"] == "HOLDS":
        for part in reset["published"]["certificate"].values():
            verify(part)
    if controls["status"] != "PASS":
        checkpoint("STAGE3", status="GATED", reason="Both 2100 controls must be proved keyless at all nine sizes",
                   sealed=False, run=False)
    files = sorted(p for p in WORK.rglob("*") if p.is_file())
    retained = [pin(p) for p in files]
    write(OUT / "RETAINED.json", dict(files=retained, total_bytes=sum(r["bytes"] for r in retained)))
    checkpoint("CLOSEOUT", status="PASS", truth_counts=counts, controls=controls["status"],
               reset=reset["status"], retained_files=len(files),
               retained_bytes=sum(r["bytes"] for r in retained))


if __name__ == "__main__":
    summarize()
