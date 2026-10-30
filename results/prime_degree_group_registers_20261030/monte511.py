"""Independent two-physical-register simulation of every frozen cell."""
from common511 import *
import math, random, struct
import numpy as np
def run():
    clock('stage2_monte_carlo_before');print(priority(),flush=True)
    keys=json.loads((D/'CELLS.json').read_text())['cells'];books=json.loads((D/'BOOKS.json').read_text());expected=json.loads((D/'EXACT_LAWS.json').read_text())['cells']
    bybook={b['book']:(np.fromfile(ROOT/b['encoded_pin']['path'],dtype=np.uint8).astype(int)-1,np.memmap(GEN/f"book{b['book']}_pairs.bin",dtype='<u4',mode='r',shape=(b['eligible_fork_pairs'],2))) for b in books}
    records=[];path_checks=0;n=2000
    for id in sorted(set(k['id'] for k in keys)):
        for law in ('natural','absorbed','uniform'):
            rng=random.Random(int.from_bytes(hashlib.sha256(json.dumps([511000001,id,law]).encode()).digest()[:8],'little'));hits=np.zeros((n,32),dtype=bool)
            for trial in range(n):
                lang='en' if rng.randrange(2)==0 else 'fi';b=rng.choice([b for b in books if b['language']==lang]);k=next(k for k in keys if k['id']==id and k['A']==b['A']);A=k['A'];alpha=k['alpha'];beta=k['beta'];read=k['read']
                if law=='uniform':
                    z=rng.randrange(b['eligible_fork_pairs']);K=0
                    for i,m in enumerate(b['histogram']):
                        z-=m
                        if z<0:K=i;break
                    pairs=[]
                    for t in range(33):
                        a=rng.randrange(A);bb=rng.randrange(A-1);bb+=bb>=a
                        pairs.append((a,bb if t<K else a))
                else:
                    text,indices=bybook[b['book']];a,bb=map(int,indices[rng.randrange(len(indices))]);K=1
                    while K<128 and text[a+K]!=text[bb+K]:K+=1
                    pairs=[(int(text[a+t]),int(text[bb+t]) if law=='natural' or t<K else int(text[a+t])) for t in range(33)]
                # Initial state sampled uniformly from the ambient affine group.
                m=k['generated_order']//83;u=pow(alpha,rng.randrange(m),83);v=rng.randrange(83)
                ga=[u,v];gb=[u,v];delta=[1,0]
                assert (ga[0]*read[pairs[0][0]]+ga[1])%83!=(gb[0]*read[pairs[0][1]]+gb[1])%83
                for t,(a,bb) in enumerate(pairs):
                    ya=(ga[0]*read[a]+ga[1])%83;yb=(gb[0]*read[bb]+gb[1])%83
                    predicted=(read[a]-delta[0]*read[bb]-delta[1])%83==0
                    assert predicted==(ya==yb),(id,law,trial,t)
                    if t:hits[trial,t-1]=ya==yb
                    # Direct state multiplication, independent of the corpus prefix code.
                    ga=[ga[0]*alpha%83,(ga[1]+ga[0]*beta[a])%83]
                    gb=[gb[0]*alpha%83,(gb[1]+gb[0]*beta[bb])%83]
                    iu=pow(alpha,-1,83)
                    delta=[delta[0],iu*(delta[0]*beta[bb]+delta[1]-beta[a])%83]
                    path_checks+=1
            e=next(e for e in expected if e['id']==id)[law];p=np.array([q['value'] for q in e['curve']]);observed=hits.mean(axis=0);tol=6*np.sqrt(p*(1-p)/n)+1/n
            assert np.all(abs(observed-p)<=tol),(id,law,observed,p)
            totals=hits.sum(axis=1);mean=totals.mean();se=totals.std(ddof=1)/math.sqrt(n);want=e['S2']['value']/36
            assert abs(mean-want)<=6*se+1/n,(id,law,mean,want,se)
            records.append(dict(id=id,law=law,forks=n,observed_curve=observed.tolist(),exact_curve=p.tolist(),max_abs_error=float(abs(observed-p).max()),max_standardized_error=float((abs(observed-p)/(np.sqrt(p*(1-p)/n)+1/n)).max()),observed_S2_per1152=36*mean,exact_S2_per1152=36*want,S2_monte_carlo_se=36*se,status='PASS'))
    save('MONTE_CARLO.json',dict(status='PASS',forks_per_cell_per_source=n,total_forks=len(records)*n,physical_relative_tick_checks=path_checks,records=records,acceptance='all32 lags within6 binomial SE+1/n and total within6 whole-fork SE+1/n; all physical-versus-relative ticks exactly equal'))
    clock('stage2_monte_carlo_checkpoint')
if __name__=='__main__':run()
