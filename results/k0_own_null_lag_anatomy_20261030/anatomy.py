#!/Users/vycdev/eyeloop/venv/bin/python
"""Step 401: independent descriptive reducer for frozen synthetic packets."""
import argparse, collections, hashlib, itertools, json, math, pathlib, random, statistics, time

ROOT=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle-lane13')
SPECS=[(370,3,'marathon22_s2_late_returns_20261030','main'),(381,6,'lf4_core_strength_dose_curve_20261030','main'),(386,2,'marathon23_late_returns_no_reader_20261030','pilot')]
OPEN=[24,24,24,5,9,5,20,20,20]
WINDOWS=[(1,4),(5,8),(9,16),(17,32),(33,64)]

def dump(p,x):
 p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n')
def digest(p):
 b=p.read_bytes();return {'bytes':len(b),'sha256':hashlib.sha256(b).hexdigest()}
def load(p):return json.loads(p.read_text())
def pair_direct(a,b):
 d=next((i for i,(x,y) in enumerate(zip(a,b)) if x!=y),None)
 h=[0]*64;o=[0]*64
 if d is None or d==0:return d,h,o
 for k in range(1,65):
  t=d+k
  if t<len(a) and t<len(b):o[k-1]+=1;h[k-1]+=int(a[t]==b[t])
 return d,h,o
def pair_vector(a,b):
 eq=[x==y for x,y in zip(a,b)]
 if not eq or all(eq):return None,[0]*64,[0]*64
 d=eq.index(False)
 if d==0:return d,[0]*64,[0]*64
 tail=eq[d+1:d+65];return d,[int(x) for x in tail]+[0]*(64-len(tail)),[1]*len(tail)+[0]*(64-len(tail))
def count(S,fn):
 hits=[0]*64;opp=[0]*64;forks=[]
 for i,j in itertools.combinations(range(len(S)),2):
  d,h,o=fn(S[i],S[j]);forks.append(d)
  hits=[x+y for x,y in zip(hits,h)];opp=[x+y for x,y in zip(opp,o)]
 return {'hits':hits,'opp':opp,'forks':forks}
def windows(a):return [sum(a[l-1:r]) for l,r in WINDOWS]
def frac(a,b):return a/(a+b) if a+b else None
def decomp(a,b,c,d):
 vals=[frac(a,b),frac(c,b),frac(a,d),frac(c,d)]
 if any(v is None for v in vals):return None
 f00,f10,f01,f11=vals
 ea=((f10-f00)+(f11-f01))/2;la=((f01-f00)+(f11-f10))/2
 assert abs(ea+la-(f11-f00))<1e-12
 return [ea,la]
def protected(S,H):
 B=[[False]*len(s) for s in S]
 for h in H:
  for i,start,end in [(h['i'],h['start'],h['end']),(h['j'],h['other_start'],h['other_end'])]:
   assert 0<=i<9 and 0<=start<=end<=len(S[i]) and end-start==h['length']
   for t in range(start,end):B[i][t]=True
 return B
def validate(p,n):
 assert p['id']=='K0' and n['id']=='K0_NULL' and n['parent_id']=='K0' and p['trial']==n['trial'] and p['language']==n['language'] and not p['control'] and n['control']
 A,C=p['S'],n['S']; assert len(A)==len(C)==9
 B=protected(A,p['H']); P=n['null_receipt']['P'];assert sorted(P)==list(range(83))
 assert n['null_receipt']['protected_blocks']==len(p['H'])
 for i,(a,c) in enumerate(zip(A,C)):
  assert len(a)==len(c) and collections.Counter(a)==collections.Counter(c)
  assert all(x!=y for x,y in zip(a,a[1:])) and all(x!=y for x,y in zip(c,c[1:]))
  for t,(x,y) in enumerate(zip(a,c)):
   if t<=OPEN[i]:assert x==y
   if B[i][t]:assert y==P[x]
 assert count(A,pair_direct)['forks']==count(C,pair_direct)['forks']
 return B
