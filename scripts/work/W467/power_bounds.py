"""Finite conditional upper bounds for observed-only coverage recovery."""
from verify import *
from power import integer_exposure,rational_exposure
from math import comb,prod
from fractions import Fraction as Q
from functools import lru_cache

@lru_cache(None)
def coverage(both,training,survival):
    # Training and surviving positions must both cover the role. Three
    # independent label values. The shared positions avoid both exclusions.
    intersection=den=0
    for a in range(8):
        for b in range(8):
            size=lambda m:bin(m).count('1')
            w=(3-size(a|b))**both*(3-size(a))**training*(3-size(b))**survival
            intersection+=(-1)**(size(a)+size(b))*w
            if a==0:den+=(-1)**size(b)*w
    mass={(0,0):1}
    for ta,sa,n in [(1,1,both),(1,0,training),(0,1,survival)]:
        for _ in range(n):
            new=Counter()
            for (a,b),w in mass.items():
                for label in (1,2,4):new[a|label*ta,b|label*sa]+=w
            mass=new
    assert mass.get((7,7),0)==intersection and sum(w for (a,b),w in mass.items() if b==7)==den
    return Q(intersection,den)

def tail(values):
    dp=[Q(1)]
    moments=[Q(1)]
    for p in values:
        dp=[x*(1-p)+y*p for x,y in zip(dp+[0],[0]+dp)]
        moments=[x+y*p for x,y in zip(moments+[0],[0]+moments)]
    result=sum(dp[18:])
    assert result==sum((-1)**(i-18)*comb(i-1,17)*moments[i] for i in range(18,len(dp)))
    return result

def law(envelope,width):
    w=list(map(len,envelope))
    table,den=integer_exposure(w,width-1)
    dec={k:Q(v,den) for k,v in table.items()}
    assert dec==rational_exposure(w,width-1)
    return dec

def before(tables):
    t={0:Q(1)}
    for i in TRAIN:
        new=Counter()
        for (pairs,_),p in tables[i].items():
            for n,q in t.items():new[n+pairs]+=p*q
        t=new
    visible=sum(p*Q(3**n-3*2**n+3,3**n)**2 for n,p in t.items() if n>=3)
    h={(0,0,0):Q(1)}
    for i in TEST:
        new=Counter()
        for (pairs,r),p in tables[i].items():
            for (n,k,e),q in h.items():new[min(n+pairs,12),min(k+(pairs>0),5),min(e+pairs+r,12)]+=p*q
        h=new
    assert sum(h.values())==sum(t.values())==1
    lower=sum(q for (n,k,e),q in h.items() if k>=5 and n>=12)
    upper=sum(q for (n,k,e),q in h.items() if k>=5 and e>=12)
    return dict(pre_visible=visible,pre_lower=lower,pre_upper=upper,pre_joint=visible*upper)

def main():
    start=time.monotonic()
    key=load(G/'key.json')
    obs=load(R/'plant.json')
    out={}
    for book in ('EN','FI','GR'):
        w,_=read(book)
        rows=[]
        for tag,rec in key['records'].items():
            if tag[:2]!=book:continue
            t=[law(w[r][l:h],width) for (r,l,h),width in zip(rec['roots'],WIDTH)]
            row=before(t)
            for profile in ('clean','omit'):
                p=Q(1)
                for role in [0,1]:
                    count=[len(plan['marks']) for plan in rec['plans']]
                    missing=[int(str(i) in rec['damage'] and rec['damage'][str(i)]%2==role) for i in range(9)]
                    common=sum(count[i]-missing[i] for i in TRAIN)
                    train_only=sum(missing[i] for i in TRAIN) if profile=='clean' else 0
                    held=sum(count[i]-missing[i] for i in TEST)
                    p*=coverage(common,train_only,held)
                o=obs[tag+'.reset.'+profile]['oracle']
                assert o==obs[tag+'.stagger.'+profile]['oracle']
                row[profile+'_visibility']=p
                row[profile+'_joint']=p*o['passed']
                row[profile+'_tail']=p*(o['rank']<=3)
            rows.append(row)
        s={}
        for name in rows[0]:
            values=[r[name] for r in rows]
            s[name]=[float(sum(values)),float(tail(values))]
        out[book]=dict(stats=s,rows=[{k:str(v) for k,v in row.items()} for row in rows])
        print(book,s,flush=True)
    (R/'bounds.json').write_text(json.dumps(out,separators=(',',':'))+'\n')
    print(time.monotonic()-start)
if __name__=='__main__':main()
