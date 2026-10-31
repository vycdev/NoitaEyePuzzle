import sys,pathlib;sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from common757 import *
from scipy.stats import binom
omega=extracted(OLD/'common743.py','omega_band',dict(C=C))
signed=extracted(OLD/'common743.py','signed',dict(C=C,statistics=statistics))
paired_delta=extracted(OLD/'common743.py','paired_delta',dict(signed=signed))
LABELS=['FAILED_CONTROL','INCOMPLETE','INSTRUMENT_WEAK','NO_ELIGIBLE_ARM','KILLED','NULL_REACHES','UNPOWERED_COHORT','CANDIDATE','PARTIAL','MAP_TRADEOFF','NONE']

def describe(a):
 a=[x for x in a if x is not None];z=C.qs(a);n=len(a)
 if n:
  k=int(binom.ppf(.025,n,.5));b=sorted(a);z['median_exact95']=[b[k-1],b[n-k]] if k else [None,None]
 else:z['median_exact95']=[None,None]
 return z

def group(v):
 n=len(v);d=dict(n=n)
 for f in ('S2','E8','R','J','M','rigid_run_count','longest_run','O','V','Omega'):d[f]=describe([r[f] for r in v])
 d['bins']=[describe([sum(r['lag'][a:b]) for r in v]) for a,b in BINS];d['occupancy']=[describe([r['occupancy'][j] for r in v]) for j in range(5)]
 for f in ('C5','CM','joint','mask_exact'):
  k=sum(r[f] for r in v);d[f]=dict(count=k,n=n,exact95=C.cp(k,n))
 d['floors']={f:dict(count=sum(r['gates'][f] for r in v),n=n,exact95=C.cp(sum(r['gates'][f] for r in v),n),values=describe([r[f] for r in v])) for f in FLOORS}
 d['class_histogram']=dict(sorted(collections.Counter(str(s) for r in v for s in r['component_sizes']).items()));d['classes_above5']=describe([sum(s>5 for s in r['component_sizes']) for r in v]);d['mean_class']=describe([r['R']/r['J'] for r in v if r['J']]);d['Omega_band']=omega(v)
 d['runs13']=dict(blocks=sum(r['runs13']>0 for r in v),runs=sum(r['runs13'] for r in v));d['within_CM']={f:describe([r[f] for r in v if r['CM']]) for f in ('R','J','M')};d['within_CM_overshoot']={f:sum(r['CM'] and r[f]>t for r in v) for f,t in [('R',363),('J',111),('M',252)]}
 return d

def overshoot(v):return C.quant([r['R'] for r in v],.025)>363 or C.quant([r['M'] for r in v],.025)>252

def kills(v,b,enabled=None):
 aa={r['trial']:r for r in v};bb={r['trial']:r for r in b};ts=sorted(aa.keys()&bb.keys());test=signed([2*aa[t]['J']-bb[t]['J'] for t in ts],0,'below')
 flags=dict(NO_DOUBLE_KILL=any(r['doubles'] for r in v),GAP_KILL=omega(v)['OUT'],BAND_KILL=not 45<=statistics.median(r['S2'] for r in v)<=95,FLOOR_KILL=C.quant([r['J'] for r in v],.05)<C.quant([r['J'] for r in b],.05)/2 and test['p']<.01,MAP_OVERSHOOT_KILL=overshoot(v))
 enabled=enabled or {k:True for k in flags};return dict(flags=flags,enabled=enabled,fires=[k for k,x in flags.items() if x and enabled.get(k,False)],floor_test=test,paired_J=paired_delta(v,b,'J'),R_q025=C.quant([r['R'] for r in v],.025),M_q025=C.quant([r['M'] for r in v],.025))

def frontier(rows,cells):
 table={}
 for a in ['BASELINE__K0','BASELINE__IRREG_R6_3',*cells]:
  v=[r for r in rows if r['id']==a];b=[r for r in rows if r['id']=='BASELINE__'+a.split('__')[1]];d=group(v);dj=paired_delta(v,b,'J');band=45<=d['S2']['median']<=95;ov=overshoot(v)
  d.update(paired_J=dj,S2_in_band=band,overshoot=ov,eligible=band and dj['median']>10 and not ov,T_inside={f:d[f]['q025']<=t<=d[f]['q975'] for f,t in [('R',363),('J',111),('M',252)]});table[a]=d
 inband=[table[a] for a in cells if table[a]['S2_in_band']]
 label='FRONTIER_REACHES_T' if any(all(d['T_inside'].values()) for d in inband) else 'TRADE_IN_SOURCE' if all(d['paired_J']['median']<=10 or d['overshoot'] for d in inband) else 'MIXED'
 rank=sorted([a for a in cells if table[a]['eligible']],key=lambda a:(-table[a]['CM']['count'],-table[a]['C5']['count'],abs(table[a]['R']['median']-363)+abs(table[a]['J']['median']-111),cells.index(a)))
 chosen=rank[:1]
 if chosen:
  other=chosen[0].split('__')[0]+'__'+('IRREG_R6_3' if chosen[0].endswith('__K0') else 'K0')
  if other in rank:chosen.append(other)
  elif len(rank)>1:chosen.append(rank[1])
 return dict(curve_label=label,table=table,rank=rank,selected=chosen)

def seal(**updates):
 path=P/'CONTROL_LEDGER.json';x=load(path) if path.exists() else {};x.update(updates);x['repairs']=load(P/'REPAIRS.json');save('CONTROL_LEDGER.json',x);save('CONTROL_STATE_SEAL.json',dict(ledger_sha256=sha(path),repairs_sha256=sha(P/'REPAIRS.json')))

