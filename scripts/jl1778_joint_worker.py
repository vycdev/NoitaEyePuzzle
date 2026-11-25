"""Run a single guarded practice-layout or exact-key search operation."""

from contextlib import nullcontext
from pathlib import Path
import sys
from unittest.mock import patch

from ft1578_runtime import read, write
from jl1778_data import OUT, WORK
from jl1778_legal import natural_proposal, natural_rules
from jl1778_outer import fit
import lr1776_width as adapter
import w83_1758_runtime as runtime


def main():
    law = sys.argv.pop(2)
    assets = WORK / "assets" / law
    with patch.multiple(adapter, WORK=WORK, OUT=OUT, ASSETS=assets):
        adapter.configure()
        if sys.argv[2] == "layout":
            runtime.check_limit(int(sys.argv[1]))
            packet, output = map(Path, sys.argv[3:])
            write(output, fit(read(packet)))
        else:
            proposal = natural_proposal() if sys.argv[2] == "proposal" else nullcontext()
            with natural_rules(law), proposal:
                adapter.main()


if __name__ == "__main__":
    main()
