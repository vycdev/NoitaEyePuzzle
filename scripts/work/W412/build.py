"""Rebuild the W393-pinned continuation in W412 storage."""
from unittest.mock import patch

from ft1578_runtime import ROOT, environment
import native

WORK = ROOT / 'generated/work_W412'
RESULTS = ROOT / 'results/work/W412'


def prepare():
    environment(WORK / 'tmp')
    with patch.multiple(native, WORK=WORK, RESULTS=RESULTS, BUILD=WORK / 'build'):
        return native.prepare()


if __name__ == '__main__':
    prepare()
