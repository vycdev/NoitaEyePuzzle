#!/usr/bin/env python3
"""Post-seal audit, from cached bodies and pinned public witnesses only."""
import datetime,hashlib,itertools,json,math
from fractions import Fraction as F
from pathlib import Path
import recount as r
import runner459 as u
P=Path(__file__).resolve().parent;G=P/'generated';old=Path('results/eye_leave_one_message_out_20261029')
assert (P/'SEAL.json').exists()
records=json.loads((G/'projection.json').read_bytes());b=u.identity(records)
assert r.digest((G/'projection.json').read_bytes())==json.loads((P/'SEAL.json').read_bytes())['projection_sha256']
frozen={}
for name,sha in u.PINS.items():
    z=(old/name).read_bytes();assert r.digest(z)==sha;frozen[name]=json.loads(z)
prefix={str(i):max([next((k for k in range(min(len(b[i]),len(b[j]))) if b[i][k]!=b[j][k]),min(len(b[i]),len(b[j]))) for j in range(i)],default=0) for i in range(9)}
assert prefix==frozen['MASKS.json'][0]['prefix_cuts']
passages=u.witness(b,frozen['PASSAGES.json'],prefix)
out=G/'independent_empty_rebuild';assert not out.exists()
art=u.rebuild(out,records,passages);u.audit(out)
assert (out/'product.json').read_bytes()==(G/'target_sealed'/'product.json').read_bytes()
# Independent direct pairwise-centered scalar route and per-label histograms.
for z,row in enumerate(art['rows']):
    ids=[i for i in range(9) if i!=z-1] if z else list(range(9))
    for field in ['b','bc']:
        hist=[]
        for i in ids:
            excluded=set(range(r.CUT[i]))
            if field=='bc':
                for ii,jj,s,t,L in passages:
                    if i==ii:excluded.update(range(s,s+L))
                    if i==jj:excluded.update(range(t,t+L))
            assert field!='bc' or sorted(excluded)==row['mask'][str(i)]
            hist.append([sum(1 for k,v in enumerate(b[i]) if k not in excluded and v==a) for a in range(83)])
        total=[sum(h[a] for h in hist) for a in range(83)];n=sum(total)
        assert hist==row[field]['by_message'] and total==row[field]['hist'] and n==row[field]['N']
        assert F(83*sum(c*c for c in total),n)-n==F(*row[field]['flat'])
        ns=[sum(h) for h in hist]
        c=F(166,n)*sum((F(hist[i][a])-F(ns[i],83))*(F(hist[j][a])-F(ns[j],83)) for i,j in itertools.combinations(range(len(ids)),2) for a in range(83))
        assert c==F(*row[field]['cross'])
# Saved table comparison occurs only after own seal and the independent rebuild.
tables=json.loads((old/'TABLES.json').read_bytes());rank=json.loads((old/'RANKINGS.json').read_bytes())
bounds=[0,4,8,16,32,64];diff=[];max_errors={'b':0.,'bc':0.,'C6':0.}
for row,other in zip(art['rows'],tables):
    assert row['selector']==other['selector']
    for k,own in [('b',float(F(*row['b']['flat']))),('bc',float(F(*row['bc']['flat']))),('C6',float(F(*row['b']['cross'])) )]:
        err=abs(own-other['primary'][k]);max_errors[k]=max(max_errors[k],err)
        if not math.isclose(own,other['primary'][k],abs_tol=1e-10,rel_tol=1e-12):diff.append([row['selector'],k,own,other['primary'][k]])
    for k,own in [('characters_b',row['b']['N']),('characters_bc',row['bc']['N']),('S2',row['pairs']['S2'])]:
        theirs=other['lag'][k] if k=='S2' else other['primary'][k]
        if own!=theirs:diff.append([row['selector'],k,own,theirs])
    for key,oldkey in [('C','counts'),('O','opportunities')]:
        bins=[sum(row['pairs'][key][bounds[i]:bounds[i+1]]) for i in range(5)]
        if bins!=other['lag'][oldkey]:diff.append([row['selector'],key,bins,other['lag'][oldkey]])
    ownruns=[[i,j,first,last,last-first+1] for i,j,d,first,last in row['pairs']['runs']]
    if ownruns!=other['runs']:diff.append([row['selector'],'runs',ownruns,other['runs']])
rankdiff={}
for k in ['b','bc','C6','S2']:
    previous=[x['removed'] for x in rank[k]]
    own=art['report']['rankings'][k]
    if previous!=own:rankdiff[k]={'own':own,'published':previous}
res={'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'status':'PASS' if not diff and not rankdiff else 'DIFFERENCES','scope':'b, bc, C6, retained denominators, five lag bins, opportunities, S2, run coordinates and ranks; 83-bin histograms not present in published tables','table_differences':diff,'ranking_differences':rankdiff,'max_absolute_float_errors':max_errors,'rebuilt_product_sha256':r.digest((out/'product.json').read_bytes()),'witnesses':len(passages),'masks':10}
u.write(P/'COMPARISON.json',res);u.clock('comparison and independent rebuild completed');print(json.dumps(res,indent=2))
