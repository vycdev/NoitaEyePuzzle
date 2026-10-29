"""Post-output verification only: separate structure enumeration and source audit.
No generation, selection, threshold changes, or imports from the card scorer.
"""
from common import *
from collections import defaultdict
import independent as V
AE={(6,7,67,70,34),(7,8,33,32,33),(7,8,67,65,33),(1,2,28,33,28),(6,8,67,68,30)}
TH={'passages':18,'extras':13,'max_offsets':4,'closures':69,'noncommuting':119,'triangle_agreements':25}
def signature(h):return h['i'],h['j'],h['start'],h['other_start'],h['length']
def structure(q):
 H=q['H'];edges=[];adj=defaultdict(list);offsets=defaultdict(set)
 for k,h in enumerate(H):
  f=dict(h['arrows']);g={v:u for u,v in f.items()};offsets[h['i'],h['j']].add(h['offset'])
  for e in [(h['i'],h['j'],h['start'],h['end'],h['offset'],f,2*k),(h['j'],h['i'],h['other_start'],h['other_end'],-h['offset'],g,2*k+1)]:edges.append(e);adj[e[0]].append(e)
 nc=0
 for a in range(len(H)):
  f=dict(H[a]['arrows'])
  for b in range(a):
   if signature(H[a]) in AE and signature(H[b]) in AE:continue
   g=dict(H[b]['arrows'])
   for label in set(f)&set(g):
    fg=g.get(f[label]);gf=f.get(g[label])
    if fg is not None and gf is not None:nc+=fg!=gf
 tri=failures=0
 # Each rooted directed triangle has three independently selected detector edges.
 for root in range(9):
  for e in adj[root]:
   for f in adj[e[1]]:
    if f[1]==root:continue
    for g in adj[f[1]]:
     if g[1]!=root or e[4]+f[4]+g[4]!=0:continue
     lo=max(e[2],f[2]-e[4],g[2]-e[4]-f[4]);hi=min(e[3],f[3]-e[4],g[3]-e[4]-f[4])
     if lo>=hi:continue
     labels=set(q['S'][root][lo:hi]);bad=sum(g[5][f[5][e[5][x]]]!=x for x in labels);failures+=bad
     if not bad:tri=max(tri,len(labels))
 cl=0;beg=time.monotonic()
 # Simple vertex cycles, root is smallest vertex, orientations deduplicated by codes.
 def walk(root,node,vertices,codes,offset,lo,hi):
  nonlocal cl
  assert time.monotonic()-beg<30,'independent closure cap'
  for e in adj[node]:
   if codes and e[6]==(codes[-1]^1):continue
   left=max(lo,e[2]-offset);right=min(hi,e[3]-offset)
   if left>=right:continue
   off=offset+e[4];chain=codes+(e[6],)
   if e[1]==root:
    if 2<=len(chain)<=8 and off==0 and chain<tuple(c^1 for c in reversed(chain)):cl+=1
   elif len(chain)<8 and e[1]>root and e[1] not in vertices:
    walk(root,e[1],vertices|{e[1]},chain,off,left,right)
   if cl>=69:return
 for root in range(9):
  walk(root,root,{root},(),0,0,len(q['S'][root]))
  if cl>=69:break
 z=dict(passages=len(H),extras=sum(signature(h) not in AE for h in H),max_offsets=max(map(len,offsets.values()),default=0),closures=cl,noncommuting=nc,triangle_agreements=tri,triangle_failures=failures)
 z['hits']={k:z[k]>=v for k,v in TH.items()};z['hits']['triangle_agreements'] &= failures==0
 return z

def main():
 clock('Supplemental audit before independent structure enumeration');receipts=[];validation=read('VALIDATION.json')
 packets={(q['id'],q['trial']):q for q in rows(GEN/'confirm_packets.jsonl')};scores={(q['id'],q['trial']):q for q in rows(GEN/'confirm_scores.jsonl')}
 for r in validation['receipts']:
  if r['stage']!='confirm':continue
  key=(r['id'],r['trial']);q=packets[key];s=scores[key];z=structure(q)
  for k in z:
   if k=='closures' and s['closure_status']=='UNKNOWN':assert z[k]<69
   else:assert z[k]==s[k],(key,k,z[k],s[k])
  # Independently derive pair first-onset from the full same-clock equality set.
  early=total=0
  for i in range(9):
   for j in range(i+1,9):
    d=V.lcp(q['S'][i],q['S'][j]);hits=[k for k in range(1,33) if d+k<min(len(q['S'][i]),len(q['S'][j])) and q['S'][i][d+k]==q['S'][j][d+k]]
    if hits:total+=1;early+=min(hits)<=8
  assert (early/total if total else None)==s['P8'];receipts.append(dict(id=key[0],trial=key[1],all_structure_fields_equal=True,P8_equal=True))
 pilot=rows(GEN/'pilot_packets.jsonl');base={q['trial']:q for q in pilot if q['id']=='T0'};sources=[]
 for q in pilot:
  if q['id'] not in ['TB3','TB6','TF']:continue
  pt=[a[:] for a in base[q['trial']]['pt']]
  for e in q['edits']:
   if q['id']=='TF':
    for child in e['children']:
     for i in child:pt[i][e['fork']]=base[q['trial']]['pt'][i][e['fork']]
    for i in e['parent']:
     for k,x in enumerate(e['tail']):
      if e['at']+e['L']+k<len(pt[i]):pt[i][e['at']+e['L']+k]=x
   for i in e['members']:pt[i][e['at']:e['at']+e['L']]=e['tokens']
  assert pt==q['pt'];sources.append(dict(id=q['id'],trial=q['trial'],plan_reconstruction_equal=True,baseline_hash_matches=q['baseline_source_hash']==base[q['trial']]['source_hash']))
  assert sources[-1]['baseline_hash_matches']
 save('INDEPENDENT_AUDIT.json',dict(status='PASS',post_output_verification_only=True,structure_and_P8_packets=len(receipts),counts_by_arm={a:sum(r['id']==a for r in receipts) for a in ['TB3','TB6']},source_plan_reconstructions=len(sources),structure_receipts=receipts,source_receipts=sources,code=pin(OUT/'audit.py')));clock('Supplemental independent structure/source audit checkpoint PASS')
if __name__=='__main__':main()
