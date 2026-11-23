"""Run the pinned puzzle workers with answer and source access blocked."""

import sys
from unittest.mock import patch

from fm1577_common import ROOT
import lf1672_worker


if __name__ == "__main__":
    with patch.object(lf1672_worker, "WORK", ROOT / "generated/rung800b_1678"):
        lf1672_worker.main(sys.argv[1], sys.argv[2:])
