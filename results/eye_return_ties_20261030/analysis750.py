from common750 import *
sys.path.insert(0,str(OLD/'generated/closure/vendor/results/marathon31_delayed_commit_20261030'))
import counters as Counters
sys.path.insert(0,str(ROOT/'results/sparse_reader_dose_20261030'))
import common740 as C
def graph_sizes(S,H):
 es=[(OFF[h['i']]+h['start']+t,OFF[h['j']]+h['other_start']+t) for h in H for t in range(h['length'])]
 return shape(es)['sizes']
def derive(r):
 r=C.derive(r);r['CM']=bool(r['C5'] and 327<=r['R']<=399 and 100<=r['J']<=122)
 r['overshoot_T']=bool(r['R']>363 or r['J']>111 or r['M']>252)
 return r
def score(p):
 S=p['S'];assert list(map(len,S))==L
 assert all(Counters.lcp(S[i],S[j])==fork(i,j) for i,j in itertools.combinations(range(9),2))
 z=Counters.structure_count(S,p['H']);lags=Counters.lag_count(S);runs=[];pair_returns=[]
 for i,j in itertools.combinations(range(9),2):
  f=fork(i,j);ct=0;run=0
  for k in range(1,66):
   hit=k<=64 and f+k<min(L[i],L[j]) and S[i][f+k]==S[j][f+k]
   if hit:run+=1
   elif run:runs.append(run);run=0
   if k<=32:ct+=hit
  pair_returns.append(ct)
 r={f:z[f] for f in (*FLOORS,'closure_status','triangle_failures')}
 r.update({f:p[f] for f in ('trial','id','machine','s','realized_s','placement','variant','kind','stage','control','book','language','source_hash','source_diagnostics','redraws')})
 r.update(lag=lags['lag_counts'],opportunities=lags['opportunities'],raw=C.positions(S),component_sizes=graph_sizes(S,p['H']),doubles=sum(a==b for s in S for a,b in zip(s,s[1:])),Lmax=max(runs,default=0),runs13=sum(n>=13 for n in runs),pair_returns=pair_returns,passage_ids=[f"{h['i']}:{h['j']}:{h['start']}:{h['other_start']}:{h['length']}" for h in p['H']],passage_lengths=[h['length'] for h in p['H']])
 r=derive(r);r['share_E1W1']=pair_returns[0]/r['S2'] if r['S2'] else None;r['share_E4E5']=pair_returns[34]/r['S2'] if r['S2'] else None
 assert sum(pair_returns)==r['S2']
 r.update({k:p[k] for k in ('w','sites','plan_hash')})
 r['mask_exact']=all((S[0][t]==S[1][t]) == (t<24 or 28<=t<32 or 36<=t<49) for t in range(49))
 r['producer_hash']=objsha({k:p[k] for k in ('trial','id','machine','source_hash','S','H','w','sites','control')})
 r['transfer']=transfer(S,p['sites']);r['site83']=transfer(S,load(P/'SITES.json')['surviving'])
 return r
def coherent(rows,expected=None):
 seen=set();arm_sources={}
 for r in rows:
  assert (r['trial'],r['id']) not in seen;seen.add((r['trial'],r['id']))
  d=derive(r)
  for f in ('S2','E8','occupancy','R','J','M','CM','C5','joint','Q','E','overshoot_T'):assert d[f]==r[f],f
  assert r['M']==r['R']-r['J'] and r['J']==len(r['component_sizes'])
  assert len(r['pair_returns'])==36 and all(type(x)is int and 0<=x<=32 for x in r['pair_returns'])
  assert sum(r['pair_returns'])==r['S2'] and r['realized_s']==r['s']
  assert r['share_E1W1']==(r['pair_returns'][0]/r['S2'] if r['S2'] else None)
  assert r['share_E4E5']==(r['pair_returns'][34]/r['S2'] if r['S2'] else None)
  assert r['machine'] in MACHINES and r['language'] in ('en','fi')
  if r['stage']!='FIXTURE':
   assert r['realized_s']==len(r['sites']) and len(set(map(tuple,r['sites'])))==len(r['sites'])
   assert r['plan_hash']==objsha(next(h for h in load(P/'PLACEMENTS.json')['plans'] if h['w']==r['w'] and h['placement']==r['placement']))
  assert r['book']['language']==r['language']
  assert r['id'].endswith(r['machine']+('_NULL' if r['control'] else ''))
  # The arm identity is joined to its immutable producing packet, not inferred
  # from a table row's order; swapped within-block IDs fail the suffix above.
  k=(r['trial'],r['placement'],r['s'],r['variant'],r['kind'])
  if k in arm_sources:assert arm_sources[k]==r['source_hash']
  arm_sources[k]=r['source_hash']
 if expected is not None:assert seen==set(map(tuple,expected)),dict(missing=len(set(map(tuple,expected))-seen),extra=len(seen-set(map(tuple,expected))))
 return dict(status='PASS',rows=len(rows),allocation_checked=expected is not None)
