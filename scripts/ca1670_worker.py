"""Run the pinned prefix and pool workers in the step 1670 directory."""

import ctypes
from pathlib import Path
import sys

from fm1577_common import ROOT

WORK = ROOT / "generated/calib840_1670"


def main(mode, args):
    ctypes.CDLL(None).pthread_set_qos_class_self_np(9, 0)
    if mode == "prefix":
        from br1619_prefix import search
        import lg1603_runtime as watchdog

        output, stop, cap, packet = args
        watchdog.WORK = WORK
        watchdog.configure_worker()
        search(Path(output), float(stop), float(cap), Path(packet), None)
    else:
        assert mode == "pool"
        import sr1652_pool as original

        request, output = map(Path, args[:2])
        original.WORK = WORK
        original.restrict([request, output, output.with_suffix(".json.tmp"),
                           output.with_suffix(".hits"), output.with_suffix(".counts"),
                           *(WORK / "tmp" / name for name in ("sweep.dylib", "replay.dylib")),
                           *(original.HIST / f"model_{lang}.ngram.gz" for lang in ("en", "fi"))])
        original.run(request, output, float(args[2]))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2:])
