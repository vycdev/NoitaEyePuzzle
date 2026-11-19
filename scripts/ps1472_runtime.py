"""Task-local build, checkpoints and child watchdog for POOLSEL716."""
import os
import signal

for variable in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
                 "VECLIB_MAXIMUM_THREADS", "NUMEXPR_NUM_THREADS", "BLIS_NUM_THREADS"):
    os.environ[variable] = "1"

import sg1470_common as prior
import sg1470_gate as engine
from sg1470_common import ROOT, awake, checked, committed, ensure, load, pin, utc, write

WORK = ROOT / "generated/ps1472"
OUT = ROOT / "results/poolsel_1472_20261119"
START = OUT / "START.json"
REVISION = "2c8154cd2"
BUILD = WORK / "build"
LIMIT = 12600
GIB = 1 << 30


class OwnedChild(engine.Child):
    """The sandbox permits a direct signal to the owned single-process solver."""

    def __init__(self, job):
        super().__init__(job)
        try:
            self.launch["pid"] = self.proc.pid
            write(job.directory / "launch.json", self.launch)
        except BaseException:
            self.stop()
            raise

    def kill(self):
        try:
            os.kill(self.proc.pid, signal.SIGKILL)
        except ProcessLookupError:
            pass


def setup():
    prior.WORK, prior.OUT, prior.START = WORK, OUT, START
    prior.INPUTS = WORK / "solver_inputs"
    prior.setup()
    os.environ["PYTHONPYCACHEPREFIX"] = str(WORK / "cache/pycache")
    engine.WORK, engine.OUT, engine.BUILD = WORK, OUT, BUILD
    engine.ROOT_BIN, engine.ENGINE_PIN = BUILD / "root_export", OUT / "ENGINE_PIN.json"
    engine.Child = OwnedChild


def build():
    checkpoint("STAGE0_BUILD_START", status="BUILDING")
    data = engine.engine_pin()
    ensure(data["revision"].startswith(REVISION), "Unexpected compact engine pin")
    published = load(prior.CL / "STAGE3_INPUTS.json")["cases"]["en0"]
    packet = load(checked(published["packet"], prior.LANE2))
    for key, stem in (("lm", "lm"), ("source_model", "S")):
        packet[key] = str(prior.ASSETS / f"{stem}_en.bin")
    path = BUILD / "opened_packet.json"
    write(path, packet)
    job, root = engine.root_job(path, BUILD / "opened_root")
    child = engine.clean(engine.children(job)[0])
    got, expected = load(root), load(checked(published["root"], prior.LANE2))
    ensure(got["root_domains"] == expected["root_domains"] and got["status"] == expected["status"],
           "Opened compact root replay differs")
    checkpoint("STAGE0_BUILD", status="PASS", engine=pin(engine.ENGINE_PIN),
               opened_case="1466 en0 floor-02-rev", root_domains_equal=True, child=child)


def checkpoint(name, **fields):
    return prior.checkpoint(name, **fields)


def remaining():
    return prior.remaining()


if __name__ == "__main__":
    setup()
    checkpoint("STAGE0_START", status="ARCHIVE_AND_ENGINE")
    build()
