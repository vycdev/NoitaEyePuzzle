from study882 import *
import numpy as np
# Reuse the measured879 tuples without pooling them into882.
def run():
 checkpoint('A_power_controls_before');rs=[r for p in sorted((ROOT/'results/naming_window_20261102/generated/pilotA').glob('part*/rows.jsonl'))for r in lines(p)]
 from scipy.stats import binom
 rng=np.random.default_rng(882020000);labels=collections.Counter();reps=2000
 arr={(a,l):np.array([[bool(r[e])for e in ['LATE5','CMm5','JOINT51']]for r in sorted(rs,key=lambda r:r['trial'])if r['id']==a and r['language']==l],dtype=np.int8)for a in set(r['id']for r in rs)for l in ['en','fi']}
 for _ in range(reps):
  inds={l:rng.integers(0,64,512)for l in ['en','fi']};cs={}
  for F in [0,1]:
   for t in TEXTS:
    high=f'A{F}W1_'+t;low=f'A{F}K0_'+t
    for c in [f'A{F}K0',f'A{F}K1',f'A{F}W0',f'A{F}W1']:
     donor=high if c.endswith(('W1','K1'))else low;v=np.empty((1024,3),dtype=np.int8)
     for j,l in enumerate(['en','fi']):v[j::2]=arr[donor,l][inds[l]]
     cs[c+'_'+t]=v
    a=f'A{F}K1_'+t;v=np.empty((512,3),dtype=np.int8)
    for j,l in enumerate(['en','fi']):v[j::2]=arr[a+'_NULL',l][inds[l][:256]%len(arr[a+'_NULL',l])]
    cs[a+'_NULL']=v
  g={a:dict(n=len(v),**{e:int(v[:,j].sum())for j,e in enumerate(['LATE5','CMm5','JOINT51'])})for a,v in cs.items()};pairs={}
  for F in [0,1]:
   for t in TEXTS:
    a=f'A{F}K1_'+t
    for b in [a+'_NULL',a.replace('K1','K0')]:
     x=cs[a][:len(cs[b]),0];y=cs[b][:len(x),0];w=int(((x>0)&(y==0)).sum());l=int(((y>0)&(x==0)).sum());pairs[a+':'+b+':LATE5']=dict(n=len(x),p=exact(w,l))
  labels[decide(dict(groups=g,pairs=pairs),'A')]+=1
 power=labels['K_SUFFICES']/reps;assert power>=.8
 # Old saved tuples also verify the planner's four supplied counts.
 corners={}
 for F in [0,1]:
  for t in TEXTS:
   corners[f'F{F}_{t}']={R:dict(n=len(v:=[r for r in rs if r['id']==f'A{F}{R}1_'+t]),LATE5=sum(r['LATE5']for r in v),CMm5=sum(r['CMm5']for r in v))for R in ['K','W']}
 write(D/'A_POWER.json',dict(passed=True,power=power,replicates=reps,labels=dict(labels),corners=corners,scope='879 measured high/low whole-tuple donor alternative; paired stratified; only K_SUFFICES gated; pilot rows not main data'))
 # Clean actual path and inherited real fault cases replay through882 finalizer.
 ps=list(lines(G/'controls/part0/packets.jsonl'));assert finalize(ps,'A')['error']is None
 faults={}
 for q in lines(ROOT/'results/naming_window_20261102/generated/fault_fixtures.jsonl'):
  kw=dict(selection_rows=[dict(stage='confirmation')])if q['fault']=='selection_reads_confirmation'else{}
  z=finalize(q['packets'],'A',**kw);assert z['label']=='FAILED_CONTROL';faults[q['fault']]=z['error']
 # Saved label fixtures exercise all live PartA labels with fixed first-match order.
 fx=read(ROOT/'results/naming_window_20261102/generated/label_fixtures.json')['A'];branches={}
 for name in ['FAILED_CONTROL','INCOMPLETE','TAPE_ONLY','K_SUFFICES','W_NEEDED','TAPE_MIXED']:
  q=fx[name];got=decide(q['primitives'],'A',**q['flags']);assert got==name;branches[name]=got
 write(D/'A_CONTROLS.json',dict(passed=True,clean_packets=len(ps),faults=faults,branches=branches));write(D/'A_PRE_MAIN.json',dict(passed=True,power=power,protocol_sha256=sha(D/'PROTOCOL.json'),code={p.name:sha(p)for p in D.iterdir()if p.suffix in ['.py','.cpp','.cjs']},controls='A_CONTROLS.json',fresh_seeds=BASES['mainA']));checkpoint('A_power_controls_complete',power=power)
if __name__=='__main__':run()
