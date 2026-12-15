"""Adapt W799's loader, widen its 51-position arrays, build locally."""
import os
from pathlib import Path
import subprocess
import sys
import types

HERE = Path(__file__).resolve().parent
OLD = HERE.parent / 'W799'
ROOT = HERE.parents[2]
TMP = ROOT / 'generated/work_W815'
OUT = ROOT / 'results/work/W815'


def module(name, code):
    m = types.ModuleType(name)
    m.__file__ = str(OLD/(name+'.py'))
    sys.modules[name] = m
    exec(compile(code, m.__file__, 'exec'), vars(m))
    return m


def loader():
    sys.path.insert(0, str(OLD))
    prep = module('setup', (OLD/'setup.py').read_text())
    prep.TMP, prep.OUT = TMP, OUT
    return prep


def load():
    loader()
    code = (OLD/'base.py').read_text().replace('work_W799', 'work_W815').replace(
        'results/work/W799', 'results/work/W815')
    return module('base', code)


def build():
    loader().prepare()
    env = dict(os.environ, TMPDIR=str(TMP), CLANG_MODULE_CACHE_PATH=str(TMP/'modules'))
    code = (OLD/'flex.cpp').read_text()
    assert code.count('[52]') == 4
    (TMP/'wide.hpp').write_text(code.replace('[52]', '[90]'))
    for src, out, flags in [(HERE/'four.cpp', 'four.so', ['-shared', '-fPIC', '-I', str(TMP)]),
                            (OLD/'all.cpp', 'all', [])]:
        subprocess.run(['clang++','-std=c++17','-O3','-Wall',*flags,src,'-o',TMP/out],
                       env=env, check=True)


if __name__ == '__main__':
    build()
