"""Generate reset-named inputs and run the finite native screen."""
import os
import subprocess
from tree import TMP, OUT, w, save, digest, perf_counter
from evaluate import revealed


def raw(p,key):
    b = p['menu'][key['index']]
    rows = [[h]+[key['bank'][w.LETTERS.index(c)] for c in word]
            for h,word in zip(key['heads'],key['words'])]
    return b, rows, [w.emit_physical(b,list(range(83)),row) for row in rows]


if __name__ == '__main__':
    os.environ['TMPDIR']=str(TMP)
    src = w.ROOT/'scripts/work/W482/bank.cpp'
    exe = TMP/'bank'
    subprocess.run(['/Library/Developer/CommandLineTools/usr/bin/clang++','-std=c++17',
                    '-O3','-fno-modules',src,'-o',exe],check=True)
    data = TMP/'bank.txt'
    with data.open('w') as f:
        for p,_,key in revealed():
            b,_,wires = raw(p,key)
            print(*b,file=f)
            for x in wires:
                print(len(x),*x,file=f)
    t = perf_counter()
    out = TMP/'candidates.txt'
    with data.open() as inp,out.open('w') as dest:
        subprocess.run([exe],stdin=inp,stdout=dest,timeout=2400,check=True)
    save(OUT/'native.json',dict(inputs=digest(data),outputs=digest(out),seconds=perf_counter()-t))
