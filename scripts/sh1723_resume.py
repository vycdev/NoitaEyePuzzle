"""Resume the frozen panel with the width-only repair compatibility fix."""

import sys

from ft1578_runtime import ROOT, pin, read, verify, write
import sh1723_run as frozen

AMENDMENT = frozen.OUT / "READ_COMPATIBILITY.json"
FAULT = frozen.SOLVER / "fi-shuffle.repair-overflow.json"
PHASES = frozen.SOLVER / "fi-shuffle.phases.json"


def resume():
    change = read(AMENDMENT)
    frozen.published(AMENDMENT)
    for spec in change["code"]:
        verify(spec)
    assert frozen.published(frozen.OUT / "SELECTIONS.json") == change["selection_commit"]
    fault = read(ROOT / verify(change["archived_fault"])["path"])
    phases = read(PHASES) or {}
    if phases.get("repair", {}).get("status") == "ERROR":
        assert phases == {"repair": fault}
        # Account for the failed attempt without treating it as a decision.
        write(PHASES, {"setup_overflow": fault})
    original_command = frozen.command
    original_worker = frozen.Worker

    def command(phase, cap, *args):
        argv = original_command(phase, cap, *args)
        if phase.startswith("repair"):
            argv[5] = str(ROOT / "scripts/sh1723_read_compat.py")
        return argv

    class Worker(original_worker):
        def __init__(self, stem, phase, cap, args):
            if stem == "fi-shuffle.repair":
                cap -= fault["timing"]["cpu_seconds"]
            super().__init__(stem, phase, cap, args)

    frozen.command = command
    frozen.Worker = Worker
    frozen.main()


if __name__ == "__main__":
    resume()
