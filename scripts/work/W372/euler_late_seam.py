"""Recheck the single capped synthetic Euler parent at a later seam."""

import signal
from time import process_time

import euler_support as support
import euler_union as union
import samples
from model import BULK, OUT, read, utc, write


def main():
    before = process_time()
    baseline = read(OUT / "euler_support.json")["parents"][0]
    assert baseline["label"] == "development-1" and baseline["status"] == "unknown"
    parent = read(BULK / "development.json")[0]["wire"]
    null = samples.null_wire(parent, [parent], ("support-count", 1))["wire"]
    signal.signal(signal.SIGPROF, support.expire)
    signal.setitimer(signal.ITIMER_PROF, support.CPU_CAP)
    seam = (3, 4)
    try:
        tiny = union.miniature_seams(seam)
        row = union.inspect_parent("development-1", parent, null, baseline, seam=seam)
    except (support.Capped, support.FamilyCap) as exc:
        row = {"status": "unknown", "label": "development-1", "error": str(exc)}
    finally:
        signal.setitimer(signal.ITIMER_PROF, 0)
    write(OUT / "euler_late_seam.json", {"utc": utc(), "cpu_seconds": process_time() - before,
                                       "seam": seam, "tiny": locals().get("tiny"), **row})


if __name__ == "__main__":
    main()
