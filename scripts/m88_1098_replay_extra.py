"""Replay development power nulls, exposed strict nulls and supplied-key seeds."""
from m88_1098_source import *
from m88_1098_independent import literal_encode

def main():
 clock('stage4_extra_replay_before');build_detectors();power=0;pilot=0;controls=0;checks=0
 for mi,r in enumerate(read(R/'SCREEN1098.json')['rows']):
  for c in r['cases']:
   d=read(ROOT/c['artifact']['path'])
   if d['null'] is None:continue
   child,cert=loose_block_null(d['ciphertext'],1098016000+100*mi+c['case']);assert child==d['null'] and canon(cert)==canon(d['null_receipt']);assert canon(independent_detect(child))==canon(d['null_hits']);power+=1;checks+=3
 for name in read(R/'PROPOSALS1098.json')['kept']:
  p=R/f'{name}_PILOT1098.json'
  if not p.exists():continue
  screen=next(r for r in read(R/'SCREEN1098.json')['rows'] if r['id']==name)
  for ci,c in enumerate(screen['cases'][:2]):
   d=read(ROOT/c['artifact']['path']);child,cert=make_null(d['recipe'],d['ciphertext'],1098036000+100*NAMES.index(name)+ci,truth=d['plaintext']);assert child==read(G/f'inputs/{name}_pilot_null{ci}.json')['ciphertext'];assert canon(cert)==canon(read(R/f'{name}_PILOT_NULLCERT{ci}_1098.json'));pilot+=1;checks+=2
 for fi,r in enumerate(read(R/'CONTROLS1098.json')['rows']):
  for c in r['supplied_key']:
   k=c['i'];rng=random.Random(1098023000+100*fi+k);key=rng.randrange(SIZES[NAMES.index(r['family'])]);m=member(r['family'],key);pt=[[rng.randrange(27) for _ in range(length)] for length in L];sig=list(range(83));rng.shuffle(sig);d=read(ROOT/c['control']['path']);assert m==d['recipe'] and pt==d['plaintext'] and sig==d['naming'] and literal_encode(m,pt,sig)==d['ciphertext'];controls+=1;checks+=4
 write(R/'SEED_REPLAY_EXTRA1098.json',dict(status='PASS',development_power_nulls=power,exposed_pilot_strict_nulls=pilot,supplied_key_controls=controls,checks=checks,no_eye_solver_replay=True));clock('stage4_extra_replay_complete',power_nulls=power,pilot_nulls=pilot,controls=controls);checkpoint('replay power nulls, exposed strict nulls and full-key control seeds')
if __name__=='__main__':main()
