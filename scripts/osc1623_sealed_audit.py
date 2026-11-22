"""Restore the JSON cycle-type tuple for verification of sealed OSC1623 results."""

from pathlib import Path
import sys

import osc1623_run as run
from osc1623_cycles import verify_certificate


def verify_saved_certificate(n, arrows, certificate):
    # JSON turns the in-memory tuple into a list. The witness and the frozen
    # experiment are preserved byte for byte.
    restored = dict(certificate, witness_type=tuple(certificate["witness_type"]))
    verify_certificate(n, arrows, restored)


if __name__ == "__main__":
    if sys.argv[1:]:
        raise SystemExit("The adapter runs only the sealed audit stage.")
    run.verify_certificate = verify_saved_certificate
    sys.argv.append("audit")
    run.main()
    run.write("AUDIT_ADAPTER", dict(
        sha256=run.digest(Path(__file__).read_bytes()),
        correction="Restore witness_type to a tuple for independent verification of JSON certificates.",
        scored_panel_changed=False,
    ))
