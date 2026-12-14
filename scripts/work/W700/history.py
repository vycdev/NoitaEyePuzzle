"""Common time propagation for arbitrary rank-history schedules."""
import json
import itertools
import random
import subprocess
import sys
from tape import OUT, GEN, ALPHA, D, T, books, save, check_deal, data, from_csv
from warm import initial


def tiny():
    # Compare forced prefix sharing with all pairs of schedules. Use every
    # pair of three-request coordinate sequences on a four-slot tape.
    tape=[(3,1),(2,1),(1,0)]
    frames=[]
    d=list(range(4))
    while True:
        for i,j in tape:
            frames.append(d[:])
            if j:
                d[i],d[j]=d[j],d[i]
        if d==list(range(4)):
            break
    P=len(frames)
    lines=list(itertools.product(range(1,4),repeat=3))
    pairs=witnesses=0
    for use in ((1,),(1,2),(1,3)):
        allowed={x:{i for i,d in enumerate(frames) if d.index(x) in use} for x in range(1,4)}
        schedules={}
        for w in lines:
            schedules[w]=[(t,a,b) for t in allowed[w[0]] for a in range(4)
                          if (t+a)%P in allowed[w[1]] for b in range(4)
                          if (t+a+b)%P in allowed[w[2]]]
        for x,y in itertools.product(lines,repeat=2):
            def prior(w,u,k):
                ans=allowed[w[k]]
                if k==2:
                    return ans
                child=visit(u,k+1)
                return ans & {(t-j)%P for t in child for j in range(4)}

            def visit(batch,k):
                return set.intersection(*(prior(w,[v for v in batch if v[k]==w[k]],k)
                                          for w in batch))

            n=1+(x[0]==y[0])+(x[:2]==y[:2])
            actual={u[0] for u in schedules[x] for v in schedules[y] if u[:n]==v[:n]}
            relaxed={u[0] for u in schedules[x]}&{v[0] for v in schedules[y]}
            assert actual==visit([x,y],0)
            pairs+=1
            witnesses+=int(relaxed!=actual)
    assert witnesses
    return pairs,witnesses


def plants(dr):
    rng=random.Random(700)
    prose=books()
    period=4484*82
    for i in range(8):
        f=1 if i%2 else 3
        h=(i//2)%2
        alpha=list(ALPHA.values())[i//2]
        src=prose[i//4]
        lo=rng.randrange(1,83)
        step=rng.randrange(1,41)
        clock=period-2 if i%2 else rng.randrange(period)
        start=clock*dr%period
        counts=[rng.randrange(83) for _ in range(105)]
        common=rng.randrange(len(src)-30)
        row=[lo,step,len(alpha),f,h,105+f,clock]
        for card in D[74:]:
            prefix=[card,66,5][:f]
            d=initial(2,start,prefix if h else [D[0]])
            t=(start-(dr<0))%82
            w=prefix[:]
            o=rng.randrange(len(src)-85)
            for c,n in zip(src[common:common+20]+src[o:o+85],counts):
                r=1+(lo-1+step*alpha.index(c))%82
                w.append(d[r])
                d[r],d[0]=d[0],d[r]
                for _ in range(n):
                    a,b=T[t]
                    if b:
                        d[a],d[b]=d[b],d[a]
                    t=(t+dr)%82
            row+=w
        yield row


def run(dr):
    check_deal()
    wires=from_csv()
    assert data()==wires
    check=tiny()
    tests=list(plants(dr))
    prior=json.loads((OUT/('stride_%s.json'%dr)).read_text())['report']
    counts=[list(map(int,x.split()[1:])) for x in prior if x.startswith('step')]
    expected=[p for step,f,h,a,n,p,q in counts if a==37]
    assert len(expected)==160
    rows=[[len(x),*x] for x in wires]+[[len(tests)]]+tests+[expected]
    inp=''.join(' '.join(map(str,row))+'\n' for row in rows)
    task=subprocess.run([GEN/'history',str(dr)],input=inp,text=True,stdout=subprocess.PIPE,check=True)
    stats=[]
    for line in task.stdout.splitlines():
        name,*rest=line.split()
        if name=='controls':
            assert int(rest[0])==len(tests)
        elif name=='width':
            f,h,a,n,nb,nt,tr,tt,cb,ct=map(int,rest)
            if a in (27,30,37):
                prev=[r for r in counts if r[1:4]==[f,h,a]]
                assert [sum(z[-2] for z in prev),sum(z[-1] for z in prev)]==[nb,nt]
            stats.append(list(map(int,rest)))
        else:
            assert name=='elapsed'
            secs=float(rest[0])
    assert len(stats)==44
    print(dr,secs,check)
    for a in range(37,26,-1):
        print(a,*[sum(r[j] for r in stats if r[2]==a) for j in range(4,10)])
    save('history_%s.json'%dr,dict(seconds=secs,tiny=check,plants=len(tests),
                                 columns='f h width tested independent_blocks phases trie_blocks phases clock_blocks phases',
                                 rows=stats))


if __name__=='__main__':
    run(int(sys.argv[1]))
