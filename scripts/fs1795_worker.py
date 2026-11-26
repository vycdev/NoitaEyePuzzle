"""One guarded worker for the free-site practice experiment."""
import sys

from fs1795_replay import WORK


def main(limit, phase, *args):
    import js1789_worker as historical

    historical.WORK, historical.ASSETS = WORK, WORK / "assets"
    if phase in {"free-sites", "soundness"}:
        import sh1723_guarded_worker as guard

        guard.worker.ASSETS = historical.ASSETS
        guard.check_limit(int(limit))
        from fs1795_reader import worker

        return worker(phase, *args)
    return historical.main(limit, phase, *args)


if __name__ == "__main__":
    main(*sys.argv[1:])
