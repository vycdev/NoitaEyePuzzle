"""Run the unchanged step 1672 workers on task-local inputs."""

import sys
from unittest.mock import patch

from fm1577_common import ROOT
import lf1672_worker

if __name__ == "__main__":
    with patch.object(lf1672_worker, "WORK", ROOT / "generated/rung800_1676"):
        lf1672_worker.main(sys.argv[1], sys.argv[2:])
