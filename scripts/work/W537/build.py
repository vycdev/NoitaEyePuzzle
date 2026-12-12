"""Restore the published W412 native continuation in task-local storage."""
from unittest.mock import patch

from ft1578_runtime import ROOT, environment
import native

def pinned_text(book, spec, memo):
    path = WORK / 'training' / f'pg{book}.txt'
    native.verify(spec, path)
    memo.append(native.pin(path))
    return path

WORK = ROOT / 'generated/work_W537'
RESULTS = ROOT / 'results/work/W537'


def main():
    environment(WORK / 'tmp')
    with patch.multiple(native, published_text=pinned_text, WORK=WORK, RESULTS=RESULTS, BUILD=WORK / 'build',
                        NEAR_REPAIR=ROOT / 'results/nearrepair_2059_20261129/STAGE0.json',
                        ESCAPE=ROOT / 'results/basinreach_2061_20261129/STAGE0.json'):
        native.prepare()


if __name__ == '__main__':
    main()
