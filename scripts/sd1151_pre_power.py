"""Exposed full-size adapter/null/scorer checks before fresh power seeds."""
from sd1151_consumer import *
from sd1151_reference import reference,verify
from sd1151_nulls import strict_null
from sd1151_free import free_local
import sd1151_readability as lm

def main():
 clock('pre_power_before');lm.prepare();rows=[]
 names=[r['id'] for r in read(R/'TAXONOMY1151.json')['secondary']]
 for index,name in enumerate(names):
  for case in range(6):
   seed=1151091000+100*index+case;key=draw(name,seed);rng=random.Random(seed+1);pt=[[rng.randrange(27) for _ in range(n)] for n in L];ct=encode(name,key,pt);assert reference(name,key,pt)==ct
   if name[:2] in ('C_','E_') or (name.startswith('CK_') and name not in ('CK_PT_LAST','CK_PT_TAIL4','CK_PT_SUM')):
    out=consumer(name,ct,5);assert out['status']=='SAT';assert reference(name,out['key'],out['plaintext'])==ct
   rows.append(dict(id=name,seed=seed,characters=1027,physical=True))
 z=read(G/'witnesses/T_LINEAR_G_NAT.json');null,cert=strict_null(z['ciphertext'],1151099900);out=consumer('T_LINEAR',null,15);assert out['status']=='UNSAT';write(G/'development_null.json',dict(ciphertext=null,certificate=cert));write(R/'PRE_POWER1151.json',dict(status='PASS',full_key_packets=len(rows),reencrypted_characters=1027*len(rows),rows=rows,strict_null=cert,strict_null_output=out,scorer=pin(R/'READABILITY1151.json')))
 new=[]
 for name in ('N_WORD','N_BIGRAM'):
  r=free_local(name,seconds=10);new.append(dict(id=name,**r));print('WORD_FREE',name,r,flush=True)
 write(R/'SOURCE_SUPPLEMENT1151.json',dict(status='COMPLETE',rows=new,qualification='Supplemental exact witness checks only, after earlier capped source queries. Earlier CAP receipts remain in SOURCESAT1151 until final consolidation; no capped call is regraded as exhaustive. No planted recovery seed was used.'))
 # Correct statistical wording for fixed book stratification without changing the zero-event bound.
 d=read(R/'CONDITIONING_PRICE1151.json');eps=math.sqrt(math.log(40)/(2*128))
 for r in d['rows']:
  k=r['no_double_successes'];n=r['n']
  if 0<k<n:
   r['initial_binomial_no_double_interval']=r['no_double_probability_interval95'];ci=[max(0,k/n-eps),min(1,k/n+eps)];r['no_double_probability_interval95']=ci;r['no_double_price_bits_interval95']=[-math.log2(ci[1]),-math.log2(ci[0]) if ci[0]>0 else None]
 d['interval_qualification']='Books were stratified32draws/book. Zero-success full-contract bounds remain valid by AM-GM: P(no successes)<= (1-mean_p)^128. Nonextreme no-double proportions use95%Hoeffding bounds for independent, possibly nonidentical Bernoulli draws; the original binomial summaries are retained alongside. Exact opening prices are separate necessary-event bounds. No statistical signal is claimed.';write(R/'CONDITIONING_PRICE1151.json',d)
 clock('pre_power_complete',full_key_packets=len(rows));print('PRE_POWER_PASS',flush=True)
if __name__=='__main__':main()
