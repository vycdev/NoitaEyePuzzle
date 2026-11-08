"""Independent scalar replay and deterministic synthetic seed regeneration.

Never runs an R search or imports an Eye packet. Timing/return bytes are
preserved by hash; a historical wall time is not claimed byte-reproducible.
"""
from bp1206_common import *
from bp1206_models import *
from bp1206_sources import source_packet
from bp1206_selector import select

def main():
 clock('closeout_synthetic_replay');rows=[];chars=0;regenerated=[]
 for op in sorted((G/'outputs').glob('*.json')):
  if op.name.endswith('.seal.json')or op.name.startswith('selected_'):continue
  o=read(op)
  if not isinstance(o,dict)or o.get('status')!='SAT'or not all(k in o for k in ['key','tau','sigma','plaintext']):continue
  tag=op.stem
  if tag.startswith('eye_'):continue
  ip=G/f'inputs/{tag}.json'
  if not ip.exists():continue
  spec=read(ip);valid(o,spec['config'],spec['ct']);n=sum(map(len,o['plaintext']));chars+=n;rows.append(dict(tag=tag,characters=n,independent_physical_reencryption=True,return_commitment=pin(op)))
  q,s=select(o,spec['config'],spec['ct']);valid(q,spec['config'],spec['ct'])
 # Descriptors contain opaque answer commitments, never a plaintext oracle.
 # Only already completed paired pilot/tail cases are regenerated here.
 for p in sorted((G/'inputs').glob('descriptor_*.json')):
  d=read(p);tag=p.stem.removeprefix('descriptor_')
  if tag.startswith('pilot_'):
   name=tag.removeprefix('pilot_').rsplit('_',1)[0]
   if not(R/f'PILOT_OUTPUT_SEAL_{name}.json').exists():continue
  elif tag.startswith('tail_'):
   name=tag.removeprefix('tail_').rsplit('_',1)[0]
   if not(R/f'TAIL_OUTPUT_SEAL_{name}.json').exists():continue
  else:continue
  cfg=next(c for c in designs()if hashlib.sha256(json.dumps(c,sort_keys=True).encode()).hexdigest()==d['config_sha256']);pt,prov=source_packet(d['language'],d['seed'],book=d['book']);k,sig=draw(d['seed'],cfg);ct=encode(cfg,k,sig,pt);assert replay(cfg,k,sig,pt)==ct
  packet=dict(ct=ct);packetbytes=(json.dumps(packet,indent=2,sort_keys=True,allow_nan=False)+'\n').encode();assert hashlib.sha256(packetbytes).hexdigest()==d['packet']['sha256']
  answer=dict(config=cfg,key=k,sigma=sig,plaintext=pt,ciphertext=ct,seed=d['seed'],book=d['book'],language=d['language'],provenance=prov,packet_sha256=d['packet']['sha256']);answerbytes=(json.dumps(answer,indent=2,sort_keys=True,allow_nan=False)+'\n').encode();assert hashlib.sha256(answerbytes).hexdigest()==d['answer']['sha256'];regenerated.append(dict(tag=tag,seed=d['seed'],exact=True))
 for p in read(R/'PINS1206.json')['pins']:assert pin(ROOT/p['path'])==p,('HISTORICAL_PIN_DRIFT',p['path'])
 f=read(R/'DECODER_FREEZE1206.json')
 for p in f['pins']+[f['engine']]:assert pin(ROOT/p['path'])==p,('DECODER_PIN_DRIFT',p['path'])
 dump('REPLAY1206',dict(status='PASS',SAT_returns=len(rows),raw_return_characters=chars,rows=rows,seed_replays=regenerated,Eye_imports=0,R_searches=0,historical_and_frozen_pins_preserved=True));print('REPLAY PASS',len(rows),chars,len(regenerated),'0Eyeimports/0Rsearches',flush=True)
if __name__=='__main__':main()
