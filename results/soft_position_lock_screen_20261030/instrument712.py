import collections, json, math, random, statistics, time
from pathlib import Path
from scipy.stats import beta
L=[98,102,117,101,136,123,118,119,113]
def dense(bs,p):
    tab=[[0]*p for _ in range(83)]
    for b in bs:
        for i,x in enumerate(b):tab[x][i%p]+=1
    return tab
def sparse(bs,p):
    c=collections.Counter((x,i%p) for b in bs for i,x in enumerate(b))
    return [[c.get((a,j),0) for j in range(p)] for a in range(83)]
def score(tab):
    rows=[sum(r) for r in tab]; cols=[sum(r[j] for r in tab) for j in range(len(tab[0]))]; n=sum(rows)
    d=(sum(x>0 for x in rows)-1)*(sum(x>0 for x in cols)-1)
    if not n or d<=0:return (0,None,0)
    x=sum((n*tab[a][j]-r*c)**2/(n*r*c) for a,r in enumerate(rows) if r for j,c in enumerate(cols) if c)
    return x,(x-d)/math.sqrt(2*d),d
def calc(bs,route=dense):
    vals=[score(route(bs,p)) for p in range(2,13)]; zs=[x[1] for x in vals if x[1] is not None]
    return max(zs) if zs else None
def rank(v,ref):
    r=[x for x in ref if x is not None]
    return None if v is None or not r else (1+sum(x>=v for x in r))/(1+len(r))
def fixture(seed):
    rng=random.Random(seed);bs=[];en=[];swaps=0
    for n in L:
        b=[i%83 for i in range(n)];rng.shuffle(b);e=b.copy();ev=[i for i in range(0,n,2) if e[i]>=41];od=[i for i in range(1,n,2) if e[i]<41]
        for i,j in list(zip(ev,od))[:20]:e[i],e[j]=e[j],e[i];swaps+=1
        assert collections.Counter(b)==collections.Counter(e)
        assert sum((x<41)==(i%2==0) for i,x in enumerate(e))-sum((x<41)==(i%2==0) for i,x in enumerate(b))==2*min(20,len(ev),len(od))
        bs.append(b);en.append(e)
    return bs,en,swaps

def run():
    t=time.monotonic();assert score([[2,0],[0,2]])==(4.0,3/math.sqrt(2),1);assert score([[1,1],[1,1]])==(0.0,-1/math.sqrt(2),1);assert score([[1,1],[0,0]])[1] is None
    b,e,_=fixture(71242)
    for p in range(2,13):
        a=dense(b,p); assert a==sparse(b,p)
        assert score(a)==score(dense(b[::-1],p))
        assert abs(score(a)[0]-score(dense([[82-x for x in body] for body in b],p))[0])<1e-9
        assert abs(score(a)[0]-score([r[1:]+r[:1] for r in a])[0])<1e-9
    cal=[calc(fixture(712100000+i)[0]) for i in range(256)]
    pairs=[fixture(712200000+i) for i in range(128)]
    un=[calc(a) for a,b,s in pairs]; planted=[calc(b) for a,b,s in pairs]
    k=sum(rank(z,cal)<=.05 for z in planted); false=sum(rank(z,cal)<=.05 for z in un)
    lo=beta.ppf(.025,k,129-k) if k else 0;hi=beta.ppf(.975,k+1,128-k) if k<128 else 1
    out={'status':'PASS' if k>=103 else 'UNPOWERED_INSTRUMENT','calibration_n':len(cal),'heldout_pairs':128,'detections':k,'empirical_detection_rate':k/128,'clopper_pearson_95':[float(lo),float(hi)],'unassociated_detections':false,'swaps_min_max':[min(s for _,_,s in pairs),max(s for _,_,s in pairs)],'matching_parity_improvement_per_group':[2*min(s for _,_,s in pairs),2*max(s for _,_,s in pairs)],'seconds':time.monotonic()-t,'note':'Instrument fixtures only; not legal ciphers or model nulls.'}
    Path(__file__).with_name('INSTRUMENT.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out))
if __name__=='__main__':run()
