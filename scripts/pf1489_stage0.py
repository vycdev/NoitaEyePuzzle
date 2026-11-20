"""Pin the archive and certify that the letter checks preserve W4 key sets."""
from pathlib import Path
import subprocess

from cl1466_engine import load_case
from pf1489_watch import Job, OUT, PYTHON, WORK, checkpoint, remaining, setup, solo
from pf1451_pool import score_config
from sc1409_replay_io import pin, read, verify
from w4r1482_engine import checked_certificate
from w4r1482_run import LADDER, archive_capture, inputs, manifest

REPAIR = Path("results/w4repair_1482_20261119")
REVISION = "0ec0def1b"
CODE = (
    "w4r1482_engine", "w4r1482_paths", "w4l1473_engine", "w4l1473_moves",
    "w4c1471_engine", "w4c1471_grade", "cl1466_engine", "cl1466_lean",
    "cs1464_engine", "cg1426_pool", "sc1409_sat", "sc1409_replay_sat",
    "sc1409_replay_io", "nm1399_run", "lr1434_score", "pf1451_pool",
    "cn1420_stages", "lb1394_common", "mc1383_run",
)
SCORE_FREEZE = Path("results/tailenc_1444_20261119/FREEZE.json")


def pinned_sources():
    revision = subprocess.check_output(["git", "rev-parse", REVISION + "^{commit}"]).decode().strip()
    subprocess.run(["git", "merge-base", "--is-ancestor", revision, "HEAD"], check=True)
    paths = [*(Path("scripts") / f"{name}.py" for name in CODE),
             SCORE_FREEZE, REPAIR / "FREEZE.json", REPAIR / "BULK_MANIFEST.json",
             LADDER / "FREEZE.json"]
    for path in paths:
        assert path.read_bytes() == subprocess.check_output(["git", "show", f"{revision}:{path}"]), path
    score_assets = [verify(row) for row in read(LADDER / "FREEZE.json")["assets"]]
    assert Path(score_assets[0]["path"]).resolve() == PYTHON.resolve()
    return dict(revision=revision, code_and_configuration=[pin(path) for path in paths],
                score_assets=score_assets, C1=score_config())


def control(kind, cap, *inputs):
    path = WORK / "outputs" / f"{kind}.json"
    job = Job(kind, cap, lambda started: [PYTHON, "-B", "scripts/pf1489_checks.py", kind,
                                           path, started + cap - 2, *inputs])
    timer = solo(job)
    assert timer["reaped"] and timer["returncode"] == 0 and timer["watchdog"] is None
    result = read(path)
    assert result["status"] == "PASS"
    return dict(result=result, output_pin=pin(path), child=timer)


def stage0():
    assert remaining() > 180
    checkpoint("STAGE0_START", status="STARTED")
    pins = pinned_sources()
    specs = inputs()
    entries = manifest(REPAIR)
    replays, paths = {}, {}
    for name in ("A_en", "C_en", "C_fi"):
        spec = specs[name]
        path = archive_capture(REPAIR, "w4r1482", f"panel_P_{name}", entries)
        paths[name] = path
        case = load_case(spec["packet"])
        record = read(path)["certificates"][0]
        witness = record["witness"]
        from sc1409_replay_io import text_hash
        assert record["text_sha256"] == text_hash(witness["plaintext"])
        checked_certificate(case, witness, witness["plaintext"], "C")
        assert len(case.ciphertext) == 9
        replays[name] = dict(packet=pin(spec["packet"]), archive=entries[str(path)],
                             text_sha256=record["text_sha256"], messages=len(case.ciphertext))
    controls = dict(toys=control("toys", 220), full=control(
        "full", 90, specs["A_en"]["packet"], specs["A_en"]["C"], paths["A_en"]))
    checkpoint("STAGE0", status="PASS", pins=pins, replays=replays, controls=controls)


if __name__ == "__main__":
    setup()
    try:
        stage0()
    except Exception as error:
        checkpoint("STAGE0", status="CHECK_FAILED", error=f"{type(error).__name__}: {error}")
        raise
