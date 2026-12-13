"""Rebuild W636 receipts in place and verify any already present."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from subprocess import run
from sys import executable
from time import perf_counter

HERE = Path(__file__).resolve().parent
OUT = HERE.parents[2]/'results/work/W636'
PRIMARY = ('run636 overlap counts resets schedule regular ambiguity '
           'cliques stride free withhold duplicates verify audit').split()
INDEPENDENT = ['matched','carry']


def rebuild(programs):
    for name in programs:
        tick = perf_counter()
        run([executable,'-B',str(HERE/(name+'.py'))],check=True)
        print('finished',name,round(perf_counter()-tick,3),flush=True)


def main():
    OUT.mkdir(exist_ok=True,parents=True)
    names = ['body','payload','controls','duplicates','suffix','free','matchedE24','matchedM']
    for stem in ('ambiguity','carry','cliques','counts','regular','resets','schedule','stride',
                 'variants','withhold'):
        names.extend([stem+'0',stem+'1'])
    files = [OUT/(name+'.json') for name in names]
    old = {f:f.read_bytes() for f in files if f.exists()}
    start = perf_counter()
    with ThreadPoolExecutor(max_workers=2) as pool:
        list(pool.map(rebuild, [PRIMARY, INDEPENDENT]))
    for f in files:
        assert f.stat().st_size < 2**20
        if f in old:
            assert f.read_bytes()==old[f],f
    total = sum(f.stat().st_size for f in files)
    assert total < 5*2**20
    print(len(files),'files,',len(old),'unchanged,',total,'bytes,',perf_counter()-start,'s')


if __name__ == '__main__':
    main()
