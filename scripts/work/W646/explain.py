"""Decompose extreme errors at fixed and changing taps by direct substitution."""
from draws import *
from collections import Counter
import time,math

def explain(c,r,replay,tables):
    a,b=r['pair']
    key=a,b,c['key'][2]
    base=c['plain']
    j,i,v,k,t,u=r['witness']
    w=audit.forward(base,key)
    middle=[row[:] for row in w]
    middle[j][i]=v
    alt=[row[:] for row in middle]
    alt[k][t]=u
    for z in [w,middle,alt]:packet_shape(z)
    assert hamming(w,middle)==hamming(middle,alt)==1
    other=audit.invert(alt,key)
    assert emit(other,key)==alt
    assert hamming(base,other)==r['peak']
    assert max(map(max,other))<29
    changes=[]
    counts=Counter()
    for panel,(source,target,l,q) in enumerate(zip(base,other,running.ranks(w),running.ranks(alt))):
        x=[0]+source[1:]
        y=[0]+target[1:]
        oracle=[0]*len(x)
        for s in range(1,len(x)):
            before=1+(x[s-1]+a)%13
            after=1+(y[s-1]+a)%13
            p=max(0,s-before)
            z=max(0,s-after)
            delta=(q[s-1]-l[s-1])%82
            inherited=b*(x[p]-y[p])%82
            choice=b*(y[p]-y[z])%82
            assert (x[s]+delta+inherited+choice)%82==y[s]
            oracle[s]=(delta-b*oracle[p])%82
            counts['oracle']+=oracle[s]!=0
            counts['switched']+=before!=after
            counts['effect']+=choice!=0
            counts['inherited']+=inherited!=0
            counts['inputs']+=delta!=0
            if delta or inherited or choice or before!=after:
                changes.append([panel,s,x[s],y[s],before,after,delta,inherited,choice,oracle[s]])
    scores=[]
    for text in [base,other]:
        truth=max(audit.score(text,tab) for tab in replay.values())
        values=[]
        for lang,size in running.PALETTES.items():
            terms=[running.term(q,size,tables[lang]) for row in text
                   for q in zip(row[1:],row[2:],row[3:],row[4:])]
            for h in range(29):
                val=math.fsum(terms+[running.term((h,*row[1:4]),size,tables[lang]) for row in text])/1000
                values.append((val,h,lang))
        assert truth==max(v for v,h,l in values if h==key[2])
        best,h,lang=max(values)
        assert best==audit.score([[h]+row[1:] for row in text],replay[lang])
        scores.append([truth,best,h,lang])
    return dict(case=r['case'],pair=r['pair'],peak=r['peak'],witness=r['witness'],counts=counts,
                changes=changes,scores=scores)

start=time.process_time()
books,counts,replay=sources()
cases=generate(books,'development',False)
tables=running.tables_for(counts)
rows=sorted([row for part in range(2) for row in read(OUT/f'radius{part}.json')['rows']],
            key=lambda r:(r['case'],r['pair']))
assert [(r['case'],tuple(r['pair'])) for r in rows]==[(i,p) for i in range(4) for p in running.PAIRS]
stats={}
witnesses=[]
for r in rows:
    i=r['case']
    b=r['pair'][1]
    for g in ('all',f'b{b}',cases[i]['language']):
        z=stats.setdefault(g,Counter())
        z['peak']=max(z['peak'],r['peak'])
        z['far_cases']+=r['peak']>20
        for d,v in r['hist'].items():
            z['edits']+=v
            z['unique']+=v*(int(d)==0)
            z['far']+=v*(int(d)>20)
            z['free_head_far']+=v*(int(d)>11)
    if r['peak']>20:
        witnesses.append(explain(cases[i],r,replay,tables))
assert stats['all']['edits']==read(OUT/'damage.json')['groups']['all0']['legal']
print(stats)
print(len(witnesses),sum(w['witness'][0]!=w['witness'][3] for w in witnesses))
for j in [0,1]:
    print('rival ties or beats source',sum(w['scores'][0][j]<=w['scores'][1][j] for w in witnesses))
write(OUT/'explain.json',dict(cpu=time.process_time()-start,stats=stats,witnesses=witnesses))