def analyse(p,n):
 B=validate(p,n); A,C=p['S'],n['S']; u=count(A,pair_direct);v=count(C,pair_direct)
 assert u==count(A,pair_vector) and v==count(C,pair_vector) and u['opp']==v['opp']
 parts={}
 for i,j in itertools.combinations(range(9),2):
  d,_,_=pair_direct(A[i],A[j])
  if d is None or d==0:continue
  for k in range(1,65):
   t=d+k
   if t>=min(len(A[i]),len(A[j])):continue
   label=('neither','one','both')[int(B[i][t])+int(B[j][t])]; fixed=int(t<=OPEN[i])+int(t<=OPEN[j]); w=next(q for q,(lo,hi) in enumerate(WINDOWS) if lo<=k<=hi)
   key=f'{w}:{label}:fixed{fixed}';z=parts.setdefault(key,[0,0,0,0]);x=A[i][t]==A[j][t];y=C[i][t]==C[j][t]
   if label=='both':assert x==y
   z[0]+=1;z[1]+=int(x and y);z[2]+=int(x and not y);z[3]+=int(not x and y)
 for w in range(5):
  z=[v for k,v in parts.items() if int(k.split(':')[0])==w]
  assert sum(x[0] for x in z)==windows(u['opp'])[w]
  assert sum(x[1]+x[2] for x in z)==windows(u['hits'])[w]
  assert sum(x[1]+x[3] for x in z)==windows(v['hits'])[w]
 a,b=sum(u['hits'][:8]),sum(u['hits'][8:32]);c,d=sum(v['hits'][:8]),sum(v['hits'][8:32])
 return {'trial':p['trial'],'language':p['language'],'original':u,'null':v,'early_late':[a,b,c,d],'E8':[frac(a,b),frac(c,d)],'decomposition':decomp(a,b,c,d),'parts':parts}
def project(x):return {k:x[k] for k in ('id','trial','control','language','S','H','parent_id','null_receipt') if k in x}
def sources():
 out=[]
 for study,lane,sub,stage in SPECS:
  base=pathlib.Path(f'/Users/vycdev/code/NoitaEyePuzzle-lane{lane}/results/{sub}');stream=base/'generated'/f'{stage}_packets.jsonl';score=base/'generated'/f'{stage}_scores.jsonl';manifest=load(base/'GENERATED_MANIFEST.json');
  for path in [stream,score]:
   e=[e for e in manifest['files'] if e['path'] in [str(path.relative_to(base)),str(path.relative_to(base.parent.parent))]]
   assert len(e)==1,(path,len(e));assert digest(path)=={k:e[0][k] for k in ('bytes','sha256')},path
  seal=load(base/(stage.upper()+'_CLOSED_SEAL.json'))
  for path in (stream,score):
   pin=[x for x in seal['pins'] if pathlib.Path(x['path']).name==path.name];assert len(pin)==1 and digest(path)=={k:pin[0][k] for k in ('bytes','sha256')}
  protocol=load(base/(stage.upper()+'_PROTOCOL.json')); ids=protocol['trials'];assert len(ids)==len(set(ids))==protocol['n']
  rows={}
  for line in stream.open():
   x=json.loads(line)
   if x['id'] not in ('K0','K0_NULL'):continue
   k=(x['trial'],x['id']);assert k not in rows;rows[k]=project(x)
  assert set(rows)==set(itertools.product(ids,['K0','K0_NULL']))
  groups=[(rows[(i,'K0')],rows[(i,'K0_NULL')]) for i in ids]
  for p,n in groups:assert p['language'] in ('en','fi') and p['language']==n['language']
  out.append({'study':study,'base':str(base),'stream':str(stream),'stream_digest':digest(stream),'score':str(score),'score_digest':digest(score),'protocol_digest':digest(base/(stage.upper()+'_PROTOCOL.json')),'manifest_digest':digest(base/'GENERATED_MANIFEST.json'),'closed_seal_digest':digest(base/(stage.upper()+'_CLOSED_SEAL.json')),'closure_digest':digest(base/'INPUT_CLOSURE.json'),'book_digest':digest(base/'BOOK_PINS.json') if (base/'BOOK_PINS.json').exists() else None,'ids':ids,'languages':[p['language'] for p,n in groups],'groups':groups})
 return out

