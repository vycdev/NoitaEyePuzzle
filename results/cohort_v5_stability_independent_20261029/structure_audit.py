#!/usr/bin/env python3
"""Count structure from saved canonical windows, using a separate graph traversal."""
import collections,datetime,json
from pathlib import Path
D=Path('/Users/vycdev/code');out=Path(__file__).resolve().parent
specs=[('121_TB3',D/'NoitaEyePuzzle-lane2/results/tc_late_onset_20261029/generated/confirm_packets.jsonl','TB3','tc_late_onset|confirm|TB3|none'),('121_TB6',D/'NoitaEyePuzzle-lane2/results/tc_late_onset_20261029/generated/confirm_packets.jsonl','TB6','tc_late_onset|confirm|TB6|none'),('141_TB3',D/'NoitaEyePuzzle-lane4/results/tc_be3_redteam_20261029/generated/confirm_packets.jsonl','TB3','tc_be3_redteam|confirm|TB3|none'),('148_Q4',D/'NoitaEyePuzzle-lane2/results/marathon13_20261029/generated/screen_packets.jsonl','Q4','marathon13|screen|Q4|original'),('166_TB3',D/'NoitaEyePuzzle-lane6/results/tb3_fresh_shape_marginals_20261029/generated/main_packets.jsonl','TB3','tb3_fresh_shape_marginals|fresh|TB3|none'),('124_O3',D/'NoitaEyePuzzle-lane4/results/marathon12_20261029/generated/confirm_packets.jsonl','O3',None)]
def rows(path):
 with path.open() as f:
  for line in f: yield json.loads(line)
outputs={r['uid']:r for r in rows(D/'NoitaEyePuzzle/results/canonical_saved_card_census_20261029/generated/census_detector_output.jsonl')}
rescores={r['uid']:r for r in rows(D/'NoitaEyePuzzle/results/canonical_saved_card_census_20261029/generated/RESCORED.jsonl')}
old_o3={r['trial']:r for r in rows(D/'NoitaEyePuzzle-lane4/results/marathon12_20261029/generated/confirm_scores.jsonl') if r['id']=='O3'}
EX={(6,7,67,70,34),(7,8,33,32,33),(7,8,67,65,33),(1,2,28,33,28),(6,8,67,68,30)}
def calc(S,H):
 def isex(h):return (h['i'],h['j'],h['start'],h['other_start'],h['length']) in EX
 maps=[dict(h['arrows']) for h in H]; comm=0
 for k in range(len(H)):
  for j in range(k):
   if isex(H[k]) and isex(H[j]):continue
   f,g=maps[k],maps[j]
   for x in f.keys() & g.keys():
    y=f.get(g[x]);z=g.get(f[x]);comm+=y is not None and z is not None and y!=z
 # Edge carries source, destination, interval, displacement and inverse pairing code.
 adj=[[] for _ in range(9)];offsets=collections.defaultdict(set)
 for k,h in enumerate(H):
  a,b=h['i'],h['j'];offsets[a,b].add(h['offset']);f=maps[k]
  adj[a].append((b,h['start'],h['end'],h['offset'],f,2*k))
  adj[b].append((a,h['other_start'],h['other_end'],-h['offset'],{v:u for u,v in f.items()},2*k+1))
 best=bad=0
 for a in range(9):
  for b,l1,u1,d1,f,c1 in adj[a]:
   for c,l2,u2,d2,g,c2 in adj[b]:
    if c==a:continue
    for dest,l3,u3,d3,h,c3 in adj[c]:
     if dest!=a or d1+d2+d3:continue
     lo=max(l1,l2-d1,l3-d1-d2);hi=min(u1,u2-d1,u3-d1-d2)
     if lo>=hi:continue
     vals={x for x in S[a][lo:hi]};fail=sum(h[g[f[x]]]!=x for x in vals);bad+=fail
     if not fail:best=max(best,len(vals))
 found=0;nodes=0;capped=False
 for root in range(9):
  for dest,lo,hi,delta,f,first in adj[root]:
   if dest<=root:continue
   stack=[(dest,frozenset((root,dest)),delta,lo,hi,first,first,1)]
   while stack and found<69 and nodes<20000000:
    at,seen,dis,lower,upper,initial,last,depth=stack.pop();nodes+=1
    for target,l,u,d,g,code in adj[at]:
     if code==(last^1):continue
     lo2=max(lower,l-dis);hi2=min(upper,u-dis)
     if lo2>=hi2:continue
     if target==root:
      if depth+1<=8 and dis+d==0 and initial<(code^1):found+=1
      if found>=69:break
     elif depth+1<8 and target>root and target not in seen:
      stack.append((target,seen|{target},dis+d,lo2,hi2,initial,code,depth+1))
   if nodes>=20000000:capped=True
   if found>=69 or capped:break
  if found>=69 or capped:break
 return {'passages':len(H),'extras':sum(not isex(h) for h in H),'max_offsets':max(map(len,offsets.values()),default=0),'closures':found,'closure_status':'UNKNOWN' if capped else 'AT_LEAST' if found>=69 else 'EXACT','noncommuting':comm,'triangle_agreements':best,'triangle_failures':bad}
results=[]
for name,path,arm,cohort in specs:
 arr=[p for p in rows(path) if p['id']==arm and (name!='148_Q4' or p.get('control') is False)]
 for lang in ('en','fi'):
  for p in sorted((p for p in arr if p['language']==lang),key=lambda p:p['trial'])[:2]:
   uid=cohort+'|'+str(p['trial']) if cohort else None;H=outputs[uid]['H'] if uid else p['H'];expected=rescores[uid] if uid else old_o3[p['trial']]
   got=calc(p['S'],H);diff={k:[v,expected[k]] for k,v in got.items() if v!=expected[k]}
   results.append({'cohort':name,'language':lang,'trial':p['trial'],'actual':got,'differences':diff})
   print(name,lang,p['trial'],'OK' if not diff else diff,flush=True)
r={'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'checks':results,'all_match':all(not r['differences'] for r in results),'scope':'Independent enumeration from saved canonical windows, not independent window detection.'}
(out/'STRUCTURE_AUDIT.json').write_text(json.dumps(r,indent=2)+'\n')
