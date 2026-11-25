"""Guard fitting and reuse the pinned v4w worker with a task-local workspace."""
import sys

from ft1578_runtime import ROOT, read, write
import ho1783_worker as frozen

WORK = ROOT / "generated/jointsites_1789"
ASSETS = WORK / "assets"


def main(limit, phase, *args):
    if phase not in ("joint-fit", "audit"):
        frozen.WORK, frozen.ASSETS = WORK, ASSETS
        return frozen.main(limit, phase, *args)
    import sh1723_guarded_worker as guard

    guard.worker.ASSETS = ASSETS
    guard.check_limit(int(limit))
    if phase == "audit":
        from js1789_audit import audit
        return audit(*args)
    from js1789_fit import fit

    source, output, rule = args
    data = read(source)
    start = bytes(data["start"]) if "start" in data else None
    result, banks = fit(data["packet"], ASSETS / "js1789.dylib", read(rule),
                        independent=data.get("independent", False), start=start)
    write(output, result | {"banks": banks})


if __name__ == "__main__":
    main(*sys.argv[1:])
