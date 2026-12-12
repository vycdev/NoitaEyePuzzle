"""Check necessary conditions only. No sign-to-letter fitting."""
import json, csv, time, itertools
from collections import Counter
from screen import OUT, Source, ARMS, L, chart, emit, draw, corpus, audit

def counts(bodies,labels):
    return [dict.fromkeys(labels,0) | dict(Counter(b[1:])) for b in bodies]

def check(table,lo,mask=511):
    return sum(all(lo<=row[c]-row[66]<=1 for i,row in enumerate(table) if mask>>i&1)
               for c in table[0] if c!=66)

def rawcheck(bodies,lo,mask):
    other=set(sum(bodies,[]))-{66}
    for i,b in enumerate(bodies):
        if mask>>i&1:
            upper=b.count(66)
            other.intersection_update({x for x in set(sum(bodies,[])) if upper-1+lo<=b.count(x)<=upper})
    return len(other)

def target():
    names=corpus.NAMES
    messages=corpus.load()
    bodies=[messages[name]['values'][1:] for name in names]
    table=counts(bodies,set(sum(bodies,[])))
    with open('data/derived/trigrams.csv') as f:
        rows=list(csv.DictReader(f))
    raw=[[int(r['value']) for r in rows if r['message']==n and int(r['index'])] for n in names]
    assert raw==bodies
    result={}
    for lo in (0,-1):
        nums={m:check(table,lo,m) for m in range(1,512)}
        assert all(v==rawcheck(raw,lo,m) for m,v in nums.items())
        shortages={}
        for k in (3,4,5):
            certs=[m for m,v in nums.items() if v<k-1]
            if certs:
                d=min(bin(m).count('1') for m in certs)
                winners=[m for m in certs if bin(m).count('1')==d]
                m=min(winners)
                shortages[k]=dict(d=d,n=len(winners),first=[n for i,n in enumerate(names) if m>>i&1],partners=nums[m])
        result[lo]=dict(all_panels=nums[511],by_panel=[nums[1<<i] for i in range(9)],shortages=shortages,
                        by_number_of_panels={d:dict(Counter(v for m,v in nums.items() if bin(m).count('1')==d)) for d in range(1,10)})
    return result

def controls():
    tested=0
    for k in (3,4,5):
        labels=[66]+list(range(k-1))
        for phase,t in itertools.product(range(k),range(1,6*k+1)):
            seq=labels[phase:]+labels[:phase]
            # Interleaving other letters would not change the projection counts.
            b=[66]+(seq*6)[:t]
            assert check(counts([b],labels),-1)==k-1
            if phase==1:
                assert check(counts([b],labels),0)==k-1
            tested+=1
        b=labels*3
        assert check(counts([b],labels),0)==k-1
        b[1]=0 if b[1]!=0 else 1
        assert check(counts([b],labels),0)<k-1
        b=[66]+labels*2
        b[1]=1
        assert check(counts([b],labels),-1)<k-1
    return tested

def simulate(lang,src,arm):
    original=json.loads((OUT/(lang+'-'+arm+'.json')).read_text())
    hist={0:Counter(),-1:Counter()}
    passes={0:0,-1:0}
    for i,rec in enumerate(original['free']):
        r=draw(lang+'-'+arm,i)
        rows=src.packet(r)
        h=rows[0][0]
        key=chart(src.alpha,h,r)
        out=emit(rows,key,arm,r,None)
        assert [h,len(key[h]),[s.count(h)-1 for s in rows],[b.count(66)-1 for b in out]]==rec
        table=counts(out,range(83))
        for lo in hist:
            a=check(table,lo)
            hist[lo][a]+=1
            passes[lo]+=a>=rec[1]-1
            if arm=='rotate':
                assert all(row[c] in (row[66],row[66]+1) for c in key[h][1:] for row in table)
    return dict(hist=hist,passes=passes)

class Tickets:
    def __init__(self,t):
        self.it=iter(t)
    def randrange(self,n):
        x=next(self.it)
        assert 0<=x<n
        return x

def complete(lang,src):
    h=src.alpha[0]
    key=chart(src.alpha,h,draw(lang+'-positive',0))
    for arm in ARMS:
        # Emit each alias once by cycling through the alphabet in rounds.
        path=[(c,t) for t in range(6) for c in src.alpha if len(key[c])>t]
        row=''.join(c for c,t in path)
        assert all(a!=b for a,b in zip(row,row[1:]))
        tickets=[(9*(len(key[c])-1) if arm=='prefer' else 1)+t-1 if t else 0 for c,t in path[1:]]
        trace=[]
        out=emit([row],key,arm,Tickets(tickets),trace)
        audit([row],key,arm,trace,out)
        assert out[0]==[key[c][i] for c,i in path] and len(set(out[0]))==83

if __name__=='__main__':
    start=time.monotonic()
    report=dict(phases=controls(),eye=target())
    print(report['eye'],flush=True)
    for lang in ('EN','FI'):
        src=Source(lang)
        complete(lang,src)
        report[lang]={a:simulate(lang,src,a) for a in ARMS if (OUT/(lang+'-'+a+'.json')).exists()}
    report['seconds']=time.monotonic()-start
    (OUT/'partners.json').write_text(json.dumps(report,indent=2)+'\n')
