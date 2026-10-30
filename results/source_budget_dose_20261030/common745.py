import sys
sys.dont_write_bytecode=True
import os
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','UV_THREADPOOL_SIZE'):os.environ[k]='1'
import pathlib,json,datetime,time,hashlib,collections,statistics,math
P=pathlib.Path(__file__).resolve().parent;ROOT=P.parents[1];G=P/'generated';START=datetime.datetime.fromisoformat('2026-10-30T19:46:50+00:00')
sys.path.insert(0,str(P));import common743 as Prev
C=Prev.C;BASES=Prev.BASES;LENGTHS=Prev.LENGTHS;OPEN=Prev.OPEN
save=Prev.save;load=Prev.load;stream=Prev.stream;sha=Prev.sha;pin=Prev.pin;balanced=Prev.balanced;omega_band=Prev.omega_band;signed=Prev.signed;paired_delta=Prev.paired_delta

def clock(stage,delivery=False):
 now=datetime.datetime.now(datetime.timezone.utc);e=(now-START).total_seconds();z=dict(stage=stage,utc=now.isoformat(),awake_seconds=e,remaining_seconds=14400-e)
 with (P/'CLOCK.jsonl').open('a') as f:f.write(json.dumps(z)+'\n')
 print(json.dumps(z),flush=True)
 if e>14400-(0 if delivery else 1500):raise TimeoutError('delivery reserve')
 return 14400-e-(0 if delivery else 1500)