def summary(rows):
 out={}
 for a in dict.fromkeys(r['id'] for r in rows):
  for lang in ('all','en','fi'):
   v=[r for r in rows if r['id']==a and (lang=='all' or r['language']==lang)]
   if not v:continue
   n=len(v);z=dict(n=n,books=dict(collections.Counter(r['book']['book'] for r in v)))
   for f in ('realized_s','S2','E8','R','J','M','share_E1W1','share_E4E5','Lmax'):z[f]=qs([r[f] for r in v])
   z['occupancy']=[dict(**qs([r['occupancy'][k] for r in v]),eye=EYE_BINS[k]) for k in range(5)]
   z['class_mean']=qs([r['R']/r['J'] for r in v if r['J']]);z['classes_above5']=qs([sum(s>5 for s in r['component_sizes']) for r in v])
   z['class_histogram_total']=dict(sorted(collections.Counter(s for r in v for s in r['component_sizes']).items()))
   z['floors']={f:dict(values=qs([r[f] for r in v]),count=sum(r[f]>=t and (f!='closures' or r['closure_status']!='UNKNOWN') and (f!='triangle_agreements' or not r['triangle_failures']) for r in v)) for f,t in FLOORS.items()}
   for f in ('CM','joint','C5','E','overshoot_T'):
    k=sum(r[f] for r in v);z[f]=dict(count=k,rate=k/n,exact95=cp(k,n))
   z['runs13']=dict(blocks=sum(r['runs13']>0 for r in v),runs=sum(r['runs13'] for r in v));z['closure_unknown']=sum(r['closure_status']=='UNKNOWN' for r in v)
   z['source_divergence']={f:qs([r['source_diagnostics'][f] for r in v]) for f in ('letter_TV','order2_TV')}
   z['redraws_total']=sum(r['redraws'] for r in v);out[a+'/'+lang]=z
 return out
def decision(s,d):
 if not s['controls_pass'] or s['logic_repairs']>2 or s['no_value_repairs']>2 or s['formatting_repairs']>3:return 'FAILED_CONTROL'
 if not s['complete']:return 'INCOMPLETE'
 if s['construction_limited']:return 'CONSTRUCTION_LIMITED'
 if not s['instrument_pass']:return 'INSTRUMENT_WEAK'
 if not s['powered']:return 'UNPOWERED'
 if all(d[m]['upper']<.01 for m in MAIN):return 'NEITHER_REACHES'
 if all(d['K0']['vs_'+m]<.01 for m in MAIN[1:]) and d['K0']['vs_null']<.01:return 'K0_FAVOURED'
 if any(d[m]['vs_K0']<.01 and d[m]['vs_null']<.01 for m in MAIN[1:]):return 'CONTEXT_FAVOURED'
 lead=max(MAIN,key=lambda m:d[m]['rate'])
 if d[lead]['rate']>0 and d[lead]['vs_null']>=.01:return 'NULL_REACHES'
 if d['K0']['lower']>=.01 and any(d[m]['lower']>=.01 and min(d[m]['vs_K0'],d['K0']['vs_'+m])>=.01 for m in MAIN[1:]):return 'BOTH_REACH'
 return 'MIXED'
def finalize_primitives(s,d):
 """The shared production/power finalizer after exact count reduction."""
 assert set(s)=={'controls_pass','logic_repairs','no_value_repairs','formatting_repairs','complete','construction_limited','instrument_pass','powered'}
 if len(d)==3:
  for m in MAIN:
   assert 0<=d[m]['rate']<=1 and 0<=d[m]['lower']<=d[m]['upper']<=1
   assert 0<=d[m]['vs_null']<=1
   for a in MAIN:
    if a!=m:assert 0<=d[m]['vs_'+a]<=1
 return decision(s,d)
