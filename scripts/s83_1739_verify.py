"""Verify the deterministic proposal ceiling and the uncapped footprint launcher."""
import signal
import subprocess
import sys

from fp1737_checks import OUT as OPENED
from fp1737_opened import STARTS
from ft1578_runtime import ROOT, awake, environment, pin, read
from ji1728_precheck import OLD, OUT as JOINT
from s83_1739_checks import OUT, STAGE1_LIMIT, WORK, checkpoint
from s83_1739_work import LAUNCHER
from se1731_panel import OUT as ARCHIVE, checked
import sh1723_run as frozen


def audit():
    deadline = read(OUT / "START.json")["start_awake"] + STAGE1_LIMIT
    assert awake() < deadline
    path = ROOT / "scripts/s83_1739_work.py"
    controls = {}
    for mib, expected in ((5120, 0), (64, -signal.SIGKILL)):
        memory = mib << 20
        cmd = [str(LAUNCHER), str(memory), sys.executable, "-B", str(path), str(memory), "probe"]
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=min(deadline - awake(), 20))
        lines = (result.stderr + result.stdout).splitlines()
        assert result.returncode == expected and f"FOOTPRINT_ACTIVE {memory}" in lines
        assert (mib == 64) or "128 MiB committed" in lines
        controls[str(mib)] = dict(returncode=result.returncode, log=lines)
    trace_receipts = {
        "1723": read(OLD / "SELECTIONS.json")["start_checkpoints"],
        "1728": pin(JOINT / "STAGE3_PROPOSALS.json"),
        "1731": pin(ARCHIVE / "PROPOSALS_fi-shuffle.json"),
        "1737": pin(OPENED / "PROPOSALS_en840.json"),
    }
    stock = {
        "1723": [dict(row, index=int(idx)) for idx, row in
                 read(checked(trace_receipts["1723"]))["en0"].items()],
        "1728": read(checked(trace_receipts["1728"]))["cases"]["en900"]["starts"],
        "1731": read(checked(trace_receipts["1731"]))["starts"],
        "1737": read(checked(trace_receipts["1737"]))["starts"],
    }
    audits = {}
    for origin, rows in stock.items():
        checks = []
        for row in rows:
            index = row["index"]
            if "proposal" not in row or not (ROOT / row["proposal"]["path"]).is_file():
                continue
            if index < 16:
                iterations = read(checked(row["proposal"]))["stats"]["iterations"]
                assert iterations <= (480 if index == 0 else 160)
                checks.append(dict(index=index, iterations=iterations))
            elif "trace" in row and (ROOT / row["trace"]["path"]).is_file():
                trace = read(checked(row["trace"]))
                if index == 18:
                    assert trace["tree"][-1]["iterations"] <= 96 and len(trace["polish"]) <= 6
                    checks.append(dict(index=index, iterations=trace["tree"][-1]["iterations"],
                                       row_sweeps=len(trace["polish"])))
                else:
                    assert trace[-1]["iterations"] <= 76
                    checks.append(dict(index=index, iterations=trace[-1]["iterations"]))
        assert checks
        audits[origin] = checks
    assert set(STARTS) == set(range(19))
    results = read(OUT / "STAGE1.json")
    compared_weight_files = {}
    for label, row in results["comparisons"].items():
        left, right = (checked(row[mode]["soft"]) for mode in ("stock", "native"))
        compared_weight_files[label] = left.read_bytes() == right.read_bytes()
        assert compared_weight_files[label] == row["weights"]
    for label, row in results["selections"].items():
        expected = read(OPENED / f"PROPOSALS_{label}.json")["selection"]["soft"]
        compared_weight_files[label] = checked(row["soft"]).read_bytes() == checked(expected).read_bytes()
        assert compared_weight_files[label] == row["weights"]
    assert awake() < deadline
    checkpoint("WORK_VERIFY", status="PASS", archived_pins=trace_receipts,
               inspected_work=audits, byte_identical_weight_files=compared_weight_files,
               launcher=pin(LAUNCHER), footprint_controls=controls,
               inherited_schedule=pin(frozen.SCHEDULE))


if __name__ == "__main__":
    environment(WORK / "tmp")
    audit()
