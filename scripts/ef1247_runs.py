"""Faithful fresh-run sensitivity at the two published incoming-tie releases."""
from ef1247_closure import *

def released_runs(windows):
    out=[]
    for w in windows:
        if w['id'] in (10,11):continue
        cuts=[k for k in range(w['n']) if (w['j'],w['t']+k) in {(7,97),(8,95)}]
        bounds=[-1]+cuts+[w['n']]
        for r,(a,b) in enumerate(zip(bounds,bounds[1:])):
            a+=1
            if b>a:out.append(dict(id=10000+10*w['id']+r,original_id=w['id'],i=w['i'],s=w['s']+a,j=w['j'],t=w['t']+a,n=b-a))
    return out
def run():
    checkpoint('continuation_released_runs_before')
    result={}
    for sel,windows in geometry().items():
        runs=released_runs(windows);ct=eye();obs=measure(ct,runs,'shortcore');maps,_=extract(ct,runs,'shortcore')
        vals=[]
        for noise in (0,2):
            rows=[]
            for i in range(50):
                rng=random.Random(SEED_SHIFT+1247400000+100000*(sel=='D1242')+10000*noise+i)
                text,_=source(windows,rng,noise,sel);deck,actions=key('C0',rng);packet,_=encode(text,deck,actions)
                z=measure(packet,runs,'shortcore');mm,_=extract(packet,runs,'shortcore');cl=closure(mm)
                if noise==0:assert cl['necessary_closure_survives']
                rows.append(dict(metrics=z['metrics'],closure=cl['row_collisions']))
            vals.append(dict(noise=noise,C0_n=50,largest_component_central95=np.quantile([r['metrics']['largest_component'] for r in rows],[.025,.975],method='inverted_cdf').tolist(),
                  closure_collisions_central95=np.quantile([r['closure'] for r in rows],[.025,.975],method='inverted_cdf').tolist(),packets_with_closure_collision=sum(r['closure']>0 for r in rows)))
        result[sel]=dict(runs=runs,metrics=obs['metrics'],maps=obs['maps'],closure=closure(maps),matched_C0=vals)
    dump('RELEASED_RUNS',dict(scope='Drop whole original clauses10/11; remove incoming ties at (7,97),(8,95); split every surviving window into maximal contiguous runs, then trim four cells per end and require length16. Each run has its own map. Original release1231-policy receipts are only point-removal sensitivities with a single surviving map per window; they do not implement a changed-letter model.',
      controls='Replay first50 unchanged main C0 keys per selection/noise through the new run extraction; not additional independent keys or a new power-pilot pass.',results=result))
    checkpoint('continuation_released_runs_complete')
if __name__=='__main__':run()
