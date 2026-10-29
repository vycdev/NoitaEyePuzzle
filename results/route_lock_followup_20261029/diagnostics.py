"""Supplied-key descriptive mechanism accounting; does not alter frozen metrics."""
import collections, hashlib, json, math, sys
from pathlib import Path
OUT=Path(__file__).resolve().parent;ROOT=OUT.parents[1]
sys.path.insert(0,str(ROOT/'scripts'))
import marathon8b_card_20261029 as C
C.OUT=OUT;C.GEN=OUT/'generated'
def main():
 C.checkpoint('mechanism_supplement_before')
 groups=collections.defaultdict(list)
 for x in (C.GEN/'mechanism_packets.jsonl').open():q=json.loads(x);groups[q['id']].append(q)
 result={}
 for ident,qs in groups.items():
  noncommuting=cyclic_nc=cyclic_opportunities=noncyclic_pairs=0;tail24=tail8=0
  for q in qs:
   rows=q['mechanism']['rows'];tail24+=sum(x['tail'] is not None and x['tail']['remaining']>=24 for x in rows);tail8+=sum(x['tail'] is not None and x['tail']['remaining']>=8 for x in rows)
   for i,h in enumerate(q['H']):
    f=dict(h['arrows'])
    for j in range(i):
     z=q['H'][j]
     if C.exact_ae(h) and C.exact_ae(z):continue
     g=dict(z['arrows']);fails=opps=0
     for x in f.keys()&g.keys():
      u=g.get(f[x]);v=f.get(g[x])
      if u is not None and v is not None:opps+=1;fails+=u!=v
     if rows[i]['cyclic'] and rows[j]['cyclic']:cyclic_nc+=fails;cyclic_opportunities+=opps
     elif fails:noncyclic_pairs+=1
     noncommuting+=fails
  assert cyclic_nc==0
  result[ident]=dict(proved_tails_ge24=tail24,proved_tails_ge8=tail8,all_noncommuting_failures=noncommuting,predicted_sigma_pair_failures=cyclic_nc,predicted_sigma_pair_comparison_opportunities=cyclic_opportunities,map_pairs_with_failure_and_at_least_one_not_predicted_sigma=noncyclic_pairs)
 # Upper bounds for only parameters actually used in these encoders.
 logfact=math.lgamma(84)/math.log(2);bits={}
 for ident in ['S01','S02']:
  bits[ident]={}
  for lang,A in [('en',27),('fi',30)]:
   mechanical=(2 if ident=='S01' else 1)*logfact+A*math.log2(82)+math.log2(83)
   bits[ident][lang]=dict(mechanical_parameter_encoding_upper_bits=mechanical,after_exact_h0_output_label_gauge_upper_bits=mechanical-math.log2(83),ciphertext_key_bits_recovered_in_this_study=0)
 # Exact finite queue witness: equal repeated requests never coalesce.
 def update(queue,a):
  locks=0
  for g in queue:
   if g>=0:locks|=(1<<g)|(1<<((g+1)%8))|(1<<((g+7)%8))
  route=a%8;return tuple((*queue[1:],-1 if locks&(1<<route) else route))
 a=(-1,-1,-1);b=(-1,-1,0);cycle=[];initial=(a,b)
 for t in range(4):
  assert a!=b;cycle.append(dict(t=t,left=a,right=b));a,b=update(a,0),update(b,0)
 assert (a,b)==initial
 # S02 legal ordinary-letter a=0, step=82 gives combined increment d=0.
 p,q=0,1;previous=[]
 for t in range(2):
  emit=lambda old:0+int(0<=old<=0)
  previous.append(dict(t=t,left_previous=p,right_previous=q,left_output=emit(p),right_output=emit(q)));p,q=emit(p),emit(q)
 assert (p,q)==(0,1)
 C.save('MECHANISM_SUPPLEMENT.json',{'descriptive_only':True,'frozen_whole_passage_metric_unchanged':True,'encoders':result,'key_bits':bits,
  'key_bit_scope':'Conservative encoding upper bounds, not entropy or cryptanalytic work factors. S01 uses L,P,step,h; S02 uses L,step,h. Generated seed/warp/punch/init and S02 P are unused and excluded. h0 is exactly absorbed into L; equivalences and unused portions may reduce bounds further. No fitted key or attacker lower bound established.',
  'S01_nonconvergent_queue_witness':{'request_repeated':0,'period':4,'paired_cycle':cycle,'scope':'Reachable grant/deny queues never coalesce; refutes universal finite lock-state synchronization, not arbitrary relabelling of a single repeated-symbol stream.'},
  'S02_nonconvergent_exclusion_witness':{'ordinary_letter':0,'legal_step':82,'combined_increment':0,'period':2,'paired_cycle':previous,'scope':'Previous-output normalized states alternate and do not converge under the predicted phase relabelling; a different transposition can still explain this constant-letter stream.'}})
 C.checkpoint('mechanism_supplement_after')
if __name__=='__main__':main()
