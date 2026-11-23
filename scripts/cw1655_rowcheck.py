"""Exercise row rejections explicitly in a width-five tiny practice split."""
import ctypes
from pathlib import Path
import sys

from cl1466_engine import LayoutCase
from cw1655_checks import check_case
from fm1577_common import write
from fm1577_worker import limit_reads
from wf1635_search import move_width


def main(output, deadline):
    ctypes.CDLL(None).pthread_set_qos_class_self_np(9, 0)
    limit_reads([output, output.with_suffix(".json.tmp")])
    # A single reading leaves the entire update row unobserved. The six flags
    # exercise impossible singleton supports and an over-width support.
    n = 6
    case = LayoutCase(n, 1, dict(enumerate(range(n))), {},
                      [[0]], [[0]], "-", "-", [0])
    plan = [dict(letter=0, site=site) for site in range(n)]
    with move_width(5):
        result = check_case(case, deadline, plan)
    assert result["keys"] == 455
    assert result["leaves"] == 64 and result["row_rejected"] == 7
    assert result["independently_unsat_leaves"] >= result["row_rejected"]
    write(output, dict(status="PASS", **result))


if __name__ == "__main__":
    out, deadline = sys.argv[1:]
    main(Path(out), float(deadline))
