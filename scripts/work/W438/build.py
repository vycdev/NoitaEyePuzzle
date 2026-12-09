"""Rebuild the pinned W393/W412 binaries and tables in W438 storage."""
from shutil import copyfile
from unittest.mock import patch

from ft1578_runtime import ROOT, environment, read, verify
import native

WORK = ROOT / 'generated/work_W438'
RESULTS = ROOT / 'results/work/W438'


def stage_public_texts():
    cache = ROOT.parent / 'NoitaEyePuzzle-work3/generated/work_W412/training'
    target = WORK / 'training'
    target.mkdir(exist_ok=True)
    for training in read(native.TRAINING)['training_pins'].values():
        for book, spec in training.items():
            source = cache / f'pg{book}.txt'
            destination = target / source.name
            if source.is_file() and not destination.exists():
                verify(spec, source)
                copyfile(source, destination)


if __name__ == '__main__':
    environment(WORK / 'tmp')
    stage_public_texts()
    with patch.multiple(native, WORK=WORK, RESULTS=RESULTS, BUILD=WORK / 'build'):
        native.prepare()
