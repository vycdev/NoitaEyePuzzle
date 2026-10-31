print('PREPILOT763',flush=True)
import faulthandler;faulthandler.enable()
import sys,pathlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from stages763 import *
clock('prepilot_full_pipeline');native();rr=[];payload=[]
with Keys()as keys:
 for i in range(8):
  s=S.generate(763090000+i,i,2);kk=keys.call(s['A'],s['trial'])
  for arm in ('K0','K0_BRANCH','R_6_3'):
   q=packet(s,kk[arm],arm,'controls');physical(q);r=measured(q);sl=slow_rank(q['S']);assert all(r[k]==v for k,v in sl.items());assert canon(short(q['S']))==canon(short_slow(q['S']));rr.append(r);payload.append(q)
   if arm=='K0_BRANCH':
    qn=ownnull(q);rn=measured(qn);rr.append(rn);payload.append(qn);assert ownnull(q)==qn
save('generated/prepilot_packets.json',payload);save('generated/prepilot_rows.json',rr);again=[measured(q)for q in load(G/'prepilot_packets.json')];assert canon(rr)==canon(again);z=tables(rr);z2=tables(load(G/'prepilot_rows.json'));assert canon(z)==canon(z2)
# b's implementation matches the explicit saved751 definition on every row.
for q,r in zip(payload,rr):
 h=collections.Counter(x for b,o in zip(q['S'],OPEN)for x in b[o:]);n=sum(h.values());assert r['b']==(83*sum(v*v for v in h.values())-n*n)/n
save('PREPILOT_PIPELINE.json',dict(status='PASS',sources=8,originals=24,nulls=8,all_serialized_rows_replayed=True,table_hash=digest(z),packet_hash=digest(payload),rank_and_short_slow=24,physical_characters=24*1027))
s=state();s['items']['full_serialized_pipeline']=dict(classification='VERDICT',status='DONE',receipt='PREPILOT_PIPELINE.json');seal_state(s);save('CONTROL_CHECKLIST.json',dict(status='DONE',before_first_cohort=True,items=s['items']));save('PRE_COHORT_SEAL.json',dict(clock=clock('before_first_cohort'),checklist_hash=sha(P/'CONTROL_CHECKLIST.json'),code={f:sha(P/f)for f in ('common763.py','stages763.py','extra763.cpp','keys763.cjs','prepilot763.py','dials763.py','dials763.cpp')},ledger_hash=sha(P/'CONTROL_LEDGER.json')))
