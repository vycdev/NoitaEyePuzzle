import random
import subprocess
import time
from screen import BULK, digest, eyes, verse, write
from replay import parse


def row(a):
    return ' '.join(map(str,[len(a)]+a))


def trials():
    for c in range(24):
        rng = random.Random(int(digest(f'W544|projection|{c}'.encode()),16))
        # A periodic source with no immediate tagged repeat. Reserve two markers.
        t = [j%8 for j in range(88)]
        y = []
        a,b = rng.sample(range(8,66),2)
        for i,x in enumerate(t):
            if i%4==0 or rng.randrange(9)==0:
                y.append(a if i%8 else b)
            y.append(x)
        bad = [{2:0,3:1,4:0}.get(x,x) for x in y]
        assert all(x!=z for x,z in zip([66]+bad,bad))
        yield from map(row,(t,y,bad))
        if c==10:
            alias = y[:]
            alias[y.index(2)] = 0
            yield from map(row,(t,alias,bad))


def main(program="pool"):
    data=list(trials())
    data.extend(map(row,eyes()))
    for lang in ('EN','FI'):
        data.extend(row([4*ord(ch)+j for ch,j in tags]) for tags in parse(lang))
    for lang in ('EN','FI'):
        data.extend(map(row,verse(lang)))
    out = subprocess.check_output([BULK/program],input='\n'.join(data)+'\n',text=True)
    print(out)
    write(program,[list(map(int,r.split())) for r in out.splitlines()])


if __name__=='__main__':
    tic = time.perf_counter()
    import sys
    main(*sys.argv[1:])
    print(time.perf_counter()-tic)
