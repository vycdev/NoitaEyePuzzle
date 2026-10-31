print('773_K0_ADAPTER_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
import sys;from pathlib import Path;sys.path.insert(0,str(Path(__file__).resolve().parent))
from common773 import *
B=Path('/Users/vycdev/code/NoitaEyePuzzle/results/clean_class_corner_20261031/generated/main/packets.jsonl')
with B.open() as f:
 for line in f:
  b=json.loads(line)
  if b.get('id')=='K0_W1' and b['index']==0:break
k=b['key'];n=len(k['S']);R=k['read'];print({v:k[v] for v in ['kind','family','m','d','H','guard','guard_universally_inactive','c']},flush=True)
checks={}
for v in ['pairs','core_pairs','tapes']:
 checks[v]=dict(shape=[len(k[v]),len(k[v][0])],first=k[v][0][:3])
for key in ['pairs','core_pairs']:
 matches=[]
 for j,ps in enumerate(k[key]):
  u=k['S'].copy()
  for x,y in ps:u[x],u[y]=u[y],u[x]
  matches.append(u==k['actions'][j])
 checks[key]['actions_matching']=sum(matches)
checks['reader_region']=set(R)<=set(k['regionF']);checks['no_double']=all(R[j] not in [u[r] for r in R] for j,u in enumerate(k['actions']));checks['region_len']=len(k['regionF']);checks['sites']=n
print(checks,flush=True);save('K0_ADAPTER_DIAGNOSTIC.json',checks)