def state(path=None):
 path=path or P/'CONTROL_LEDGER.json';x=load(path)
 if path==P/'CONTROL_LEDGER.json':
  seal=load(P/'CONTROL_STATE_SEAL.json');assert seal['ledger_sha256']==sha(path) and seal['repairs_sha256']==sha(P/'REPAIRS.json')
  assert x['repairs']==load(P/'REPAIRS.json')
 r=x['repairs'];return dict(controls_pass=x['controls_pass'] and all(v['status']=='DONE' for v in x['items'].values() if v['class']=='VERDICT'),logic_repairs=len(r['wrong_value_logic']),no_value_repairs=len(r['postblock_no_value']),formatting_repairs=len(r['formatting']),complete=x['complete'],construction_limited=x['construction_limited'],instrument_pass=x['instrument_pass'],powered=x['powered'])
def seal_state():
 x=load(P/'CONTROL_LEDGER.json');x['repairs']=load(P/'REPAIRS.json');save('CONTROL_LEDGER.json',x);save('CONTROL_STATE_SEAL.json',dict(ledger_sha256=sha(P/'CONTROL_LEDGER.json'),repairs_sha256=sha(P/'REPAIRS.json')))
def finalizer(rows,expected=None,ledger_path=None):
 validation=coherent(rows,expected);s=state(ledger_path);groups=summary(rows);d={};cross={}
 for m in MAIN:
  v=[r for r in rows if r['id']==m];n=[r for r in rows if r['id']==m+'_NULL']
  if not v:continue
  z=groups[m+'/all']['CM'];d[m]=dict(rate=z['rate'],lower=z['exact95'][0],upper=z['exact95'][1],vs_null=paired(v,n)['p'] if n else 1.)
  for other in MAIN:
   if m!=other:d[m]['vs_'+other]=paired(v,[r for r in rows if r['id']==other])['p']
  if m!='K0':
   for null in (False,True):
    suffix='_NULL' if null else '';a={r['trial']:r for r in rows if r['id']==m+suffix};b={r['trial']:r for r in rows if r['id']=='K0'+suffix};cells={}
    for t in sorted(a.keys()&b.keys()):
     band=lambda r:45<=r['S2']<=95
     key=str(int(band(b[t])))+str(int(band(a[t])));v2=cells.setdefault(key,dict(n=0,K0_only_CM=0,context_only_CM=0,both_CM=0));v2['n']+=1;v2['K0_only_CM']+=bool(b[t]['CM'] and not a[t]['CM']);v2['context_only_CM']+=bool(a[t]['CM'] and not b[t]['CM']);v2['both_CM']+=bool(a[t]['CM'] and b[t]['CM'])
    cross[m+suffix]=cells
 label=finalize_primitives(s,d) if len(d)==3 or not s['controls_pass'] or not s['complete'] or s['construction_limited'] or not s['instrument_pass'] or not s['powered'] else 'INCOMPLETE'
 return dict(label=label,state=s,validation=validation,groups=groups,tests=d,common_block_S2_band_2x2=cross,row_order=list(dict.fromkeys(r['id'] for r in rows)),conditional=True,scoreboard='lead after review; no automatic change; no Eye key bits')
def markdown(z):
 lines=[z['label'],'','|Arm/scope|n|s|S2|E8|R|J|M|CM [exact95]|','|---|---:|---:|---:|---:|---:|---:|---:|---|']
 for a in z['row_order']:
  for lang in ('all','en','fi'):
   if a+'/'+lang not in z['groups']:continue
   d=z['groups'][a+'/'+lang];c=d['CM'];lines.append('|'+ '|'.join(map(str,[a+'/'+lang,d['n'],*[d[f]['median'] for f in ('realized_s','S2','E8','R','J','M')],str(c['count'])+' '+str(c['exact95'])]))+'|')
 return '\n'.join(lines)+'\n'
def report(rows,name,expected=None,base=P,ledger_path=None):
 z=finalizer(rows,expected,ledger_path);save(name+'.json',z,base);(base/(name+'.md')).write_text(markdown(z));return z

