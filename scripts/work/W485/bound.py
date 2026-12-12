"""Optimistic frontier for scores that only remove support, conditional on observed ties."""
from common import *
from fractions import Fraction
from math import comb
from grade_rep import interval
from keys import ARMS

def verify(rawrec,text,det):
    nodes=defaultdict(list)
    for h,t in enumerate(rawrec['attempts']):
        k=s.key(rawrec['master']+3000*h+t*100000)
        c=s.encode(*k,text)
        assert s.decrypt(c,k[1],k[2],k[0])==text and s.legal(c)
        raw=det(c)
        if h==0: assert raw==rawrec['raw']
        for e in s.ties(margin(raw)):
            nodes[h,e[:2]].append(e[2:])
            nodes[h,e[2:]].append(e[:2])
    for st,i,x,j,y,d,*tail in rawrec['rows']:
        counts=[]
        for ix in range(4):
            via=set()
            for h in range(15):
                if ix==0 and h!=0: continue
                if ix in (1,2) and h!=1: continue
                if ix==3 and h%2==0: continue
                right=h+int(ix>=2)
                for k,u in nodes[h,(i,x)]:
                    if k in (i,j): continue
                    if ix==3 and 1+2*(k-int(i<k)-int(j<k))!=h: continue
                    if (k,u) in nodes[right,(j,y)]: via.add(k)
            counts.append(len(via))
        assert counts==tail[:4]

def bound(groups,bad,kept,score):
    denom=lost=diff=0
    expected=0
    zeros=0
    observed=0
    for g in groups.values():
        u=[score[e] for e in g if e not in bad]
        v=[score[e] for e in g if e in bad]
        f=len(v)
        z=u.count(0)
        zeros+=z
        denom+=len(u)*f
        lost+=f*z
        diff+=sum((a>b)-(a<b) for a in u for b in v)
        observed+=sum(1 if a else .5 for a in u for b in v)
        k=len(kept.intersection(g))
        draws=max(0,k-(len(u)-z))
        if f:
            p=Fraction(f*draws,f+z)
            assert p==Fraction(sum(i*comb(f,i)*comb(z,draws-i)
                                   for i in range(max(0,draws-z),min(f,draws)+1)),comb(f+z,draws))
            expected+=p
    assert 2*observed==2*denom-lost and diff<=denom-lost
    return [denom,diff,lost,zeros,float(expected)]

def main():
    start=time.monotonic()
    books=[book(l) for l in ('EN','FI')]
    det=distance_detector()
    stats=defaultdict(list)
    keys=set()
    archive=read(OUT/'keys.json')['rows']
    for name in ['rank','rep','keys0','keys1']:
        path=WORK/(name+'.json')
        seal={'rank':'seal','rep':'rep_seal','keys0':'key_seal0','keys1':'key_seal1'}[name]
        assert sha256(path.read_bytes()).hexdigest()==read(OUT/(seal+'.json'))['rank']['sha256']
        multi=name.startswith('keys')
        for idx,r in enumerate(read(path)):
            if r.get('arm')=='twin': continue
            master=r['master']
            lang=(master-BASE)%2
            text=s.project(s.tree_source(books[lang],s.derive(master,'source'),'P')[0],s.FULL)
            if multi:
                for h,t in enumerate(r['attempts']):
                    seed=master+h*3000+t*100000
                    assert seed not in keys
                    keys.add(seed)
                if idx<24: verify(r,text,det)
            groups=defaultdict(list)
            bad=set()
            kept=set()
            scores=[{} for _ in range(4 if multi else 1)]
            for row in r['rows']:
                e=tuple(row[1:5])
                i,x,j,y=e
                if text[i][x]!=text[j][y]: bad.add(e)
                if row[5 if multi else 6]: kept.add(e)
                groups[row[0]].append(e)
                for j,score in enumerate(scores):
                    score[e]=row[6+j] if multi else row[5]
            edges=set(scores[0])
            # All-equal legs imply query truth. Count only those paths.
            real=boolean(edges-bad)
            certified={e:real.get(e,0) for e in edges}
            assert all(v<=scores[0][e] for e,v in certified.items())
            scores.append(certified)
            for j,score in enumerate(scores):
                arm='verified' if j==len(scores)-1 else ARMS[j]
                key=('keys' if multi else name)+'/'+arm+'/'+['EN','FI'][lang]
                den,diff,loss,z,er=bound(groups,bad,kept,score)
                if multi and arm!='verified':
                    assert [den,diff]==archive[master-BASE-20000][5+j][:2]
                if arm=='verified': assert diff==den-loss
                stats[key].append([den,diff,loss,z,er,len(bad&kept),len(kept),len(edges-bad)])
    out={}
    for k,data in stats.items():
        a=[1-loss/(2*n) for n,d,loss,*rest in data if n]
        g=[(d-er)/m for n,v,l,z,er,d,m,t in data]
        out[k]=dict(informative=len(a),auc=mean(a),gain=mean(g),interval=interval(g,rng('bound',k)),
                    totals=[sum(t) for t in zip(*data)])
        print(k,round(mean(a),5),round(mean(g)*100,5),out[k]['interval'])
    assert len(keys)==18000
    save(OUT/'bound.json',dict(stats=out,accepted=len(keys),regenerated=720,seconds=time.monotonic()-start))

if __name__=='__main__': main()
