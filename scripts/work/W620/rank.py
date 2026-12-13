from check import *
from itertools import permutations
import math
import subprocess


def run(wires,keys,k,cut,which=-1,exe='rank'):
    args=[len(keys),k,cut,which]+[v for pair in keys for v in pair]
    for w in wires:
        args.extend([len(w),*w])
    out=subprocess.check_output([BULK/exe],input=' '.join(map(str,args)),text=True,timeout=1200)
    return list(map(int,out.split()))


def tiny():
    keys=[(5,5),(7,7),(9,9),(10,10),(10,10),(16,16)]
    for i in range(24):
        g=rng('rank',i)
        wires=[bytes(g.randrange(83) for _ in range(g.randrange(13,25))) for _ in range(9)]
        k=4+i%9
        count=0
        allkeys=set(permutations(keys))
        for seq in allkeys:
            peak=0
            for w in wires:
                src=iter(w)
                p=bytearray(len(w))
                for j in sorted(range(6),key=seq.__getitem__):
                    col=deque(range(j,len(w),6))
                    col.rotate(-seq[j][0])
                    for u in col:
                        p[u]=(next(src)-seq[j][1])%83
                peak=max(peak,score(p))
            count+=int(peak>=k)
        assert run(wires,keys,k,3)==[20,len(allkeys),count]


def main():
    before=time.monotonic()
    tiny()
    report={}
    for mode,v,cut,ks in [('len',L,9,range(9,13)),('sum',S,7,[11,12])]:
        keys=sorted(zip(v,L))
        count=math.factorial(15)
        for mult in Counter(keys).values():
            count//=math.factorial(mult)
        for k in ks:
            row=run(labels(),keys,k,cut)
            assert row[:2]==[math.comb(15,cut),count]
            report[mode+str(k)]=row
            print(mode,k,row,time.monotonic()-before)
    report['seconds']=time.monotonic()-before
    (OUT/'rank.json').write_text(json.dumps(report)+'\n')


if __name__=='__main__':
    main()
