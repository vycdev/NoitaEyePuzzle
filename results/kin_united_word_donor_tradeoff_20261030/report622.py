"""One actual aggregate/test/export path, used for controls, pilot, main and rebuild."""
import json,pathlib,collections,hashlib,math
import numpy as np
from scipy import stats
P=pathlib.Path(__file__).resolve().parent
ARMS=['T-E','U-C-E','U-W-E','T-S','U-C-S','U-W-S'];FAMS=['K0','LF4-TC6']
LANG=['vocab_complete_fraction','vocab_edge_fraction','vocab_pair_fraction','donor_word_fraction','donor_bounded_word_fraction','donor_pair_fraction']
RET=['S2','E8','background','designated_share','role_E1W1_share','role_E4E5_share','Lmax']
COST=['largest_component','changed_positions','implied_extra_equalities','proposal_overwrites','intra_span_conflicts','donor_retries','links_retained','layout_rejections']
GRAPH=['passages','extras','closures','noncommuting','triangle_agreements','max_offsets']
JOINT=['five_floor_joint','six_floor_joint','return_corner','corner_five','corner_six']
METRICS=LANG+RET+['cost.'+k for k in COST]+['graph.'+k for k in GRAPH]+['floor.'+k for k in GRAPH]+JOINT+['occ'+str(i) for i in range(5)]
def canon(x):return json.dumps(x,sort_keys=True,separators=(',',':'),allow_nan=False)
def save(p,x):p.write_text(json.dumps(x,indent=2,sort_keys=True,allow_nan=False)+'\n')
def get(r,k):
 if k in LANG:return r['language_metrics'][k]
 if k.startswith('cost.'):return r['source_audit'][k[5:]]
 if k.startswith('graph.'):
  if k=='graph.closures' and r['graph']['closure_status']!='EXACT':return None
  return r['graph'][k[6:]]
 if k.startswith('floor.'):return r['floor_hits'][k[6:]]
 if k.startswith('occ'):return r['occupancy_rates'][int(k[3:])]
 return r[k]
def paired_test(x):
 a=np.asarray(x,dtype=float);n=a.shape[-1]
 if n<2:return {'mean':float(a.mean()) if n else None,'p':None,'n':n}
 avg=a.mean(axis=-1);se=a.std(axis=-1,ddof=1)/math.sqrt(n);stat=np.divide(np.abs(avg),se,out=np.where(avg==0,0.,np.inf),where=se!=0);p=2*stats.t.sf(stat,n-1)
 if a.ndim==1:return {'mean':float(avg),'p':float(p),'n':n}
 return {'mean':avg,'p':p,'n':n}
def wilson(h,n):
 z=1.959963984540054;p=h/n;den=1+z*z/n;half=z*math.sqrt(p*(1-p)/n+z*z/(4*n*n));center=p+z*z/(2*n);return [(center-half)/den,(center+half)/den]
def band(a):
 x=sorted(v for v in a if v is not None);return [x[max(0,math.ceil(len(x)*p)-1)] for p in [.025,.5,.975]] if x else None

def table(rows,failures,trials):
 out={'planned_blocks':len(trials),'trials':trials,'completed_packets':len(rows),'failed_packets':len(failures),'failures':failures,'empty_main':not rows,'groups':{}}
 for family in FAMS:
  for arm in ARMS:
   rr=[r for r in rows if r['family']==family and r['arm']==arm];metrics={}
   for k in METRICS:
    v=[get(r,k) for r in rr];defined=[float(x) for x in v if x is not None];metrics[k]={'n_defined':len(defined),'n_unknown':sum(x is None for x in v),'mean':sum(defined)/len(defined) if defined else None,'bands':band(v)}
   totals={k:sum(r['language_metrics'][k] for r in rr) for k in ['vocab_complete_n','vocab_complete_d','vocab_edge_n','vocab_edge_d','vocab_pair_n','vocab_pair_d','donor_word_n','donor_word_d','donor_bounded_word_n','donor_pair_n','donor_pair_d']}
   out['groups'][family+'/'+arm]={'n':len(rr),'missing_ids':sorted(set(trials)-{r['trial'] for r in rr}),'languages':dict(collections.Counter(r['language'] for r in rr)),'books':dict(collections.Counter(str(r['book']) for r in rr)),'metrics':metrics,'language_totals':totals,'floor_counts':{k:{'true':sum(r['floor_hits'][k] is True for r in rr),'false':sum(r['floor_hits'][k] is False for r in rr),'unknown':sum(r['floor_hits'][k] is None for r in rr)} for k in GRAPH},'joint_counts':{k:{'true':sum(r[k] is True for r in rr),'false':sum(r[k] is False for r in rr),'unknown':sum(r[k] is None for r in rr)} for k in JOINT},'occupancy_counts':[band([r['occupancy_counts'][i] for r in rr]) for i in range(5)],'actual_occupancy_exposures':[sorted(set(r['occupancy_denominators'][i] for r in rr)) for i in range(5)],'closure_status':dict(collections.Counter(r['graph']['closure_status'] for r in rr)),'closure_observed_lower_bound_bands':band([r['graph']['closures'] for r in rr]),'closure_numeric_contrasts':'EXACT counts only; AT_LEAST/UNKNOWN values are retained lower bounds, excluded from exact-count differences and listed with missing/unknown IDs'}
 return out

