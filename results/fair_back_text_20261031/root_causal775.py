"""Saved-only edge-deletion observer, late descriptive and zero weight."""
from base775 import *
def run():
 clock('saved_edge_deletion_before');native();out=[]
 for q in rows(P772/'generated/main/packets.jsonl'):
  if q['id']!='R63_W2':continue
  _,hs,n=R.detect(q['S']);u=R.UF()
  def fill(uf,skip=None):
   for h in hs[:n]:
    if skip is not None and(h.i,h.j,h.d)==(7,8,skip):continue
    for t in range(h.n):uf.union(OFF[h.i]+h.s+t,OFF[h.j]+h.u+t)
  fill(u);group=max(u.components(),key=lambda g:(len(g),[-x for x in g]));g=set(group);cert=[]
  one=[h for h in hs[:n]if(h.i,h.j,h.d)==(7,8,-1)];two=[h for h in hs[:n]if(h.i,h.j,h.d)==(7,8,-2)]
  for h in one:
   for k in two:
    # W4@t --(-1)--> E5@(t-1) <--(-2)-- W4@(t+1).
    for t in range(max(h.s,k.s-1),min(h.t,k.t-1)):
     if all(p in g for p in [OFF[7]+t,OFF[7]+t+1,OFF[8]+t-1]):cert.append(t)
  fragments={}
  for skip in [-1,-2]:
   v=R.UF();fill(v,skip);sizes=collections.Counter(v.root(p)for p in g);fragments[str(skip)]=max(sizes.values())
  out.append(dict(trial=q['trial'],largest=len(group),adjacent_W4_chain_witnesses=sorted(set(cert)),edge_deleted_largest_fragment=fragments))
  if len(out)==256:break
 assert len(out)==256;large=[v for v in out if v['largest']>5];summary=dict(n=256,above5=len(large),strict_overlap_chain_in_largest=sum(bool(v['adjacent_W4_chain_witnesses'])for v in large),minus1_deletion_leaves_at_most5=sum(v['edge_deleted_largest_fragment']['-1']<=5 for v in large),minus2_deletion_leaves_at_most5=sum(v['edge_deleted_largest_fragment']['-2']<=5 for v in large),either_deletion_leaves_at_most5=sum(min(v['edge_deleted_largest_fragment'].values())<=5 for v in large))
 save('GIANT_EDGE_DELETION.json',dict(classification='LATE_DESCRIPTIVE',weight=0,summary=summary,blocks=out,scope='Delete detector edges from already saved unchanged W2 packets; no new cipher/source draw and no change to any775 measurement.'))
 print(canon(summary),flush=True);checkpoint('saved_edge_deletion');return summary