def controls():
 N=0
 for la in range(1,5):
  for lb in range(1,5):
   for a in itertools.product(range(2),repeat=la):
    for b in itertools.product(range(2),repeat=lb):assert pair_direct(a,b)==pair_vector(a,b);N+=1
 for lag in [1,4,8,16,32,64]:
  a=[0]*66;b=[0,1]+[1]*64;b[1+lag]=0;d,h,o=pair_direct(a,b);assert d==1 and h[lag-1]==1 and o[lag-1]==1
 a=[0]*70;b=[0,1]+[0]*68
 assert sum(pair_direct(a,b)[1])==64
 assert pair_direct([0,1],[0,2])[0]==1 and sum(pair_direct([0,1],[0,2])[2])==0
 S=[([i]+[0,1]*40) for i in range(9)];assert count(S,pair_direct)==count(S,pair_vector)
 assert decomp(0,0,1,1) is None and decomp(1,1,0,0) is None and decomp(1,1,2,1) is not None
 # Labelled count instruments exercise the exact same summary and decomposition path.
 for n in [8,32]:
  v=[(4,4,2,6)]*n;assert sum(c-a for a,b,c,d in v)==-2*n and sum(d-b for a,b,c,d in v)==2*n
  assert all(abs((frac(c,d)-frac(a,b))-sum(decomp(a,b,c,d)))<1e-12 for a,b,c,d in v)
  assert all(decomp(a,b,a,b)==[0,0] for a,b,_,_ in v)
 # Identity-parent full-size instrument and invalid-map/invariant checks.
 S=[[((t+i) % 83) for t in range(120)] for i in range(9)]
 p={'id':'K0','trial':401000000,'language':'en','control':False,'S':S,'H':[{'i':0,'j':1,'start':30,'end':40,'other_start':30,'other_end':40,'length':10}]}
 n={'id':'K0_NULL','parent_id':'K0','trial':401000000,'language':'en','control':True,'S':[x[:] for x in S],'null_receipt':{'P':list(range(83)),'protected_blocks':1}}
 x=analyse(p,n);assert x['early_late'][0:2]==x['early_late'][2:4] and x['decomposition'] in ([0,0],None)
 import copy
 for bad in ('parent','permutation','block','histogram'):
  z=copy.deepcopy(n)
  if bad=='parent':z['parent_id']='wrong'
  if bad=='permutation':z['null_receipt']['P'][0]=1
  if bad=='block':z['S'][0][30],z['S'][0][45]=z['S'][0][45],z['S'][0][30]
  if bad=='histogram':z['S'][0][80]=z['S'][0][81]
  try:validate(p,z)
  except AssertionError:pass
  else:raise AssertionError('accepted corrupt '+bad)
 # Round-trip each declared outcome and undefined decomposition through disk.
 import tempfile
 with tempfile.TemporaryDirectory(dir=ROOT/'results/k0_own_null_lag_anatomy_20261030/generated') as td:
  for status in ['DESCRIPTIVE_COMPLETE','DISCREPANCY','FAILED_CONTROL','INCOMPLETE']:
   f=pathlib.Path(td)/status/'receipt.json';dump(f,{'status':status,'decomposition':None});assert load(f)=={'status':status,'decomposition':None}
 return {'serialized_outcomes':['DESCRIPTIVE_COMPLETE','DISCREPANCY','FAILED_CONTROL','INCOMPLETE'],'short_pairs':N,'boundary_lags':[1,4,8,16,32,64],'count_instruments':[8,32],'nine_body':True,'undefined':True}

def median(xs):return statistics.median(xs) if xs else None
def quant(xs,q):
 xs=sorted(xs);t=(len(xs)-1)*q;i=int(t);return xs[i]+(xs[min(i+1,len(xs)-1)]-xs[i])*(t-i)