def differences(rows,family,which,left,right,metric,language=None):
 rr=[r for r in rows if r['family']==family and (language is None or r['language']==language)];a={r['trial']:r for r in rr if r['arm']==left+'-'+which};b={r['trial']:r for r in rr if r['arm']==right+'-'+which};ids=sorted(set(a)&set(b));valid=[t for t in ids if get(a[t],metric) is not None and get(b[t],metric) is not None]
 return valid,[float(get(a[t],metric))-float(get(b[t],metric)) for t in valid],a,b

def contrasts(rows,trials):
 out={}
 for family in FAMS:
  for which in ['E','S']:
   for left,right in [('U-W','U-C'),('U-W','T'),('U-C','T')]:
    for language in [None,'en','fi']:
     key='/'.join([family,which,left+'-'+right,language or 'pooled']);result={}
     expected=[t for t in trials if language is None or ('en' if t%9<3 else 'fi')==language]
     for metric in METRICS:
      ids,d,a,b=differences(rows,family,which,left,right,metric,language);r=paired_test(d);missing=sorted(set(expected)-set(ids));r.update(ids=ids,missing_or_unknown_ids=missing,planned_n=len(expected))
      if d:
       seed=622314159+int(hashlib.sha256((key+'/'+metric).encode()).hexdigest()[:8],16);rng=np.random.default_rng(seed);x=np.asarray(d);means=x[rng.integers(0,len(x),size=(10000,len(x)))].mean(axis=1);r['paired_block_bootstrap95']=np.quantile(means,[.025,.975]).tolist()
      else:r['paired_block_bootstrap95']=None
      bounded=metric in LANG or metric in JOINT or metric.startswith('floor.') or metric.startswith('occ') or metric in ['E8','background','designated_share','role_E1W1_share','role_E4E5_share']
      limit=1 if bounded else 1152 if metric=='S2' else None
      r['missing_unknown_mean_bounds']=[(sum(d)-limit*len(missing))/len(expected),(sum(d)+limit*len(missing))/len(expected)] if limit is not None and expected else None
      if metric in JOINT or metric.startswith('floor.'):
       r['gained_ids']=[t for t in ids if get(a[t],metric) is True and get(b[t],metric) is False];r['lost_ids']=[t for t in ids if get(a[t],metric) is False and get(b[t],metric) is True]
      result[metric]=r
     out[key]=result
 return out

def compact(r):
 z={k:v for k,v in r.items() if k!='pairs'};z['pair_rows']=[[x['lcp'],x['hits'],x['opportunities']] for x in r['pairs']];z['language_metrics']={k:v for k,v in r['language_metrics'].items() if k!='offer_target_counts'};return z

def export(rows,failures,trials,prefix,dest=P):
 for family in FAMS:
  for which in ['E','S']:
   rr=[compact(r) for r in rows if r['family']==family and r['arm'].endswith('-'+which)];(dest/(prefix+'ROWS_'+family+'_'+which+'.json')).write_text(canon(rr)+'\n')
 t=table(rows,failures,trials);c=contrasts(rows,trials);save(dest/(prefix+'TABLES.json'),t);save(dest/(prefix+'CONTRASTS.json'),c);return t,c

def reload_rows(prefix,dest=P):
 out=[]
 for family in FAMS:
  for which in ['E','S']:
   for x in json.loads((dest/(prefix+'ROWS_'+family+'_'+which+'.json')).read_text()):
    rr=x.pop('pair_rows');x['pairs']=[dict(zip(['i','j','lcp','hits','opportunities'],[i,j]+v)) for (i,j),v in zip(__import__('itertools').combinations(range(9),2),rr)];out.append(x)
 return out

def fmt(x,digits=4):return 'UNKNOWN' if x is None else f'{x:.{digits}f}'
def estimate(r):
 ci=r.get('paired_block_bootstrap95');return fmt(r['mean'])+(' ['+', '.join(fmt(x) for x in ci)+']' if ci else '')
