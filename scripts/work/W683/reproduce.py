"""Reproduce W683 from the repository root. --check compares to the saved run."""
import argparse
import json
import os
from pathlib import Path
import subprocess
import sys
from time import perf_counter

SRC = Path(__file__).resolve().parent
ROOT = SRC.parents[2]
DEST = ROOT/'results/work/W683'
BULK = ROOT/'generated/work_W683'
# Each entry lists the script and exactly the new result files it writes.
STAGES = {
    'main': ['audit.json','support.csv','read.txt'],
    'first': ['first.json','first.csv'],
    'pools': ['pools.json','pools.csv'],
    'eight': ['eight.json','eight.csv'],
    'bags': ['bags.json','bags.csv'],
    'weights': ['weights.json','weights.csv'],
    'lazy': ['lazy.json','lazy.csv'],
    'selectors683': ['select.json','select.csv'],
    'passages': ['passages.json','passages.csv'],
    'render': ['render.json','render.txt'],
    'phase': ['phase.json','phase.csv'],
    'mask': ['mask.json','mask.csv'],
    'sharedbags': ['sharedbags.json','sharedbags.csv'],
    'deferred': ['deferred.json','deferred.csv'],
    'robust': ['robust.json','robust.csv'],
}
NATIVE = {'pools','eight','bags','weights','lazy','select','phase','mask','sharedbags','deferred'}


def compare(path):
    # The check uses its own generated directory. Compare every substantive
    # value, including exact bulk file sizes/hashes and decoded strings.
    source = DEST/path.name
    if path.suffix=='.json':
        current=json.loads(path.read_text().replace('generated/work_W683/check/','generated/work_W683/'))
        previous=json.loads(source.read_text())
        for info in (current,previous):
            info.pop('seconds',None)
        assert current==previous,path
    else:
        assert path.read_bytes()==source.read_bytes(),path


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check',action='store_true',help='write separate outputs and compare')
    args=parser.parse_args()
    base=BULK/'check' if args.check else BULK
    output=base/'results' if args.check else DEST
    output.mkdir(parents=True,exist_ok=True)
    base.mkdir(parents=True,exist_ok=True)
    ignore=BULK/'.gitignore'
    if not ignore.exists():
        ignore.write_text('*\n')
    env=dict(os.environ,W683_CHECK=str(int(args.check)),TMPDIR=str(base),
             CLANG_MODULE_CACHE_PATH=str(base/'cache'),PYTHONDONTWRITEBYTECODE='1')
    start=perf_counter()
    files=0
    for stage,names in STAGES.items():
        binary='select' if stage=='selectors683' else stage
        if binary in NATIVE:
            subprocess.run(['clang++','-O3','-std=c++17','-Wall','-Wextra','-Werror',
                            SRC/(binary+'.cpp'),'-o',base/binary],cwd=ROOT,env=env,check=True)
        print('Running',stage,flush=True)
        subprocess.run([sys.executable,'-B',SRC/(stage+'.py')],cwd=ROOT,env=env,check=True)
        if args.check:
            for name in names:
                compare(output/name)
                files+=1
            print('Compared',files,'files',flush=True)
    elapsed=perf_counter()-start
    print('Elapsed',elapsed,flush=True)
    if args.check:
        (base/'check.json').write_text(json.dumps(dict(files=files,seconds=elapsed))+'\n')


if __name__=='__main__':
    main()
