"""Exact Euler probabilities and conditional power of the two-tail + breadth rule."""
import bisect
from screen import *

K = (1,2,4,8,16,32,64)
UNIT = 1<<64


def load(name):
    return json.loads((OUT/(name+'.json')).read_text())


def banks():
    w = eyes()
    obs = load('eyes')
    g = rng('eyes-Euler',0)
    h = rng('eyes-N1',0)
    samplers = [EulerSampler(b[24:]) for b in w]
    es,ns = [],[]
    for _ in range(999):
        es.append([score(s.draw(g)) for s in samplers])
        ns.append([score(shuffle(b,h)) for b in w])
    med = [sorted(a)[499][0] for a in zip(*es)]
    assert med==[p['median'] for p in obs['panels'].values()]
    for key,bank in [('Euler',es),('N1',ns)]:
        assert summarize(obs['terms'],bank)==obs[key]
    # The 25th and 50th null scores must be strictly higher than the candidate.
    den = sum(n for s,n in obs['terms'])
    cut = [[math.ceil(sorted(map(pool,b))[i]*den)-1 for i in [24,49]] for b in [es,ns]]
    (a,b),(c,d) = cut
    top = max(min(a,d),min(b,c))
    for total in (top,top+1):
        ranks = sorted(1+sum(pool(r)<=Fraction(total,den) for r in bank) for bank in (es,ns))
        assert (ranks[0]<=25 and ranks[1]<=50)==(total==top)
    return dict(medians=med,den=den,cut=cut,top=top)


def pack(a,width):
    return int.from_bytes(b''.join(v.to_bytes(width,'little') for v in a),'little')


