"""Cross-check weighted rejection and final receipts with the exact panel counts."""
from collections import Counter
import json,math
from pathlib import Path
out=Path('results/work/W524')
def get(name):
    return json.load(open(out/(name+'.json')))
def audit(settings):
    trials=get('tilt')
    n=trials['N']
    panels=get('joint')
    counts=get('counts')['counts']
    summary={}
    for key in settings:
        a,b=map(int,key.split('-'))
        row=trials[key]
        zscores=[]
        held=[1.]
        for i,(name,rec) in enumerate(counts.items()):
            (_,first),(_,later)=rec['kept']
            c=Counter(first)+Counter(later)
            raw=math.factorial(sum(c.values()))//math.prod(math.factorial(k) for k in c.values())
            weights=Counter()
            for u,v,freq in panels[name]['counts']:
                weights[u]+=freq*a**u*b**(c['60']-v)
            p=sum(weights.values())/(raw*a**c['66']*b**c['60'])
            zscores.append((p*row['tries'][i]-n)/math.sqrt(n*(1-p)))
            if i>=5:
                q=weights[1]/sum(weights.values())
                held=[x*(1-q)+y*q for x,y in zip(held+[0],[0]+held)]
        error=max(abs(row['hist'].get(str(j),0)/n-pr) for j,pr in enumerate(held))
        z=max(map(abs,zscores))
        assert z<6 and error<math.sqrt(math.log(50000)/(2*n))
        # With enough 66, the reference requires reciprocal depletion at
        # least 9*47/179, attained by 0 first hits out of four held.
        rate=sum(k for m,k in row['law'].items() if float(m)>=9*47/179-1e-12)/n
        assert rate==row['rates'][0]
        assert sum(row['law'].values())==row['flags'] and sum(row['hist'].values())==n
        summary[key]=dict(max_abs_z=z,max_held_error=error,selection=row['selected']/n,
                          reference=rate,exact=panels[key])
        print(key,summary[key])
    return summary

if __name__=='__main__':
    data=audit(['1-1','3-1','1-3','3-3','9-9'])
    for arm in ['negative','head','both','back']:
        cases=get(arm)
        assert len(cases)==24 and not get('replay')[arm]['changed']
        assert all(c['detect']==(c['p']<=.05 and c['directions_and_size']) for c in cases)
    assert get('eyes')[0]['tail']==get('replay')['primary_tail']
    (out/'verify.json').write_text(json.dumps(data))
