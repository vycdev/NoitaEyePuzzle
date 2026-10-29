import os,sys,json,hashlib,datetime
for k in ['OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','UV_THREADPOOL_SIZE']:os.environ[k]='1'
sys.dont_write_bytecode=True
import step135_run as M
from pathlib import Path
P=Path(__file__).resolve().parent;G=P/'generated'
M.clock('supplement before physical TC and intervals')
seal=json.loads((P/'SEAL.json').read_text())
for z in seal.values():assert M.pin(z['path'])==z
packets=M.rows(G/'confirm_packets.jsonl'); scores=M.rows(G/'confirm_scores.jsonl'); physical={}
for c in ['O3','TC']:
 chosen=[q for q in packets if q['id']==c][:32];events=0
 for q in chosen:
  a=M.accounting(q);b=M.accounting(q,True);assert a==b
  events+=sum(z['opportunities'] for z in a.values())
 physical[c]={'paired_cases':len(chosen),'opportunities_physically_checked':events}
intervals={}
for c in ['O3','TC']:
 group=[x for x in scores if x['id']==c];items={}
 for k in M.C.THRESHOLDS:
  n=sum(x['hits'][k] is True for x in group);assert all(x['hits'][k] is not None for x in group);items[k]={'hits':n,'n':len(group),'exact_95_binomial':M.interval(n,len(group))}
 intervals[c]=items
M.dump(P/'SUPPLEMENT.json',dict(status='PASS',physical=physical,structure_intervals=intervals,scope='First32 paired trials, both O3 and TC; two independent scatter decks per pair; all lag-bin opportunities and ciphertext equality events matched; descriptive intervals assume independent generated packets, not independent return opportunities.'))
M.clock('supplement checkpoint PASS')