def transfer(S,sites):
 out={}
 for group in ('all','E1W1','E4E5','rest'):
  h=[(i,j,t) for i,j,t in sites if group=='all' or (group=='E1W1' and (i,j)==(0,1)) or (group=='E4E5' and (i,j)==(6,8)) or (group=='rest' and (i,j) not in ((0,1),(6,8)))]
  out[group]=[]
  for a,b in ((1,4),(5,8),(9,16),(17,32),(33,64)):
   q=[(i,j,t) for i,j,t in h if a<=t-fork(i,j)<=b];out[group].append([sum(S[i][t]==S[j][t] for i,j,t in q),len(q)])
 return out

basic_summary=summary
def summary(rows):
 import numpy as np
 out=basic_summary(rows)
 for key,z in out.items():
  arm,lang=key.rsplit('/',1);v=sorted([r for r in rows if r['id']==arm and (lang=='all' or r['language']==lang)],key=lambda r:r['trial']);tags=[(r['language'],r['book']['book']) for r in v]
  if v[0]['stage']=='FIXTURE':continue
  stats={}
  for f in ('realized_s','S2','E8','R','J','M','share_E1W1','share_E4E5','Lmax','runs13'):
   vals=[r[f] if r[f] is not None else np.nan for r in v]
   if not all(math.isnan(x) for x in vals):stats[f]=boot(vals,tags)
  for k,(a,b) in enumerate(((0,4),(4,8),(8,16),(16,32),(32,64))):
   stats['bin'+str(k)]=boot([r['occupancy'][k] for r in v],tags);stats['count_bin'+str(k)]=boot([sum(r['lag'][a:b]) for r in v],tags)
  stats['mean_class']=boot([r['R']/r['J'] if r['J'] else np.nan for r in v],tags);stats['classes_above5']=boot([sum(s>5 for s in r['component_sizes']) for r in v],tags)
  z['intervals']=stats
  for f,t in FLOORS.items():
   k=z['floors'][f]['count'];z['floors'][f].update(n=len(v),rate=k/len(v),exact95=cp(k,len(v)))
  z['mask_exact']=dict(count=sum(r['mask_exact'] for r in v),n=len(v));z['w']=v[0]['w'];z['placement']=v[0]['placement']
  for typ in ('transfer','site83'):
   zz={}
   for group in ('all','E1W1','E4E5','rest'):
    rr=[]
    for b in range(5):
     hits=[r[typ][group][b][0] for r in v];den=[r[typ][group][b][1] for r in v];n=sum(den)
     if n:rr.append(dict(hits=sum(hits),opportunities=n,rate=sum(hits)/n,whole_block95=boot([h/d for h,d in zip(hits,den)],tags,False)['whole_block95']))
     else:rr.append(dict(hits=0,opportunities=0,rate=None,whole_block95=None))
    zz[group]=rr
   z[typ]=zz
 return out

def transfer_excess(rows):
 by=collections.defaultdict(dict)
 for r in rows:by[r['id']][r['trial']]=r
 out={}
 for arm,rr in by.items():
  first=next(iter(rr.values()))
  if first['control'] or first['w']=='R0':continue
  zeros=[v for v in by.values() if next(iter(v.values()))['machine']==first['machine'] and next(iter(v.values()))['w']=='R0' and not next(iter(v.values()))['control']]
  if not zeros:continue
  zero=zeros[0];ts=sorted(rr.keys()&zero.keys());z={}
  for group in ('all','E1W1','E4E5','rest'):
   v=[]
   for b in range(5):
    den=[rr[t]['site83'][group][b][1] for t in ts]
    if sum(den):
     dif=[(rr[t]['site83'][group][b][0]-zero[t]['site83'][group][b][0])/d for t,d in zip(ts,den)];tags=[(rr[t]['language'],rr[t]['book']['book']) for t in ts];v.append(dict(excess=statistics.mean(dif),whole_block95=boot(dif,tags,False)['whole_block95'],n=len(ts),opportunities=sum(den)))
    else:v.append(dict(excess=None,whole_block95=None,n=len(ts),opportunities=0))
   z[group]=v
  out[arm]=z
 return out

def write_tables(rows,name,base=P,ledger_path=None,expected=None):
 z=finalizer(rows,expected,ledger_path);z['transfer_excess_vs_R0']=transfer_excess(rows)
 if rows and rows[0]['stage'] in ('screen','frame_report'):
  z['generic_main_label']=z['label'];z['label']='DESCRIPTIVE_'+rows[0]['stage'].upper()
 for group in z['groups'].values():group.get('intervals',{}).pop('runs13',None)
 save(name+'.json',z,base);(base/(name+'.md')).write_text(markdown(z));return z
