import sys
sys.dont_write_bytecode=True
"""Task-owned clock, exact gap/opening counters, reducers and production finalizer."""
import os
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','UV_THREADPOOL_SIZE'):os.environ[k]='1'
import pathlib,json,datetime,time,hashlib,collections,statistics,math
from fractions import Fraction
P=pathlib.Path(__file__).resolve().parent;ROOT=P.parents[1];G=P/'generated'
START=datetime.datetime.fromisoformat('2026-10-30T16:45:41.222686+00:00')
GAPS=tuple(range(2,65));SHORT=tuple(range(2,13));EYE=[5,9,26,11,12,12,11,18,11,10,7]
ARMS=('K0','R_6_3','IRREG_R6_3','IRREG_8_0','IRREG_6_1','IRREG_8_1')
DOSES=('IRREG_R6_3','IRREG_8_0','IRREG_6_1','IRREG_8_1')
ORDER=ARMS+tuple(a+'_NULL' for a in ARMS)
FLOORS={'passages':18,'extras':13,'closures':69,'noncommuting':119,'triangle_agreements':25}
WEIGHTS={'NO_LEGAL_ARM':{'Context':-2,'Letter-dependent':2},'ARM_STILL_LOCKED':{'Context':-2,'Letter-dependent':2},'LOCK_CARRIES_EDGE':{'Context':-4,'Letter-dependent':3,'Unknown':1},'EDGE_SHRINKS':{'Context':-2,'Letter-dependent':2},'EDGE_SURVIVES':{'Context':1,'Heavy':-1}}
def save(name,x,base=P):
 p=base/name;p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n')
def load(p):
 p=pathlib.Path(p);x=json.loads(p.read_text())
 if isinstance(x,dict) and x.get('_kind')=='cohort_table_index':
  out={}
  for name in x['_parts']:
   part=json.loads((p.parent/name).read_text());assert not(set(out)&set(part));out.update(part)
  assert len(out)==x['tables'];return out
 return x
def stream(p):
 with pathlib.Path(p).open() as f:
  for l in f:
   if l.strip():yield json.loads(l)
def sha(p):
 h=hashlib.sha256()
 with pathlib.Path(p).open('rb') as f:
  for b in iter(lambda:f.read(1048576),b''):h.update(b)
 return h.hexdigest()
