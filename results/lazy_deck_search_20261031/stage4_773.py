print('773_STAGE4_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
import sys;from pathlib import Path;sys.path.insert(0,str(Path(__file__).resolve().parent))
from native773 import *
from plant773 import truth
from independent773 import replay,lazy
from reducers773 import summarize
import statistics,hashlib
clock('stage4_before')
BULK=Path('/Users/vycdev/code/NoitaEyePuzzle/results/clean_class_corner_20261031/generated/main')
rows=[];selected=[]
# Read lane1 as a stream, no packet/key/source copies written to this clone.
with (BULK/'packets.jsonl').open() as f:
 for line in f:
  block=json.loads(line)
  if block.get('id')!='K0_W1' or block.get('control') or block.get('index',999)>7:continue
  selected.append((block,hashlib.sha256(line.encode()).hexdigest()))
  if len(selected)==8:break
assert len(selected)==8 and sum(b.get('language',b.get('lang'))=='fi' for b,h in selected) in [0,4]
for block,linehash in selected:
 k=block['key'];n=len(k['deck']);a=len(k['read']);m=len(k.get('core_pairs',k['pairs'])[0]);k={**k,'n':n,'a':a,'m':m,'pairs':k.get('core_pairs',k['pairs'])}
 F=k.get('F',k.get('regionF',k.get('class_sites')))
 if F is None:F=list(k['read'])+sorted(set(range(n))-set(k['read']))[:n//2-a]
 k['F']=F;p=dict(n=n,a=a,m=m,f=len(F),lengths=list(map(len,block['S'])))
 pk=dict(params=p,ciphertext=block['S']);assert legal(k,p);assert replay(k,block['pt'])==block['S']
 # Relabel initial cards to abstract site identities. Binding absorbs the original deck.
 for dose in [0,1,2,4,8,16,32,64,'random']:
  values=[];start=time.process_time()
  for i in range(16 if dose not in [0,'random'] else 1 if dose==0 else 16):
   seed=773800000+block['index']*10000+([0,1,2,4,8,16,32,64,'random'].index(dose))*100+i
   kk=k if dose==0 else randkey(p,seed) if dose=='random' else mutate(k,p,seed,dose,-1)
   x=Eval(pk).run(kk,beam=256);values.append(dict(seed=seed,D=x['D'],DL=x['DL'],nodes=x['nodes'],capped=x['capped'],exact=False))
  s=dict(cell='K0_W1',index=block['index'],book=block.get('book'),language='EN' if a==27 else 'FI',a=a,m=m,L=sum(p['lengths']),dose=dose,beam=256,lower_bound=True,**summarize(values),cpu=time.process_time()-start,line_sha256=linehash)
  s['evals_per_cpu_second']=len(values)/s['cpu'];rows.append(s);save('FULL_SIZE_ROWS.json',rows);print('FULL',block['index'],dose,s['DL']['median'],round(s['evals_per_cpu_second'],2),flush=True)
# N13 report-only, same frozen beam and perturbation units.
tag=749300000;pk=packet(tag);p=pk['params'];k=truth(tag)['key']
for dose in [0,1,2,4,8,16,32,64,'random']:
 values=[];start=time.process_time()
 for i in range(1 if dose==0 else 16):
  seed=773890000+[0,1,2,4,8,16,32,64,'random'].index(dose)*100+i;kk=k if dose==0 else randkey(p,seed) if dose=='random' else mutate(k,p,seed,dose,-1);x=Eval(pk).run(kk,beam=256);values.append(dict(seed=seed,D=x['D'],DL=x['DL'],nodes=x['nodes'],capped=x['capped'],exact=False))
 s=dict(cell='N13',tag=tag,dose=dose,beam=256,lower_bound=True,L=sum(p['lengths']),**summarize(values),cpu=time.process_time()-start);s['evals_per_cpu_second']=len(values)/s['cpu'];rows.append(s);save('FULL_SIZE_ROWS.json',rows)
# Cheap-check reach arithmetic in the stated ordered parameter representation.
n=83;a=27;m=16;units=a*m+1+a
B=read('ARITHMETIC.json')['rows'][-1]['without_labelling_ordered_recipe_upper_bits']
# Necessary basin volume fraction 2^-40; no Hamming metric equivalence assumed.
save('FULL_SIZE_REACH.json',dict(raw_ordered_parameter_bits=B,needed_basin_fraction=2.0**-40,needed_volume_bits=B-40,units=units,interpretation='2^40 independent cheap checks need hit probability at least2^-40 (63.2% success at that rate). A local slope must reach a basin of at least this prior mass; a count of 64 sequential accepted replacements is not a measured basin volume. Coordinate-gauge and factorization support counts are upper bounds, not entropy.',fullsize_blocks=8,balanced=4,beam_is_lower_bound=True))
clock('stage4_checkpoint')
