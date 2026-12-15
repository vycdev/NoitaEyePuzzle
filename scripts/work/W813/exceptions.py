"""Verify reciprocal bounds on visits inconsistent with both samplers."""
import hashlib, itertools, math, sys, subprocess, time, json
from fractions import Fraction
from inputs import (C, W, STOPS, LENS, CELLS, CTRL, OUT, GEN, decks, line, source,
                    word, ranks, random, save)
from decide import make_data

def evaluate(cases,route,cap):
    start=time.monotonic()
    proc=subprocess.Popen([GEN/'blocks',str(route),str(cap)],text=True,
                          stdin=subprocess.PIPE,stdout=subprocess.PIPE)
    cells=[]
    for header,data in cases:
        assert data
        n,_,_,_,lo,hi,limit,mode=data.split()[:8]
        n,lo,hi,limit,mode=map(int,(n,lo,hi,limit,mode))
        unit=math.lcm(*range(1,n+1))
        proc.stdin.write(data)
        proc.stdin.flush()
        result=[]
        for L in range(lo,hi+1):
            values=[]
            digest=hashlib.sha256()
            for s in range(1 if mode==1 else n):
                row=proc.stdout.readline().strip()
                assert row,('UNKNOWN',header,proc.wait())
                digest.update((row+'\n').encode())
                length,S,*rec=map(int,row.split())
                assert length==L and (mode==1 or S==s)
                assert len(rec)==5*((L+2)//3)
                floors=[]
                for b in range(0,len(rec),5):
                    x=Fraction(rec[b],unit)
                    need=[max(0,math.ceil((x-g)*n/(n-1))) for g in [27,30,37,limit]]
                    assert need==rec[b+1:b+5]
                    floors.append([math.ceil(x)]+need)
                cols=list(zip(*floors))
                values.append([max(cols[0])]+[sum(v) for v in cols[1:]])
            t,count=proc.stdout.readline().split()
            assert t=='trials' and int(count)==len(values)*sum(n**min(2,L-i-1) for i in range(0,L,3))
            result.append([L,int(count),[min(v) for v in zip(*values)],digest.hexdigest()])
        assert proc.stdout.readline().split()==['end',str(unit)]
        cpu=float(proc.stdout.readline().split()[1])
        cells.append([header,result,cpu])
        if n==82 and mode==0 and (len(cells)%6==0 or len(cells)==1):
            print(header,route,round(sum(c[-1] for c in cells),2),[r[2] for r in result],flush=True)
    proc.stdin.close()
    assert proc.wait()==0
    return dict(cells=cells,elapsed=time.monotonic()-start)

def tiny():
    rng=random.Random('813/exceptions/tiny')
    cases=[];targets=[];pairs=0
    for n in [3,4,5]:
        parts=[p for p in CTRL.set_partitions(n) if len(set(p))==2]
        for j in range(4):
            stop=rng.choice(STOPS)
            rows=[[rng.randrange(n) for _ in range(4+j*4)] for _ in range(2)]
            cases.append(([n,j],line(n,stop,'X',rows,(1,4),2,0)))
            allowed={}
            for part in parts:
                s=stop
                for t in range(len(rows[0])):
                    s=C.nxt(s)
                    for b in range(n):
                        p={i for i in range(n) if part[i]==part[b]}
                        for y in range(n):
                            ord_=CTRL.arc_count(p,(b-y)%n,b,n)
                            allowed[tuple(part),t,b,y]=ord_ in (C.rnd(s,len(p)),len(p)*s//W.P)
            def cost(w,part):
                fail=0
                for row in rows:
                    b=0
                    for t,y in enumerate(row):
                        b=(b+y+w[t%len(w)])%n
                        fail+=not allowed[part,t,b,y]
                return fail
            targets.append([min(cost(w,tuple(p)) for p in parts for w in itertools.product(range(n),repeat=L))
                            for L in range(1,5)])
            pairs+=len(parts)*sum(n**L for L in range(1,5))
    return cases,targets,pairs

def altered():
    rng=random.Random('813/exceptions/altered')
    cases=[];counts=[]
    for i in range(48):
        lang=i%2
        d,f,_=CELLS[i//2%12]
        B=decks()[d]
        stop=STOPS[d]
        L=1+(i//2+i//24)%6
        w=word(rng,82,L)
        book=CTRL.random_book(rng,lang,'freq' if i<24 else 'unequal')
        text=source(lang)
        g=len(W.ALPHA[lang])
        rate=(0,5,20,50)[(i//6)%4]
        ws=[]
        failures=0
        for panel,n in enumerate(LENS):
            start=rng.randrange(len(text)-n+1)
            msg=[W.C0[panel],66,5][:f]
            b=0;prev=B[0] if f==1 else 5
            s=stop
            for t,x in enumerate(text[start:start+n-f]):
                s=C.nxt(s)
                a=(b+w[t%L])%82
                choices=sorted((e-a)%82 for e,q in enumerate(book) if q==x)
                m=len(choices)
                legal={C.rnd(s,m),m*s//W.P}
                outside=sorted(set(range(m))-legal)
                if outside and rng.randrange(100)<rate:
                    q=rng.choice(outside);failures+=1
                else:q=rng.choice(sorted(legal))
                y=choices[q]
                prev=[x for x in B if x!=prev][y]
                msg.append(prev)
                b=(a+y)%82
            ws.append(msg)
        ys=ranks(ws,B,f,0)
        cases.append(([i,lang,L,rate],line(82,stop,'X',ys,(L,L),g,1,w+[W.ALPHA[lang].index(c) for c in book])))
        counts.append([failures])
    return cases,counts

def controls():
    small,expected,pairs=tiny()
    other,costs=altered()
    cases=small+other
    a,b=[evaluate(cases,r,150) for r in range(2)]
    values=[]
    for left,right,true in zip(a['cells'],b['cells'],expected+costs):
        assert left[:2]==right[:2]
        v=[x[2][-1] for x in left[1]]
        assert len(v)==len(true) and all(j<=i for i,j in zip(true,v))
        values.append([left[0],true,v])
    record=dict(tiny_pairs=pairs,times=[a['elapsed'],b['elapsed']],bounds=values)
    save('exception_controls',record)
    print('Tiny candidates',pairs,'practice failures and bounds',values[len(small):])

def check(scope):
    a,b=[json.loads((OUT/('blocks'+scope+str(i)+'.json')).read_text()) for i in range(2)]
    assert len(a['cells'])==len(b['cells'])==(6 if scope=='eye' else 96)
    for x,y in zip(a['cells'],b['cells']):assert x[:2]==y[:2]
    for v in (a,b):print('cpu',sum(x[-1] for x in v['cells']),'elapsed',v['elapsed'])
    for i in range(6):
        cols=list(zip(*[x[1][i][2] for x in a['cells']]))
        print(i+1,[(min(z),max(z)) for z in cols])

if __name__=='__main__':
    scope=sys.argv[1]
    if scope=='controls':controls()
    elif sys.argv[2]=='check':check(scope)
    else:
        r=int(sys.argv[2])
        result=evaluate(make_data(scope,r,1,6,'blocks'),r,int(sys.argv[3]))
        save('blocks'+scope+str(r),result)
