"""Independent arithmetic replay from saved scalar vector; no receipt reload."""
from common887 import *
checkpoint('placement_replay_before')
P=read(D/'PLACEMENT.json');V=read(D/'EYE_RECEIPT_LOAD.json')['features'];M=read(D/'MODELS.json');F=read(D/'FREEZE.json')
rows=[r for t in ['SB3L','FSL']for r in lines(G/'main_test'/(t+'.jsonl'))];checks=[]
for setting in ['NAT','DOOR']:
 m=M[setting]['placeable'];assert m['names']==F['placeable'][setting]
 def logit(v):return m['w'][0]+math.fsum(w*(v[n]-mu)/sd for n,mu,sd,w in zip(m['names'],m['mean'],m['scale'],m['w'][1:]))
 eye={n:q['value']for n,q in V.items()};x=logit(eye)
 for text,q in P['settings'][setting]['placement'].items():
  h=q['bandwidth'];v=[r for r in rows if r['setting']==setting and(text=='pooled'or r['text']==text)];means=[]
  for y in [1,0]:
   vals=[math.exp(-.5*((x-logit(r['features']))/h)**2)for r in v if r['y']==y];means.append(math.fsum(vals)/len(vals))
  lr=math.log2(means[0]/means[1]);assert abs(lr-q['log2_LR'])<1e-10 and abs(x-q['score'])<1e-10
  checks.append(dict(setting=setting,text=text,logit_difference=abs(x-q['score']),LR_difference=abs(lr-q['log2_LR'])))
write(D/'PLACEMENT_REPLAY.json',dict(passed=True,checks=checks,actual_receipt_reloads=0,source='saved EYE_RECEIPT_LOAD.json scalar vector only',new_features_or_model_fits=0));checkpoint('placement_replay_complete')
