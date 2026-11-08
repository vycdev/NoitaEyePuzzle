"""Replay sealed puzzle outputs and regenerate only exposed synthetic packets."""
from m107_1211_common import *
from m107_1211_clock import encode,replay,resultkey,draw
from m107_1211_sources import source_packet

def main():
 clock('final_physical_replay');rows=[];reg=[]
 for sealpath in sorted(R.glob('SEAL_*.json')):
  s=read(sealpath)
  if not s.get('output'):continue
  assert pin(ROOT/s['input']['path'])==s['input'];assert pin(ROOT/s['output']['path'])==s['output'];o=read(ROOT/s['output']['path']);spec=read(ROOT/s['input']['path'])
  if o['status']!='SAT':continue
  c=spec['config'];pt=o['plaintext'];key=resultkey(o);assert replay(c,key,o['sigma'],pt)==spec['ct'];assert encode(c,key,o['sigma'],pt)==spec['ct'];rows.append(dict(tag=sealpath.stem[5:],cells=sum(map(len,pt)),physical_reencryption=True,output=s['output']))
 for p in sorted((G/'answers').glob('*.json')):
  if not p.name.startswith(('pilot_','gate_')):continue
  a=read(p);pt,prov=source_packet(a['language'],a['source_seed'],book=a['book']);key,sig=draw(a['key_seed'],a['config']);assert pt==a['plaintext']and prov==a['provenance']and key==a['key']and sig==a['sigma'];assert encode(a['config'],key,sig,pt)==a['ciphertext'];reg.append(dict(tag=p.stem,source_seed=a['source_seed'],key_seed=a['key_seed'],book=a['book'],all_fields_seed_replayed=True))
 from m107_1211_models import replay as oldreplay
 contrasts=[]
 for p in sorted((G/'answers').glob('contrast[0-9].json')):
  a=read(p);assert oldreplay(a['config'],a['key'],a['sigma'],a['plaintext'])==a['ciphertext'];contrasts.append(dict(tag=p.stem,cells=1027,scalar_physical_reencryption=True))
 dump('REPLAY1211',dict(utc=utc(),status='PASS',returned_full_keys=len(rows),returned_cells=sum(r['cells']for r in rows),rows=rows,synthetic_seed_regeneration=reg,contrast_replays=contrasts,implementation='Scalar literal rank counts, analytic first24vowel sum, declared public integer coordinate table, literal body chart power and shared naming; compared with a separate cached encoder. Never imports C++ solver or fits an Eye key.',fresh_credit=False))
 clock('final_replay_complete')
if __name__=='__main__':main()
