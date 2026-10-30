"""490 position moments for the write-behind deck; explicit queue simulation companion."""
from common548 import *
from design548 import prototype,IDS
import numpy as np,subprocess,math
def operators(k,pi):
    U=np.asarray(k['actions']);r=np.asarray(k['read']);N=k['N'];M=np.zeros((N,N));ix=np.arange(N);equal=float(pi@pi)
    for p,u in zip(pi,U):M[ix,u]+=p
    def common(H,squared=False):
        out=np.zeros_like(H)
        for p,u in zip(pi,U):out+=(p*p if squared else p)*H[np.ix_(u,u)]
        return out
    def different(H):return (M@H@M.T-common(H,True))/(1-equal)
    def reward(H,diff=False):
        B=H[np.ix_(r,r)]
        return float((pi@B@pi-np.dot(pi*pi,np.diag(B)))/(1-equal)) if diff else float(pi@np.diag(B))
    return common,different,reward
def curve(k,counts,hist,T=64):
    pi=np.asarray(counts,float)/sum(counts);ph=np.asarray(hist,float)/sum(hist);cdf=np.cumsum(ph)
    C,B,R=operators(k,pi);nmax=T-k['d'];Dmat=np.eye(k['N']);shared=np.zeros_like(Dmat);states=[(Dmat.copy(),shared.copy())]
    for n in range(1,max(0,nmax)+1):
        Dmat=B(Dmat);shared=C(shared)+ph[n]*Dmat;states.append((Dmat.copy(),shared.copy()))
    values=[]
    for t in range(1,T+1):
        n=max(0,t-k['d']);v,s=states[n]
        values.append(R(s)+(cdf[t]-cdf[n])*R(v)+(1-cdf[t])*R(v,True))
    return values
def summary(v):
    e=sum(v[:4])/4;l=sum(v[4:8])/4;s=36*sum(v[:32]);return dict(occupancy_1_4=e,occupancy_5_8=l,S2=s,E8_ratio_of_expectations=sum(v[:8])/sum(v[:32]) if s else None,rise_ratio=l/e if e else None,rank_distance=abs(s-66)/50+max(0,e-6/144)/(6/144)+max(0,8/144-l)/(8/144))
def pooled(rows):
    lang={l:np.mean([r['lag'] for r in rows if r['language']==l],axis=0) for l in ('en','fi')}
    return ((lang['en']+lang['fi'])/2).tolist()
def main():
    clock('stage1_predictions_before');laws=json.loads((D/'SOURCE_LAWS.json').read_text())['books'];nat=json.loads((ROOT/'results/rising_hazard_theory_20261030/NATURAL_K.json').read_text())
    for b in laws:
        n=next(x for x in nat['books'] if x['book']==b['book']);assert b['histogram']==n['histogram'] and sum(b['counts'])==n['normalized_length'];assert pin(ROOT/n['path'])['sha256']==n['sha256']
    out=[]
    for d in (1,2,3,4,6):
        name='WB'+str(d);bs=[]
        for b in laws:bs.append(dict(book=b['book'],language=b['language'],lag=curve(prototype(name,b['A']),b['counts'],b['histogram'])))
        v=pooled(bs);out.append(dict(id=name,lag=v,books=bs,method='Exact N^2 finite-sum recurrence evaluated in Float64; absorbed independent-order0/NATURAL_K surrogate.',**summary(v)));clock('stage1_predict_'+name)
    save('WB_PREDICTIONS.json',out)
    jobs=[dict(key=prototype(name,b['A']),book=b['book'],language=b['language'],counts=b['counts'],hist=b['histogram'],draws=8192,seed=548001000+100*i+j) for i,name in enumerate(('PIPE2','PIPE4','PIPE6')) for j,b in enumerate(laws)]
    save('generated/prediction_jobs.json',jobs)
    with (G/'prediction_jobs.json.flat').open('w') as f:
        f.write(str(len(jobs))+'\n')
        for q in jobs:
            k=q['key'];f.write(f"{k['id']} {k['A']} {k['d']} {q['book']} {q['language']} {q['draws']} {q['seed']} {len(q['hist'])}\n")
            f.write(' '.join(map(str,q['counts']))+'\n'+' '.join(map(str,q['hist']))+'\n')
    subprocess.run(['clang++','-O3','-std=c++17',str(D/'forecast548.cpp'),'-o',str(G/'forecast548')],check=True,env=env())
    subprocess.run([str(G/'forecast548'),str(G/'prediction_jobs.json'),str(G/'pipe_predictions.json')],check=True,env=env(),timeout=clock('stage1_queue_forecasts_before'))
    pipe=json.loads((G/'pipe_predictions.json').read_text())
    for name in ('PIPE2','PIPE4','PIPE6'):
        bs=[r for r in pipe if r['id']==name];v=pooled(bs);out.append(dict(id=name,lag=v,books=bs,method='8192 independent full-queue physical forks per book, fixed seed; predictive Monte Carlo only. No whole-card or floor forecast.',**summary(v)))
    chosen=[x for x in out if x['id'] in IDS];chosen.sort(key=lambda x:(x['rank_distance'],IDS.index(x['id'])))
    save('PREDICTIONS.json',dict(rows=out,ranked_kept=[r['id'] for r in chosen],arithmetic='WB finite N^2 moment sums in Float64; PIPE Monte Carlo with explicit queued state; no K-marginal-only formula substituted for queue correlations.',scope='Independent unequal order0 letters until natural K, then permanently common iid letters; isolated fork, not TB3 prose or first hazard. S2=36*sum64-curve[:32]. K>=128 affects no requested lag.'))
    design=json.loads((D/'DESIGN.json').read_text());design['arms']=[r['id'] for r in chosen];save('DESIGN.json',design)
    seal('STAGE1_FREEZE.json');clock('stage1_predictions_checkpoint');print(json.dumps([dict(id=r['id'],**summary(r['lag'])) for r in out],indent=2))
if __name__=='__main__':main()
