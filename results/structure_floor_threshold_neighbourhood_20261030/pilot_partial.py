#!/usr/bin/env python3
"""Saved pilot measurements only; deliberately does not infer missing physical witnesses."""
import collections, hashlib, json, time
from pathlib import Path
from controls import count,reduce,BASE
P=Path(__file__).resolve().parent
SRC=Path('/Users/vycdev/code/NoitaEyePuzzle-lane15/results/lf4_independent_replication_20261029/generated')
EXPECTED={'main.jsonl':'e4fc896f38fd85f646ded107d9042bc94af9ba9095bc143a5c2b0ff05f746bf9','main_closed.jsonl':'b29deef970bc82f8a4bb990cbe2a25188e9cdfcaed19717f991ce1c58b2d130e'}
IDS=(305100000,305100003,305100001,305100004)
def digest(x):return hashlib.sha256(json.dumps(x,sort_keys=True,separators=(',',':'),allow_nan=False).encode()).hexdigest()
def main():
 for f,h in EXPECTED.items():assert hashlib.sha256((SRC/f).read_bytes()).hexdigest()==h
 raw=[json.loads(x) for x in (SRC/'main.jsonl').read_text().splitlines()]
 assert len(raw)==64 and all(set(g)=={'trial','language','arms','equal_common_arrays'} for g in raw)
 assert all(set(g['arms'][a])=={'S','measurement','guards'} for g in raw for a in ('K0','LF4'))
 rows={}
 for line in (SRC/'main_closed.jsonl').read_text().splitlines():
  r=json.loads(line);q=r['row'];q['metrics']['returns']['run_histogram']={int(k):v for k,v in q['metrics']['returns']['run_histogram'].items()};assert digest(q)==r['sha256'];key=(q['trial'],q['arm'],q['control']);assert key not in rows;rows[key]=q
 assert len(rows)==384
 results=[];start=time.monotonic()
 for g in raw:
  if g['trial'] not in IDS:continue
  for arm in ('K0','LF4'):
   a=rows[g['trial'],arm,False];b=rows[g['trial'],arm,True];assert a['S']==g['arms'][arm]['S'];S,T,H=a['S'],b['S'],a['H'];perm=b['null_info']['permutation'];assert sorted(perm)==list(range(83))
   fixed=[set() for s in S];block=[set() for s in S]
   for i,s in enumerate(S):
    for j,t in enumerate(S):
     if i==j:continue
     d=next((k for k,(x,y) in enumerate(zip(s,t)) if x!=y),min(len(s),len(t)))
     fixed[i].update(range(min(len(s),d+1)))
   for h in H:block[h['i']].update(range(h['start'],h['end']));block[h['j']].update(range(h['other_start'],h['other_end']))
   for i,(s,t) in enumerate(zip(S,T)):
    assert len(s)==len(t) and collections.Counter(s)==collections.Counter(t)
    assert all(s[k]==t[k] for k in fixed[i]);assert all(t[k]==perm[s[k]] for k in block[i]);assert all(x!=y for x,y in zip(t,t[1:]))
   for q in (a,b):
    v=count(q['S'],q['H']);hits,joint=reduce(v,BASE);producer=q['metrics']['structure'];assert hits==producer['hits'] and joint==producer['joint']
    results.append({'trial':q['trial'],'arm':arm,'control':q['control'],'status':v['closure_status'],'counts':{k:v[k] for k in BASE_NAMES},'hits':hits})
 assert len(results)==16
 print(json.dumps({'ids':IDS,'rows':len(results),'baseline_discrepancies':0,'null_audits':8,'seconds':time.monotonic()-start,'physical_replay':'BLOCKED: saved records omit plaintext and key','rows_summary':results},sort_keys=True))
BASE_NAMES=('passages','extras','max_offsets','closures','noncommuting','triangle_agreements','triangle_failures')
if __name__=='__main__':main()