def unpack(value,width):
    data = value.to_bytes(((value.bit_length()+8*width-1)//(8*width))*width,'little')
    return [int.from_bytes(data[i:i+width],'little') for i in range(0,len(data),width)]


def conditional(hists,scores):
    den = math.prod(map(lambda h:sum(h.values()),hists))
    width = (den.bit_length()+7)//8
    polys = [pack([h.get(j,0) for j in range(max(h)+1)],width) for h in hists]
    ans = {}
    for skip in range(-1,len(hists)):
        values = unpack(math.prod(p for j,p in enumerate(polys) if j!=skip),width)
        n = den if skip<0 else den//sum(hists[skip].values())
        target = sum(s for j,s in enumerate(scores) if j!=skip)
        assert sum(values)==n
        assert sum(i*v for i,v in enumerate(values))==sum(
            sum(v*k for k,v in h.items())*(n//sum(h.values())) for j,h in enumerate(hists) if j!=skip)
        low = sum(values[:target+1])
        ans['all' if skip<0 else BODY_NAMES[skip]] = dict(total=target,count=n,lower=low,p=low/n,
                upper=(n-low+values[target])/n,mean=sum(i*v for i,v in enumerate(values))/n,
                median=bisect.bisect_left(list(itertools.accumulate(values)),(n+1)//2))
    return ans


def law(h,k):
    n = sum(h.values())
    denom = n**k
    a = []
    before = denom
    for j in range(max(h)+1):
        n -= h.get(j,0)
        after = n**k
        a.append((before-after)*UNIT//denom)
        before = after
    assert 0<=UNIT-sum(a)<len(a)
    return a


def split(a,med):
    # Return distributions for the total, and total by number of misses 0,1.
    return (a,a[:med],[0]*med+a[med:])


def combine(states,arms,top):
    # Truncate costs above cutoff. Miss counts >2 cannot pass breadth.
    # Coefficients count fixed-point probability units, added over subsets.
    # Input subset count <= 126, so 144 bits prevent convolution carries.
    width = 18
    dest = defaultdict(lambda:[0]*4)
    for shift,(allp,win,lose) in arms.items():
        w,l = pack(win,width),pack(lose,width)
        for m,(full,z,o,t) in states.items():
            f = dest[m+shift]
            p,q,r,s = [pack(arr,width) for arr in (full,z,o,t)]
            f[0]+=p*(w+l)
            f[1]+=q*w
            f[2]+=q*l+r*w
            f[3]+=r*l+s*w
    return {i:[[v//UNIT for v in unpack(a,width)[:top+1]] for a in row] for i,row in dest.items()}


def model(hists,ref,k):
    med,top = ref['medians'],ref['top']
    # Drop panel minimum offsets before convolution.
    mins = list(map(min,hists))
    threshold = top-sum(mins)
    actual = sum(p['total'] for p in load('eyes')['panels'].values())-sum(mins)
    states = {0:([UNIT],[UNIT],[],[])}
    breadth = {0:[1.]}
    for j,h in enumerate(hists):
        choices = [(0,k)] if k else [(0,1),(1,64)]
        arms = {shift:split(law(h,d)[mins[j]:],med[j]-mins[j]) for shift,d in choices}
        states = combine(states,arms,max(threshold,actual))
        br = defaultdict(lambda:[0.]*(j+2))
        for shift,d in choices:
            pr = (sum(v for t,v in h.items() if t>=med[j])/sum(h.values()))**d
            for m,row in breadth.items():
                for misses,value in enumerate(row):
                    br[m+shift][misses]+=value*(1-pr)
                    br[m+shift][misses+1]+=value*pr
        breadth = br
    result = {}
    for m,(f,z,o,t) in states.items():
        subsets = math.comb(9,m)
        scale = UNIT*subsets
        values = dict(tails=sum(f[:threshold+1])/scale,breadth=sum(breadth[m][:3])/subsets,
                both=sum(sum(a[:threshold+1]) for a in (z,o,t))/scale,
                deep=1-sum(f[:actual])/scale)
        assert values['both']<=min(values['tails'],values['breadth'])+1e-12
        result[m]=values
    return result


def simulate(hists,ref):
    # Sample minima via independent inverse CDF (no fixed-point polynomial).
    cdfs = [list(itertools.accumulate([h.get(j,0) for j in range(max(h)+1)])) for h in hists]
    actual = sum(p['total'] for p in load('eyes')['panels'].values())
    n = 100000
    out = {}
    for arm,values in [('dose',K),('subset',range(10))]:
        for k in values:
            g = rng(arm,k)
            counts = Counter()
            for _ in range(n):
                strong = set(g.sample(range(9),k)) if arm=='subset' else None
                wins = total = 0
                for j,cdf in enumerate(cdfs):
                    d = k if strong is None else (64 if j in strong else 1)
                    u = 1-g.random()**(1/d)
                    v = bisect.bisect_right(cdf,u*cdf[-1])
                    wins+=v<ref['medians'][j]
                    total+=v
                counts['breadth']+=wins>=7
                counts['tails']+=total<=ref['top']
                counts['both']+=wins>=7 and total<=ref['top']
                counts['deep']+=total>=actual
            out[arm+str(k)]={key:v/n for key,v in counts.items()}
    return out


def main():
    start = time.monotonic()
    if sys.argv[1]=='banks':
        ref = banks()
        print(ref)
        (OUT/'banks.json').write_text(json.dumps(dict(**ref,seconds=time.monotonic()-start))+'\n')
        return
    ref = load('banks')
    rows = {**load('small')['rows'],**load('large')['rows']}
    hists = [{int(s):v for s,v in rows[n]['hist'].items()} for n in BODY_NAMES]
    scores = [rows[n]['total'] for n in BODY_NAMES]
    assert sum(scores)==sum(x[0] for x in load('eyes')['terms'])
    panels = {}
    for name,h,s in zip(BODY_NAMES,hists,scores):
        n = sum(h.values())
        panels[name]=dict(mean=sum(j*v for j,v in h.items())/n,p=sum(v for j,v in h.items() if j<=s)/n,
            median=next(j for j in sorted(h) if 2*sum(v for i,v in h.items() if i<=j)>=n))
    adj = 0
    for j,name in enumerate(sorted(panels,key=lambda name:panels[name]['p'])):
        adj = min(1,max(adj,panels[name]['p']*(9-j)))
        panels[name]['holm']=adj
    pooled = conditional(hists,scores)
    print(panels,pooled,flush=True)
    power = {}
    for k in K:
        power['dose'+str(k)] = model(hists,ref,k)[0]
        print(k,power['dose'+str(k)],flush=True)
    for m,v in model(hists,ref,0).items():
        power['subset'+str(m)]=v
    assert abs(power['dose1']['deep']-pooled['all']['upper'])<1e-12
    for k,m in [(1,0),(64,9)]:
        assert power['dose'+str(k)]==power['subset'+str(m)]
    sim = simulate(hists,ref)
    for case,vals in power.items():
        for key,p in vals.items():
            assert abs(sim[case][key]-p)<=6*math.sqrt(p*(1-p)/100000)+.0001
    result = dict(panels=panels,pooled=pooled,power=power,simulation=sim,seconds=time.monotonic()-start)
    (OUT/'power.json').write_text(json.dumps(result,indent=2)+'\n')

if __name__=='__main__':
    main()
