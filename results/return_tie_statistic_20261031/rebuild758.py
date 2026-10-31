import sys,pathlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from model758 import *
from legality758 import minimum_remove
from stage4_758 import eye_map

def main():
 t0=time.monotonic();clock('all_table_rebuild_before');d=G/(sys.argv[1] if len(sys.argv)>1 else 'empty_rebuild');d.mkdir(exist_ok=False);done=[]
 def check(name,value):
  save(name,value,d);assert objsha(load(d/name))==objsha(load(P/name)),name;done.append(dict(table=name,sha256=sha(d/name),canonical_equal=True))
 cells=collections.defaultdict(list)
 for r in stream(G/'saved_rows.jsonl'):cells[r['cell']].append(r)
 check('CONFOUND_TABLES.json',dict(status='REPORT_ONLY',cells={k:summarize(v)for k,v in sorted(cells.items())}));del cells
 old=load(M/'CLUSTERS.json')['rows']
 def oldstats(v):return summarize([dict(r,events=r['true_returns']+r['accidental_returns'],t=r['true_returns']/(r['true_returns']+r['accidental_returns']))for r in v])
 r0=[r for r in old if r['group']=='R0'];pr=[r for r in old if r['group']=='prose'];check('READINGS_1_TO_3.json',dict(prose=oldstats(pr),R0=oldstats(r0),R0_55plus=[dict(trial=r['trial'],events=r['true_returns']+r['accidental_returns'],share=r['cluster_share'])for r in r0 if r['true_returns']+r['accidental_returns']>=55]))
 bands=load(P/'ALLOCATION.json')['bands'];cells=collections.defaultdict(list)
 for r in stream(G/'fresh/rows.jsonl'):cells[r['cell']].append(r)
 tab={k:summarize(v)for k,v in cells.items()};real={k:dict(n=sum(inband(r,bands)for r in v),low=sum(r['t']<=.35 and inband(r,bands)for r in v),high=sum(r['t']>=.60 and inband(r,bands)for r in v))for k,v in cells.items()}
 check('MATCHED_CELLS.json',dict(cells=tab,bands=bands,realized=real,physical_characters=sum(len(v)for v in cells.values())*1027));del cells
 allrows=list(stream(G/'feature_rows.jsonl'));data=[r for r in allrows if inband(r,bands)];models={};predictions={};gates={};comps={}
 splits=[('machine/'+m,lambda r,m=m:r['machine']!=m)for m in MACHINES]+[('placement/'+f,lambda r,f=f:r['family']!=f)for f in('BIN','SHIFT','PERMUTED','PROSE')]
 for name,accept in splits:
  model=choose([r for r in data if fold(r)==0 and accept(r)]);models[name]=model;held=[]
  for r in data:
   if fold(r)!=1:continue
   z=decorated(r);z['estimate']=float(np.mean(score(model,r['X'])));held.append(z)
  gout={};cout={}
  for machine in([name.split('/')[1]]if name.startswith('machine/')else MACHINES):
   cal=[r for r in held if r['machine']!=machine];res=residual_interval([r['t']-r['estimate']for r in cal]);cr=residual_interval([r['t']-r['cluster_share']for r in cal]);ev=[]
   for r in held:
    if r['machine']!=machine or(name.startswith('placement/')and r['family']not in(name.split('/')[1],'STRICT_R0','R0')):continue
    z=copy.deepcopy(r);z['estimate_lower'],z['estimate_upper']=interval(z['estimate'],res);z['cluster_share_lower'],z['cluster_share_upper']=interval(z['cluster_share'],cr);z['residual_source_machines']=sorted(set(r['machine']for r in cal));ev.append(z)
   gout[machine]=dict(**gate(ev),residual_interval=res,calibration_n=len(cal));cout[machine]=dict(**gate(ev,'cluster_share'),residual_interval=cr,calibration_n=len(cal));predictions[name+'/'+machine]=ev
  gates[name]=gout;comps[name]=cout
 check('MODELS.json',models);check('GATES.json',dict(score=gates,cluster_share=comps,bands=bands,matching_only=True))
 # Rebuild simulation/SE tables to an empty destination, using frozen rows/state.
 import power758,auc_boot758
 def destsave(n,x,base=None):save(n,x,d)
 power758.save=destsave;auc_boot758.save=destsave;power758.power(predictions,gates);auc_boot758.auc_boot(predictions)
 for name in('POWER.json','AUC_TRIAL_STANDARD_ERRORS.json'):
  assert objsha(load(d/name))==objsha(load(P/name)),name;done.append(dict(table=name,canonical_equal=True,sha256=sha(d/name)))
 scores=load(P/'SITE_SCORES.json');ev=scores['events'];pp=scores['probabilities_by_fit'];groups={'pooled':list(range(len(ev))),'E1W1':[k for k,e in enumerate(ev)if tuple(e['site'][:2])==(0,1)],'E4E5':[k for k,e in enumerate(ev)if tuple(e['site'][:2])==(6,8)],'rest':[k for k,e in enumerate(ev)if tuple(e['site'][:2])not in((0,1),(6,8))]};groups.update({'bin'+str(b):[k for k,e in enumerate(ev)if e['bin']==b]for b in range(5)});results={}
 for group,ix in groups.items():
  out={};means=[]
  for name,vals in pp.items():
   v=float(np.mean([vals[k]for k in ix]))if ix else None
   if name.startswith('machine/'):means.append(v)
   for m,g in gates[name].items():
    lo,hi=interval(v,g['residual_interval']);out[name+'/'+m]=dict(estimate=v,lower=lo,upper=hi,calibration_n=g['calibration_n'])
  results[group]=dict(n=len(ix),estimate=float(np.mean(means)),lower=min(v['lower']for v in out.values()),upper=max(v['upper']for v in out.values()),heldout_fits=out,interval_scope='Whole-block conformal residuals reused for subgroup; subgroup coverage unvalidated'if group!='pooled'else'Widest union over frozen heldout fits')
 tails={};lowq={};highq={};pooled=results['pooled']
 for m in MACHINES:
  key='machine/'+m+'/'+m;rr=predictions[key];low=[r['estimate']for r in rr if r['t']<=.35];high=[r['estimate']for r in rr if r['t']>=.6];lowq[m]=float(np.quantile(low,.975))if low else 1.;highq[m]=float(np.quantile(high,.025))if high else 0.;v=pooled['heldout_fits'][key]['estimate'];tails[m]=dict(heldout_fit_eye=v,low_n=len(low),high_n=len(high),low_q975=lowq[m],high_q025=highq[m],midrank_low=(sum(x<v for x in low)+.5*sum(x==v for x in low))/len(low)if low else None,midrank_high=(sum(x<v for x in high)+.5*sum(x==v for x in high))/len(high)if high else None)
 eye=dict(estimate=pooled['estimate'],lower=pooled['lower'],upper=pooled['upper'],low_q975=lowq,high_q025=highq)
 check('EYE_ESTIMATES.json',dict(groups=results,tails=tails,eye=eye,conditional='Synthetic fitted event classifier; unusable as evidence if gate fails',point_estimate='Mean of three leave-machine-out event probabilities; widest interval over all heldout fits binds'))
 # Rebuild site-score aggregation from the single stored feature evaluation.
 rebuilt=[]
 for k,e in enumerate(ev):
  p=float(np.mean([pp['machine/'+m][k]for m in MACHINES]));rebuilt.append(dict(e,score=p))
 by={tuple(h):r for r in rebuilt for h in r['aliases']};ss=[r['site']for r in scores['sites']];sites=[dict(site=h,event=by[tuple(h)]['event'],score=by[tuple(h)]['score'])for h in ss]
 check('SITE_SCORES.json',dict(conditional_on_model=True,evidence_for_single_letter=False,feature_names=FEATURES,one_Eye_feature_pass=True,events=rebuilt,probabilities_by_fit=pp,sites=sites,site_count=len(ss),event_count=len(ev)))
 check('EYE_LEGALITY.json',{mode:minimum_remove(ss,eye_map(),mode)for mode in('triples','near')})
 saved=load(P/'SAVED_LEGALITY.json');tab={}
 for group in('prose','map_text','R0'):
  v=[r for r in saved['rows']if r['group']==group];tab[group]=dict(n=len(v),true_tie_alone_triple_rate=sum(r['true_alone_triples']for r in v)/sum(r['true_events']for r in v),triples={k:qs([r['triples'][k]for r in v])for k in('minimum','before','true_removed','accidental_removed')},near={k:qs([r['near'][k]for r in v])for k in('minimum','before','true_removed','accidental_removed')})
 check('SAVED_LEGALITY.json',dict(saved,tables=tab))
 selected=load(P/'EYE_LEGALITY.json')['near']['removed'];strata=collections.Counter((by[tuple(h)]['bin'],by[tuple(h)]['features'][10:13].index(1))for h in selected);stats={}
 for st,n in strata.items():
  num=den=trnum=0;block=[]
  for r in allrows:
   count=0
   for x,y in zip(r['X'],r['y']):
    if x[5+st[0]]and x[10+st[1]]and not y:num+=x[-2];trnum+=x[-1];den+=1;count+=x[-2]
   block.append(count)
  stats[str(st)]=dict(eye_removed_sites=n,accidental_events=den,accidental_gap_le2_rate=num/den if den else None,accidental_triple_rate=trnum/den if den else None,block_flag_counts=qs(block),blocks_at_least_eye=sum(c>=n for c in block),blocks=len(block),scope='NonSITES saved+fresh panel; raw sites and event units distinguished; no independence p-value')
 check('ACCIDENT_LEGALITY_CALIBRATION.json',dict(strata=stats,Eye_sites=selected,interpretation='Conditional geometry comparison; not a plaintext assertion. Same-cell event dependence prevents multiplying single-event rates.'))
 from exact_count_descriptive758 import table as exact_table
 if(P/'EXACT_COUNT_BALANCED_DESCRIPTIVE.json').exists():check('EXACT_COUNT_BALANCED_DESCRIPTIVE.json',exact_table())
 check('VERDICT.json',finalizer(next(iter(predictions.values())),eye))
 assert render(load(P/'VERDICT.json'))==(P/'VERDICT.txt').read_text()
 save('ALL_TABLES_REBUILD.json',dict(status='PASS',tables=done,empty_directory=str(d.relative_to(ROOT)),canonical_comparison='Sorted canonical JSON SHA256; parameters refit and gates rebuilt; Eye features reused from one sealed evaluation, not reread',seconds=time.monotonic()-t0));clock('all_table_rebuild_checkpoint')
if __name__=='__main__':main()
