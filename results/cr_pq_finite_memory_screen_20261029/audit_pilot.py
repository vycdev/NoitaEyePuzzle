import os,sys,json,importlib.util,datetime,statistics,hashlib
from pathlib import Path
for k in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','UV_THREADPOOL_SIZE'):os.environ[k]='1'
sys.dont_write_bytecode=True
P=Path(__file__).resolve().parent;sys.path.insert(0,str(P));import run169 as r
r.verify();r.clock('pilot independent audit begin')
ps=[json.loads(x) for x in (P/'generated/pilot_packets.jsonl').read_text().splitlines()];ss=[json.loads(x) for x in (P/'generated/pilot_scores.jsonl').read_text().splitlines()];out={}
for arm in r.IDS:
 rows=[p for p in ps if p['id']==arm];scores=[q for q in ss if q['id']==arm]; trials={p['trial'] for p in rows};refs=[p for p in ps if p['id']=='EX16' and p['trial'] in trials];rs=[q for q in ss if q['id']=='EX16' and q['trial'] in trials]
 assert len(rows)==len(refs)==32
 for a,b in zip(rows,refs):assert a['trial']==b['trial'] and a['pt']==b['pt'] and a['key']['base']==b['key']['base']
 for p,s in zip(rows[:8],scores[:8]):
  assert sum(r.ind.decode(p,i) for i in range(9))==1027
  a=r.ind.independent(p['S'],p['H']);b=r.on.recount(p['S']);assert a['lag_counts']==b['lag_counts'] and a['opportunities']==b['opportunities']
  for k in ('b','C6','S2','E8','P8','flatness','bc','T_b','T_bc','EW_b','doubles'):
   assert (a[k] is None and s[k] is None) or abs(a[k]-s[k])<1e-8,(arm,k,a[k],s[k])
 out[arm]={'paired_source_and_base_keys':32,'physical_and_independent_score':8,'characters':8216,'E8_medians':[statistics.median(x['E8'] for x in scores),statistics.median(x['E8'] for x in rs)],'S2_medians':[statistics.median(x['S2'] for x in scores),statistics.median(x['S2'] for x in rs)],'books':sorted({str(p['book']['id']) for p in rows}),'languages':{lang:sum(p['language']==lang for p in rows) for lang in ('en','fi')},'A':sorted({p['key']['A'] for p in rows})}
r.save('PILOT_AUDIT.json',{'status':'PASS','arms':out,'scope':'post-seal independent audit of first eight per arm; no additional plants'});r.clock('pilot independent audit checkpoint');print(json.dumps(out))