def summaries(rows):
 result={}
 for study in (370,381,386):
  for lang in ('all','en','fi'):
   rr=[r for r in rows if r['study']==study and (lang=='all' or r['language']==lang)]
   d={'n':len(rr),'undefined_E8':[sum(r['E8'][j] is None for r in rr) for j in (0,1)],'undefined_decomposition':sum(r['decomposition'] is None for r in rr)}
   for side in ('original','null'):
    counts=[r[side] for r in rr];hh=[sum(x['hits'][i] for x in counts) for i in range(64)];oo=[sum(x['opp'][i] for x in counts) for i in range(64)]
    d[side]={'lag_hits':hh,'lag_opp':oo,'lag_pooled_rate':[h/o if o else None for h,o in zip(hh,oo)],'lag_median_group_rate':[median([x['hits'][i]/x['opp'][i] for x in counts if x['opp'][i]]) for i in range(64)],'window_hits':windows(hh),'window_opp':windows(oo),'window_pooled_rate':[h/o if o else None for h,o in zip(windows(hh),windows(oo))], 'window_median_group_rate':[median([windows(x['hits'])[i]/windows(x['opp'])[i] for x in counts if windows(x['opp'])[i]]) for i in range(5)],'S2':sum(hh[:32]),'early':sum(hh[:8]),'late':sum(hh[8:32]),'pooled_E8':frac(sum(hh[:8]),sum(hh[8:32])),'median_group_E8':median([r['E8'][side=='null'] for r in rr if r['E8'][side=='null'] is not None])}
   d['paired_early_difference']=sum(r['early_late'][2]-r['early_late'][0] for r in rr);d['paired_late_difference']=sum(r['early_late'][3]-r['early_late'][1] for r in rr)
   d['paired_mean_E8_difference']=statistics.mean([r['E8'][1]-r['E8'][0] for r in rr if None not in r['E8']]) if any(None not in r['E8'] for r in rr) else None
   d['paired_mean_window_rate_difference']=[statistics.mean([windows(r['null']['hits'])[i]/windows(r['null']['opp'])[i]-windows(r['original']['hits'])[i]/windows(r['original']['opp'])[i] for r in rr if windows(r['original']['opp'])[i]]) for i in range(5)]
   parts=collections.defaultdict(lambda:[0,0,0,0])
   for r in rr:
    for k,v in r['parts'].items():parts[k]=[a+b for a,b in zip(parts[k],v)]
   d['parts']=dict(parts);result[f'{study}:{lang}']=d
 return result

def bootstrap(rows):
 rng=random.Random(401200000);indices={};intervals={}
 for study in (370,381,386):
  strata={l:[i for i,r in enumerate(rows) if r['study']==study and r['language']==l] for l in ('en','fi')};draws=[];vals=collections.defaultdict(list);missing=collections.Counter()
  for _ in range(2000):
   ix=[rng.choice(strata[l]) for l in ('en','fi') for j in strata[l]];draws.append(ix)
   for l in ('all','en','fi'):
    sample=[rows[i] for i in ix if l=='all' or rows[i]['language']==l]
    for side in ('original','null'):
     for k in range(64):
      h=sum(r[side]['hits'][k] for r in sample);o=sum(r[side]['opp'][k] for r in sample)
      if o:vals[f'{l}:{side}:lag{k+1}:pooled_rate'].append(h/o)
     for k in range(5):
      h=sum(windows(r[side]['hits'])[k] for r in sample);o=sum(windows(r[side]['opp'])[k] for r in sample)
      if o:vals[f'{l}:{side}:window{k}:pooled_rate'].append(h/o)
     a=sum(r['early_late'][0 if side=='original' else 2] for r in sample);b=sum(r['early_late'][1 if side=='original' else 3] for r in sample)
     if a+b:vals[f'{l}:{side}:pooled_E8'].append(a/(a+b))
    for k in range(64):
     dif=[r['null']['hits'][k]/r['null']['opp'][k]-r['original']['hits'][k]/r['original']['opp'][k] for r in sample if r['original']['opp'][k]]
     if dif:vals[f'{l}:paired_lag{k+1}'].append(statistics.mean(dif))
    for k in range(5):
     dif=[windows(r['null']['hits'])[k]/windows(r['null']['opp'])[k]-windows(r['original']['hits'])[k]/windows(r['original']['opp'])[k] for r in sample if windows(r['original']['opp'])[k]]
     if dif:vals[f'{l}:paired_window{k}'].append(statistics.mean(dif))
    dif=[r['E8'][1]-r['E8'][0] for r in sample if None not in r['E8']]
    if dif:vals[f'{l}:paired_E8'].append(statistics.mean(dif))
    else:missing[l]+=1
  indices[str(study)]=draws;intervals[str(study)]={k:{'low':quant(v,.025),'high':quant(v,.975),'defined':len(v)} for k,v in vals.items()};intervals[str(study)]['undefined_resamples']=dict(missing)
 return indices,intervals

