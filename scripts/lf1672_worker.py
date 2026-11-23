"""Run the pinned 1652 puzzle workers with step 1672 input isolation."""

from pathlib import Path
import sys
from unittest.mock import patch

import ca1670_worker

WORK = ca1670_worker.ROOT / "generated/lift840_1672"


def main(mode, args):
    def guard(event, args):
        if event == "open" and isinstance(args[0], (str, bytes, Path)):
            path = Path(args[0].decode() if isinstance(args[0], bytes) else args[0]).resolve()
            if path.is_relative_to(WORK / "sources") or path.name.endswith(".answer.json"):
                raise PermissionError(f"Sealed practice input: {path.name}")

    sys.addaudithook(guard)
    with patch.object(ca1670_worker, "WORK", WORK):
        ca1670_worker.main(mode, args)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2:])
