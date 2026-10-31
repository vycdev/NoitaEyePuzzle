"""Independent admission roster and late descriptive precision supplements."""
from base775 import *
import decimal
from stages775 import load_rows
def roster(rr,stage):
 a=read(D/'MAIN_ALLOCATION.json');parentstage='main'if stage=='report'else stage;base=775200000 if parentstage=='main'else 775100000
 entries=[v for k in range(2)for v in read(G/parentstage/('part'+str(k))/'ADMITTED.json')];by={v['trial']:v for v in entries};assert len(by)==len(entries);assert sorted(v['ordinal']for v in entries)==list(range(len(entries)))
 for slot in range(2):
  vv=sorted((v for v in entries if v['ordinal']%2==slot),key=lambda v:v['ordinal']);assert all(v['index']%2==slot for v in vv);assert all(x['index']<y['index']for x,y in zip(vv,vv[1:]))
  dropped=list(rows(G/parentstage/('part'+str(slot))/'dropped.jsonl'));attempted={v['index']for v in vv}|{v['index']for v in dropped};assert attempted==set(range(slot,max(attempted)+1,2))
 if stage=='pilot':quotas=dict(R63_BX=256,K0_W1=256,K0_F1=256,R63_BX_NULL=64,R63_W2=256,K0_BX=256)
 elif stage=='main':quotas=dict(R63_BX=a['n'],K0_W1=a['n'],K0_F1=a['n'],R63_BX_NULL=a['null_n'],R63_W2=a['small_n'],K0_BX=a['small_n'])
 else:quotas=dict(R63_W1_BX=a['report_n'],TWIN41_BX=a['report_n'])
 for r in rr:
  v=by[r['trial']];assert r['trial']==base+r['index'];assert(r['index'],r['ordinal'])==(v['index'],v['ordinal']);assert r['language']==('en'if r['index']%2==0 else'fi');assert r['book']==S.book_for(r['index'])['book']
 for cell,quota in quotas.items():assert{r['trial']for r in rr if r['id']==cell}=={t for t,v in by.items()if v['ordinal']<quota},cell
 return dict(passed=True,stage=stage,accepted_parent_trials=len(entries),quotas=quotas,ordinal_shape=True,book_rotation=True,language_balance=True,no_candidate_skipped_without_logged_rejection=True,first_accepted_subsets=True)
def supplements():
 clock('late_audit_before');a=read(D/'MAIN_ALLOCATION.json');out={}
 for stage in ['pilot','main']:
  en=[v for k in range(2)for v in read(G/stage/('part'+str(k))/'ADMITTED.json')];drop=[v for k in range(2)for v in rows(G/stage/('part'+str(k))/'dropped.jsonl')]
  quotas=dict(R63_BX=256,K0_W1=256,K0_F1=256,R63_BX_NULL=64,R63_W2=256,K0_BX=256)if stage=='pilot'else dict(R63_BX=a['n'],K0_W1=a['n'],K0_F1=a['n'],R63_BX_NULL=a['null_n'],R63_W2=a['small_n'],K0_BX=a['small_n'])
  cells={}
  for cell,quota in quotas.items():
   for lang in ['all','en','fi']:
    present=[v for v in en if v['ordinal']<quota and(lang=='all'or(v['index']%2==0)==(lang=='en'))];failed=[v for v in drop if v['ordinal']<quota and(lang=='all'or(v['index']%2==0)==(lang=='en'))];n=len(present)+len(failed);cells[cell+'/'+lang]=dict(admitted=len(present),dropped=len(failed),attempted=n,drop_exact95=interval(len(failed),n),drop_share=len(failed)/n,causes=dict(collections.Counter(f['arm']for v in failed for f in v['failures'])))
  out[stage]=dict(total_admitted=len(en),total_dropped=len(drop),cells=cells)
 source_failed=any(g['drop_share']>.02 for k,g in out['main']['cells'].items()if k.endswith('/all'));assert source_failed==state()['source_failed'],'independent per-cell no-source ceiling differs from frozen pooled finalizer'
 save('SOURCE_FILTER_TABLES.json',dict(census=out,independent_per_primary_cell_ceiling=source_failed,agrees_with_sealed_source_state=True,language_splits_report_only=True))
 # Preserve exact binomial rational tails when the frozen floating renderer
 # underflows. The significance decisions are unchanged and remain exact at.01.
 z=read(D/'MAIN_TABLES.json');tails=[]
 with decimal.localcontext()as ctx:
  ctx.prec=60
  for contrast,events in z['comparisons'].items():
   for endpoint,p in events.items():
    for direction,w,l in [('p_R',p['n10'],p['n01']),('p_K',p['n01'],p['n10'])]:
     if p[direction]!=0:continue
     d=w+l;numerator=sum(math.comb(d,j)for j in range(w,d+1));value=decimal.Decimal(numerator)/(decimal.Decimal(2)**d);tails.append(dict(contrast=contrast,endpoint=endpoint,direction=direction,wins=w,losses=l,numerator=str(numerator),denominator_power_of_two=d,decimal60=str(value),native_float_underflow=True))
 save('EXACT_P_TAILS.json',dict(method='Exact integer sum C(discordances,j), j=wins..discordances, divided by2^discordances;60digit decimal rendering. Only native floating underflows need this supplement.',tails=tails,primary_decision_unchanged=True));save('SUPPLEMENTARY_ROSTERS.json',{s:roster(load_rows(s),s)for s in ['pilot','main','report']if(D/(s.upper()+'_TABLES.json')).exists()})
 old=list(rows(P772/'CLOCK.jsonl'));starts={v.get('folder'):v for v in old if v.get('stage')=='main_before'and str(v.get('folder','')).startswith('main')};ends={v.get('folder'):v for v in old if v.get('stage')=='main_complete'and str(v.get('folder','')).startswith('main')};saved={}
 for name in starts.keys()&ends.keys():
  s,e=starts[name],ends[name];saved[name]=dict(start=s['utc'],end=e['utc'],wall_seconds=(datetime.datetime.fromisoformat(e['utc'])-datetime.datetime.fromisoformat(s['utc'])).total_seconds(),counts=e.get('counts'),cohort_seconds=e.get('seconds'))
 save('772_CLOCK_RECOUNT.json',dict(classification='LATE_DESCRIPTIVE',weight=0,worker_spans=saved,supplied_observation=dict(blocks=20480,minutes=36),qualification='The allocation used the actual775 pilot rate, not the old observation or any doubled forecast. This old-clock reconstruction is report-only.'))
 checkpoint('late_audit');return dict(source_ceiling_agrees=True,underflow_tails=len(tails))
