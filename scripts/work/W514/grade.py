"""Grade frozen predicted and supplied comparisons by direct packet counts."""
from design import *
from transfer import intervals

def grade(split):
    start=perf_counter()
    fixed=t.load(OUT/'freeze.json')
    major=np.array(fixed['majority'],bool)
    s,rows=load(split)
    d=np.array(list(map(len,rows)))
    records=[]
    oracle=[]
    for src,r in zip(s,rows):
        ends=[[g[0],g[-1]] for g in intervals(src)[:9]]
        x,y=np.array(ends).T
        hits=int((r[:,x]!=r[:,y]).any(1).sum())
        oracle.append(hits)
        records.append(dict(D=len(r),oracle=hits,ends=ends))
    report=dict(D=int(d.sum()),oracle=sum(oracle),oracle90=int((10*np.array(oracle)>=9*d).sum()),arms={})
    for key,menu in fixed['designs'].items():
        m=np.array(menu)
        right=((s[:,a]==s[:,b])==major)[:,m]
        good=right.all(2)
        kills=np.zeros(good.shape,int)
        for i,(src,r) in enumerate(zip(s,rows)):
            # Use only the pairs sampled, caching identical nine-pair decisions.
            uniq,rev=np.unique(m.ravel(),return_inverse=True)
            x,y=a[uniq],b[uniq]
            discrepancy=(r.T[x]==r.T[y])!=(src[x]==src[y])[:,None]
            packed=np.packbits(discrepancy,axis=1)
            mask=packed[rev].reshape(len(menu),9,-1)
            kills[i]=np.bitwise_count(np.bitwise_or.reduce(mask,axis=1)).sum(axis=1)
            main=discrepancy[rev[:9]]
            prefix=np.logical_or.accumulate(main).sum(1)
            wrong=np.flatnonzero(~right[i,0]).tolist()
            records[i][key]=dict(prefix=prefix.tolist(),wrong=wrong)
            assert prefix[-1]==kills[i,0]
        scores=dict(truths=good.sum(0),predicted=(good*kills).sum(0),truthful=kills.sum(0))
        result={k:int(v[0]) for k,v in scores.items()}
        result.update(missed_D=int(d[~good[:,0]].sum()),
                      errors=(~right[:,0]).sum(0).tolist(),
                      first=[sum(x[key]['wrong'][:1]==[k] for x in records) for k in range(9)],
                      histogram=np.bincount((~right[:,0]).sum(1),minlength=10).tolist(),
                      lost_by_first=[sum(x['D'] for x in records if x[key]['wrong'][:1]==[k]) for k in range(9)],
                      gain_lost=[sum(x[key]['prefix'][-1] for x in records if x[key]['wrong'][:1]==[k]) for k in range(9)])
        for label,sl in [('nodes',slice(1,200)),('physical',slice(200,399))]:
            result[label]={name:dict(p=(1+int((v[sl]>=v[0]).sum()))/200,
                   min=int(v[sl].min()),median=int(np.median(v[sl])),max=int(v[sl].max())) for name,v in scores.items()}
        report['arms'][key]=result
        t.save(OUT/f'{split}_{key}.json',{k:v.tolist() for k,v in scores.items()})
    if split=='test':
        stats=summary(*matrix(split),major)
        report['bound']=stats
    report.update(seconds=perf_counter()-start,freeze=t.digest(OUT/'freeze.json'))
    t.save(OUT/f'{split}_report.json',report)
    t.save(OUT/f'{split}_packet.json',records)
    print(report)

if __name__=='__main__':grade(sys.argv[1])