def env():
 e=os.environ.copy();e.update(PYTHONDONTWRITEBYTECODE='1',EDIT_NAMESPACE='745000000',NOITA_DATA_ROOT=str(G/'public'),TMPDIR=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'));return e
def shape(v):
 hist=collections.Counter(s for r in v for s in r['component_sizes']);n=len(v)
 return dict(n=n,**{f:C.qs([r[f] for r in v]) for f in ('R','J','M','S2','E8')},class_histogram_total=dict(sorted(hist.items())),classes_per_block={str(k):C.qs([r['component_sizes'].count(k) for r in v]) for k in sorted(hist)},above5=C.qs([sum(s>5 for s in r['component_sizes']) for r in v]),mean_class_size=C.qs([r['R']/r['J'] for r in v if r['J']]),pooled_mean_class_size=sum(r['R'] for r in v)/sum(r['J'] for r in v) if sum(r['J'] for r in v) else None,corner_S2_split={name:dict(n=sum(pred(r) for r in v),corners=sum(r['C5'] and pred(r) for r in v),E=sum(r['E'] and pred(r) for r in v)) for name,pred in [('below45',lambda r:r['S2']<45),('45to66',lambda r:45<=r['S2']<=66),('above66',lambda r:r['S2']>66)]},within_corner={f:C.qs([r[f] for r in v if r['C5']]) for f in ('R','J','M')})

def derive(r):
 r=C.derive(r);r['banded_C5']=bool(r['C5'] and r['S2']>=45);r['banded_E']=bool(r['E'] and r['S2']>=45);return r
def order(cells,frontier=False):
 b=BASES[:1] if frontier else BASES
 return list(b)+list(cells)+[a+'_NULL' for a in list(b)+list(cells)]
def coherent(rows,cells,allocation=None,frontier=False):
 allowed=set(order(cells,frontier));seen=set()
 for r in rows:
  assert r['id'] in allowed and (r['trial'],r['id']) not in seen;seen.add((r['trial'],r['id']))
  assert r['language'] in ('en','fi') and len(r['lag'])==len(r['opportunities'])==64
  assert all(type(x)is int and type(o)is int and 0<=x<=o for x,o in zip(r['lag'],r['opportunities']))
  assert len(r['raw'])==63 and all(type(x)is int and x>=0 for x in r['raw'])
  assert sum(r['component_sizes'])<=1027 and all(type(s)is int and s>=2 for s in r['component_sizes'])
  z=derive(r)
  for f in ('S2','E8','R','J','M','Q','C5','E','joint','O','V','Omega','occupancy','banded_C5','banded_E'):assert z[f]==r[f],f
  assert r['M']==r['R']-r['J'] and r['J']==len(r['component_sizes'])
  assert (r['Lmax']>=13)==(r['runs13']>0)
 if allocation:
  originals=(BASES[:1] if frontier else BASES)+tuple(cells)
  expected={(t,a) for t in allocation['trials'] for a in originals}|{(t,a+'_NULL') for t in allocation['null_trials'] for a in originals};assert expected==seen,dict(missing=sorted(expected-seen)[:5],extra=sorted(seen-expected)[:5])
 return dict(status='PASS',rows=len(rows),unique_keys=len(seen),complete_allocation=bool(allocation))
def overshoot(v,enabled=None):
 if enabled is None:enabled=load(P/'PROTOCOL.json')['overshoot_enabled']
 return bool(enabled and (C.quant([r['R'] for r in v],.025)>363 or C.quant([r['M'] for r in v],.025)>252))
def kills(v,b):
 z=Prev.kills(v,b);z['flags']['MAP_OVERSHOOT_KILL']=overshoot(v);z['fires']=[k for k,x in z['flags'].items() if x];z['marginal_q025']={f:C.quant([r[f] for r in v],.025) for f in ('R','M')};return z
def frontier(rows,cells):
 by={a:[r for r in rows if r['id']==a] for a in [BASES[0],*cells]};b=by[BASES[0]];table={}
 for a in [BASES[0],*cells]:
  v=by[a];s=shape(v);delta=paired_delta(v,b,'J');band=45<=s['S2']['median']<=95;ov=overshoot(v)
  s.update(banded_corners=sum(r['banded_C5'] for r in v),corners=sum(r['C5'] for r in v),E=sum(r['E'] for r in v),banded_E=sum(r['banded_E'] for r in v),occupancy=[C.qs([r['occupancy'][j] for r in v]) for j in range(5)],paired_J=delta,S2_in_band=band,overshoot=ov,T_in_marginal={f:s[f]['q025']<=t<=s[f]['q975'] for f,t in [('R',363),('J',111),('M',252)]},eligible=band and delta['median']>10 and not ov);table[a]=s
 inband=[table[a] for a in cells if table[a]['S2_in_band']]
 if any(all(s['T_in_marginal'].values()) for s in inband):label='FRONTIER_REACHES_T'
 elif all(s['paired_J']['median']<=10 or s['overshoot'] for s in inband):label='TRADE_IN_SOURCE'
 else:label='MIXED'
 eligible=[a for a in cells if table[a]['eligible']];eligible.sort(key=lambda a:(-table[a]['banded_corners'],abs(table[a]['R']['median']-363),cells.index(a)))
 return dict(status='PASS',curve_label=label,table=table,eligible=eligible,selected=eligible[:3],row_order=[BASES[0],*cells])
def seal_control_state():
 x=load(P/'CONTROL_LEDGER.json');x['repairs']=load(P/'REPAIRS.json');x['repair_counts']={k:len(v) for k,v in x['repairs'].items()};save('CONTROL_LEDGER.json',x)
 save('CONTROL_STATE_SEAL.json',dict(ledger_sha256=sha(P/'CONTROL_LEDGER.json'),repairs_sha256=sha(P/'REPAIRS.json'),utc=datetime.datetime.now(datetime.timezone.utc).isoformat()))
def state(ledger_path=None,**override):
 ledger_path=ledger_path or P/'CONTROL_LEDGER.json';x=load(ledger_path)
 if ledger_path==P/'CONTROL_LEDGER.json':
  seal=load(P/'CONTROL_STATE_SEAL.json');assert sha(ledger_path)==seal['ledger_sha256'] and sha(P/'REPAIRS.json')==seal['repairs_sha256'];assert x['repairs']==load(P/'REPAIRS.json');assert x['repair_counts']=={k:len(v) for k,v in x['repairs'].items()}
 rep=x['repairs'];s=dict(validation_mismatches=x['validation_mismatches'],unfinished_verdict_entries=sum(e['class']=='VERDICT' and e['status']!='DONE' for e in x['items'].values()),wrong_value_logic_fixes=len(rep['wrong_value_logic']),postblock_no_value_fixes=len(rep['postblock_no_value']),formatting_repairs=len(rep['formatting']),power_lower=x['power_lower'],instrument_pass=x['instrument_pass'],no_eligible=x['no_eligible'],killed=x['killed']);s.update(override);return s

def decide(d,s):
 if s['validation_mismatches'] or s['unfinished_verdict_entries'] or s['wrong_value_logic_fixes']>2 or s['postblock_no_value_fixes']>2 or s['formatting_repairs']>3 or not s['instrument_pass']:return 'FAILED_CONTROL'
 if s['no_eligible']:return 'NO_ELIGIBLE_ARM'
 if s['killed']:return 'KILLED'
 if d['null_corners']>=1 and d['corner_null_p']>=.01:return 'NULL_REACHES'
 if s['power_lower']<.8:return 'UNPOWERED_COHORT'
 edge=d['corner_K0_p']<.01 and d['corner_null_p']<.01
 if edge and d['S2_in_band'] and d['E_count']>=3 and d['E_rate_ge_K0'] and all(d['T_in_bands'].values()) and d['occupancy_rises'] and not d['Omega_OUT']:return 'CANDIDATE'
 if edge and d['S2_in_band'] and d['J_median_delta']>0 and d['J_p']<.01 and not d['overshoot']:return 'PARTIAL'
 if d['corner_K0_p']<.01:return 'MAP_TRADEOFF'
 return 'NONE'
def summary(rows,cells,frontier_mode=False):
 prior=C.ORDER
 try:C.ORDER=tuple(order(cells,frontier_mode));out=C.summary(rows)
 finally:C.ORDER=prior
 for a in order(cells,frontier_mode):
  for lang in ('all','en','fi'):
   v=[r for r in rows if r['id']==a and (lang=='all' or r['language']==lang)]
   if not v:continue
   d=out[a+'/'+lang];d['Omega_band']=omega_band(v);d['J5']=C.quant([r['J'] for r in v],.05);d['class_shape']=shape(v)
   for f in ('banded_C5','banded_E'):
    k=sum(r[f] for r in v);d[f]=dict(count=k,n=len(v),exact95=C.cp(k,len(v)))
   d['within_banded_corner']={f:C.qs([r[f] for r in v if r['banded_C5']]) for f in ('R','J','M')}
   d['E_with_E8_le_0227']=dict(count=sum(r['E'] and r['E8'] is not None and r['E8']<=.227 for r in v),n=len(v))
 return out

def finalizer(rows,cells,ledger_path=None,allocation=None,frontier_mode=False):
 # Do not overwrite an incoherent measured row by deriving before validating it.
 coherent(rows,cells,allocation,frontier_mode);s=state(ledger_path);groups=summary(rows,cells,frontier_mode);out={}
 if not frontier_mode:
  for a in cells:
   out[a]={}
   for lang in ('all','en','fi'):
    v=[r for r in rows if r['id']==a and (lang=='all' or r['language']==lang)];b=[r for r in rows if r['id']==BASES[0] and (lang=='all' or r['language']==lang)];n=[r for r in rows if r['id']==a+'_NULL' and (lang=='all' or r['language']==lang)]
    if not v or not n:continue
    z=groups[a+'/'+lang];bs=groups[BASES[0]+'/'+lang];ns=groups[a+'_NULL/'+lang];p=C.paired(v,b,'banded_C5');pn=C.paired(v,n,'banded_C5');j=paired_delta(v,b,'J')
    d=dict(corner_K0_p=p['p'],corner_null_p=pn['p'],null_corners=ns['banded_C5']['count'],E_count=z['banded_E']['count'],E_rate_ge_K0=z['banded_E']['count']*bs['n']>=bs['banded_E']['count']*z['n'],S2_in_band=45<=z['S2']['median']<=95,T_in_bands={f:z['within_banded_corner'][f]['q025'] is not None and z['within_banded_corner'][f]['q025']<=t<=z['within_banded_corner'][f]['q975'] for f,t in [('R',363),('J',111),('M',252)]},occupancy_rises=z['occupancy'][1]['median']>z['occupancy'][0]['median'],Omega_OUT=z['Omega_band']['OUT'],J_median_delta=j['median'],J_p=j['p'],overshoot=overshoot(v))
    host='BASELINE__'+a.split('__')[-1];hv=[r for r in rows if r['id']==host and (lang=='all' or r['language']==lang)]
    out[a][lang]=dict(verdict=decide(d,s),primitives=d,banded_corner_vs_K0=p,banded_corner_vs_own_null=pn,J_vs_K0=j,J_vs_own_null=paired_delta(v,n,'J'),same_host=host,banded_corner_vs_same_host=C.paired(v,hv,'banded_C5'),J_vs_same_host=paired_delta(v,hv,'J'))
 cross={}
 for a in cells:
  aa={r['trial']:r for r in rows if r['id']==a};bb={r['trial']:r for r in rows if r['id']==BASES[0]};nn={r['trial']:r for r in rows if r['id']==a+'_NULL'};ts=sorted(set(aa)&set(bb)&set(nn));counter=collections.Counter()
  for t in ts:
   label=lambda r:'LOW' if r['S2']<45 else 'IN' if r['S2']<=66 else 'HIGH'
   counter[(label(bb[t]),label(aa[t]),label(nn[t]))]+=1
  cross[a]=dict(n=len(ts),counts={'/'.join(k):v for k,v in sorted(counter.items())})
 return dict(state=s,validation=coherent(rows,cells,allocation,frontier_mode),row_order=order(cells,frontier_mode),groups=groups,cells=out,common_block_band_crossing=cross,verdict='NO_ELIGIBLE_ARM' if s['no_eligible'] else 'KILLED' if s['killed'] else None,scoreboard='lead only; no key bits removed')
def markdown(z):
 lines=['|Scope|Cell|n|S2|E8|R|J|M|Banded corners [exact95]|Banded E [exact95]|','|---|---|---:|---:|---:|---:|---:|---:|---|---|']
 for lang in ('all','en','fi'):
  for a in z['row_order']:
   d=z['groups'].get(a+'/'+lang)
   if d:lines.append('|'+ '|'.join(map(str,[lang,a,d['n'],*[d[f]['median'] for f in ('S2','E8','R','J','M')],*[str(d[f]['count'])+' '+str(d[f]['exact95']) for f in ('banded_C5','banded_E')]]))+'|')
 return '\n'.join(lines)+'\n'
def report(rows,cells,base=P,name='TABLES',allocation=None,frontier_mode=False,ledger_path=None):
 z=finalizer(rows,cells,ledger_path,allocation,frontier_mode);save(name+'.json',z,base);(base/(name+'.md')).write_text(markdown(z));return z
