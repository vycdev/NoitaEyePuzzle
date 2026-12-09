"""Restore the published W412 native continuation in task-local storage."""
from unittest.mock import patch

from ft1578_runtime import ROOT, environment
import native

WORK = ROOT / 'generated/work_W431'
RESULTS = ROOT / 'results/work/W431'


def main():
    environment(WORK / 'tmp')
    with patch.multiple(native, WORK=WORK, RESULTS=RESULTS, BUILD=WORK / 'build',
                        NEAR_REPAIR=ROOT / 'results/nearrepair_2059_20261129/STAGE0.json',
                        ESCAPE=ROOT / 'results/basinreach_2061_20261129/STAGE0.json'):
        native.prepare()


if __name__ == '__main__':
    main()
