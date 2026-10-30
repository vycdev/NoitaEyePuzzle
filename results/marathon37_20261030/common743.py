"""Owned study definitions, clocks, full nine-body reducer and first-match finalizer."""
import sys
sys.dont_write_bytecode=True
import os
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','UV_THREADPOOL_SIZE'):os.environ[k]='1'
import pathlib,json,datetime,time,hashlib,collections,statistics,math
P=pathlib.Path(__file__).resolve().parent;ROOT=P.parents[1];G=P/'generated';START=datetime.datetime.fromisoformat('2026-10-30T18:26:01+00:00')
sys.path.insert(0,str(ROOT/'results/sparse_reader_dose_20261030'))
import common740 as C
LENGTHS=[98,102,117,101,136,123,118,119,113];OPEN=[24,24,24,5,9,5,20,20,20]
BASES=('BASELINE__K0','BASELINE__IRREG_R6_3','BASELINE__R_6_1')
def save(n,x,base=P):
 p=base/n;p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n')
def load(p):return json.loads(pathlib.Path(p).read_text())
def stream(p):
 with pathlib.Path(p).open() as f:
  for l in f:
   if l.strip():yield json.loads(l)
def sha(p):return hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()
def pin(p):p=pathlib.Path(p);return {'path':str(p.relative_to(ROOT)),'bytes':p.stat().st_size,'sha256':sha(p)}
def clock(stage,delivery=False):
 now=datetime.datetime.now(datetime.timezone.utc);e=(now-START).total_seconds();z={'stage':stage,'utc':now.isoformat(),'awake_seconds':e,'remaining_seconds':14400-e}
 with (P/'CLOCK.jsonl').open('a') as f:f.write(json.dumps(z)+'\n')
 print(json.dumps(z),flush=True)
 if e>14400-(0 if delivery else 1500):raise TimeoutError('delivery reserve')
 return 14400-e-(0 if delivery else 1500)
