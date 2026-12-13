"""Reproduce development only, in a new ignored directory. No gate generation.

From the repository root, python3 -B scripts/work/W594/rebuild.py witnesses
regenerates the 3.9 MB of joint streams. Use 'all' for the complete
development sequence, or 'check' for direct verification of an existing blob.
"""
from pathlib import Path
import os
import shutil
import subprocess
import sys
import tempfile
from draws import BULK,OUT,read,digest,ROOT

HERE=Path(__file__).resolve().parent


def check(path):
    meta=read(OUT/'witnesses.json')
    blob=path.read_bytes()
    assert len(blob)==meta['size'] and digest(blob)==meta['sha256']
    pairs={tuple(row) for row in meta['keys']}
    denied={(i,j,n) for i,j,n,_ in read(OUT/'potential.json')}
    assert len(pairs)==len(meta['keys']) and not pairs&denied
    assert pairs|denied=={(i,j,n) for i in range(64) for j in range(i+1,64) for n in (26,29)}
    print('Verified',len(pairs),'witnesses and',len(denied),'complementary bounds',flush=True)


def main():
    mode,=sys.argv[1:]
    if mode=='check':
        return check(BULK/'witnesses.bin')
    assert mode in ('witnesses','all')
    BULK.mkdir(parents=True,exist_ok=True)
    directory=Path(tempfile.mkdtemp(dir=BULK,prefix='repeat-'))
    print(directory,flush=True)
    os.environ.update(TMPDIR=str(directory),PYTHONDONTWRITEBYTECODE='1')
    def compile_one(name,source=None,*options):
        subprocess.run(['clang++','-O3','-std=c++17',*options,
                        HERE/((source or name)+'.cpp'),'-o',directory/name],check=True)
    def run(name,*args):
        program="""import sys,runpy
from pathlib import Path
sys.path.insert(0,str(Path(sys.argv[2]).parent))
import draws
draws.BULK=draws.OUT=Path(sys.argv[1])
sys.argv=sys.argv[2:]
runpy.run_path(sys.argv[0],run_name='__main__')
"""
        subprocess.run([sys.executable,'-B','-c',program,directory,HERE/(name+'.py'),*args],
                       cwd=ROOT,check=True)
    def pipe(name,dest,source=None):
        data=(directory/source).read_bytes() if source else b''
        with (directory/dest).open('xb') as f:
            subprocess.run([directory/name],input=data,stdout=f,check=True)
    for name in ['ambiguity','loops']:
        compile_one(name)
    if mode=='witnesses':
        for name in ['ambiguity','loops','tree','align','counts']:
            shutil.copyfile(OUT/(name+'.json'),directory/(name+'.json'))
    else:
        for name in ['windows','cost','confirm','rejoin','search','opposite','factor','reverse',
                     'euler','edits','signature','first','boundary']:
            compile_one(name)
        compile_one('budget','euler','-DHALF')
        compile_one('history','signature','-DLIST_TIES')
        run('develop')
        run('paths')
        run('gate','rehearse')
        for name in ['windows','cost','confirm']:
            run(name)
        pipe('rejoin','paths.txt')
        run('rejoin')
        run('prune')
        pipe('search','search.txt','reduced.txt')
        for name in ['search','cycle','subset','opposite','factor','reverse','classify','english',
                     'trails','euler','budget','edits','robust','mixtures','ambiguity','loops',
                     'counts','potential','tree','align','signature','history','first','boundary','residual']:
            run(name)
    run('witnesses')
    check(directory/'witnesses.bin')
    if mode=='all':
        run('far')

if __name__=='__main__':
    main()
