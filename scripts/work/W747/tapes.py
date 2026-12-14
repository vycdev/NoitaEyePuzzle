from binary import stream
from run import *

def task(n,rows,m,groups=()):
    spec=f'{n} {m} {len(rows)} {len(groups)} '+c.pack(rows)+'\n'
    for u in groups:
        a=tuple(u.index(x) for x in sorted(u))
        j=list(itertools.permutations(range(m))).index(a)
        spec+=' '.join(map(str,[j]+sorted(u)))+'\n'
    return spec

def brute(rows,u,tape):
    for row in rows:
        pos=0
        for y,b in zip(row,tape):
            if y in u:
                pos=(pos+b)%len(u)
                if u[pos]!=y:return False
    return True

def cases():
    rng=Random(747)
    tiny=[]
    for i in range(90):
        m=i%3+2
        n=6
        length=i//3%5
        rows=[[rng.randrange(n) for _ in range(length)] for j in range(i%4+1)]
        choices=set()
        members=set()
        for u in itertools.permutations(range(n),m):
            if any(brute(rows,u,tape) for tape in itertools.product(range(m),repeat=length)):
                choices.add(u)
                members.add(mask(u))
        tiny.append((task(n,rows,m),len(members),len(choices)))
    return tiny

def plants():
    rng=Random(747)
    for alphabet,text in ctl.books():
        a=len(alphabet)
        for i in range(12):
            sizes=[4,3,2]+[1]*(a-3)
            while sum(sizes)<82:
                j=rng.randrange(3,a)
                if sizes[j]<4:sizes[j]+=1
            perm=rng.sample(range(82),82)
            book=[[perm.pop() for _ in range(m)] for m in sizes]
            tapes={m:[rng.randrange(m) for _ in range(136)] for m in range(1,5)}
            rows=[]
            for n in c.LENS:
                off=rng.randrange(len(text)-n)
                pos=[0]*a
                row=[]
                for t,x in enumerate(text[off:off+n].replace('Z','S')):
                    j=alphabet.index(x)
                    m=sizes[j]
                    pos[j]=(pos[j]+tapes[m][t])%m
                    row.append(book[j][pos[j]])
                rows.append(row)
            for m in range(2,5):
                group=[u for u in book if len(u)==m]
                assert all(brute(rows,u,tapes[m]) for u in group)
                yield task(82,rows,m,group),len(group)

def controls():
    tiny=cases()
    for (spec,n,k),v in zip(tiny,stream([s for s,n,k in tiny],'tapes')):
        assert list(map(int,v[2:4]))==[n,k]
    full=list(plants())
    assert all(int(v[2])==n for v,(s,n) in zip(stream([s for s,n in full],'tapes'),full))
    return dict(tiny=len(tiny),tiny_legal=sum(k for s,n,k in tiny),books=len(full)//3,pools=sum(n for s,n in full))

def main():
    t=time.monotonic()
    out=dict(controls=controls(),cells={})
    out['ctl_s']=time.monotonic()-t
    print(out,flush=True)
    for k,rows in inputs().items():
        v=[list(map(int,r)) for r in stream([task(82,rows,m) for m in (2,3,4)],'tapes')]
        assert all(r[1]==math.comb(82,m) for m,r in zip((2,3,4),v))
        out['cells'][k]=v
        print(k,v,flush=True)
        out['seconds']=time.monotonic()-t
        save('tapes',out)
if __name__=='__main__':main()
