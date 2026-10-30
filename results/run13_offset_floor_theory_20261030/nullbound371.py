"""Pre-pilot deterministic lower bound: which forecast returns the null MUST keep."""
import json,hashlib,datetime
from collections import defaultdict
from pathlib import Path
P=Path(__file__).resolve().parent
def main():
 rows=[]
 for line in open(P/'generated/forecast_packets.jsonl'):
  q=json.loads(line);S=q['S'];block=[[False]*len(s) for s in S]
  for h in q['H']:
   for b,s in [(h['i'],h['start']),(h['j'],h['other_start'])]:
    for t in range(s,s+h['length']):block[b][t]=True
  witness=None
  for i in range(9):
   for j in range(i+1,9):
    n=min(len(S[i]),len(S[j]));d=next((t for t in range(n) if S[i][t]!=S[j][t]),n);c=0
    for t in range(d+1,n):
     c=c+1 if S[i][t]==S[j][t] and block[i][t] and block[j][t] else 0
     if c>=13:witness={'i':i,'j':j,'start':t-12};break
  rows.append({'reader':q['reader'],'language':q['language'],'trial':q['trial'],'original_run13':q['prediction']['run13'],'null_must_keep_run13':bool(witness),'witness':witness})
 cells={}
 for reader in ['K0','LF4']:
  for lang in ['en','fi','pooled']:
   a=[r for r in rows if r['reader']==reader and (lang=='pooled' or r['language']==lang)];cells[reader+'_'+lang]={'n':len(a),'guaranteed_null_run13':sum(r['null_must_keep_run13'] for r in a),'rate_lower_on_this_forecast_cohort':sum(r['null_must_keep_run13'] for r in a)/len(a)}
 out={'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'proof':'Every label in both sides of a protected block is changed by the SAME common permutation P. Therefore a pre-existing aligned equality remains equal; if all 13 positions are protected on both bodies, its run survives every feasible null proposal and residual shuffle. Opening/fork invariants keep its earlier divergence. This is a deterministic packet-conditional lower bound, not a population estimate or extra null draw.','cells':cells}
 (P/'NULL_PRESERVATION_BOUND.json').write_text(json.dumps(out,indent=2)+'\n');(P/'generated/NULL_BOUND_ROWS.json').write_text(json.dumps(rows,separators=(',',':'))+'\n');print(json.dumps(cells))
if __name__=='__main__':main()
