"""Run the pinned stock prefix and pool workers in the step 1681 directory."""

import sys
from unittest.mock import patch

from fm1577_common import ROOT
import lf1672_worker


if __name__ == "__main__":
    with patch.object(lf1672_worker, "WORK", ROOT / "generated/emptypool780_1681"):
        lf1672_worker.main(sys.argv[1], sys.argv[2:])
