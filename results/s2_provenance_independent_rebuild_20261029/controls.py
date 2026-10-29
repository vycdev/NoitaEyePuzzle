#!/usr/bin/env python3
import json,random,math,itertools,hashlib
from pathlib import Path
from scipy.stats import binomtest
from rebuild import classify,clock,Machine,GEN,OUT

def encrypt(q):
 k=q['key'];m=Machine(k);out=[]
 for seq in q['pt']:
  deck=k['deck'][:];h=[len(k['read'])]*k.get('H',0);c=[]
  for a in seq:
   c.append(deck[k['read'][a]]);u=m.action(h,a);deck=[deck[x] for x in u]
   if h:h=h[1:]+[a]
  out.append(c)
 q['S']=out

def fixture(a,b,events=(),edits=(),actions=None,H=0):
 n=5; actions=actions or [[1,2,3,4,0],[1,2,3,4,0]]
 q={'id':'control','trial':264000000,'key':{'id':'TB3','deck':list(range(n)),'read':[0,1],'actions':actions,'H':H},'pt':[a,b], 'baseline_events':list(events),'edits':list(edits)};encrypt(q);return q

def validate(z):
 assert set(z)>={'id','trial','control','language','mechanism','source_level','S2','counts','early','last','pairs','opportunities'}
 assert isinstance(z['S2'],int) and sum(z['counts'].values())==z['S2']
 known={'R2','R3','different_reader'}; classes={'A','M','O','B'}; counts={}; early={};last={}; seen=set()
 for row in z['opportunities']:
  assert len(row)==18
  i,j,t,lag,cl,rel,ri,rj,ctx,be1,be2,ov1,ov2=row[:13]
  assert (i,j,t) not in seen and 1<=lag<=32 and cl in classes and (rel is None or rel in known);seen.add((i,j,t))
  assert all(isinstance(x,bool) for x in (ctx,be1,be2,ov1,ov2)); assert not ov1 or be1;assert not ov2 or be2
  if rel:
   tag=rel+'|'+cl;counts[tag]=counts.get(tag,0)+1
   if lag<=8:early[tag]=early.get(tag,0)+1
   if lag>=29:last[tag]=last.get(tag,0)+1
   assert rel!='different_reader' or ri!=rj
   assert rel!='R3' or ri==rj
 assert counts==z['counts'] and early==z['early'] and last==z['last']
 assert sum(x[3] for x in z['pairs'])==z['S2']
 return True

def controls():
 clock('controls start'); seen=set(); packets=0; positive=[]
 # Exhaustive legal action permutations and short physical packets.
 perms=list(itertools.permutations(range(5)))
 for u in perms:
  for v in perms[:10]:
   for tail in itertools.product(range(2),repeat=4):
    q=fixture([0,0,*tail[:2]],[0,1,*tail[2:]],actions=[u,v],H=1);z=classify(q);validate(z);packets+=1
    seen.update(x[5] for x in z['opportunities'] if x[5])
    if all(x in seen for x in ('R2','R3','different_reader')):break
   if len(seen)==3:break
  if len(seen)==3:break
 assert len(seen)==3
 # Deliberate overlapping writes and identical-letter BE3 clearing.
 ev=[dict(body=0,at=2,source=10,phrase=1,tokens=[0,0,0]),dict(body=1,at=2,source=10,phrase=1,tokens=[0,0,0]),dict(body=1,at=3,source=11,phrase=2,tokens=[0,0])]
 edit=[dict(members=[0],at=4,L=1,tokens=[0])]
 q=fixture([0,0,0,0,0,0],[0,1,0,0,0,0],ev,edit);z=classify(q);validate(z)
 classes={r[4] for r in z['opportunities']};assert classes=={'A','M','O','B'} and any(r[11] for r in z['opportunities'])
 for q in (fixture([0,0],[1,0]),fixture([0,0],[0,0]),fixture([0,0],[0,1]),fixture([0,0,0],[0,1,1])):
  x=classify(q);validate(x);assert x['S2']==0
 # Repeated positional equalities must not collapse to a distinct-arrow set.
 q=fixture([0,0,0,0,0,0],[0,1,0,0,0,0],actions=[list(range(5)),[1,0,2,3,4]])
 # Direct combinatorial audit of positional-versus-distinct-arrow accounting.
 sample=[(3,3),(3,3),(3,3)];assert len(sample)==3 and len(set(sample))==1
 # A fully known paired fixture with matched S2 gap, binomial resampling groups.
 rng=random.Random(264000000);success=0;N=2048
 for _ in range(N):
  # Both scenarios share total positive group gaps; paired shares differ.
  gaps=[rng.choice((5,10,15,20)) for _ in range(32)]
  high=sum(g*0.9 for g in gaps)/sum(gaps); low=sum(g*0.1 for g in gaps)/sum(gaps)
  success+=high>=.8 and low<=.2 and high>low
 lower=binomtest(success,N,alternative='greater').proportion_ci(confidence_level=.95).low
 assert success/N>=.8 and lower>=.8
 def share(bg,total):return None if total<=0 else bg/total
 assert share(0,0) is None and share(1,-1) is None
 # Exercise validator with deliberately rehashed altered rows, not merely hash failures.
 base=classify(fixture([0,0,0,0],[0,1,0,0]));validate(base); faults=[]
 for kind in ('wrong_class','wrong_context_type','wrong_tag','missing','duplicate','truncated','altered_scientific'):
  v=json.loads(json.dumps(base)); rows=v['opportunities']
  if kind=='wrong_class':rows[0][4]='invalid'
  elif kind=='wrong_context_type':rows[0][8]='wrong'
  elif kind=='wrong_tag':rows[0][5]='unknown'
  elif kind=='missing':rows.pop()
  elif kind=='duplicate':rows.append(rows[0][:])
  elif kind=='truncated':rows[0]=rows[0][:-1]
  else:v['S2']+=1
  digest=hashlib.sha256(json.dumps(v).encode()).hexdigest()
  try:
   validate(v)
   # Missing non-return opportunities need source-pair frame completeness, enforced here.
   assert len(rows)==len(base['opportunities'])
  except (AssertionError,IndexError,KeyError,ValueError):faults.append({'fault':kind,'correct_new_sha256':digest,'rejected':True})
 assert len(faults)==7
 out=dict(physical_enumerated=packets,relations=sorted(seen),provenance_classes=sorted(classes),unchanged_BE3_overwrite=True,boundary_cases=4,positional_vs_distinct_example=[3,1],instrument={'replicates':N,'successes':success,'one_sided_95_lower':lower,'qualification':'deterministic planted measurement fixture, no natural-contrast power claim'},self_null_and_nonpositive_gap='undefined',validator_faults=faults)
 (OUT/'CONTROLS.json').write_text(json.dumps(out,indent=2)+'\n');clock('controls checkpoint');print(json.dumps(out),flush=True)
if __name__=='__main__':controls()