def markdown(t,c,pilot,result,support=None):
 lines=['# United kin and passage word-donor trade-off — step 622','',f"**{result['status']}**. Synthetic source-law experiment. No unknown readable text was sought or recovered; no Eye input or fitting, cipher SIGNAL, family exclusion, removed bits or recovery-gate credit.",'','WORD-PROJECT samples uniform occurrence-weighted complete-word spans of the exact passage length from the same normalized book, then projects their characters onto the frozen601 equality graph. Fixed components and earlier first-visit assignments win; single-character inequality retries remain unchanged. These projected passages are composites, not quotations. L=2 remains Eye-count-selected and was not recalibrated. Vocabulary membership is not grammatical or semantic language.','',f"Completed main packets: {t['completed_packets']} from {t['planned_blocks']} planned blocks; failures: {t['failed_packets']}. All denominators and missing/UNKNOWN IDs are retained in TABLES/CONTRASTS and rows. Language fractions use equal whole-block weights; the two families share each source and are not independent language replications.",'','|Family/arm|n|Complete vocabulary|Edge vocabulary|Donor word interval|Donor word with boundary|Donor adjacent pair|Final vocabulary pair|','|---|---:|---:|---:|---:|---:|---:|---:|']
 for key,g in t['groups'].items():
  m=g['metrics'];lines.append('|'+key+'|'+str(g['n'])+'|'+'|'.join(fmt(m[k]['mean']) for k in ['vocab_complete_fraction','vocab_edge_fraction','donor_word_fraction','donor_bounded_word_fraction','donor_pair_fraction','vocab_pair_fraction'])+'|')
 lines+=['','Primary paired WORD minus united CHAR; means and 10,000 whole-block bootstrap 95% intervals. Full pooled/EN/FI W–C, W–T and C–T contrasts for every metric, including floor lost/gained IDs and missing bounds, are in CONTRASTS.json.','', '|Family/layout/language|Vocabulary-token fraction Δ|Donor-word interval Δ|S2 Δ|E1/W1 share Δ|E4/E5 share Δ|','|---|---|---|---|---|---|']
 for family in FAMS:
  for which in ['E','S']:
   for lang in ['pooled','en','fi']:
    m=c['/'.join([family,which,'U-W-U-C',lang])];lines.append('|'+family+'/'+which+'/'+lang+'|'+'|'.join(estimate(m[k]) for k in ['vocab_complete_fraction','donor_word_fraction','S2','role_E1W1_share','role_E4E5_share'])+'|')
 lines+=['','|Family/arm|Largest component bands|Changed sites bands|Implied equalities bands|Mean proposal overwrites|Mean retries|','|---|---|---|---:|---:|']
 for key,g in t['groups'].items():
  m=g['metrics'];lines.append('|'+key+'|'+'|'.join(str(m['cost.'+k]['bands']) for k in ['largest_component','changed_positions','implied_extra_equalities'])+'|'+fmt(m['cost.proposal_overwrites']['mean'])+'|'+fmt(m['cost.donor_retries']['mean'])+'|')
 lines+=['','|Family/arm|S2 mean|E8 mean|Background mean|E1/W1 share|E4/E5 share|Five joint|Six joint|Return only|Corner five|Corner six|','|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|']
 for key,g in t['groups'].items():
  m=g['metrics'];lines.append('|'+key+'|'+'|'.join(fmt(m[k]['mean']) for k in ['S2','E8','background','role_E1W1_share','role_E4E5_share'])+'|'+'|'.join(str(g['joint_counts'][k]['true']) for k in JOINT)+'|')
 lines+=['','Every individual graph floor, historical sixth, closure status, all five occupancy bins with actual exposures, retained/omitted links and source failure denominator are in TABLES and per-block rows. The complete601 corner is pinned verbatim in PROTOCOL: S2∈[45,95], designated share≥.25, background≤.05, E8≤.30, occupancy1–4≤6/144 and5–8≥8/144, joined to five floors (18 passages,13 extras,69 closures,119 noncommuting,25 triangle agreements with zero conflicts); historical sixth additionally max offsets≥4. UNKNOWN closures stay UNKNOWN unless a known failed term settles the conjunction. Numeric closure differences use exact counts only; saturated AT_LEAST and capped UNKNOWN observations remain explicit lower bounds in rows/tables and receive no exact-count interval.','', 'Pilot and delivery: '+json.dumps(pilot,sort_keys=True), '', 'The shared pinned581 source/key factory and canonical passage discovery are reused. All measurements are task-owned; independent book normalization, boundaries, source constraints/provenance, lag recount, slow literal graph traversal and physical decode/re-encryption are verified. Eight balanced main blocks/all arms/families are regenerated into empty owned storage. Compact rows canonically rebuild tables, contrasts and report text. See CONTROLS, ARCHIVE_REPLAY, PILOT, REPLAY, REBUILD, FIXES, dependency pins, generated manifest and REPRODUCE for scope and exact commands.', '', 'A language improvement without E1/W1 improvement is a trade-off, not a source solution. Imposed source priors cannot supply independent evidence that the Eyes use these sources.']
 return '\n'.join(lines)+'\n'
