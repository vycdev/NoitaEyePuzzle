from joint import *


def tiny_mixed():
    for i in range(24):
        g=rng('prose',i)
        l=[10,10,10,9,9,5][:4+i%3]
        rot=[108,108,104,89,94,39][:len(l)]
        wires=[bytes(g.randrange(83) for _ in range(g.randrange(10,21))) for _ in range(9)]
        best=0
        for seq in permutations(range(len(l))):
            scores=[]
            for w in wires:
                p=bytearray(len(w))
                src=iter(w)
                for j in sorted(range(len(l)),key=lambda j:l[seq[j]]):
                    cells=deque(range(j,len(w),len(l)))
                    cells.rotate(-rot[seq[j]])
                    for u in cells:
                        p[u]=(next(src)-l[seq[j]])%83
                flags=bytes(int(c.isalpha() or c==' ' or (i%2 and c in PUNCT)) for c in render(p))
                scores.append(max(map(len,flags.split(b'\0'))))
            best=max(best,sorted(scores)[-3])
        assert query(wires,l,l,best,rot,i%2)[1]==1
        assert query(wires,l,l,best+1,rot,i%2)[1]==0


if __name__=='__main__':
    start=time.monotonic()
    tiny_mixed()
    w=labels()
    report={}
    for punct in (False,True):
        for v in (L,S):
            for rot in (L,S):
                name=('P' if punct else 'L')+('l' if v==L else 's')+('l' if rot==L else 's')
                lo,hi=0,136
                rows=[]
                while hi-lo>1:
                    k=(hi+lo)//2
                    row=query(w,v,L,k,rot,punct)
                    rows.append(row)
                    if row[1]<0:
                        break
                    if row[1]:
                        lo=k
                    else:
                        hi=k
                report[name]=dict(lo=lo,hi=hi,rows=rows)
                print(name,lo,hi,max(max(x[2:4]) for x in rows),time.monotonic()-start)
    report['seconds']=time.monotonic()-start
    (OUT/'prose.json').write_text(json.dumps(report)+'\n')
