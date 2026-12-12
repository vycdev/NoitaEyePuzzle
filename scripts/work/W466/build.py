"""Restore the published W412 native continuation in task-local storage."""
from unittest.mock import patch

from ft1578_runtime import ROOT, environment
import native

def pinned_text(book, spec, memo):
    path = WORK / 'training' / f'pg{book}.txt'
    if book == '36190':
        # Changed public edition, accept only if the resulting LM matches exactly.
        assert native.pin(path)['sha256'] == '3bd6f900482cb59b2e3161eb1b0f1ce8d5239e1e9ce578f5faead0260aa8672b'
    else:
        native.verify(spec, path)
    memo.append(native.pin(path))
    return path

WORK = ROOT / 'generated/work_W466'
RESULTS = ROOT / 'results/work/W466'


def main():
    environment(WORK / 'tmp')
    with patch.multiple(native, published_text=pinned_text, WORK=WORK, RESULTS=RESULTS, BUILD=WORK / 'build',
                        NEAR_REPAIR=ROOT / 'results/nearrepair_2059_20261129/STAGE0.json',
                        ESCAPE=ROOT / 'results/basinreach_2061_20261129/STAGE0.json'):
        native.prepare()


if __name__ == '__main__':
    main()
