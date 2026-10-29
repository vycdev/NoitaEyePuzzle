#!/usr/bin/env python3
import itertools,json,pathlib,subprocess,sys
import pipeline as p
G=p.G/'fixtures';G.mkdir(exist_ok=True)
# Exhaust every pair of permutations and reader sites, with nonsymmetric orientation.
checks=0
for n in (3,4):
 perms=list(itertools.permutations(range(n)))
 for left in perms:
  for right in perms:
   delta=p.mul(p.inv(left),right); reverse=p.mul(p.inv(right),left)
   for a in range(n):
    for b in range(n):
     assert (left[a]==right[b])==(delta[b]==a)
     assert (right[b]==left[a])==(reverse[a]==b);checks+=1
# Fork timing and repeated-key action: physical label-location vs relative recurrence, both directions.
mut={'wrong_inverse':0,'wrong_lag':0,'redraw':0,'trim':0};pairs=0
u0=[1,2,0,3];u1=[0,2,1,3];key={'deck':list(range(4)),'S':list(range(4)),'read':[0,1],'actions':[u0,u1]}
words=list(itertools.product(range(2),repeat=6))
for a in words:
 for b in words:
  if a[0]==b[0]:continue
  pt=[list(a),list(b)];out=p.physical(key,pt);delta=p.mul(p.inv(u0 if a[0]==0 else u1),u0 if b[0]==0 else u1)
  wrong=p.mul(u0 if a[0]==0 else u1,p.inv(u0 if b[0]==0 else u1));red=delta
  for t in range(1,6):
   v=delta[key['read'][b[t]]]==key['read'][a[t]];assert v==(out[0][t]==out[1][t])
   mut['wrong_inverse']+=(wrong[key['read'][b[t]]]==key['read'][a[t]])!=v
   mut['wrong_lag']+=(out[0][t-1]==out[1][t-1])!=v
   # Erroneous fresh identity action at each tick rather than retaining fixed keyed actions.
   mut['redraw']+=(red[key['read'][b[t]]]==key['read'][a[t]])!=v
   delta=p.mul(p.inv(key['actions'][a[t]]),p.mul(delta,key['actions'][b[t]]))
   wrong=p.mul(key['actions'][a[t]],p.mul(wrong,p.inv(key['actions'][b[t]])))
  pairs+=1
# Known witness and scalar diagonals + unequal lengths/opening trimming.
a=[0]+[0]*8;b=[1]+[0]*8
z=p.relative(key,[a,b],opens=[0,0],maxlag=8);assert z['counts'][:6]==[0,1,0,0,1,0]
control=p.relative(key,[a,a],opens=[0,0],maxlag=8);assert control['first']==[None] and sum(control['opportunities'])==0
v=p.relative(key,[[0,1,0,1,0],[1,0,1]],opens=[2,1],maxlag=2)
w=p.relative(key,[[0,1,0,1,0],[1,0,1]],opens=[0,0],maxlag=2);mut['trim']=int(v['b']!=w['b'] or v['C6']!=w['C6']);assert v['M']==5 and w['M']==8
# Single event: diagonal equals one, yielding (N-1) exactly.
one=p.relative(key,[[0]],opens=[0],maxlag=1);assert one['b']==[3,1] and one['C6']==[0,1]
assert all(mut.values()),mut
# Exercise production exporter and adapter after a real serialization.
base={'identity':['TB3',314000000,'en',1,'en',0],'counts':[1,0],'opportunities':[2,1],'b':[3,2],'C6':[5,3]}
p.dump(G/'pred.json',[base]);p.dump(G/'out.json',[base]);assert p.compare(json.loads((G/'pred.json').read_text()),json.loads((G/'out.json').read_text()))==[]
p.dump(G/'results.json',{'equality_orientations':checks,'word_pairs':pairs,'mutant_discrepancies':mut,'nonmonotone':z['counts'],'diagonal':one['b'],'unequal_M':[v['M'],w['M']]})
print((G/'results.json').read_text())
import evaluate
pt=[[0,0,0,1,0,1],[1,0,0,1,1,0]];opens=[0,0]
# Saved-adapter schema is rehearsed with synthetic outcomes and nontrivial full book identity.
base['counts']=[0]*64;base['opportunities']=[0]*64;base['b']=[3,2];base['C6']=[5,3]
score={'id':'TB3','trial':314000000,'language':'en','book':{'id':1,'language':'en','start':0},'lag_counts':base['counts'],'opportunities':base['opportunities'],'b_fraction':base['b'],'C6_fraction':base['C6']}
p.dump(G/'score.json',[score]);s=json.loads((G/'score.json').read_text());assert len(evaluate.score_join([base],s))==1
for variant in ([],s+s):
 try:evaluate.score_join([base],variant);raise RuntimeError('join accepted faulty input')
 except AssertionError:pass
# Re-execute serialized tiny fixtures in a fresh directory and compare deterministic content.
first=(G/'results.json').read_bytes();subprocess.run([sys.executable,__file__,'child'],check=True,stdout=subprocess.DEVNULL) if len(sys.argv)==1 else None
assert (G/'results.json').read_bytes()==first
