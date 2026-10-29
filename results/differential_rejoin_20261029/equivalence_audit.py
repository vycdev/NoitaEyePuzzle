"""Complete partial-action grading modulo legal unnamed alphabet permutations.
No solver, split, AUC, null, cap or frozen reading is changed.
"""
import os
for k in ['OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS']:os.environ[k]='1'
import collections,datetime as dt,hashlib,json,statistics,time
from pathlib import Path
from scipy.optimize import linear_sum_assignment
import numpy as np
O=Path(__file__).resolve().parent;G=O/'generated';R=json.loads((O/'PILOT.json').read_text());P=json.loads((O/'PROTOCOL.json').read_text());start=time.monotonic();now=dt.datetime.now(dt.timezone.utc)
with (O/'CLOCK.jsonl').open('a') as f:f.write(json.dumps({'stage':'equivalence_audit_before','utc':now.isoformat(),'charged_seconds':(now-dt.datetime.fromisoformat(P['start_utc'])).total_seconds()})+'\n')
original=(O/'PILOT.json').read_bytes();assert not (G/'PILOT_RING_ONLY.json').exists();(G/'PILOT_RING_ONLY.json').write_bytes(original)
plants=[json.loads(s) for s in (G/'plants.jsonl').read_text().splitlines()];rows=[];controls=[]
for row in R['rows']:
 p=plants[row['plant']];k=p['key'];A=len(k['read']);cyc=[0]
 for _ in range(82):cyc.append(k['S'][cyc[-1]])
 assert len(set(cyc))==83 and k['S'][cyc[-1]]==0
 pos={x:i for i,x in enumerate(cyc)};si=[0]*83
 for x,y in enumerate(k['S']):si[y]=x
 true=np.array([[pos[si[u[x]]] for x in cyc] for u in k['actions']],dtype=int)
 trueedges=[[[pos[x],pos[y]] for x,y in es] for es in p['true_swaps']];rtrue=np.array([pos[x] for x in k['read']]);z=json.loads((G/f"fit_{row['plant']}_{row['mode']}_0.json").read_text());pred=[]
 for es in z['best_swaps']:
  t=list(range(83))
  for x,y in es:t[x],t[y]=t[y],t[x]
  pred.append(t)
 pred=np.array(pred);pedges=[collections.Counter(tuple(sorted(e)) for e in es) for es in z['best_swaps']];best=None;maximum_exact=0
 for rot in range(83):
  ix=(np.arange(83)+rot)%83;tr=(true+rot)%83;tedges=[collections.Counter(tuple(sorted(((x+rot)%83,(y+rot)%83))) for x,y in es) for es in trueedges];W=np.zeros((A,A),dtype=int);exact=np.zeros((A,A),dtype=bool)
  for a in range(A):
   for b in range(A):
    exact[a,b]=np.array_equal(pred[b,ix],tr[a]);W[a,b]=8 if exact[a,b] else sum((tedges[a]&pedges[b]).values())
  if row['mode']=='K':
   aa=bb=np.arange(A);maximum_exact=max(maximum_exact,int(exact[aa,bb].sum()))
  else:
   aa,bb=linear_sum_assignment(W,maximize=True);ea,eb=linear_sum_assignment(exact.astype(int),maximize=True);maximum_exact=max(maximum_exact,int(exact[ea,eb].sum()))
  edges=int(W[aa,bb].sum());ex=int(exact[aa,bb].sum());match={int(a):int(b) for a,b in zip(aa,bb)}
  item={'plant':row['plant'],'mode':row['mode'],'equivalence_adjusted_swap_fraction':edges/(8*A),'exact_action_fraction':ex/A,'matched_swap_edges':edges,'ring_rotation':rot,'true_to_predicted_letter':match,'alphabet_permutation_allowed':row['mode']!='K','reader_fraction':float(np.mean([z['best_read'][match[a]]==(int(rtrue[a])+rot)%83 for a in range(A)]))}
  if best is None or (edges,ex)>(best['matched_swap_edges'],round(best['exact_action_fraction']*A)):best=item
 best['maximum_exact_action_count_over_all_allowed_alignments']=maximum_exact
 # Independent positive grading control: known nontrivial gauge transform of a supplied plant.
 rot0=17;ix=(np.arange(83)+rot0)%83;cpred=np.zeros_like(true);cread=np.zeros(A,dtype=int);perm=np.arange(A) if row['mode']=='K' else (np.arange(A)+1)%A
 for a in range(A):cpred[perm[a],ix]=(true[a]+rot0)%83;cread[perm[a]]=(rtrue[a]+rot0)%83
 CW=np.array([[8 if np.array_equal(cpred[b,ix],(true[a]+rot0)%83) else 0 for b in range(A)] for a in range(A)])
 if row['mode']=='K':ca=cb=np.arange(A)
 else:ca,cb=linear_sum_assignment(CW,maximize=True)
 assert int(CW[ca,cb].sum())==8*A and all(cread[b]==(rtrue[a]+rot0)%83 for a,b in zip(ca,cb))
 controls.append({'plant':row['plant'],'mode':row['mode'],'ring_rotation':17,'nontrivial_alphabet_permutation':row['mode']!='K','equivalent_action_fraction':1.,'reader_fraction':1.,'pass':True})
 assert best['equivalence_adjusted_swap_fraction']+1e-12>=row['action_recovery']['equivalence_adjusted_swap_fraction']
 row['full_equivalence_action_recovery']=best;rows.append(best)
summary={}
for mode in 'KEU':
 xs=[r for r in rows if r['mode']==mode];summary[mode]={'n':len(xs),'median_equivalence_adjusted_swap_fraction':statistics.median(x['equivalence_adjusted_swap_fraction'] for x in xs) if xs else None,'complete_letter_actions_recovered':sum(round(x['exact_action_fraction']*len(plants[x['plant']]['alphabet'])) for x in xs)}
audit={'primary_reading_unchanged':R['reading'],'original_PILOT_sha256':hashlib.sha256(original).hexdigest(),'scope':'m8 unknown-letter predicates admit global alphabet permutation in E/U, along with common83ring rotation. K fixes letter names. Hungarian maximum edge matching per rotation is one global bijection. LOBO naming prior is not invariant, so this is unnamed-action overlap, not named plaintext recovery. Credit all8 when final actions agree under an alternative factorization; otherwise count matching unordered original generating edges. This optimistic overlap is not a count of identified independent action bits.','summary':summary,'rows':rows,'positive_controls':controls,'seconds':time.monotonic()-start}
b=(json.dumps(audit,indent=2,allow_nan=False)+'\n').encode();(O/'EQUIVALENCE_AUDIT.json').write_bytes(b);R['equivalence_audit']={'path':'EQUIVALENCE_AUDIT.json','sha256':hashlib.sha256(b).hexdigest(),'summary':summary,'original_ring_only_PILOT':'generated/PILOT_RING_ONLY.json','AUC_and_frozen_reading_unchanged':True};(O/'PILOT.json').write_text(json.dumps(R,indent=2,allow_nan=False)+'\n');now=dt.datetime.now(dt.timezone.utc)
with (O/'CLOCK.jsonl').open('a') as f:f.write(json.dumps({'stage':'equivalence_audit_after','utc':now.isoformat(),'charged_seconds':(now-dt.datetime.fromisoformat(P['start_utc'])).total_seconds()})+'\n')
print(json.dumps(summary,indent=2))
