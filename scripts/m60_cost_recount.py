"""Independent whole-domain recount of all16-shard cost decisions."""
from m60_common import *
from m60_recount import physical,recensus
from m60_source import natural,BOOKS

def main():
 checkpoint('stage5_before_independent_cost_recount');begin=time.monotonic();rows=[]
 for mi,old in enumerate(read(R/'COST.json')['rows']):
  m=old['model'];index=1000+mi;src=natural(98,934010100+index);pt=src['plaintext'];rng=random.Random(934011100+index)
  for group,starts in [([0,1,2],[45,48,51]),([3,4,5,6,7,8],[42,44,46,48,50,52])]:
   text,_=BOOKS[98].choose(34,False,rng,());passage=[ABC.index(c) for c in text]
   for b,s in zip(group,starts):pt[b][s:s+34]=passage
  rng=random.Random(934031000+mi);ns=81 if m=='E5' else 27;key=[rng.randrange(ns),rng.randrange(27),rng.randrange(1,83),rng.randrange(83)]
  ct=physical(m,key,pt);re=recensus(dict(model=m,ciphertext=ct),[]);sums=[0]*12;allc=[];elapsed=0
  expected_stats=['named_domain_covered','inverse_trials','full_legal','ngram_rejected','ngram_passed','time_cap','capacity_cap','legal_xor64','legal_sum64','internal_streams','repeated_plaintext_agreement_keys','reserved']
  for j in range(16):
   out=read(G/'controls'/f'{m}_cost{j}.json');assert out['naming_range']==[6806*j//16,6806*(j+1)//16]
   assert out['status']=='EXHAUSTIVE';elapsed+=out['seconds'];allc.extend((tuple(c['key']),digest(c['plaintext'])) for c in out['candidates'])
   for i,k in enumerate(expected_stats):
    if i==7:sums[i]^=out['stats'][k]
    else:sums[i]=(sums[i]+out['stats'][k])%(1<<64)
  assert sums==re['stats'];assert sorted(allc)==sorted((tuple(c['key']),digest(c['plaintext'])) for c in re['candidates'])
  assert sums[0]==ns*27*6806 and abs(elapsed-old['whole_domain_seconds'])<1e-12
  label='COST_READY' if elapsed<=120 else 'GATE_TOO_BIG';assert old['label']==label
  rows.append(dict(model=m,label=label,domain=sums[0],inverse_trials=sums[1],full_legal=sums[2],exact_ngram_key_text_set_agrees=True,complete_stats_and_fingerprints_agree=True,measured_16_shard_seconds=elapsed,independent_whole_domain_seconds=re['seconds'],no_worst_case_bound=True))
 write(R/'COST_RECOUNT.json',dict(pass_recount=True,rows=rows,seconds=time.monotonic()-begin));charge('stage5_cost_full_recount',time.monotonic()-begin);checkpoint('stage5_cost_recount_complete',models=3)
if __name__=='__main__':main()
