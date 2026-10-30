"""Expose every fixed corner/coordinate cut and actual matched64 allocation."""
from common704 import *
from counters704 import fraction_ratio
from summary704 import run as report,pooled_h
from audit_summary704 import rebuild,equal,hazard,confidence
NAMES=('S2_band','early_ceiling','late_floor','no_doubles','R_floor','J_floor','M_floor')

def produce(rs):
 out={}
 for scope in ('all','en','fi'):
  out[scope]={}
  for role in ORDER:
   allv=[r for r in rs if r['id']==role and (scope=='all' or r['language']==scope)];v=[r for r in allv if r['status']=='SUCCESS'];n=len(allv);caps=n-len(v)
   predicates={name:[] for name in NAMES}
   for r in v:
    bits=(45<=r['S2']<=95,r['occupancy'][0] is not None and r['occupancy'][0]<=6/144,r['occupancy'][1] is not None and r['occupancy'][1]>=8/144,r['doubles']==0,r['R']>=363,r['J']>=111,r['M']>=252)
    for name,b in zip(NAMES,bits):predicates[name].append(b)
   cut={}
   for name in NAMES:
    k=sum(predicates[name]);cut[name]=dict(count=k,allocated=n,caps=caps,failures=len(v)-k,completion_rate_bounds=[k/n,(k+caps)/n],exact95_envelope=[cp(k,n)[0],cp(k+caps,n)[1]])
   corners=[r for r in v if r['corner']];k=sum(r['run13'] for r in corners);cn=len(corners);cut['corner_subset']=dict(n=cn,H=pooled_h(corners),run13_count=k,run13_rate=k/cn if cn else None,run13_exact95=cp(k,cn),passage_lengths=dict(sum((collections.Counter(r['passage_histogram']) for r in corners),collections.Counter())))
   out[scope][role]=cut
 return out

def independent(rs,z):
 for scope in ('all','en','fi'):
  for role in ORDER:
   group=[r for r in rs if r['id']==role and (scope=='all' or r['language']==scope)];ok=[r for r in group if r['status']=='SUCCESS'];n=len(group);caps=n-len(ok)
   values={f:0 for f in NAMES}
   for r in ok:
    lc=r['lag_counts'];op=r['opportunities'];valid=(r['S2']>=45 and r['S2']<=95,sum(op[:4])>0 and sum(lc[:4])*144<=6*sum(op[:4]),sum(op[4:8])>0 and sum(lc[4:8])*144>=8*sum(op[4:8]),not r['doubles'],r['R']-363>=0,r['J']-111>=0,r['M']-252>=0)
    for f,b in zip(NAMES,valid):values[f]+=b
   for f,k in values.items():equal(z[scope][role][f],dict(count=k,allocated=n,caps=caps,failures=len(ok)-k,completion_rate_bounds=[k/n,(k+caps)/n],exact95_envelope=[confidence(k,n)[0],confidence(k+caps,n)[1]]),scope+'/'+role+'/'+f)
   c=[r for r in ok if r['corner']];k=sum(r['run13'] for r in c);hist=collections.Counter()
   for r in c:hist.update(r['passage_histogram'])
   equal(z[scope][role]['corner_subset'],dict(n=len(c),H=hazard(c),run13_count=k,run13_rate=k/len(c) if c else None,run13_exact95=confidence(k,len(c)) if c else [0.,1.],passage_lengths=dict(hist)))
 return True

if __name__=='__main__':
 clock('diagnostic_views_before');rs=rows(G/'main/rows.jsonl');z=produce(rs);independent(rs,z);save('CORNER_COORDINATE_CUTS.json',dict(status='PASS',scopes=z,scope='Fixed predeclared thresholds only; independent integer-cross-product recount and exact-binomial interval check. Coordinatewise marginal medians need not themselves satisfy M=R-J; every row does.'))
 allocated=set(load(D/'ALLOCATIONS.json')['main_null']);matched=[r for r in rs if r['trial'] in allocated];base=G/'matched64';base.mkdir(exist_ok=False);jsonlines(base/'rows.jsonl',matched);report(matched,base,False);rebuild(rows(base/'rows.jsonl'),base,False);save('MATCHED64_SUMMARY.json',load(base/'SUMMARY.json'));save('MATCHED64_REBUILD.json',load(base/'REBUILD.json'));clock('diagnostic_views_checkpoint')
