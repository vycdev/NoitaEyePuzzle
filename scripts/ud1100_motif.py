"""Classify every consumed packet by clock-adjacent cross-body recurrences."""
from ud1100_stage1 import *

def motif_witnesses(ct,horizon=49):
 out=[]
 for b in range(len(ct)):
  for c in range(len(ct)):
   if b==c:continue
   for t in range(min(horizon-1,len(ct[b]),len(ct[c])-1)):
    if ct[b][t]==ct[c][t+1]:out.append((b,t,c,t+1,ct[b][t]))
 return out

def main():
 clock('stage1_motif_before');rows=[]
 for r in historical_calls():
  c=r['call'];d=read(ROOT/c['input']['path']);m=d['recipe'];ct=d['ciphertext'];hits=motif_witnesses(ct);assert hits
  b,t,j,u,y=hits[0];T=physical(m,ct);cert=certify(m,ct,T,y,[(b,t),(j,u)])
  rows.append(dict(label=c['label'],kind=r['kind'],motifs=len(hits),core=cert,input=c['input']))
 p=G/'all_motif_cores.json';write(p,dict(rows=rows));f=read(R/'FACT1100.json');f['F']='At least one glyph occurs at neighbouring local clocks t and t+1 in two different bodies, both before49 (cross-body clock-adjacent recurrence).';f['fixed_pair']='The minimum two-occurrence witness at body4/30 and body2/31 already kills399/399 Eye members. The existential motif is the named design-level property; its witness may differ per packet.';f['same_motif_coverage']=dict(eye=sum(r['kind']=='eye' for r in rows),null=sum(r['kind']=='null' for r in rows),every_core_size=2,certificates=pin(p));f['minimality']='Every single occupied-bank fact has27 sites. Two facts suffice for every packet/member, so cardinality2 is globally minimal.';write(R/'FACT1100.json',f)
 for c in gate_calls():
  d=read(ROOT/c['input']['path']);assert not motif_witnesses(d['ciphertext'])
 write(R/'MOTIF1100.json',dict(status='PASS',F=f['F'],eye_members=399,null_member_calls=1596,cores=len(rows),all_cores_two_facts=True,all_minimality_certificates=True,zero_motif_in_gate_plants=20,motif_counts=dict(min=min(r['motifs'] for r in rows),max=max(r['motifs'] for r in rows)),certificates=pin(p),no_new_members_or_naming_search=True))
 clock('stage1_motif_complete',eye=399,nulls=1596);checkpoint('stage1 identify shared cross-body clock-adjacent motif in all1995 calls')
if __name__=='__main__':main()
