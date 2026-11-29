"""Run the frozen join worker with optional bounded support instead of exact support."""
from unittest.mock import patch

import sb2005_worker
from sf2097_model import build


if __name__ == "__main__":
    with patch.object(sb2005_worker, "build", build):
        sb2005_worker.main()
