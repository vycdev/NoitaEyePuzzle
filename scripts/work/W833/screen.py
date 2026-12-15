"""Literal menu and exact first exclusions for Eyes or comparison packets."""
from collections import Counter
import decision as D
from model import *

def literal_trials(cell,zs,table,complete):
    # All settings, every panel even if an earlier panel already failed.
    counts=Counter()
    for word in KEYS:
        par=matrices(word)
        assert det(par[0])%82==1
        for p,z in enumerate(zs):
            x=decode(z,*par)
            assert x==literal(z,word) and forward(x,*par)==z
            for law in LAWS:
                inv={v:c for c,v in chart(law,word).items()}
                ordinary=ALPHA[law[:2]]
                keyed=''.join(sorted(ordinary,key=lambda ch:(word+ordinary).index(ch)))
                ref={j if law[-1]=='J' else (82*j)//len(keyed):c for j,c in enumerate(keyed)}
                assert ref==inv
                first=next((i for i,v in enumerate(x) if v not in inv),len(x))
                counts[first]+=1
                row=[cell.tag,word,law,L.SHORT[p],first]
                if first==len(x):
                    text=''.join(inv[v] for v in x)
                    assert forward([chart(law,word)[c] for c in text],*par)==z
                    complete.append(row+[text])
                if table is not None:
                    table.writerow(row+([first+cell.h,x[first]] if first<len(x) else ['','']))
    return counts

def screen(kind):
    start=time.perf_counter()
    before=D.child()
    budget=1800 if kind=='eyes' else 600
    allrows={}
    details=kind=='eyes'
    if details:
        stream=(R/'literal.csv').open('w',newline='')
        table=csv.writer(stream,lineterminator='\n')
        table.writerow(['cell','word','law','panel','legal_prefix','first_bad_c','bad_value'])
    else: table=None
    totals=[0,0]
    for tag,msgs,order,perm in packets(kind):
        cases={}
        complete=[]
        counts=Counter()
        distinct=set()
        for cell in CELLS:
            B=[cell.deck[i] for i in order]+cell.deck[74:]
            zs,bars=trace(cell,B,msgs)
            if bars:
                cases[cell.tag]=dict(bars=bars)
                continue
            signature=sha(b'\xff'.join(bytes(z) for z in zs))
            distinct.add(signature)
            counts.update(literal_trials(cell,zs,table,complete))
            h,hits,dur=D.both(zs)
            totals=[a+b for a,b in zip(totals,dur)]
            ans=D.summary(zs,h,hits,details)
            if details:
                ans['z_sha']=signature
                ans['native_s']=dur
            else:
                ans=[(ans[k]['rows'],int(ans[k]['feasible']),ans[k]['first'],ans[k]['last'])
                     for k in LIMITS]+[ans['first_sha']]
            cases[cell.tag]=ans
            if max(totals)+time.process_time()>=budget: raise TimeoutError
        print(tag,sum(counts.values()),len(complete),len(distinct),totals,flush=True)
        for row in complete: print(row,flush=True)
        allrows[tag]=dict(head=order,labels=perm,distinct=len(distinct),cells=cases,
                          legal_prefix=dict(sorted(counts.items())),complete=complete)
    if details:
        stream.close()
        assert (R/'literal.csv').stat().st_size<1<<20
    save(kind+'.json',dict(trials=allrows,methods=['crt','orbits'],native_cpu_s=totals,
                          timing=timed(start),child_s=D.child()-before,
                          literal_distinct=len({(matrices(w),tuple(chart(l,w).items()))
                                                for w in KEYS for l in LAWS}),
                          direction_sha=sha(h),inputs=S.files()))
if __name__=='__main__':
    assert sys.argv[1] in ('eyes','comparisons')
    screen(sys.argv[1])
