"""Nonperiodic exceptions, including late special readers in positive cases."""
import math
import subprocess
import time
from prepare import inputs, pack, reset, rng, GEN, KEYWORDS, save

patterns = ['0','1']+[''.join(str(ord(c)%2) for c in k) for k in KEYWORDS]


def generate():
    g,decks = inputs()
    tables = (GEN/'tables').read_bytes()
    rand = rng('exceptions')
    with (GEN/'exception_plants').open('wb') as f:
        for i in range(80):
            mode = i%10
            bits = patterns[mode]*82
            w = rand.randrange(167)
            rev,deck,frame = i//10%2,i//20%2,1+2*(i//40)
            bank = rand.sample(range(1,83),37)
            special = set(bank[-(3 if mode<2 else 2):])
            assert len(special)==(3 if mode<2 else 2)
            result = []
            touched = set()
            for j,v in enumerate(g):
                d = reset(decks[deck],v[:frame])
                out = bytearray(v[:frame])
                reads = rand.choices(bank[:-1],k=len(v)-frame)
                if j==8:
                    reads[-2:] = [bank[-1]]*2
                for r in reads:
                    out.append(d[r])
                    touched.add(r)
                    start = (w*82+(82-r if rev else r-1))*82
                    q = tables[start:start+82]
                    after = d[1:r]+d[:1]+d[r+1:]
                    dest = bytearray(82)
                    if int(bits[r-1])^(r in special):
                        for x,y in enumerate(q):
                            dest[y] = after[x]
                    else:
                        dest = bytes(after[y] for y in q)
                    d = d[r:r+1]+dest
                result.append(bytes(out))
            assert touched==set(bank)
            f.write(bytes([w,rev,deck,frame,mode])+pack(result,decks))


if __name__=='__main__':
    generate()
    start = time.monotonic()
    proc = subprocess.Popen(['./exceptions'],cwd=GEN,stdout=subprocess.PIPE,text=True)
    records = []
    sizes = [sum(math.comb(82,k) for k in range(4 if i<2 else 3)) for i in range(10)]
    for line in proc.stdout:
        print(line.strip(),flush=True)
        if line.startswith('test'):
            tests = line.strip()
            continue
        pid,a,b,*groups = line.split()
        cells = []
        for j,group in enumerate(groups):
            n,leaves,bars,e1,all_,last,*hist = map(int,group.split(','))
            assert n==1336*sizes[j]
            if pid=='0':
                assert n==sum(hist)+all_
            cells.append(dict(n=n,leaves=leaves,bars=bars,e1=e1,joint=all_,last=last,
                              first={t:k for t,k in enumerate(hist,1) if k}))
        records.append(dict(packet=int(pid),cumulative=[float(a),float(b)],cells=cells))
    assert proc.wait()==0 and len(records)==17
    save('exceptions',dict(test=tests,elapsed=time.monotonic()-start,sizes=sizes,centers=patterns,
                           records=records))
