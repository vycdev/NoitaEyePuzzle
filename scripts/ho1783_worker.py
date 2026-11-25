"""Run one guarded synthetic layout or frozen v4w operation."""
from pathlib import Path
import sys

from ft1578_runtime import ROOT, read, write
import lv1779_worker as v4w

WORK = ROOT / "generated/handoff_1783"
ASSETS = WORK / "assets"


def main(limit, phase, *args):
    v4w.WORK, v4w.ASSETS = WORK, ASSETS
    if phase in ("layout", "root", "joint-repair"):
        import sh1723_guarded_worker as guard

        guard.worker.ASSETS = ASSETS
        guard.check_limit(int(limit))
        packet, output = map(Path, args[:2])
        if phase == "layout":
            from jl1778_outer import fit

            write(output, fit(read(packet)))
        elif phase == "root":
            import ws1709_worker

            v4w.install_sites()
            ws1709_worker.NATIVE = ASSETS / "ws1709_root.dylib"
            ws1709_worker.export_root(packet, output)
        else:
            from ho1783_repair import repair

            write(output, repair(read(packet), float(args[2])))
        return
    v4w.main(limit, phase, *args)


if __name__ == "__main__":
    main(*sys.argv[1:])