def env():
 e=os.environ.copy();e.update(PYTHONDONTWRITEBYTECODE='1',EDIT_NAMESPACE='743000000',NOITA_DATA_ROOT=str(G/'public'),TMPDIR=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'));return e
def balanced(base,n):
 en=[t for t in range(base,base+3*n+30) if t%9<3];fi=[t for t in range(base,base+3*n+30) if t%9>=3]
 return [x for pair in zip(en[:n//2],fi[:n//2]) for x in pair]
def seal(n,extra=()):
 paths=sorted(p for p in P.iterdir() if p.suffix in ('.py','.cjs') or p.name in ('PROTOCOL.json','CATALOG.json','MENU.json','CONTROL_CHECKLIST.json','CONTROLS.json'))+list(extra)
 save(n,{'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'files':[pin(p) for p in paths]})
def checkseal(n):
 for q in load(P/n)['files']:assert pin(ROOT/q['path'])==q,q['path']
def order(cells):return list(BASES)+list(cells)+[a+'_NULL' for a in list(BASES)+list(cells)]
def omega_band(v):
 defined=[(r['O'],r['V']) for r in v if r['O']+r['V']];n=len(defined)
 lo=sum(C.cmpov(x,(60,72))<=0 for x in defined);hi=sum(C.cmpov(x,(60,72))>=0 for x in defined)
 p=min(1,2*(1+min(lo,hi))/(n+1));return {'n':n,'undefined':len(v)-n,'lower_inclusive':lo,'upper_inclusive':hi,'two_sided':p,'OUT':p<=.02}
def signed(v,threshold=0,direction='above'):
 d=[x-threshold for x in v];plus=sum(x>0 for x in d);minus=sum(x<0 for x in d)
 return {'n':len(d),'plus':plus,'minus':minus,'ties':len(d)-plus-minus,'p':C.exact_p(plus,minus) if direction=='above' else C.exact_p(minus,plus),'median':statistics.median(v) if v else None}
def paired_delta(a,b,f):
 aa={r['trial']:r for r in a};bb={r['trial']:r for r in b};ts=sorted(aa.keys()&bb.keys());return signed([aa[t][f]-bb[t][f] for t in ts])
def ratio(a,b):
 from scipy.stats import beta
 ka=sum(r['E'] for r in a);kb=sum(r['E'] for r in b);na=len(a);nb=len(b)
 def ci(k,n):return [float(beta.ppf(.0125,k,n-k+1)) if k else 0.,float(beta.ppf(.9875,k+1,n-k)) if k<n else 1.]
 x,y=ci(ka,na),ci(kb,nb)
 return {'numerator_count':ka,'numerator_n':na,'denominator_count':kb,'denominator_n':nb,'ratio':(ka/na)/(kb/nb) if kb else 'INF' if ka else None,'exact_conservative95':[x[0]/y[1],x[1]/y[0] if y[0] else 'INF'],'method':'Divide simultaneous97.5% exact marginal intervals; valid under pairing. Zero/zero undefined; zero is a bound.'}
def coherent(rows,cells,allocation=None):
 allowed=set(order(cells));seen=set()
 for r in rows:
  assert r['id'] in allowed and (r['trial'],r['id']) not in seen;seen.add((r['trial'],r['id']))
  assert r['language'] in ('en','fi');assert len(r['lag'])==len(r['opportunities'])==64
  assert all(type(x)is int and type(o)is int and 0<=x<=o for x,o in zip(r['lag'],r['opportunities']))
  assert len(r['raw'])==63 and all(type(x)is int and x>=0 for x in r['raw']);assert sum(r['component_sizes'])<=1027 and all(type(x)is int and x>=2 for x in r['component_sizes'])
  z=C.derive(r)
  for f in ('S2','E8','R','J','M','Q','C5','E','joint','O','V','Omega','occupancy'):assert z[f]==r[f],f
  assert r['M']==r['R']-r['J'] and r['J']==len(r['component_sizes']) and r['E']==(r['C5'] and r['Q'])
  assert (r['Lmax']>=13)==(r['runs13']>0);assert r['closure_status'] in ('EXACT','AT_LEAST','UNKNOWN')
 if allocation:
  expected={(t,a) for t in allocation['trials'] for a in BASES+tuple(cells)}|{(t,a+'_NULL') for t in allocation['null_trials'] for a in BASES+tuple(cells)}
  assert seen==expected,{'missing':sorted(expected-seen)[:5],'extra':sorted(seen-expected)[:5]}
 return {'rows':len(rows),'unique_keys':len(seen),'status':'PASS','complete_allocation':bool(allocation)}
def summary(rows,cells):
 out={};original=C.ORDER
 try:
  C.ORDER=tuple(order(cells));out=C.summary(rows)
 finally:C.ORDER=original
 for a in order(cells):
  for lang in ('all','en','fi'):
   v=[r for r in rows if r['id']==a and (lang=='all' or r['language']==lang)]
   if not v:continue
   d=out[a+'/'+lang];d['Omega_band']=omega_band(v);d['J5']=C.quant([r['J'] for r in v],.05)
   for f in ('H','extras','closures','noncommuting','triangle_agreements'):d[f]=C.qs([r[f] for r in v])
   d['E_with_E8_le_0227']={'count':sum(r['E'] and r['E8'] is not None and r['E8']<=.227 for r in v),'n':len(v)}
   d['books']=dict(collections.Counter(str(r['book']) for r in v));d['passage_length_histogram']=dict(sorted(collections.Counter(str(x) for r in v for x in r.get('passage_lengths',[])).items()))
 return out
def kills(rows,baseline):
 d={'NO_DOUBLE_KILL':any(r['doubles'] for r in rows),'GAP_KILL':omega_band(rows)['OUT'],'MAP_KILL':statistics.median(a-b for a,b in zip([r['J'] for r in sorted(rows,key=lambda r:r['trial'])],[r['J'] for r in sorted(baseline,key=lambda r:r['trial'])])) < -10,'BAND_KILL':not 45<=statistics.median(r['S2'] for r in rows)<=95}
 basefloor=C.quant([r['J'] for r in baseline],.05)
 aa={r['trial']:r for r in rows};bb={r['trial']:r for r in baseline};test=signed([2*aa[t]['J']-bb[t]['J'] for t in sorted(aa.keys()&bb.keys())],0,'below')
 d['FLOOR_KILL']=C.quant([r['J'] for r in rows],.05)<basefloor/2 and test['p']<.01
 return {'fires':[k for k,v in d.items() if v],'flags':d,'baseline_J5':basefloor,'cell_J5':C.quant([r['J'] for r in rows],.05),'floor_exact_median_test':test,'Omega':omega_band(rows),'paired_median_J_change':paired_delta(rows,baseline,'J')['median']}
def instrument(rows):
 a=[r for r in rows if r['id']==BASES[2]];b=[r for r in rows if r['id']==BASES[0]];p=C.paired(a,b)
 return {'test':p,'pass':sum(r['C5'] for r in a)>sum(r['C5'] for r in b) and p['p']<.01,'rule':'R_6_1 corners aboveK0, exact pairedp<.01; failed sensitivity gate stops further arm promotion'}
def select(rows,cells):
 b=[r for r in rows if r['id']==BASES[0]];stats={a:kills([r for r in rows if r['id']==a],b) for a in cells};survivors=[a for a in cells if not stats[a]['fires']]
 survivors.sort(key=lambda a:(-sum(r['C5'] for r in rows if r['id']==a),-C.quant([r['J'] for r in rows if r['id']==a],.05),cells.index(a)))
 return {'kills':stats,'survivors':survivors,'selected':survivors[:2],'instrument':instrument(rows),'verdict':'KILLED' if not survivors else'SURVIVES'}
def allocate(forecast2048,forecast1024,available):
 return {'n':2048 if forecast2048<=available else 1024 if forecast1024<=available else 0,'forecast':forecast2048 if forecast2048<=available else forecast1024,'available':available,'status':'PASS' if min(forecast2048,forecast1024)<=available else'TIME_LIMIT'}
def decide(d,state):
 if state['validation_mismatches'] or state['unfinished_verdict_entries'] or state['wrong_value_logic_fixes']>1 or not state.get('instrument_pass',True):return 'FAILED_CONTROL'
 if state.get('no_eligible'):return 'NO_ELIGIBLE_ARM'
 if state.get('killed'):return 'KILLED'
 if d['null_corners']>=1 and d['corner_null_p']>=.01:return 'NULL_REACHES'
 if state['power_lower']<.80:return 'UNPOWERED_COHORT'
 edge=d['corner_K0_p']<.01 and d['corner_null_p']<.01
 common=edge and d['S2_in_band']
 if common and d['E_count']>=3 and d['E_rate_ge_K0'] and all(d['T_in_bands'].values()) and d['occupancy_rises'] and not d['Omega_OUT']:return 'CANDIDATE'
 if common and d['J_median_delta']>0 and d['J_p']<.01:return 'PARTIAL'
 if d['corner_K0_p']<.01:return 'MAP_TRADEOFF'
 return 'NONE'
def finalizer(rows,cells,state,allocation=None):
 rows=[C.derive(r) for r in rows];validation=coherent(rows,cells,allocation);groups=summary(rows,cells);out={}
 for a in cells:
  out[a]={}
  for lang in ('all','en','fi'):
   v=[r for r in rows if r['id']==a and (lang=='all' or r['language']==lang)];b=[r for r in rows if r['id']==BASES[0] and (lang=='all' or r['language']==lang)];n=[r for r in rows if r['id']==a+'_NULL' and (lang=='all' or r['language']==lang)]
   if not v:continue
   s=groups[a+'/'+lang];ks=groups[BASES[0]+'/'+lang];ns=groups[a+'_NULL/'+lang]
   p=C.paired(v,b);pn=C.paired(v,n);j=paired_delta(v,b,'J');jn=paired_delta(v,n,'J')
   d={'corner_K0_p':p['p'],'corner_null_p':pn['p'],'null_corners':ns['C5']['count'],'E_count':s['E']['count'],'E_rate_ge_K0':s['E']['count']*ks['n']>=ks['E']['count']*s['n'],'S2_in_band':45<=s['S2']['median']<=95,'T_in_bands':{f:s['within_corner'][f]['q025'] is not None and s['within_corner'][f]['q025']<=t<=s['within_corner'][f]['q975'] for f,t in [('R',363),('J',111),('M',252)]},'occupancy_rises':s['occupancy'][1]['median']>s['occupancy'][0]['median'],'Omega_OUT':s['Omega_band']['OUT'],'J_median_delta':j['median'],'J_p':j['p']}
   host='BASELINE__'+a.split('__')[-1];hv=[r for r in rows if r['id']==host and (lang=='all' or r['language']==lang)]
   out[a][lang]={'verdict':decide(d,state),'primitives':d,'corner_vs_K0':p,'corner_vs_own_null':pn,'J_vs_K0':j,'J_vs_null':jn,'K0_to_cell_E_ratio':ratio(b,v),'same_host':host,'corner_vs_same_host':C.paired(v,hv),'J_vs_same_host':paired_delta(v,hv,'J'),'language_power':'Pooled allocation only; language label descriptive' if lang!='all' else 'Pooled gate'}
 return {'state':state,'validation':validation,'row_order':order(cells),'groups':groups,'cells':out,'weights_applied':{},'scoreboard':'Lead applies the frozen scoreboard after review; executor makes no update.'}
def markdown(z):
 fmt=lambda x:'undefined' if x is None else f'{x:.7g}' if isinstance(x,float) else str(x)
 ci=lambda d:f"{d['count']} [{fmt(d['exact95'][0])}, {fmt(d['exact95'][1])}]"
 o=['|Scope|Cell|n|S2|E8|Median J|J5|Corners [exact95]|E [exact95]|','|---|---|---:|---:|---:|---:|---:|---|---|']
 for lang in ('all','en','fi'):
  for a in z['row_order']:
   d=z['groups'].get(a+'/'+lang)
   if d:o.append('|'+ '|'.join(map(str,[lang,a,d['n'],fmt(d['S2']['median']),fmt(d['E8']['median']),fmt(d['J']['median']),fmt(d['J5']),ci(d['C5']),ci(d['E'])]))+'|')
 o+=['','|Cell|Scope|Verdict|Corner p vs K0 / null|Paired J delta / p|','|---|---|---|---|---|']
 for a in z['row_order']:
  if a not in z['cells']:continue
  langs=z['cells'][a]
  for lang,d in langs.items():o.append('|'+ '|'.join([a,lang,d['verdict'],fmt(d['corner_vs_K0']['p'])+' / '+fmt(d['corner_vs_own_null']['p']),fmt(d['J_vs_K0']['median'])+' / '+fmt(d['J_vs_K0']['p'])])+'|')
 o+=['','Intervals are exact two-sided95% binomial rate intervals. A zero is an upper bound, not a zero population rate. Comparisons use exact paired discordance tails. No Eye key bits removed; all source laws post hoc.']
 return '\n'.join(o)+'\n'
def report(rows,cells,state,base=P,name='TABLES',allocation=None):
 z=finalizer(rows,cells,state,allocation);save(name+'.json',z,base);(base/(name+'.md')).write_text(markdown(z));return z
