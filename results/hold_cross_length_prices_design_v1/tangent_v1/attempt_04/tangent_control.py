from __future__ import annotations
import hashlib, importlib.util, itertools, json, random, time
from fractions import Fraction as Q
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
GROUP_PATH = ROOT / 'scripts/hold_length_group_bound.py'
OLD_PATH = ROOT / 'scripts/hold_occupant_bound.py'
GROUP_SHA = '3e8fc4e0eb6ada9699f8dfbea0670f39257cde3a948acb77fc4f47f903684b29'
OLD_SHA = 'beb119a63e88dc66e9840f1e0de443a3a3295cb0997bb04b92c8a3c7dda817d0'
SEED = 2026100604

def load(path, name, expected):
    data = path.read_bytes()
    if hashlib.sha256(data).hexdigest() != expected:
        raise ValueError(f'dependency hash mismatch: {path}')
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
    return mod

def ceil_q(x): return -((-x.numerator) // x.denominator)

def alpha_beta(x0, M):
    if x0 + 2*M == 0:
        return Q(1), Q(0)
    D = x0 + 2*M
    return x0*(x0+4*M)/(D*D), -2*M*x0*x0/(D*D)

def priced_bound(times, k, prices, gm):
    individual, groups, meta = gm.tables(times, k)
    heavy, light = meta['designated'], meta['rest']; labels = heavy + light
    n, width = len(labels), 1 << len(heavy)
    price = {y: prices[i] for i,y in enumerate(light)}
    # Rebuild exact residue sizes and pair-translation maxima independently of
    # the priced DP, from the frozen synthetic time sets.
    perL = {}
    for L in range(1,n+1):
        residues = [{t % L for t in times[x]} for x in labels]
        sizes = [len(a) for a in residues]
        ov = [[0]*n for _ in range(n)]
        for i in range(n):
            for j in range(i+1,n):
                if L > 1:
                    ov[i][j] = ov[j][i] = max(len(residues[i] & {(v+d)%L for v in residues[j]}) for d in range(1,L))
        perL[L] = (sizes,ov)
    # The Lagrangian outer DP uses exact rational transition lower bounds.
    inf = None
    dp = {(0,0): Q(0)}
    for L in range(1,n+1):
        nxt = dict(dp)
        sizes,ov = perL[L]
        pair_light = sorted((ov[i][j] for i in range(len(heavy),n) for j in range(i+1,n)), reverse=True)
        for (covered,used), val in list(dp.items()):
            available = (width-1)^used
            sub = available
            while True:
                Hidx = [i for i in range(len(heavy)) if sub>>i&1]
                hlabels = [heavy[i] for i in Hidx]
                IH = sum(sizes[i] for i in Hidx)
                hh = sum(ov[i][j] for a,i in enumerate(Hidx) for j in Hidx[a+1:])
                cross = [sum(ov[i][len(heavy)+j] for i in Hidx) for j in range(len(light))]
                m0 = len(light)
                for r in range(1,(n-covered)//L+1):
                    m = r*L-len(Hidx)
                    if m<0 or m>m0: continue
                    oldfloor = groups[L][r][sub]
                    if oldfloor is None: continue
                    cross_top = sum(sorted(cross, reverse=True)[:m])
                    K = (m//L)*(L*(L-1)//2) + (m%L)*(m%L-1)//2
                    M = hh + cross_top + sum(pair_light[:K])
                    chosen_sizes = sorted(sizes[len(heavy):])
                    xmin = Q(IH + sum(chosen_sizes[:m]))
                    xmax = Q(IH + sum(chosen_sizes[len(chosen_sizes)-m:]) if m else IH)
                    tangent_values = []
                    for x0 in sorted(set((xmin,xmax))):
                        a,b = alpha_beta(x0,M)
                        coeff = sorted((a*sizes[len(heavy)+j]-price[light[j]] for j in range(m0)))[:m]
                        tangent_values.append(a*IH+b+sum(coeff,Q(0)))
                    adjusted_old = Q(oldfloor)-sum(sorted(prices, reverse=True)[:m],Q(0))
                    add = max([adjusted_old]+tangent_values)
                    key=(covered+r*L,used|sub)
                    cand=val+add
                    if key not in nxt or cand<nxt[key]: nxt[key]=cand
                if sub==0: break
                sub=(sub-1)&available
        dp=nxt
    target=dp[(n,width-1)]+sum(prices,Q(0))
    return ceil_q(target), target, (individual,groups,meta)

def run():
    gm=load(GROUP_PATH,'group_bound',GROUP_SHA)
    old=load(OLD_PATH,'occupant',OLD_SHA)
    rng=random.Random(SEED); cases=[]; all_sampled=[]; grid=(-Q(1,2),Q(0),Q(1,2))
    begun=time.monotonic()
    eligible=[]
    for index in range(100):
        n=4+rng.randrange(3)
        times={x:set(rng.sample(range(12),rng.randrange(4))) for x in range(n)}
        base=gm.evaluate(times,2)['grouped_bound']; exact=old.exact_oracle(times)
        row={'index':index,'n':n,'times':{str(x):sorted(v) for x,v in times.items()},'base':base,'exact':exact,'gap':exact-base}
        all_sampled.append(row)
        if base<exact:
            eligible.append(row)
            if len(eligible)==6: break
    for row in eligible:
        n=row['n']; times={int(x):set(v) for x,v in row['times'].items()}
        base,exact=row['base'],row['exact']; best=base; bestprice=None; tried=0
        for ps in itertools.product(grid,repeat=n-2):
            val,raw,_=priced_bound(times,2,ps,gm); tried+=1
            combined=max(base,val)
            if combined>exact:
                raise AssertionError({'index':row['index'],'n':n,'prices':list(map(str,ps)),'base':base,'val':val,'exact':exact,'raw':str(raw)})
            if combined>best: best,bestprice=combined,ps
        cases.append({'index':row['index'],'n':n,'base':base,'exact':exact,'best_tangent':best,'best_prices':[str(x) for x in bestprice] if bestprice else None,'price_vectors':tried})
    elapsed=time.monotonic()-begun
    if elapsed>60: raise TimeoutError(f'control exceeded 60s: {elapsed}')
    return {'status':'PASS_SYNTHETIC','seed':SEED,'price_grid':['-1/2','0','1/2'],'sampled_count':len(all_sampled),'sampled':all_sampled,'eligible_count':len(eligible),'cases':cases,'strict_increase_cases':sum(c['best_tangent']>c['base'] for c in cases),'elapsed_seconds':elapsed}

if __name__=='__main__':
    Path(__file__).with_name('result.json').write_text(json.dumps(run(),indent=2)+'\n',encoding='utf-8')
