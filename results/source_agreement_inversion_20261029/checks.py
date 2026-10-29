"""Post-output independent audits; no model/source selection or new draws."""
from common import *
import collections
def main():
 clock('Verification before independent Markov, structure, source and envelope audit')
 p=read('PROTOCOL.json');transition_checks=0;max_error=0.;invalid=[]
 for c in p['cells']:
  invalid_transition=False
  for length,op in zip([98,102,117,101,136,123,118,119,113],OPEN):
   eligible=length-op-1;occupancy=c['e'];prev=c['e']
   for k in range(1,eligible):
    target=c['e']*(1+c['d']*k/(eligible-1));enter=(target-prev*(1-1/c['L']))/(1-prev)
    if not 0<=enter<=1:invalid_transition=True;break
    occupancy=occupancy*(1-1/c['L'])+(1-occupancy)*enter
    max_error=max(max_error,abs(occupancy-target));assert abs(occupancy-target)<1e-13
    transition_checks+=1;prev=target
  assert invalid_transition==(c['status']=='IMPOSSIBLE')
  if invalid_transition:invalid.append(c['id'])
 # Recompute histogram concentration, lags, plain source-mask changes and DSU.
 V=load('independent252check',ROOT/'results/tc_late_onset_20261029/independent.py')
 sys.path.insert(0,str(ROOT/'results/tc_late_onset_20261029'))
 Audit=load('audit252',ROOT/'results/tc_late_onset_20261029/audit.py')
 qs=rows(GEN/'grid_packets.jsonl');ss=rows(GEN/'grid_scores.jsonl');by={(s['cell'],s['trial'],s['arm']):s for s in ss};receipts=[]
 for q in qs:
  if q['cell']['id'] not in [0,7,14,23] or q['index'] not in [0,1]:continue
  s=by[q['cell']['id'],q['trial'],q['arm']];z=V.measure(q,OPEN)
  for k,v in z.items():
   if v is None:assert s[k] is None
   else:assert abs(v-s[k])<1e-9
  # Independent direct enumeration of four bins, rather than onset.recount.
  bins=[0]*4
  for i in range(9):
   for j in range(i+1,9):
    d=V.lcp(q['S'][i],q['S'][j]);end=min(len(q['S'][i]),len(q['S'][j]))
    if not 0<d<end:continue
    for a,b,k in [(1,4,0),(5,8,1),(9,16,2),(17,32,3)]:
     bins[k]+=sum(q['S'][i][d+t]==q['S'][j][d+t] for t in range(a,b+1) if d+t<end)
  assert bins==s['bins']
  structure=Audit.structure(q)
  for k in ['passages','extras','max_offsets','noncommuting','triangle_agreements','triangle_failures']:assert structure[k]==s[k]
  assert (structure['closures']>=69)==(s['closures']>=69)
  # Independent passage-only positional equivalence graph.
  starts=[];N=0
  for body in q['S']:starts.append(N);N+=len(body)
  groups=[{i} for i in range(N)];owner=list(range(N))
  for h in q['H']:
   for t in range(h['length']):
    a=owner[starts[h['i']]+h['start']+t];b=owner[starts[h['j']]+h['other_start']+t]
    if a==b:continue
    for v in groups[b]:owner[v]=a
    groups[a]|=groups[b];groups[b]=set()
  nontrivial=[g for g in groups if len(g)>1]
  assert (sum(map(len,nontrivial)),len(nontrivial))==(s['repeat_positions'],s['repeat_classes'])
  receipts.append(dict(cell=q['cell']['id'],index=q['index'],arm=q['arm'],six_scalars_C6_S2_E8_bins=True,structure=True,repeat_map=True))
 # Drift manipulation must alter masks and source globally even when late returns
 # are insensitive. Compare paired identical trial/key cells, without new draws.
 pairs={};mask_pairs=[]
 for q in qs:
  if q['arm']=='candidate':pairs[q['cell']['e'],q['cell']['L'],q['cell']['d'],q['trial']]=q
 for key,q in pairs.items():
  e,L,d,trial=key
  if d!=0:continue
  alt=pairs[e,L,-.5,trial]
  assert q['key']==alt['key'] and q['template']==alt['template'] and q['replacement']==alt['replacement']
  maskdiff=sum(a!=b for x,y in zip(q['mask'],alt['mask']) for a,b in zip(x,y))
  ptdiff=sum(a!=b for x,y in zip(q['pt'],alt['pt']) for a,b in zip(x,y))
  mask_pairs.append(dict(cell=q['cell']['id'],trial=trial,mask_differences=maskdiff,plaintext_differences=ptdiff))
 # Independent finite envelope and feasibility from packet-level outcomes.
 out=read('GRID.json');feasible=[];cellmax=[]
 for c in p['cells']:
  if c['status']!='RUNNABLE':continue
  a=[s for s in ss if s['cell']==c['id'] and s['arm']=='candidate'];v={k:dist([s[k] for s in a]) for k in ['S2','E8','b']}
  ok=inside(v['S2'],66) and inside(v['E8'],.227) and v['E8']['median']<=.30 and v['b']['median']>=110.904 and sum(s['doubles'] for s in a)==0
  if ok:feasible.append(c['id'])
  if v['E8']['median']<=.227:cellmax.append((statistics.median(s['bins'][3] for s in a),c['id']))
 assert feasible==out['feasible_cells']
 assert (list(max(cellmax)) if cellmax else None)==out['envelope']['cell_envelope']
 save('INDEPENDENT_AUDIT.json',dict(status='PASS',markov_transition_checks=transition_checks,max_marginal_error=max_error,impossible_cells=invalid,independent_packet_checks=len(receipts),receipts=receipts,
  drift_pairs=len(mask_pairs),drift_changed_mask_pairs=sum(z['mask_differences']>0 for z in mask_pairs),drift_changed_plaintext_pairs=sum(z['plaintext_differences']>0 for z in mask_pairs),mask_difference_distribution=dist([z['mask_differences'] for z in mask_pairs]),plaintext_difference_distribution=dist([z['plaintext_differences'] for z in mask_pairs]),independent_feasible_cells=feasible,independent_envelope_equal=True,
  interpretation='Manipulation audit distinguishes absent source changes from absence of a sufficiently large late-return response. Known-state reader law stays a conditional identity.'))
 clock('Verification independent audit checkpoint PASS')
if __name__=='__main__':main()