def pin(p):p=pathlib.Path(p);return {'path':str(p),'bytes':p.stat().st_size,'sha256':sha(p)}
def save_partitioned(name,tables,base=P):
 prefix=name.removesuffix('_TABLES.json') if name.endswith('_TABLES.json') else name.removesuffix('.json');parts=[]
 for cohort in sorted({k.split('/')[0] for k in tables}):
  obj={k:v for k,v in tables.items() if k.split('/')[0]==cohort};groups=[(cohort,obj)]
  if len(json.dumps(obj,separators=(',',':')))>950000:
   groups=[(cohort+'_'+lang,{k:v for k,v in obj.items() if k.split('/')[2]==lang}) for lang in sorted({k.split('/')[2] for k in obj})]
  for tag,obj in groups:
   fn=prefix+'_'+tag+'.json';(base/fn).write_text(json.dumps(obj,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n');assert (base/fn).stat().st_size<1048576;parts.append(fn)
 save(name,{'_kind':'cohort_table_index','_parts':parts,'tables':len(tables),'note':'Disjoint cohort tables, numerical fields unchanged.'},base)

def clock(stage,delivery=False):
 now=datetime.datetime.now(datetime.timezone.utc);e=(now-START).total_seconds();r={'stage':stage,'utc':now.isoformat(),'awake_seconds':e,'remaining_seconds':14400-e}
 with (P/'CLOCK.jsonl').open('a') as f:f.write(json.dumps(r)+'\n')
 print(json.dumps(r),flush=True)
 if e>14400-(0 if delivery else 1500):raise TimeoutError('time reserve')
 return 14400-e-(0 if delivery else 1500)
def literal(S,gaps=GAPS):return [sum(s[i]==s[i+g] for s in S for i in range(max(0,len(s)-g))) for g in gaps]
def positions(S,gaps=GAPS):
 ix={g:i for i,g in enumerate(gaps)};out=[0]*len(gaps);top=max(gaps)
 for s in S:
  ps=collections.defaultdict(list)
  for i,x in enumerate(s):ps[x].append(i)
  for pp in ps.values():
   for j,a in enumerate(pp):
    for b in pp[j+1:]:
     d=b-a
     if d>top:break
     if d in ix:out[ix[d]]+=1
 return out
def opening(S,gaps=GAPS):
 ids={};nodes=[];mult=collections.Counter()
 for s in S:
  parent=0;ns=[]
  for x in s:
   k=(parent,x)
   if k not in ids:ids[k]=len(ids)+1
   parent=ids[k];ns.append(parent);mult[parent]+=1
  nodes.append(ns)
 removed=[];dedup=[];ro=[];do=[];within=[]
 for g in gaps:
  rem=0;r_opp=0;eq=set();allp=set();w=0
  for s,ns in zip(S,nodes):
   for i in range(max(0,len(s)-g)):
    hit=s[i]==s[i+g];shared=mult[ns[i+g]]>1
    if shared:w+=hit
    else:rem+=hit;r_opp+=1
    pair=(ns[i],ns[i+g]);allp.add(pair)
    if hit:eq.add(pair)
  removed.append(rem);dedup.append(len(eq));ro.append(r_opp);do.append(len(allp));within.append(w)
 return {'removed':removed,'dedup':dedup,'removed_opp':ro,'dedup_opp':do,'within_opening':within}
def ov(counts,gaps=SHORT):
 O=sum(v for g,v in zip(gaps,counts) if g%2);V=sum(v for g,v in zip(gaps,counts) if not g%2)
 return {'O':O,'V':V,'total':O+V,'Omega':O/(O+V) if O+V else None}
def cmpov(a,b):return (a[0]*(b[0]+b[1])>b[0]*(a[0]+a[1]))-(a[0]*(b[0]+b[1])<b[0]*(a[0]+a[1]))
def band(v,target=(60,72)):
 defined=[x for x in v if x[0]+x[1]];n=len(defined);low=sum(cmpov(x,target)<=0 for x in defined);high=sum(cmpov(x,target)>=0 for x in defined)
 p=min(1.,2*(1+min(low,high))/(n+1));return {'n':n,'undefined':len(v)-n,'lower_inclusive':low,'upper_inclusive':high,'two_sided':p,'OUT':n>=1024 and p<=.002,'rule':'2*min(inclusive lower, inclusive upper), add one / (n+1), capped at 1; integer cross-products'}
def scalar_rank(v,t):return {'n':len(v),'lower':(1+sum(x<=t for x in v))/(len(v)+1),'upper':(1+sum(x>=t for x in v))/(len(v)+1)}
def derive(r):
 r=r.copy();lag=r['lag'];opp=r['opportunities'];r['S2']=sum(lag[:32]);r['E8']=sum(lag[:8])/r['S2'] if r['S2'] else None
 r['occupancy']=[sum(lag[a:b])/sum(opp[a:b]) if sum(opp[a:b]) else None for a,b in ((0,4),(4,8),(8,16),(16,32),(32,64))]
 r['joint']=all(r[f]>=v and not(f=='closures' and r['closure_status']=='UNKNOWN') and not(f=='triangle_agreements' and r['triangle_failures']) for f,v in FLOORS.items())
 r['C5']=r['joint'] and r['doubles']==0 and 45<=r['S2']<=95 and r['occupancy'][0] is not None and r['occupancy'][0]<=6/144 and r['occupancy'][1]>=8/144
 sizes=r['component_sizes'];r['R']=sum(sizes);r['J']=len(sizes);r['M']=r['R']-r['J'];r['Q']=r['R']>=363 and r['J']>=111 and r['M']>=252;r['E']=r['C5'] and r['Q']
 r.update(ov(r['raw'][:11]));return r
def exact_p(plus,minus):
 from scipy.stats import binom
 return float(binom.sf(plus-1,plus+minus,.5)) if plus+minus else 1.
def paired(a,b,field='C5'):
 aa={r['trial']:r for r in a};bb={r['trial']:r for r in b};ts=sorted(aa.keys()&bb.keys());ct=[0]*4
 for t in ts:ct[2*bool(aa[t][field])+bool(bb[t][field])]+=1
 return {'n':len(ts),'counts_00_01_10_11':ct,'p':exact_p(ct[2],ct[1]),'excess':(ct[2]-ct[1])/len(ts) if ts else None}

WEIGHTS={'ARM_STILL_LOCKED':{'Context':-2,'Letter-dependent':2},'EDGE_LOST':{'Context':-4,'Letter-dependent':3,'Unknown':1},'EDGE_SHRINKS':{'Context':-2,'Letter-dependent':2},'EDGE_SURVIVES':{'Context':1,'Heavy':-1}}
def cp(k,n):
 from scipy.stats import beta
 return [float(beta.ppf(.025,k,n-k+1)) if k else 0.,float(beta.ppf(.975,k+1,n-k)) if k<n else 1.] if n else None
def quant(v,p):
 v=sorted(x for x in v if x is not None);return v[max(0,min(len(v)-1,math.ceil(p*len(v))-1))] if v else None
def qs(v):
 a=[x for x in v if x is not None]
 return {'n':len(v),'undefined':len(v)-len(a),'median':statistics.median(a) if a else None,**{n:quant(a,p) for n,p in [('min',0),('q025',.025),('q25',.25),('q75',.75),('q975',.975),('max',1)]}}
def two_scalar(v,t):
 x=scalar_rank(v,t);return {**x,'two_sided':min(1.,2*min(x['lower'],x['upper'])),'target':t}
def summary(rr):
 out={}
 for a in ORDER:
  for lang in ('all','en','fi'):
   v=[r for r in rr if r['id']==a and (lang=='all' or r['language']==lang)]
   if not v:continue
   n=len(v);d={'n':n,'Omega_band':band([(r['O'],r['V']) for r in v]),'total_placement':two_scalar([r['total'] for r in v],132),'mean_O':statistics.mean(r['O'] for r in v),'mean_V':statistics.mean(r['V'] for r in v),'mean_total':statistics.mean(r['total'] for r in v),'ratio_of_means':sum(r['O'] for r in v)/sum(r['total'] for r in v) if sum(r['total'] for r in v) else None}
   for f in ('Omega','total','S2','E8','R','J','M'):d[f]=qs([r[f] for r in v])
   for f in ('joint','C5','Q','E'):
    k=sum(bool(r[f]) for r in v);d[f]={'count':k,'rate':k/n,'exact95':cp(k,n)}
   d['floor_hits']={f:sum(r[f]>=t and (f!='closures' or r['closure_status']!='UNKNOWN') and (f!='triangle_agreements' or not r['triangle_failures']) for r in v) for f,t in FLOORS.items()}
   d['within_corner']={'n':d['C5']['count'],**{f:qs([r[f] for r in v if r['C5']]) for f in ('R','J','M')},'T':{'R':363,'J':111,'M':252}}
   d['occupancy']=[qs([r['occupancy'][j] for r in v]) for j in range(5)]
   d['gaps2_12']=[{'gap':g,'mean':statistics.mean(r['raw'][g-2] for r in v),'count':sum(r['raw'][g-2] for r in v),'placement':two_scalar([r['raw'][g-2] for r in v],target)} for g,target in zip(SHORT,EYE)]
   d['opening_adjusted']={mode:{str(g):{'mean':statistics.mean(r['opening'][mode][g-2] for r in v),'placement':two_scalar([r['opening'][mode][g-2] for r in v],target)} for g,target in [(4,23 if mode=='removed' else 24),(9,15 if mode=='removed' else 16)]} for mode in ('removed','dedup')}
   d['13_run_census']={'blocks':sum(r.get('Lmax',0)>=13 for r in v),'runs':sum(r.get('runs13',0) for r in v),'Lmax':qs([r.get('Lmax',0) for r in v])}
   d['mask_exact']={'count':sum(r.get('mask_exact',False) for r in v),'definition':'E1W1 first49:1^24 0^4 1^4 0^4 1^13'}
   d['doubles_total']=sum(r['doubles'] for r in v);out[a+'/'+lang]=d
 return out

def flags(primitives):
 # No independent truth labels: control/power gates are derived from actual receipts.
 return {'controls_pass':primitives['validation_mismatches']==0 and primitives['unfinished_verdict_entries']==0 and primitives['wrong_value_logic_fixes']<=2,'powered':primitives['power_lower']>=.8}
def decision(d,s):
 if not s['controls_pass']:return 'FAILED_CONTROL'
 if not s['powered']:return 'UNPOWERED'
 if d['band']['OUT']:return 'ARM_STILL_LOCKED'
 if d['corner_vs_K0']['p']>=.01:return 'EDGE_LOST'
 if d['excess_below_half']:return 'EDGE_SHRINKS'
 if d['own_null']['p']<.05 and abs(d['median_J_difference'])<=10:return 'EDGE_SURVIVES'
 return 'EDGE_UNSUPPORTED'
def compare(a,b,field='C5'):
 z=paired(a,b,field);aa={r['trial']:r for r in a};bb={r['trial']:r for r in b};ts=sorted(aa.keys()&bb.keys());z['paired_median_J_difference']=statistics.median(aa[t]['J']-bb[t]['J'] for t in ts) if ts else None;return z

def finalize(rows,primitives):
 rr=[derive(r) for r in rows];by={a:[r for r in rr if r['id']==a] for a in ORDER}
 for a,v in by.items():assert len(v)==len({r['trial'] for r in v}),a
 groups=summary(rr);langout={}
 for lang in ('all','en','fi'):
  b={a:[r for r in v if lang=='all' or r['language']==lang] for a,v in by.items()}
  if not b['IRREG_R6_3']:continue
  d={'band':groups['IRREG_R6_3/'+lang]['Omega_band'],'corner_vs_K0':compare(b['IRREG_R6_3'],b['K0']),'parent_vs_K0':compare(b['R_6_3'],b['K0']),'own_null':compare(b['IRREG_R6_3'],b['IRREG_R6_3_NULL'])}
  # Compare integer paired excesses on exactly the same trial set.
  t=d['corner_vs_K0'];p=d['parent_vs_K0'];assert t['n']==p['n']
  d['excess_below_half']=2*(t['counts_00_01_10_11'][2]-t['counts_00_01_10_11'][1])<(p['counts_00_01_10_11'][2]-p['counts_00_01_10_11'][1])
  d['median_J_difference']=groups['IRREG_R6_3/'+lang]['J']['median']-groups['R_6_3/'+lang]['J']['median'];verdict=decision(d,flags(primitives));langout[lang]={'verdict':verdict,'details':d,'weights':WEIGHTS.get(verdict,{}) if lang=='all' else {},'language_power_note':'Pooled power only; language labels descriptive' if lang!='all' else 'Primary pooled allocation'}
 dose={}
 for a in DOSES:
  if not by[a]:continue
  s=groups[a+'/all'];test=compare(by[a],by['K0']);edge=test['p']<.0025;jok=abs(test['paired_median_J_difference'])<=10;eok=s['E8']['median'] is not None and s['E8']['median']<=.30
  dose[a]={'n':s['n'],'not_OUT':not s['Omega_band']['OUT'],'S2_in_band':45<=s['S2']['median']<=95,'corner_test':test,'edge':edge,'J_ok':jok,'E8_ok':eok,'median_J':s['J']['median'],'median_E8':s['E8']['median'],'escapes':not s['Omega_band']['OUT'] and 45<=s['S2']['median']<=95 and edge and jok and eok}
 if any(x['escapes'] for x in dose.values()):label='DOSE_ESCAPES'
 elif not any(x['edge'] for x in dose.values()):label='DOSE_NO_EDGE'
 elif all(not x['J_ok'] or not x['E8_ok'] for x in dose.values() if x['edge']):label='DOSE_SAME_TRADE'
 else:label='DOSE_UNSPECIFIED' # Literal requested labels leave this residual; fixture and report preserve it.
 comps={}
 for lang in ('all','en','fi'):
  b={a:[r for r in v if lang=='all' or r['language']==lang] for a,v in by.items()}
  for a in ARMS:
   if not b[a]:continue
   comps[a+'/'+lang]={'corner_vs_K0':compare(b[a],b['K0']),'corner_vs_own_null':compare(b[a],b[a+'_NULL']),'E_vs_K0':compare(b[a],b['K0'],'E'),'E_vs_own_null':compare(b[a],b[a+'_NULL'],'E')}
 return {'verdict':langout['all']['verdict'],'weights':langout['all']['weights'],'reference_replacement':'IRREG_R6_3' if langout['all']['verdict']=='EDGE_SURVIVES' else None,'state_primitives':primitives,'derived_state':flags(primitives),'primary_by_language':langout,'groups':groups,'comparisons':comps,'dose_label':label,'dose':dose,'K0_SPARSE':{'label':'NOT_BUILT','predicted_total':None,'measured_total':None,'reason':'THEORY.md; finite return-scale movement unproved'},'row_order':list(ORDER),'dose_rule_residual':'In-band/S2 failure with edge and J/E8 passing matches none of the three requested labels; DOSE_UNSPECIFIED carries no weights.'}

def fmt(x):return 'undefined' if x is None else f'{x:.8g}' if isinstance(x,float) else str(x)
def interval(x):return f"{x['count']} [{fmt(x['exact95'][0])}, {fmt(x['exact95'][1])}]"
def markdown(z):
 lines=[z['verdict'],'',f"Family weight changes: {z['weights']}. Dose label: {z['dose_label']}. K0_SPARSE: NOT_BUILT.",'','|Scope|Arm|n|Omega median / placement|S2|E8|Median J|Corners [exact95]|E [exact95]|','|---|---|---:|---|---:|---:|---:|---|---|']
 for lang in ('all','en','fi'):
  for a in ORDER:
   s=z['groups'].get(a+'/'+lang)
   if s:lines.append('|'+ '|'.join(map(str,[lang,a,s['n'],fmt(s['Omega']['median'])+' / '+fmt(s['Omega_band']['two_sided'])+(' OUT' if s['Omega_band']['OUT'] else ''),fmt(s['S2']['median']),fmt(s['E8']['median']),fmt(s['J']['median']),interval(s['C5']),interval(s['E'])]))+'|')
 lines+=['','|Dose arm|Median J|Paired median J minus K0|Median E8|Corner p|J pass|E8 pass|','|---|---:|---:|---:|---:|---|---|']
 for a in DOSES:
  if a not in z['dose']:continue
  d=z['dose'][a];lines.append('|'+ '|'.join(map(str,[a,fmt(d['median_J']),fmt(d['corner_test']['paired_median_J_difference']),fmt(d['median_E8']),fmt(d['corner_test']['p']),d['J_ok'],d['E8_ok']]))+'|')
 lines+=['','All intervals are exact two-sided 95% binomial intervals for rates. Zero is an upper bound, not zero population probability. Paired tests are one-sided exact discordance tests; their counts, including ties, are in the JSON. All language labels are descriptive without separate power credit. No key bits are removed from the Eyes.']
 return '\n'.join(lines)+'\n'
def report(rows,primitives,base=P,name='TABLES'):
 z=finalize(rows,primitives);save(name+'.json',z,base);(base/(name+'.md')).write_text(markdown(z));return z
