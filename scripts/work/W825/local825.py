"""Use W815 in place, routing all builds, inputs and outputs into W825."""
import os
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
WORK = HERE.parent
ROOT = WORK.parents[1]
OUT = ROOT / 'results/work/W825'
TMP = ROOT / 'generated/work_W825'
TMP.mkdir(parents=True, exist_ok=True)
OUT.mkdir(parents=True, exist_ok=True)
os.environ.update(TMPDIR=str(TMP), CLANG_MODULE_CACHE_PATH=str(TMP/'modules'))
sys.path.insert(0, str(WORK/'W815'))
import prepare

prepare.TMP, prepare.OUT = TMP, OUT


def load():
    prepare.loader()
    code = (prepare.OLD/'base.py').read_text().replace('work_W799', 'work_W825').replace(
        'results/work/W799', 'results/work/W825')
    return prepare.module('base', code)


prepare.load = load

if __name__ == '__main__':
    prepare.build()
    import more
    for name in ('census', 'limits', 'vector'):
        more.build(name)