def historical(src,rows):
 out=[]
 for s in src:
  scores={}
  for line in pathlib.Path(s['score']).open():
   x=json.loads(line)
   if x['id'] in ('K0','K0_NULL'):scores[(x['trial'],x['id'])]=x
  for r in [r for r in rows if r['study']==s['study']]:
   for side,id in [('original','K0'),('null','K0_NULL')]:
    a=r[side];v=scores[(r['trial'],id)]; mismatch=[]
    for field,own in [('lag_counts',a['hits']),('opportunities',a['opp']),('counts',windows(a['hits'])),('bin_opportunities',windows(a['opp'])),('S2',sum(a['hits'][:32]))]:
     if v[field]!=own:mismatch.append(field)
    if v['E8']!=r['E8'][side=='null']:mismatch.append('E8')
    out.append({'study':s['study'],'trial':r['trial'],'id':id,'mismatch':mismatch})
 return out

def main():
 ap=argparse.ArgumentParser();ap.add_argument('mode',choices=['freeze','pilot','census','rebuild']);ap.add_argument('--out',required=True);args=ap.parse_args();out=pathlib.Path(args.out);out.mkdir(parents=True,exist_ok=True)
 if args.mode=='freeze':
  c=controls();src=sources();scope=[{k:v for k,v in s.items() if k!='groups'} for s in src];dump(out/'freeze.json',{'scope':scope,'controls':c,'code':digest(pathlib.Path(__file__)),'definitions':'d first unequal; exclude d=0/no fork and d; k 1..64; windows 1-4,5-8,9-16,17-32,33-64; E8=sum 1-8 / sum 1-32; two-order symmetric count decomposition; bootstrap 2000 stratified within study seed 401200000','pilot':'first EN and first FI in each protocol order; included in census'})
  return
 frozen=load(out/'freeze.json');assert frozen['code']==digest(pathlib.Path(__file__));src=sources();assert [{k:v for k,v in s.items() if k!='groups'} for s in src]==frozen['scope']
 rows=[]
 for s in src:
  seen=set()
  for p,n in s['groups']:
   if args.mode=='pilot' and p['language'] in seen:continue
   seen.add(p['language']);r=analyse(p,n);r['study']=s['study'];rows.append(r)
 dump(out/('pilot.json' if args.mode=='pilot' else 'census.json'),rows)
 if args.mode=='pilot':assert len(rows)==6;return
 assert len(rows)==72
 summary=summaries(rows);indices,intervals=bootstrap(rows);dump(out/'summary.json',summary);dump(out/'indices.json',indices);dump(out/'intervals.json',intervals)
 # Counts and tables are sealed before opening producer score records.
 dump(out/'count_seal.json',{k:digest(out/k) for k in ('census.json','summary.json','indices.json','intervals.json')})
 compare=historical(src,rows);dump(out/'comparison.json',compare)
 lines=['# K0 own-null lag anatomy','',f'DESCRIPTIVE_COMPLETE: {len(rows)} matched synthetic groups. E8 is hits 1–8 divided by hits 1–32; smaller means later-shaped.','']
 for key,v in summary.items():
  a=v['original'];b=v['null'];lines.append(f"- {key} (n={v['n']}): early {a['early']} → {b['early']}; late {a['late']} → {b['late']}; pooled E8 {a['pooled_E8']:.6f} → {b['pooled_E8']:.6f}; median group E8 {a['median_group_E8']:.6f} → {b['median_group_E8']:.6f}; undefined decomposition {v['undefined_decomposition']}.")
 lines+=['',f"Historical selected-field comparison: {sum(bool(x['mismatch']) for x in compare)} of {len(compare)} records differ.",'','The full lag/window rates, paired changes, attribution, decomposition and stratified bootstrap are in the serialized receipts. This is accounting under a conditioned null, not causal evidence about a cipher mechanism. The producer packets and detector are inputs; null mixing and uniformity are not certified. No Eye input was accessed, no source or key was inferred, and no physical encoding claim is made.']
 (out/'report.md').write_text('\n'.join(lines)+'\n')
if __name__=='__main__':main()
