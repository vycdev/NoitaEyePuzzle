"""One-bit controls and dual cut certificates."""
import sys, time, subprocess, json, itertools
from inputs import (C, W, STOPS, LENS, CELLS, CTRL, OUT, GEN, decks, line, source,
                    word, ranks, random, save)
from decide import make_data
from controls import run_pair

def tiny(opts=()):
    rng=random.Random('813/half/tiny')
    expected=[];lines=[];pairs=valid=passed=0
    inputs={(n,j):(rng.choice(STOPS),[[rng.randrange(n) for t in range(4+3*j)] for k in range(2)])
            for n in range(3,7) for j in range(6)}
    for n,groups in [(n,g) for n in range(3,7) for g in range(1,n+1)]:
        parts=[p for p in CTRL.set_partitions(n) if len(set(p))==groups]
        for j in range(6):
            stop,rows=inputs[n,j]
            lines.append(line(n,stop,'H',rows,(1,3),groups,2))
            pool=[[{i for i in range(n) if p[i]==p[e]} for e in range(n)] for p in parts]
            for L in range(1,4):
                ans=[]
                for w in itertools.product(range(n),repeat=L):
                    events=[]
                    for row in rows:
                        b=0;s=stop
                        for t,y in enumerate(row):
                            s=C.nxt(s)
                            a=(b+w[t%L])%n
                            b=(a+y)%n
                            events.append((a,b,s*2>W.P))
                    mask=True
                    for c in range(n):
                        first=set();last=set()
                        for e in range(n):
                            prev={(e-i-1)%n for i in range((e-c)%n+1)}
                            nxt={(e+i+1)%n for i in range(n-(e-c)%n)}
                            if e not in prev and all(CTRL.arc_count(prev,a,b,n)==len(prev)
                                                     for a,b,hi in events if b==e and hi):
                                first.add(e)
                            if e not in nxt and all(CTRL.arc_count(nxt,a,b,n)==0
                                                     for a,b,hi in events if b==e and not hi):
                                last.add(e)
                        if min(len(first),len(last),len(first|last)//2)<(n-groups+1)//2:
                            mask=False;break
                    ans.append(int(mask))
                    passed+=mask
                    for sets in pool:
                        pairs+=1
                        for a,b,hi in events:
                            q=CTRL.arc_count(sets[b],a,b,n)
                            m=len(sets[b])
                            if (q if hi else m-1-q)<m//2:break
                        else:
                            valid+=1
                            assert mask
                expected.append(ans)
    out,cpu=run_pair(lines, 'half',opts)
    for data in out:
        assert data[1::2]==expected
    return dict(word_partition_pairs=pairs,valid_pairs=valid,word_total_checks=sum(map(len,expected)),
                allowed_words=passed,cpu=cpu)

def practice(drop=False,opts=()):
    rng=random.Random('813/half/practice')
    cases=[];outside=0
    for i in range(48):
        lang=i%2
        d,f,_=CELLS[i//2%12]
        B=decks()[d];stop=STOPS[d]
        L=1+(i//2+i//24)%6
        w=word(rng,82,L)
        book=CTRL.random_book(rng,lang,'freq' if i<24 else 'unequal')
        text=source(lang)
        g=len(W.ALPHA[lang]);ws=[]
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
                q=rng.randrange((m+1)//2)
                if s*2>W.P:q=m-1-q
                outside+=q not in (C.rnd(s,m),m*s//W.P)
                y=choices[q]
                prev=[x for x in B if x!=prev][y]
                msg.append(prev)
                b=(a+y)%82
            ws.append(msg)
        if drop:del ws[i%9]
        ys=ranks(ws,B,f,0)
        cases.append(line(82,stop,'H',ys,(L,L),g,1,w+[W.ALPHA[lang].index(c) for c in book]))
    out,cpu=run_pair(cases, 'half',opts)
    assert out[0]==out[1] and len(out[0])==48 and outside>0
    return dict(packets=len(cases),outside_RF=outside,member_checks=sum(v[1] for v in out[0]),cpu=cpu)

def deleted_cases(scope,route,drop):
    for hdr,data in make_data(scope,route,4,6,'half'):
        assert data
        hdr[-1]='H'
        if not drop:
            yield hdr,data.replace(' X ',' H ')
            continue
        v=data.split()
        assert v[3]=='9'
        rows=[];offset=8
        for i in range(9):
            end=offset+1+int(v[offset])
            rows.append(list(map(int,v[offset+1:end])))
            offset=end
        assert offset==len(v)
        for omit in range(9):
            yield hdr+[omit],line(82,int(v[1]),'H',rows[:omit]+rows[omit+1:],(4,6),37,0)

def run(scope,route,cap,tag):
    drop=tag!='half'
    start=time.monotonic()
    proc=subprocess.Popen([GEN/'half',str(route),str(cap)]+(['priority'] if tag=='fast' else []),text=True,
                          stdin=subprocess.PIPE,stdout=subprocess.PIPE)
    cells=[]
    for hdr,data in deleted_cases(scope,route,drop):
        proc.stdin.write(data)
        proc.stdin.flush()
        stats=[]
        while True:
            row=proc.stdout.readline().strip()
            if not row:
                code=proc.wait()
                save(tag+scope+str(route),dict(status='UNKNOWN',at=hdr,code=code,cells=cells))
                raise RuntimeError((route,hdr,code))
            if row.startswith('end '):break
            v=list(map(int,row.split()))
            L=v[0]
            assert len(v)==7+2*L and sum(v[3:7])==82**L
            stats.append(v)
        sec=float(proc.stdout.readline().split()[1])
        assert len(stats)==3
        cells.append([hdr,stats,sec])
        if len(cells)%(54 if drop else 6)==0 or (scope=='eye' and len(cells)%(9 if drop else 1)==0):
            print(hdr,route,round(sum(x[-1] for x in cells),3),
                  [r[7:7+r[0]] for r in stats],flush=True)
    proc.stdin.close()
    assert proc.wait()==0
    save(tag+scope+str(route),dict(status='complete',cells=cells,elapsed=time.monotonic()-start,
            fields='L true_sites digest left cut_first cut_last cut_union tried[1:L] kept[1:L]'))

def check(scope,tag):
    a,b=[json.loads((OUT/(tag+scope+str(i)+'.json')).read_text()) for i in [0,1]]
    assert a['status']==b['status']=='complete'
    assert len(a['cells'])==len(b['cells'])==(6 if scope=='eye' else 96)*(9 if tag!='half' else 1)
    for x,y in zip(a['cells'],b['cells']):
        assert x[0]==y[0] and len(x[1])==len(y[1])
        for r,t in zip(x[1],y[1]):assert r[:4]==t[:4] and r[8+r[0]:]==t[8+t[0]:]
    if tag=='fast' and scope=='eye':
        for i,v in enumerate([a,b]):
            orig=json.loads((OUT/('omiteye'+str(i)+'.json')).read_text())
            for x,y in zip(orig['cells'],v['cells']):
                assert x[0]==y[0]
                for r,t in zip(x[1],y[1]): assert r[:4]==t[:4] and r[7:]==t[7:]
    for v in [a,b]:
        print('cpu',sum(x[-1] for x in v['cells']),'elapsed',v['elapsed'])
        for j in range(3):
            rows=[c[1][j] for c in v['cells']]
            print(rows[0][0],[sum(z) for z in zip(*rows)][3:])

if __name__=='__main__':
    scope=sys.argv[1]
    tag=sys.argv[-1] if sys.argv[-1] in ('omit','fast') else 'half'
    if scope=='controls':
        t=time.monotonic()
        opts=['priority'] if tag=='fast' else []
        result=dict(tiny=tiny(opts),practice=practice(tag!='half',opts),elapsed=time.monotonic()-t)
        save(tag+'_controls',result)
        print(result)
    elif sys.argv[2]=='check':check(scope,tag)
    else:run(scope,int(sys.argv[2]),int(sys.argv[3]),tag)
