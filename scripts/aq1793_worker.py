"""Launch a single practice worker with the inherited hard footprint guard."""

from pathlib import Path
import sys
from time import process_time

from ft1578_runtime import GIB, ROOT, read
import sd1786_rule as rules

rules.WORK = ROOT / "generated/anonrare_1793"
rules.ASSETS = rules.WORK / "assets"

import sd1786_worker as sound


def main(limit, phase, *args):
    if phase not in {"anon-controls", "anon-read"}:
        return sound.main(limit, phase, *args)

    from sh1723_guarded_worker import check_limit, worker

    worker.ASSETS = rules.ASSETS
    check_limit(limit)
    if phase == "anon-controls":
        from aq1793_checks import controls

        return controls(Path(args[0]), int(args[1]))

    from aq1793_reader import rare_letters, solve

    packet, proposal, output, plan = map(Path, args[:4])
    sound.guarded([packet, proposal, output, plan])
    data, guess, config = map(read, (packet, proposal, plan))
    return solve(data, guess, rare_letters(data, config["threshold"]), output,
                 rules.ASSETS / "deadline.dylib", process_time() + float(args[4]),
                 float(args[5]), config)


if __name__ == "__main__":
    raw, phase, *args = sys.argv[1:]
    limit = int(raw)
    assert limit == 5 * GIB
    main(limit, phase, *args)
