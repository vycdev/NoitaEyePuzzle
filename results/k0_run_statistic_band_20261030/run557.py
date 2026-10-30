import sys,json,hashlib,math,statistics,itertools,datetime
from pathlib import Path
from scipy.stats import beta
P=Path('results/k0_run_statistic_band_20261030'); G=P/'generated'
RAW=Path('/Users/vycdev/code/NoitaEyePuzzle-lane8/results/k0_nat_all_books_transfer_completed_20261030/generated/main/raw.jsonl')
EYE=Path('results/eye_first_hazard_schema_safe_recount_20261030/generated/projection.json')
def sha(b): return hashlib.sha256(b).hexdigest()
def save(p,x): p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n')
def now(): return datetime.datetime.now(datetime.timezone.utc).isoformat()
def score(bodies,drop=False):
 runs=[]; hits=0; ineligible=0
 for i,j in itertools.combinations(range(len(bodies)),2):
  if drop and (i,j)==(0,1): continue
  a,b=bodies[i],bodies[j]; n=min(len(a),len(b)); d=0
  while d<n and a[d]==b[d]: d+=1
  if d==0 or d==n: ineligible+=1;continue
  run=0
  for k in range(1,65):
   pos=d+k; eq=pos<n and a[pos]==b[pos]
   if eq: hits+=1;run+=1
   elif run: runs.append(run);run=0
  if run:runs.append(run)
 numerator=sum(r for r in runs if r>=2)
 return dict(Lmax=max(runs,default=0),N4=sum(r>=4 for r in runs),N8=sum(r>=8 for r in runs),RF=numerator/hits if hits else None,RF_n=numerator,returns=hits,ineligible=ineligible)
def check():
 raw=EYE.read_bytes(); assert sha(raw)=='f1d9db4b9c6799bb8f144a04cd97393dcd6a150eff821bab7104165ae951dc0d'
 b=json.loads(raw); full=score(b); drop=score(b,True)
 expected=[13,2,1,26,83]; expected_drop=[3,0,0,9,64]
 keys=['Lmax','N4','N8','RF_n','returns']
 assert [full[k] for k in keys]==expected,(full,expected)
 assert [drop[k] for k in keys]==expected_drop,(drop,expected_drop)
 save(P/'EYE_CONTROL.json',dict(utc=now(),projection_sha256=sha(raw),expected=expected,observed=full,expected_drop=expected_drop,observed_drop=drop))
 # Prefix a, mismatch b/c, five matches, a break, one match: 5/6.
 tests=[('run5',[list('ab12345xZ'),list('ac12345yZ')],[5,1,0,5,6,0]),('all_distinct',[list('abc'),list('xyz')],[0,0,0,0,0,1]),('identical',[list('abc'),list('abc')],[0,0,0,0,0,1])]
 out=[]
 for name,b,exp in tests:
  got=score(b); vals=[got[k] for k in keys+['ineligible']];out.append(dict(name=name,expected=exp,observed=got));assert vals==exp,(name,vals,exp)
 save(P/'CONTROLS.json',dict(utc=now(),tests=out,fixes=[]))
def quant(xs):
 x=sorted(v for v in xs if v is not None); return [x[max(0,math.ceil(len(x)*p)-1)] for p in (.025,.5,.975)] if x else None
def summary(rows):
 n=len(rows); hit=sum(x['Lmax']>=13 for x in rows); joint=sum(x['Lmax']>=13 and x['RF'] is not None and x['RF']>=26/83 for x in rows)
 ci=[0 if hit==0 else float(beta.ppf(.025,hit,n-hit+1)),1 if hit==n else float(beta.ppf(.975,hit+1,n-hit))]
 return dict(n=n,run13=hit,prob=hit/n,cp95=ci,joint_RF_ge_26_over_83=joint,quantiles={k:quant([x[k] for x in rows]) for k in ['Lmax','N4','N8','RF']},undefined_RF=sum(x['RF'] is None for x in rows))
def run(dest):
 raw=RAW.read_bytes(); digest=sha(raw); assert digest=='98da68d09bce05e98777d2be3065fdb3cea47e58018a9e711c7f95a10d320dc5'
 data=[json.loads(l) for l in raw.splitlines()];assert len(data)==384 and len({x['trial'] for x in data})==384
 assert all(len(x['S'])==9 and len(x['pt'])==9 for x in data)
 assert [x['cohort'] for x in data]==[i//8 for i in range(384)]
 rows=[dict(trial=x['trial'],language=x['language'],cohort=x['cohort'],full=score(x['S']),drop=score(x['S'],True)) for x in data]
 result={'stream_sha256':digest,'n':len(rows),'full':summary([r['full'] for r in rows]),'drop':summary([r['drop'] for r in rows]),'language':{},'conditional':{},'cohort_bands':{}}
 for mode in ['full','drop']:
  result['language'][mode]={lang:summary([r[mode] for r in rows if r['language']==lang]) for lang in ['en','fi']}
  selected=[r[mode] for r in rows if r[mode]['Lmax']>=13]
  result['conditional'][mode]=summary(selected) if selected else {'n':0}
  for size in (8,16):
   blocks=[rows[i:i+size] for i in range(0,384,size)]
   # As step 515, nearest-rank quantiles of within-block medians.
   medians={k:[statistics.median(r[mode][k] for r in block if r[mode][k] is not None) for block in blocks if any(r[mode][k] is not None for r in block)] for k in ['Lmax','N4','N8','RF']}
   result['cohort_bands'][f'{mode}_{size}']={'blocks':len(blocks),'median_quantiles':{k:quant(v) for k,v in medians.items()}}
 save(dest/'rows.json',rows);save(dest/'summary.json',result)
if __name__=='__main__':
 if sys.argv[1]=='controls':check()
 elif sys.argv[1]=='main': run(G/'main')
 elif sys.argv[1]=='rebuild':
  dest=G/'rebuild';assert not dest.exists();run(dest)
  for f in ['rows.json','summary.json']:
   a=json.loads((G/'main'/f).read_text());b=json.loads((dest/f).read_text());assert json.dumps(json.loads(json.dumps(a)),sort_keys=True)==json.dumps(json.loads(json.dumps(b)),sort_keys=True)
  save(P/'REBUILD.json',dict(utc=now(),status='PASS',method='JSON round-trip both sides, sorted dumps',files=['rows.json','summary.json'],hashes={f:sha((dest/f).read_bytes()) for f in ['rows.json','summary.json']}))
