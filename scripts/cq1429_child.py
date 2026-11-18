"""Count the initial frozen SAT formula without retaining its native clauses."""
from pathlib import Path
import sys
import time

from cq1429_runtime import WORK

sys.path.insert(0, str(WORK / "stock"))
from cn1420_pool import CountOnly, MeteredFormula, layout, peak_rss
from sc1409_replay_io import parse, read, write


def main(source, root, output):
    start = time.clock_gettime(time.CLOCK_UPTIME_RAW)
    case, masks = parse(source), read(root)
    kind, args, _, _, policy = layout("adaptive", case, masks)
    formula = MeteredFormula(CountOnly())
    encoding = kind(formula, case, masks, *args)
    encoding.prepare("B")
    write(Path(output), dict(status="COUNTED", initial_cnf=formula.counts(),
                             families=formula.family_counts(), topology=dict(encoding.topology),
                             build_seconds=time.clock_gettime(time.CLOCK_UPTIME_RAW) - start,
                             peak_rss_bytes=peak_rss(), policy=policy))


if __name__ == "__main__":
    main(*sys.argv[1:])
