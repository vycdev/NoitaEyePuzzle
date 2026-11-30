"""Run only the frozen range decision and suppress its witness publication."""

from pathlib import Path
import sys
from unittest.mock import patch

from rc2124_protocol import LANE1, read


def main():
    target, build, protocol_path = map(Path, sys.argv[1:])
    sys.path.insert(0, str(LANE1 / "scripts"))
    import jl1966_model
    import jl1966_worker as worker
    from sf2097_model import build as range_model
    from rc2124_protocol import audit_imports

    protocol = read(protocol_path)
    audit_imports(protocol)
    worker.guard.WORK = build
    worker.guard.check_limit()
    original_write = worker.write

    def status_only(path, value):
        # The frozen decision returns this internally. Do not open, log or persist it.
        if path.name != "witnesses.json":
            assert path.name == "status.json"
            original_write(path, value)

    with patch.object(jl1966_model, "build", range_model), patch.object(worker, "write", status_only):
        worker.solve(target, "first", "v2")


if __name__ == "__main__":
    main()
