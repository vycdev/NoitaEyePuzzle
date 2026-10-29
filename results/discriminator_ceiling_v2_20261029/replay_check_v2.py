"""Run only in a fresh regeneration copy after study.py pilot."""
from common import *

def check():
 clock('Stage0 before exact replay comparison')
 old=ROOT/'results/discriminator_ceiling_20261029';expected=json.loads((old/'PILOT.json').read_text());actual=load('PILOT.json');values=[]
 for key,ss in expected['results'].items():
  for s,ks in ss.items():
   for kind,z in ks.items():
    observed=actual['results'][key][s][kind]['AUC']
    assert observed==z['AUC'],'REPLAY FAIL'
    values.append(dict(pair=key,block=s,learner=kind,AUC=observed))
 assert len(values)==20
 save('REPLAY.json',dict(passed=True,exact_AUC_matches=len(values),values=values))
 manifest=json.loads((old/'PILOT_CLOSED.json').read_text())['packets'];p=pin(G/'pilot_packets.jsonl')
 assert p['sha256']==manifest['sha256'] and p['bytes']==manifest['bytes'],'REPLAY FAIL'
 save('REPLAY_STREAM.json',dict(exact_packet_bytes=True,replay=p,original=manifest))
 save('INPUT_CLOSURE.json',dict(utc=dt.datetime.now(dt.timezone.utc).isoformat(),files=[pin(f) for f in load('ACCESS.json')['read_only_factory_and_corpus_allowlist']],feature_seal_unchanged=pin(O/'FEATURE_SEAL.json')['sha256']==pin(old/'FEATURE_SEAL.json')['sha256'],before_fresh_replicate_draws=not (G/'independent32_0_jobs.json').exists(),note='Complete declared read-only dependencies, including lazy marathon7; no factory or feature change.'))
 clock('Stage0 exact replay and full input closure checkpoint')

if __name__=='__main__':check()
