import os
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS'):os.environ[k]='1'
import json,pathlib,sys,statistics,collections,datetime,hashlib
import numpy as np
from inverse642 import forward
from reducers642 import returns,structure,EDGES
from slow642 import recount
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent.parent/'qt_locked_cells_independent_replication_20261030'))
from inverse597 import codec
D=pathlib.Path(__file__).resolve().parent;G=D/'generated';CELLS=['K0','R10','R21'];F=['passages','extras','closures','noncommuting','triangle_agreements'];METRICS=['S2','E8','occ0','occ1','occ2','occ3','occ4','five_joint','corner']
def save(p,o):p.write_text(json.dumps(o,indent=2,sort_keys=True,allow_nan=False)+'\n')
def read(p):return [json.loads(x) for x in p.open() if x.strip()]
def score(q,slow=False):
 a=returns(q['S']);a.update(structure(q['S'],q['H']))
 if slow:
  z=recount(q['S'],q['H'])
  for k,v in z.items():assert a[k]==v,(q['trial'],q['id'],k,a[k],v)
 for k in ('id','trial','language','book'):a[k]=q[k]
 a['occ']=[sum(a['lag_counts'][x:y])/sum(a['opportunities'][x:y]) if sum(a['opportunities'][x:y]) else None for x,y in EDGES]
 a['doubles']=sum(x==y for body in q['S'] for x,y in zip(body,body[1:]));a['corner']=bool(a['five_joint'] and not a['doubles'] and 45<=a['S2']<=95 and a['occ'][0] is not None and a['occ'][1] is not None and a['occ'][0]<=6/144 and a['occ'][1]>=8/144)
 pairs=[]
 for i in range(9):
  for j in range(i+1,9):
   def lcp(x,y):
    return next((t for t,(u,v) in enumerate(zip(x,y)) if u!=v),min(len(x),len(y)))
   s=lcp(q['pt'][i],q['pt'][j]);c=lcp(q['S'][i],q['S'][j]);pairs.append([i,j,s,c])
 a['openings']=pairs;a['ineligible']=sum(c==0 or c==min(len(q['S'][i]),len(q['S'][j])) for i,j,s,c in pairs);a['hidden_forks']=sum(c>s for i,j,s,c in pairs)
 a['selected_sites']=dict(collections.Counter(str(t[1]) for b in q['trace'] for t in b));a['guard_sites']=dict(collections.Counter(str(t[1]) for b in q['trace'] for t in b if t[2]));a['guards']=sum(a['guard_sites'].values())
 return a
def verify(q):
 for p,s,t in zip(q['pt'],q['S'],q['trace']):
  out,tr=forward(q['key'],p,q['r']);assert out==s and tr==t
  if q['id']=='K0':assert codec(q['key'],s,True)[0]==p and codec(q['key'],p)[0]==s
 assert sum(map(len,q['S']))==1027

def aggregate(rows):
 out={}
 for cell in CELLS:
  for lang in ('en','fi','all'):
   v=[r for r in rows if r['id']==cell and (lang=='all' or r['language']==lang)]
   if not v:continue
   lag=[sum(r['lag_counts'][i] for r in v) for i in range(64)];opp=[sum(r['opportunities'][i] for r in v) for i in range(64)]
   out[cell+'_'+lang]={'n':len(v),'floor_hits':{f:sum(r['hits'][f] for r in v) for f in F},'offset_hits':sum(r['hits']['max_offsets'] for r in v),'joint':sum(r['five_joint'] for r in v),'corner':sum(r['corner'] for r in v),'doubles':sum(r['doubles'] for r in v),'S2_median':statistics.median(r['S2'] for r in v),'S2_total':sum(lag[:32]),'E8_pooled':sum(lag[:8])/sum(lag[:32]) if sum(lag[:32]) else None,'occupancy':[{'hits':sum(lag[x:y]),'opportunities':sum(opp[x:y]),'rate':sum(lag[x:y])/sum(opp[x:y]) if sum(opp[x:y]) else None} for x,y in EDGES],'ineligible':sum(r['ineligible'] for r in v),'hidden_source_forks':sum(r['hidden_forks'] for r in v),'selected_sites':dict(sum((collections.Counter(r['selected_sites']) for r in v),collections.Counter())),'guard_sites':dict(sum((collections.Counter(r['guard_sites']) for r in v),collections.Counter()))}
 return out
def metric(x,m):
 if m.startswith('occ'):return x['occ'][int(m[-1])]
 return x[m]
def bootstrap(rows):
 by={(x['trial'],x['id']):x for x in rows};trials=sorted(t for t,c in by if c=='K0');strata=collections.defaultdict(list)
 for t in trials:
  x=by[t,'K0'];b=x['book'];strata[(x['language'],str(b['id'] if isinstance(b,dict) else b))].append(t)
 rng=np.random.default_rng(642400000);samples=[[int(x) for ts in strata.values() for x in rng.choice(ts,len(ts),replace=True)] for _ in range(2000)];out={}
 for cell in CELLS[1:]:
  for m in METRICS:
   def avg(ts):
    v=[metric(by[t,cell],m)-metric(by[t,'K0'],m) for t in ts if metric(by[t,cell],m) is not None and metric(by[t,'K0'],m) is not None]
    return float(np.mean(v)) if v else None
   point=avg(trials);vals=[avg(s) for s in samples];ok=[x for x in vals if x is not None]
   out[cell+'_'+m]={'n':len(trials),'point':point,'interval95':[float(x) for x in np.quantile(ok,[.025,.975])] if ok else None,'undefined_resamples':len(vals)-len(ok)}
 return out
def writers(rows,dest,status='PASS'):
 dest.mkdir(parents=True,exist_ok=True);summary=aggregate(rows);comp=bootstrap(rows) if rows else {}
 save(dest/'summary.json',summary);save(dest/'paired.json',comp);save(dest/'status.json',{'status':status,'rows':len(rows)})
 lines=['# Reader bank screen',f'Status: {status}', '', '|Arm|n|Floor P/X/C/NC/T|Joint|Corner|S2 median|E8 pooled|Occupancy hits/opportunities|', '|---|---:|---|---:|---:|---:|---:|---|']
 for key,v in summary.items():lines.append('|'+key+'|'+str(v['n'])+'|'+ '/'.join(str(v['floor_hits'][f]) for f in F)+'|'+str(v['joint'])+'|'+str(v['corner'])+'|'+str(v['S2_median'])+'|'+str(v['E8_pooled'])+'|'+' / '.join(str(x['hits'])+'/'+str(x['opportunities']) for x in v['occupancy'])+'|')
 (dest/'report.md').write_text('\n'.join(lines)+'\n')
def stage(name):
 qs=read(G/name/'packets.jsonl');group=collections.defaultdict(dict);rows=[]
 for q in qs:verify(q);rows.append(score(q,True));group[q['trial']][q['id']]=q
 for t,g in group.items():
  assert set(g)==set(CELLS)
  assert all(q['key']==g['K0']['key'] and q['pt']==g['K0']['pt'] for q in g.values())
 save(G/name/'scores.json',rows);writers(rows,G/name/'tables');print(name,len(group),len(qs),flush=True)
if __name__=='__main__':stage(sys.argv[1])
