import os,sys,json,statistics,datetime
from pathlib import Path
for k in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','UV_THREADPOOL_SIZE'):os.environ[k]='1'
sys.dont_write_bytecode=True
P=Path(__file__).resolve().parent;sys.path.insert(0,str(P));import run169 as r
r.verify();r.clock('paired independent recount begin');packets=[json.loads(x) for x in (P/'generated/pilot_packets.jsonl').read_text().splitlines()];scores=[json.loads(x) for x in (P/'generated/pilot_scores.jsonl').read_text().splitlines()];output={}
for arm in r.IDS:
 a=[p for p in packets if p['id']==arm];z=[]
 for p in a[:8]:
  q=next(x for x in packets if x['id']=='EX16' and x['trial']==p['trial']);assert p['pt']==q['pt'] and p['key']['base']==q['key']['base']
  for packet in (p,q):
   score=next(x for x in scores if x['id']==packet['id'] and x['trial']==packet['trial']);assert sum(r.ind.decode(packet,i) for i in range(9))==1027
   d=r.ind.independent(packet['S'],packet['H']);o=r.on.recount(packet['S']);assert d['lag_counts']==o['lag_counts'] and d['opportunities']==o['opportunities']
   for k in ('b','C6','S2','E8','P8','flatness','bc','T_b','T_bc','EW_b','doubles'):
    assert (d[k] is None and score[k] is None) or abs(d[k]-score[k])<1e-8,(k,d[k],score[k])
  z.append(p['trial'])
 output[arm]={'paired_groups':len(z),'ids':z,'characters':len(z)*2*1027,'guard_counts':{'arm':[sum(x['repairs']) for x in a], 'reference':[sum(next(y for y in packets if y['id']=='EX16' and y['trial']==x['trial'])['repairs']) for x in a]}}
r.save('PAIRED_AUDIT.json',{'status':'PASS','arms':output,'forecast':'128 pilot packets generated in 21.1 s; another 128 paired packets per advancing arm plus scoring and validation are comfortably within remaining 10600 s even with substantial overhead. No arm advanced.'});r.clock('paired independent recount checkpoint');print(json.dumps(output))
