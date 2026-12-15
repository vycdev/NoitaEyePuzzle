"""Prepare the W780 loader in job-local storage without invoking its experiment."""
import os
from pathlib import Path
import subprocess

HERE=Path(__file__).resolve().parent
W=HERE.parent
ROOT=W.parents[1]
TMP=ROOT/'generated/work_W799'
OUT=ROOT/'results/work/W799'
M=W/'W780/model.py'


def prepare():
    TMP.mkdir(exist_ok=True,parents=True)
    OUT.mkdir(exist_ok=True,parents=True)
    env=dict(os.environ,TMPDIR=str(TMP),CLANG_MODULE_CACHE_PATH=str(TMP/'modules'))
    for name in ('scan','slide','flex'):
        subprocess.run(['clang++','-std=c++17','-O3','-shared','-fPIC',HERE/(name+'.cpp'),
                        '-o',TMP/(name+'.so')],check=True,env=env)
    # Execute just the input copy portion. Keep the original __file__ so all
    # input paths resolve as in W780. No W780 results or temp directories used.
    code=M.read_text().split("if __name__ == '__main__':")[0]
    g={'__file__':str(M)}
    exec(compile(code,str(M),'exec'),g)
    g.update(TMP=TMP,SRC=TMP/'src',OUT=OUT)
    g['setup']()


if __name__=='__main__':
    prepare()