def state(path=None):
 path=path or P/'CONTROL_LEDGER.json';x=load(path);s=load(path.with_name('CONTROL_STATE_SEAL.json'));assert sha(path)==s['ledger_sha256'];assert objsha(x['repairs'])==s.get('repairs_object_sha256',objsha(load(P/'REPAIRS.json')))
 return x

def validate(rows,expected=None,stage=None):
 seen=set()
 for r in rows:
  k=(r['trial'],r['id']);assert k not in seen;seen.add(k);d=derive(r)
  for f in ('S2','E8','R','J','M','C5','CM','joint','Omega','occupancy'):assert d[f]==r[f],f
  assert r['gates']==gates(r) and r['CM']==all(r['gates'].values());assert r['M']==r['R']-r['J']
  assert r['id'].endswith('__'+r['machine']+('_NULL' if r['control'] else ''))
  if stage:assert r['stage']==stage and r['trial']>=757000000
  if expected is not None:
   assert k in expected;assert (r['source_hash'],r['key_hash'],r['stage'])==tuple(expected[k])
 if expected is not None:assert seen==set(expected)
 return dict(status='PASS',rows=len(rows),complete_allocation=expected is not None)

def decision(s,d):
 rep=s['repairs']
 if not s['controls_pass'] or s.get('validation_mismatches',0) or len(rep['wrong_value_logic'])>2 or len(rep['postblock_no_value'])>2 or len(rep['formatting'])>3:return 'FAILED_CONTROL'
 if not s['complete']:return 'INCOMPLETE'
 if not s['instrument_pass']:return 'INSTRUMENT_WEAK'
 if s['no_eligible']:return 'NO_ELIGIBLE_ARM'
 if s['killed']:return 'KILLED'
 if d['null_count'] and d['null_p']>=.01:return 'NULL_REACHES'
 if s['power_lower']<.8:return 'UNPOWERED_COHORT'
 edge=d['baseline_p']<.01 and d['null_p']<.01
 if edge and d['S2_in_band'] and d['M_inside_CM'] and d['bin_rises'] and d['E8_close'] and not d['Omega_OUT']:return 'CANDIDATE'
 if edge and d['S2_in_band'] and d['J_p']<.01 and d['J_delta']>0 and not d['overshoot']:return 'PARTIAL'
 if min(d['baseline_p'],d['C5_p'])<.01:return 'MAP_TRADEOFF'
 return 'NONE'

def finalizer(rows,cells,ledger_path=None,expected=None,stage=None):
 val=validate(rows,expected,stage);s=state(ledger_path);groups={};tests={};order=list(dict.fromkeys(r['id'] for r in rows))
 for a in order:
  for lang in ('all','en','fi'):
   v=[r for r in rows if r['id']==a and (lang=='all' or r['language']==lang)]
   if v:groups[a+'/'+lang]=group(v)
 for a in cells:
  tests[a]={}
  for lang in ('all','en','fi'):
   v=[r for r in rows if r['id']==a and (lang=='all' or r['language']==lang)];b=[r for r in rows if r['id']=='BASELINE__'+a.split('__')[1] and (lang=='all' or r['language']==lang)];n=[r for r in rows if r['id']==a+'_NULL' and (lang=='all' or r['language']==lang)]
   if not v or not n:continue
   g=groups[a+'/'+lang];pb=C.paired(v,b,'CM');pn=C.paired(v,n,'CM');pj=paired_delta(v,b,'J');mj=g['within_CM']['M'];d=dict(baseline_p=pb['p'],null_p=pn['p'],C5_p=C.paired(v,b,'C5')['p'],null_count=sum(r['CM'] for r in n),S2_in_band=45<=g['S2']['median']<=95,M_inside_CM=mj['n']>0 and mj['q025']<=252<=mj['q975'],bin_rises=g['bins'][1]['median']>g['bins'][0]['median'],E8_close=g['E8']['median'] is not None and abs(g['E8']['median']-.227)<=.10,Omega_OUT=g['Omega_band']['OUT'],J_p=pj['p'],J_delta=pj['median'],overshoot=overshoot(v))
   common={};aa={r['trial']:r for r in v};nn={r['trial']:r for r in n}
   for x,y in itertools.product((False,True),repeat=2):
    ts=[t for t in sorted(aa.keys()&nn.keys()) if (45<=aa[t]['S2']<=95)==x and (45<=nn[t]['S2']<=95)==y];common[str(int(x))+str(int(y))]=dict(n=len(ts),CM_discordance=C.paired([aa[t] for t in ts],[nn[t] for t in ts],'CM'))
   tests[a][lang]=dict(verdict=decision(s,d),primitives=d,CM_vs_baseline=pb,CM_vs_null=pn,J_vs_baseline=pj,common_band_2x2=common)
 return dict(state=s,validation=val,order=order,groups=groups,cells=tests,verdict=next((x for x in LABELS if any(t.get('all',{}).get('verdict')==x for t in tests.values())),decision(s,dict(null_count=0,null_p=1,baseline_p=1,C5_p=1,S2_in_band=False,M_inside_CM=False,bin_rises=False,E8_close=False,Omega_OUT=True,J_p=1,J_delta=0,overshoot=False))))

def renderer(z):
 lines=[z.get('verdict',z.get('curve_label','TABLE')),'','|Cell/scope|n|S2|E8|R|J|M|Mean class|C5|CM [exact95]|','|---|---:|---:|---:|---:|---:|---:|---:|---:|---|']
 groups=z.get('groups') or {a+'/all':v for a,v in z['table'].items()}
 for a,g in groups.items():
  lines.append('|'+ '|'.join(str(x) for x in [a,g['n'],*[g[f]['median'] for f in ('S2','E8','R','J','M')],g['mean_class']['median'],g['C5']['count'],str(g['CM']['count'])+' '+str(g['CM']['exact95'])])+'|')
 return '\n'.join(lines)+'\n'
