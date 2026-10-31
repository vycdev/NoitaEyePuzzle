from core752 import *
from site752 import relocate,seed,closure_stats,site_counts

def fast_filter(wanted):
 # Exact equivalent of750 chronological closure filter, with reversible one-edge UF.
 # Every accepted state is conflict-free/run24-free; only a newly joined component can change it.
 u=graph(ES,True);accepted=[];lost=[]
 for h in sorted(wanted):
  a,b=Geo.siteedge(h);ra,rb=u.root(a),u.root(b)
  if ra==rb:accepted.append(h);continue
  lo,hi=min(ra,rb),max(ra,rb);u.p[hi]=lo
  # No path-compressing calls until the proposal is committed, so rollback is exact.
  def root(x):
   while u.p[x]!=x:x=u.p[x]
   return x
  conflict=any(root(OFF[i]+fork(i,j))==root(OFF[j]+fork(i,j)) for i,j in Geo.PAIRS)
  run24=False
  if not conflict:
   for i,j in Geo.PAIRS:
    run=0
    for t in range(fork(i,j)+1,min(L[i],L[j])):
     run=run+1 if root(OFF[i]+t)==root(OFF[j]+t) else 0
     if run>=24:run24=True;break
    if run24:break
  if conflict or run24:u.p[hi]=hi;lost.append(dict(site=h,reason='CONFLICT' if conflict else 'RUN24'))
  else:accepted.append(h)
 return accepted,lost

def make_plan(w,family,trial):
 original=S.getplan(w,'SITES')
 if family=='SITES':return original
 if family=='PERMUTED':
  if w==4:return S.getplan(4,'PERMUTED')
  return Geo.plan(w,'PERMUTED')
 wanted=relocate(original['sites'],family,seed('placement',trial,w,family));selected,lost=fast_filter(wanted)
 return dict(w=w,placement=family,sites=selected,wanted=len(wanted),realized=len(selected),inside32=sum(t-fork(i,j)<=32 for i,j,t in selected),lost=lost,lost_fraction=len(lost)/len(wanted),status='FEASIBLE',requested_counts=site_counts(wanted),realized_counts=site_counts(selected))

def controls():
 # Rehearse optimized exact closure filter against unedited750 for three deterministic small packets.
 out=[]
 for z in range(3):
  h=relocate([(0,1,t) for t in range(25,40)]+[(6,8,t) for t in range(30,38)],'BIN',seed('filtercontrol',z))
  a,lost=fast_filter(h);b=Geo.plan(0,'CONTROL',h);assert a==b['sites'];assert [x['reason'] for x in lost]==[x['reason'] for x in b['lost']];out.append(dict(packet=z,sites=len(a),rejected=len(lost)))
 save('PLACEMENT_FILTER_CONTROL.json',dict(status='PASS',equivalent_to750=out))

def placement_label(comparisons):
 def hit(family):return all(comparisons[m+'/'+family]['median']>=15 and comparisons[m+'/'+family]['p']<.01 for m in ('K0','R_6_3'))
 if hit('BIN') and hit('SHIFT'):return 'J_GAP_REAL'
 if hit('PERMUTED') and not hit('BIN') and not hit('SHIFT'):return 'J_GAP_DERANGEMENT'
 return 'J_GAP_NONE'

def placement():
 clock('stage4_before');t0=time.monotonic();controls();jj=[];plans=[]
 for w in (2,4):
  for family in ('SITES','PERMUTED','BIN','SHIFT'):
   for t in balanced(752400000,128):
    plan=make_plan(w,family,t);prefix=f'{family}_w{w}__';q=dict(trial=t,stage='placement',w=w,placement=family,machines=['K0','R_6_3'],null=False,cell_prefix=prefix)
    if family not in ('SITES',) and not(family=='PERMUTED' and w==4):
     # Per-block lookup name prevents collisions in unedited getplan.
     q['placement']=family+'_'+str(t);plan=dict(plan,placement=q['placement']);q['plan']=plan
    q['plan_record']=dict(family=family,w=w,trial=t,wanted=plan['wanted'],realized=plan['realized'],shortfall=1-plan['realized']/plan['wanted'],flag=(1-plan['realized']/plan['wanted'])>.05,counts=site_counts(plan['sites']),requested_counts=plan.get('requested_counts',site_counts(plan['sites'])),plaintext=closure_stats(plan['sites'],detail=True));plans.append(q['plan_record']);jj.append(q)
 save('PLACEMENT_PLANS.jsonl_MANIFEST.json',dict(plans=len(plans),requested_rule='BIN/SHIFT relocate expandedSITES plan preserving numberbeforeclosure; SHIFT not lag quotas'))
 rr,meta=run('placement',jj,max(1,1800-(time.monotonic()-t0)-120));save('PLACEMENT_TABLES.json',stats(rr));comparisons={};allcomp={}
 for w in (2,4):
  for m in ('K0','R_6_3'):
   a=[r for r in rr if r['id']==f'SITES_w{w}__'+m]
   for family in ('PERMUTED','BIN','SHIFT'):
    b=[r for r in rr if r['id']==f'{family}_w{w}__'+m];d={f:delta(a,b,f) for f in ('J','R','M','S2')}
    for k,(lo,hi) in enumerate(BINS):d['bin'+str(k)]=delta([dict(r,ct=sum(r['lag'][lo-1:hi])) for r in a],[dict(r,ct=sum(r['lag'][lo-1:hi])) for r in b],'ct')
    for f in FLOORS:d[f]=delta(a,b,f)
    allcomp[f'{m}/w{w}/{family}']=d
    if w==4:comparisons[m+'/'+family]=d['J']
 # Plaintext-only geometry summaries are published before cipher interpretation.
 geometry={}
 for w in (2,4):
  for family in ('SITES','PERMUTED','BIN','SHIFT'):
   v=[p for p in plans if p['family']==family and p['w']==w];geometry[f'{family}/w{w}']=dict(n=len(v),wanted=qs([p['wanted'] for p in v]),realized=qs([p['realized'] for p in v]),flagged_over5percent=sum(p['flag'] for p in v),MERGES=qs([p['plaintext']['MERGES'] for p in v]),largest=qs([p['plaintext']['largest_nonopening'] for p in v]),histograms=[p['plaintext']['class_histogram'] for p in v],realized_pair_bins={key:qs([p['counts'].get(key,0) for p in v]) for key in sorted(set(k for p in v for k in p['counts']))})
 save('PLACEMENT_GEOMETRY.json',geometry);save('PLACEMENT_RESULT.json',dict(label=placement_label(comparisons),comparisons=allcomp,primary_w4=comparisons,plaintext_explanation='Compare MERGES, largest and histogram before interpreting J. BIN preserves pair/bin quotas before closure; SHIFT preserves circular runs and pair counts, deliberately not lag quotas.',shortfall_flags={k:v['flagged_over5percent'] for k,v in geometry.items()}));save('STAGE4_CHECKPOINT.json',dict(status='PASS',seconds=time.monotonic()-t0,limit=1800,label=placement_label(comparisons)));clock('stage4_checkpoint')
if __name__=='__main__':placement()
