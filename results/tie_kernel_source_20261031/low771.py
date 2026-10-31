print('771_SAVED_LOW_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
from kernel771 import *
def run():
 clock('late_saved_low_before');lib=engine();aa=np.zeros((13,5,2,2,2),np.int64);tt=np.zeros((13,5,2,2),np.float64);n=0;meta=[];path=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle/results/clean_class_corner_20261031/generated/main/packets.jsonl')
 retired=None
 if(P/'KERNEL_LOW.json').exists()and any(x['id']!='K0_LOW_W1'for x in load(P/'KERNEL_LOW.json')['first_keys']):
  folder=G/'retired_low_label';folder.mkdir(exist_ok=True)
  for name in ['KERNEL_LOW.json','CAPACITY_LOW.json']:save(name,load(P/name),folder)
  retired=dict(path=str(folder.relative_to(ROOT)),kernel_hash=sha(folder/'KERNEL_LOW.json'),capacity_hash=sha(folder/'CAPACITY_LOW.json'))
 for q in stream(path):
  if q.get('control'):continue
  label=q.get('id','')+' '+q.get('machine','')
  if q.get('id')!='K0_LOW_W1'or q.get('w')!=1:continue
  k=q['key'];assert k['kind']=='K0'and k['d']==0 and'accepted_key_trial'in k
  if n==0:print('SAVED_LOW_SCHEMA',q['id'],q.get('machine'),q['w'],k['id'],flush=True)
  a,t=count(q,lib);aa+=a;tt+=t;n+=1
  if len(meta)<8:meta.append(dict(trial=q['trial'],id=q['id'],key_hash=digest(k),accepted_key_trial=k['accepted_key_trial'],language=q['language']))
  if n>=1024:break
 assert n==1024,(n,'prescribed saved LOW W1 stream')
 assert all(x['id']=='K0_LOW_W1'for x in meta)
 save('KERNEL_LOW.json',dict(status='LATE_DESCRIPTIVE',n=n,source=str(path),source_framing='Exact K0_LOW_W1 cell, distinct from F1 and the requested TWIN41 W2 sample; no pooling or verdict use',first_keys=meta,groups={'766/K0_LOW/W1':summarize(aa,tt)}))
 from capacity771 import run as capacity
 capacity(['K0_LOW'])
 if retired:
  from decision771 import seal
  r=load(P/'REPAIRS.json');r.setdefault('late_descriptive',[]).append(dict(event='LOW_CELL_LABEL',detail='w1 metadata also appears on766 F1. Provisional saved-low descriptor is retired; exact K0_LOW_W1 cell is now selected before its optional arithmetic. No original key draw, source selection, main power or primary metric depends on LOW.',retired=retired));save('REPAIRS.json',r);s=load(P/'CONTROL_LEDGER.json');s['repairs']=r;seal(s)
 clock('late_saved_low_checkpoint')
