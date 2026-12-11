"""Audit key namespaces; keep earlier cohorts intact."""
import json
from collections import Counter
import source as s
from run import write
import replicate, band

def load(stem):
    return json.loads((s.OUT/(stem+'.json')).read_text())

def main():
    accepted=set()
    rejected=set()
    result={}
    for cohort in ('plant','replicate','band'):
        if cohort=='band':
            rows=[dict(zip(band.fields,row)) for index in (0,1) for row in load('band'+str(index))['rows']]
        else:
            rows=load(cohort)
        used=set()
        skipped=set()
        keep=[]
        hits=[]
        rejects=[]
        for r in rows:
            m=r['master']
            k=m+r['attempt']*100000
            assert k not in used
            used.add(k)
            skipped.update(range(m,k,100000))
            if k in accepted: hits.append(m)
            else: keep.append(r)
            if k in rejected: rejects.append(m)
        accepted.update(used)
        rejected.update(skipped)
        result[cohort]=dict(n=len(rows),earlier_accepted=hits,earlier_rejected=rejects,
                            retries=len(skipped),retained=len(keep))
        if cohort=='replicate':
            for r in keep:
                for name in ('incidence','contiguous'):
                    if r.get(name): r[name]={int(k):v for k,v in r[name].items()}
            stats=replicate.stats(keep)
            result[cohort]['metrics']={k:stats[k] for k in ('incidence','contiguous','all')}
        elif cohort=='band':
            subset=[]
            for r in keep:
                if r['windows']<0: continue
                drop=r['margin_pairs']-r['final_pairs']
                if 18<=drop<=28:
                    subset.append(dict(r,drop=drop,bad=r['margin_false']-r['final_false'],
                        diff=r['margin_false']/r['margin_pairs']-r['final_false']/r['final_pairs']))
            result[cohort]['metrics']=band.counts(subset)
    print(result)
    write('sensitivity.json',result)

if __name__=='__main__': main()
