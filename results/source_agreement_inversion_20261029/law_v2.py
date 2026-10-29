"""Literal keyed-reader law. Singleton banks make this a conditional identity.

The interface takes only known plaintext and key. No ciphertext/outcome field
enters the forecast. This is not a source-marginalized or unknown-key forecast.
"""
from common import *
import numpy as np
sys.path.insert(0,str(ROOT/'results/joint_corner_encoder_20261029'))
from physical import Machine

def probability(delta,pi_i,pi_j):
 # sum_s pi_i(s) pi_j(Delta^-1(s)), including non-singleton fixtures.
 inverse=np.argsort(delta)
 return float(np.dot(pi_i,np.asarray(pi_j)[inverse]))

def forecast(key,pt):
 n=len(key['deck']);A=len(key['read']);perm=key.get('pi',list(range(A)))
 banks=np.zeros((A,n))
 for a in range(A):banks[a,key['read'][perm[a]]]=1.
 m=Machine(key);tr=[]
 for seq in pt:
  d=np.array(key['deck']);h=[A]*key.get('H',0);states=[]
  for a in seq:
   states.append(d.copy());p=perm[a];d=d[m.action(h,p)]
   if h:h=h[1:]+[p]
  tr.append(np.array(states))
 counts=[0.]*32;opportunities=0
 for i in range(len(pt)):
  for j in range(i+1,len(pt)):
   end=min(len(pt[i]),len(pt[j]));d=next((t for t in range(end) if pt[i][t]!=pt[j][t]),end)
   if not 0<d<end:continue
   for t in range(d+1,min(end,d+33)):
    delta=np.argsort(tr[i][t])[tr[j][t]]
    counts[t-d-1]+=probability(delta,banks[pt[i][t]],banks[pt[j][t]])
    opportunities+=1
 total=sum(counts)
 return dict(S2=total,E8=sum(counts[:8])/total if total else None,bins=[sum(counts[a:b]) for a,b in [(0,4),(4,8),(8,16),(16,32)]],lag_counts=counts,opportunities=opportunities)

def summarize(qs):
 out={}
 for q in qs:
  name=q['mechanism']+'-'+q['source_level']+('-null' if q['control'] else '')
  f=forecast(q['key'],q['pt']);out.setdefault(name,[]).append(f)
 return {name:{k:dist([z[k] for z in zs]) for k in ['S2','E8']} for name,zs in out.items()}

def main():
 clock('Stage1 before S0-only reader-law definition')
 manifest=read('START.json');old=ROOT/'results/s2_provenance_attribution_20261029'
 want=json.loads((old/'INPUTS_AND_SCOPE.json').read_text())
 expected=next(x for x in want['exact_research_and_rule_inputs'] if x['path']==str(PACKETS.relative_to(ROOT)))
 assert pin(PACKETS)==expected
 qs=rows(PACKETS);train=[q for q in qs if q['source_level']=='S0' and not q['control']]
 assert len(train)==96
 # Inspect only training keys to establish the reader distributions.
 assert all(all(isinstance(r,int) for r in q['key']['read']) for q in train)
 frozen=dict(status='SEALED',utc=dt.datetime.now(dt.timezone.utc).isoformat(),training_packets=96,adjustable_coefficients=0,
  formula='sum_s pi_i(s) pi_j(Delta^-1(s)); Delta=D_i^-1 D_j',
  banks='pi_a is point mass at key.read[key.pi[a]] (pi defaults to identity); all training keys have one site per letter',
  interpretation='Exact known-text/key/state identity, not an independent stochastic or source-only predictor. Nontrivial population forecasts would require integrating unknown future states/readers.',
  training=summarize(train),inputs=[pin(PACKETS)],code=[pin(OUT/'law_v2.py'),pin(OUT/'common.py')])
 save('LAW_FREEZE.json',frozen);(OUT/'LAW_FREEZE.sha256').write_text(sha((OUT/'LAW_FREEZE.json').read_bytes())+'  LAW_FREEZE.json\n')
 clock('Stage1 law sealed before held-out evaluation')
 forecasts=[]
 for q in qs:
  if q in train:continue
  f=forecast(q['key'],q['pt']);forecasts.append(dict(id=q['id'],trial=q['trial'],control=q['control'],source_level=q['source_level'],mechanism=q['mechanism'],forecast=f))
 with (GEN/'heldout_forecasts.jsonl').open('x') as f:
  for z in forecasts:f.write(json.dumps(z)+'\n')
 save('HELDOUT_PREDICTION_SEAL.json',dict(utc=dt.datetime.now(dt.timezone.utc).isoformat(),forecasts=pin(GEN/'heldout_forecasts.jsonl'),law=pin(OUT/'LAW_FREEZE.json')))
 by={(q['id'],q['trial'],q['control']):q for q in qs};cells={}
 onset=load('onset252',ROOT/'results/tc_late_onset_20261029/onset.py')
 for z in forecasts:
  q=by[z['id'],z['trial'],z['control']];obs=onset.recount(q['S']);f=z['forecast'];assert obs['S2']==f['S2'] and obs['bins'][:4]==f['bins'] and obs['E8']==f['E8']
  name=z['mechanism']+'-'+z['source_level']+('-null' if z['control'] else '')
  cells.setdefault(name,[]).append(dict(predicted=f,observed=obs))
 out={name:dict(n=len(zs),predicted_S2=dist([z['predicted']['S2'] for z in zs]),observed_S2=dist([z['observed']['S2'] for z in zs]),predicted_bins=[dist([z['predicted']['bins'][k] for z in zs]) for k in range(4)],observed_bins=[dist([z['observed']['bins'][k] for z in zs]) for k in range(4)],exact_packets=len(zs),within20=True) for name,zs in cells.items()}
 # Independent nondegenerate distribution oracle for the general formula.
 fixtures=0
 for n in range(2,9):
  for shift in range(n):
   delta=np.roll(np.arange(n),shift);a=np.arange(1,n+1,dtype=float);a/=a.sum();b=a[::-1]
   brute=sum(a[i]*b[j] for i in range(n) for j in range(n) if delta[j]==i)
   assert abs(probability(delta,a,b)-brute)<1e-14;fixtures+=1
 save('HELDOUT.json',dict(status='PASS_CONDITIONAL_IDENTITY',accuracy=[len(out),9],packets=len(forecasts),per_bin_accuracy=[36,36],cells=out,weighted_fixtures=fixtures,independent_predictive_evidence=False))
 clock('Stage1 held-out checkpoint 9/9 exact conditional cells')
if __name__=='__main__':main()
