"""Build and reproduce W710 only. Run from repository root with python3 -B."""
import argparse
import os
from pathlib import Path
import subprocess
import sys

HERE=Path(__file__).resolve().parent
BASE=HERE.parents[2]
TEMP=BASE/'generated/work_W710/run5'
NATIVE=('stride','replay','local_marks','short','free','free_index','masks',
        'masks_verify','space','space_verify','edit','edit_verify','inside',
        'inside_verify','pieces','pieces_verify','count_blocks','count_audit','events')
STEPS=('validate','run','replay','short','short_verify','free','private','masks',
       'masks_verify','space','space_verify','edit','edit_verify','edit_full','inside',
       'inside_verify','pieces','pieces_verify','counts','counts_join','free_spaces',
       'count_audit','events','event_test','event_verify','universal')

def build(checked):
    temp=TEMP/'checked' if checked else TEMP
    temp.mkdir(parents=True,exist_ok=True)
    env=os.environ.copy()
    env.update(TMPDIR=str(temp),CLANG_MODULE_CACHE_PATH=str(temp/'modules'),
               W710_CHECKED=str(int(checked)),PYTHONDONTWRITEBYTECODE='1')
    flags=['-std=c++17','-Wall','-Wextra','-Wshadow','-Werror']
    flags+=['-dynamiclib'] if sys.platform=='darwin' else ['-shared','-fPIC']
    flags+=(['-O2','-fsanitize=undefined','-fsanitize-trap=undefined'] if checked else ['-O3'])
    for name in NATIVE:
        subprocess.run(['clang++',*flags,str(HERE/(name+'.cpp')),'-o',str(temp/(name+'.dylib'))],
                       check=True,env=env,cwd=BASE)
    return env

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('mode',choices=['build','primary','research','controls','verify'])
    mode=parser.parse_args().mode
    (BASE/'results/work/W710').mkdir(parents=True,exist_ok=True)
    if mode=='verify':
        steps=['audit']
        env=os.environ.copy()
    else:
        env=build(mode=='controls')
        steps={'build':(), 'primary':STEPS[:3], 'research':STEPS,'controls':['stress']}[mode]
    for name in steps:
        subprocess.run([sys.executable,'-B',str(HERE/(name+'.py'))],env=env,cwd=BASE,check=True)

if __name__=='__main__':
    main()
