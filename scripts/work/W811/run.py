"""Reproduce the W811 screen with at most two single-thread compute workers."""
from pathlib import Path
import json
import os
import subprocess
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
OUT = ROOT / 'results/work/W811'
BUDGET = dict(joint=600000,forced=100000,ceiling=512)
TMP = ROOT / 'generated/work_W811'
os.chdir(ROOT)
TMP.mkdir(parents=True,exist_ok=True)
(TMP/'.gitignore').write_text('*\n')
for name in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','VECLIB_MAXIMUM_THREADS','MKL_NUM_THREADS'):
    os.environ[name]='1'
os.environ.update(TMPDIR=str(TMP),PYTHONDONTWRITEBYTECODE='1')


def run(script,*args,parallel=False):
    labels = ('EN','FI') if parallel else (None,)
    if script=='paired':
        labels=('study','replicate')
    procs = []
    for label in labels:
        cmd = [sys.executable,'-B',str(HERE/(script+'.py'))]
        if label:
            cmd.append(label)
        procs.append(subprocess.Popen(cmd+list(map(str,args))))
    rc = [p.wait() for p in procs]
    if any(rc):
        raise SystemExit((script,rc))


def size(script):
    name = 'pilot' if script=='joint' else 'pilot_'+script
    times = [json.loads((OUT/(name+'_'+lang+'.json')).read_text()) for lang in ('EN','FI')]
    if script=='joint':
        choices = (2400000,1800000,1200000,600000,240000)
        t = max(sum(rec['timing'].values()) for rec in times)/10000
        return next(v for v in choices if t*v<=1800)
    if script=='forced':
        n,lo,budget = 100000,6250,720
        t = max(sum(rec['timing'].values()) for rec in times)/500
    else:
        n,lo,budget = 512,32,600
        t = max(rec['draw_seconds'] for rec in times)/4
    while n>lo and n*t>budget:
        n//=2
    return n


if __name__=='__main__':
    if len(sys.argv)>1:
        for name in sys.argv[1:]:
            run(name,'pilot',parallel=True)
            print(name,size(name),flush=True)
        sys.exit()
    run('shared')
    run('words')
    run('main',parallel=True)
    run('main','target')
    run('replay')
    run('interiors',parallel=True)
    run('compare',parallel=True)
    run('selection')
    for mode in ('word','freq','inside'):
        run('score',mode)
    run('natural',parallel=True)
    run('repeat',parallel=True)
    run('choice',parallel=True)
    for name in ('joint','forced','ceiling'):
        run(name,'pilot',parallel=True)
        run(name,BUDGET[name],parallel=True)
    run('aware',parallel=True)
    run('rare','pilot',parallel=True)
    run('rare',2000000,parallel=True)
    run('marked','pilot',parallel=True)
    run('marked',400000,parallel=True)
    run('direct','pilot',parallel=True)
    run('direct',4000000,parallel=True)
    run('ending')
    run('boundary',parallel=True)
    run('recheck',parallel=True)
    run('paired',parallel=True)
    run('replacements',parallel=True)
    run('verify')
