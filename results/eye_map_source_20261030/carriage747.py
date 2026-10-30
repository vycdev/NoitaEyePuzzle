from study747 import *
dest=pathlib.Path(sys.argv[1]) if len(sys.argv)>1 else P
clock('late_descriptive_carriage_before')
rows=[]
for p in stream(G/'screen/packets.jsonl'):
 if p['placement']!='PROPORTIONAL':continue
 planned={(h['i'],h['j'],t) for h in p['runs'] for t in range(h['start'],h['start']+h['length'])}
 effective={(i,j,t) for i,j,t in planned if fork(i,j)<t<=fork(i,j)+32}
 source_equal=total=inside=0
 for i,j in itertools.combinations(range(9),2):
  f=fork(i,j)
  for t in range(f+1,min(f+33,L[i],L[j])):
   source_equal+=p['pt'][i][t]==p['pt'][j][t]
   hit=p['S'][i][t]==p['S'][j][t];total+=hit;inside+=bool(hit and (i,j,t) in effective)
 budget=collections.Counter((h['i'],h['j']) for h in [])
 for h in p['runs']:budget[h['i'],h['j']]+=h['length']
 rows.append(dict(trial=p['trial'],id=p['id'],machine=p['machine'],s=p['s'],realized_s=p['realized_s'],explicit_pairs_in_S2=len(effective),source_equal_pairs_in_S2=source_equal,S2=total,hits_at_explicit_pairs=inside,hits_elsewhere=total-inside,pair_budget={NAMES[i]+'/'+NAMES[j]:n for (i,j),n in budget.items()},source_hash=p['source_hash']))
with (G/'carriage_rows.jsonl').open('w') as f:
 for r in rows:f.write(json.dumps(r)+'\n')
by={}
for m in MACHINES:
 by[m]={}
 for s in DIALS:
  v=[r for r in rows if r['machine']==m and r['s']==s];k=sum(r['S2']>=66 for r in v);w=max(v,key=lambda r:r['S2'])
  by[m][str(s)]=dict(n=len(v),**{f:qs([r[f] for r in v]) for f in ('explicit_pairs_in_S2','source_equal_pairs_in_S2','hits_at_explicit_pairs','hits_elsewhere','S2')},at_least66=dict(count=k,exact95=cp(k,len(v))),witness_max=w,pair_budget_mean={NAMES[i]+'/'+NAMES[j]:statistics.mean(r['pair_budget'].get(NAMES[i]+'/'+NAMES[j],0) for r in v) for i,j in itertools.combinations(range(9),2)})
free_by_clock=[sum(t<L[i] and t>OPEN[i] and OFF[i]+t not in MAP_NODES for i in range(9)) for t in range(max(L))]
upper=sum(n//2 for n in free_by_clock)
save('CARRIAGE.json',dict(status='LATE_DESCRIPTIVE',scope='Post-screen requested capacity interpretation; no gates, selection, labels or values changed. Explicit source ties are not a causal attribution: hits at those positions need not have been caused by them.',geometry=dict(free_body_sites=sum(free_by_clock),pair_capacity_upper_ignoring_min_run_and_separators=upper,certified_200_feasible=True,maximum_not_proved=True,pair_free_intervals={NAMES[i]+'/'+NAMES[j]:v for (i,j),v in available().items()}),by_machine_dial=by),dest)
if dest==P:
 z=load(P/'CONTROL_CHECKLIST.json');z['late_descriptive']+=['CARRIAGE.json: all-clock budget versus32-lag effective ties, source coincidences, output hits at explicit ties, finite66 witnesses'];save('CONTROL_CHECKLIST.json',z)
clock('late_descriptive_carriage_checkpoint')
