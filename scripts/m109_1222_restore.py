"""Restore collided task-local synthetic witness bytes by their frozen hash.

No model result is regraded. Replays must reproduce the existing hash exactly.
The current contents of every shared task-local slot are restored afterwards.
"""
from m109_1222_common import *
import importlib
def restore():
 clock('closeout_witness_pin_replay');archive=G/'witness_archive';archive.mkdir(exist_ok=True);rows=[];originals={}
 for p in R.glob('TAIL_ADMISSION1222_*.json'):
  ix=int(p.stem.rsplit('_',1)[1]);rec=read(p);old=rec.get('physical',{}).get('artifact')
  if old is None:continue
  path=ROOT/old['path']
  if path.exists()and pin(path)['sha256']==old['sha256']:continue
  if ix<100:raise RuntimeError('UNEXPECTED_NONCACHE_PIN_MISMATCH')
  originals.setdefault(path,path.read_bytes()if path.exists()else None)
  modname='m109_1222_cache_run'if ix<200 else'm109_1222_cache_v2_run'if ix<300 else'm109_1222_cache_v3_run'
  mod=importlib.import_module(modname);ns=vars(mod).copy();ns['left']=lambda:9999.;defs(ROOT/('scripts/'+modname+'.py'),{'witness'},ns);d=read(R/f'TAIL_PROPOSAL1222_{ix}.json')['design'];new=ns['witness'](d,max(3,rec['physical']['seconds']*5+1));assert new['status']=='WITNESS';actual=pin(path);assert actual['sha256']==old['sha256'],(ix,old,actual)
  dest=archive/(old['sha256']+'.json');dest.write_bytes(path.read_bytes());rows.append(dict(proposal=ix,frozen_pin=old,archived_pin=pin(dest),byte_identical=True,regenerated_from_frozen_model_seed=True,reason='Task-localcache_witness_<order>slotwasreusedacrossprototypefamilies;receiptsandfrozenhashesremainunchanged.'))
 for p,data in originals.items():
  if data is None:p.unlink(missing_ok=True)
  else:p.write_bytes(data)
 # Resolve every synthetic physical witness, including ones already intact.
 for p in R.glob('TAIL_ADMISSION1222_*.json'):
  old=read(p).get('physical',{}).get('artifact')
  if old is None:continue
  path=ROOT/old['path'];dest=archive/(old['sha256']+'.json')
  assert(path.exists()and pin(path)['sha256']==old['sha256'])or(dest.exists()and pin(dest)['sha256']==old['sha256'])
 dump('WITNESS_PIN_RESTORATION1222',dict(utc=utc(),rows=rows,all_physical_witness_contents_resolve_by_frozen_hash=True,current_slot_contents_restored=True,preexisting_historical_artifacts_edited=False))
if __name__=='__main__':restore()
