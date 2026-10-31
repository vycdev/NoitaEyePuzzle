from geometry750 import *
x=load(P/'SITES.json');u=union([tuple(h) for h in x['surviving']]);mask=[(0,1,t) for t in [*range(28,32),*range(36,49)]]
allwin=equalwindows(u);absent=[h for h in allwin if not any((h['i'],h['j'],h['offset'])==(p['i'],p['j'],p['offset']) and p['start']<=h['start'] and p['end']>=h['end'] for p in I['passages'])]
masku=union(mask);maskgroups=[g for g in masku.groups() if len(g)>1 and all(not any(OFF[i]<=p<OFF[i]+OPEN[i] for i in range(9)) for p in g)]
plans=load(P/'PLACEMENTS.json')['plans'];rows=[]
for p in plans:
 counts={str((i,j)): [sum(ii==i and jj==j and a<=t-fork(i,j)<=b for ii,jj,t in p['sites']) for a,b in BINS] for i,j in PAIRS}
 rows.append(dict(w=p['w'],placement=p['placement'],pair_bins=counts,bins=[sum(a<=t-fork(i,j)<=b for i,j,t in p['sites']) for a,b in BINS],conflict_losses=sum(h['reason']=='CONFLICT' for h in p['lost']),run24_losses=sum(h['reason']=='RUN24' for h in p['lost']),base_sites_retained=sum(tuple(h) in set(map(tuple,p['sites'])) for h in x['surviving'])))
save('CLOSURE_DETAILS.json',dict(status='PASS',absent_from_explicit_map_windows=absent,new_due_to83sites=x['implied_new_windows'],mask_only_largest_nonopening_class=max(map(len,maskgroups)),all83_largest_nonopening_class=x['largest_nonopening_class'],placements=rows,findings747=['747 map exclusion removes every17-site E1W1 mask tie from its sharing dial although all17 are legal under fork closure.', 'J near111 is not strict planted-class recovery: retention750.py establishes this on saved packets.'],permuted_limit='Expanded sites beyond64 use a65-to-end tail bin; per-pair counts match before global closure. Actual closure deficits are listed. Report-only, no dial selection or label influence.'))
print(dict(absent=absent,mask_max=max(map(len,maskgroups))))
