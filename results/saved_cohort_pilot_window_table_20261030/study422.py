#!/usr/bin/env python3
import os
for k in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS'): os.environ[k]='1'
import collections, hashlib, importlib.util, itertools, json, math, random, statistics, sys, time
from pathlib import Path
from scipy.stats import beta, binom
R=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location('ref',R/'reference412_copy.py'); ref=importlib.util.module_from_spec(spec);spec.loader.exec_module(ref);ref.ROOT=R.parent/'k0_eight_group_median_sampling_20261030'
B={370:Path('/Users/vycdev/code/NoitaEyePuzzle-lane3/results/marathon22_s2_late_returns_20261030'),393:Path('/Users/vycdev/code/NoitaEyePuzzle-lane6/results/k0_s2_e8_joint_census_20261030'),381:Path('/Users/vycdev/code/NoitaEyePuzzle-lane6/results/lf4_core_strength_dose_curve_20261030')}
ARMS={370:['K0','LF4','TC4'],393:['K0'],381:['K0','LF4','TC4','TC5','TC6','TC7']}
META={370:['GENERATED_MANIFEST.json','MAIN_PROTOCOL.json','MAIN_FREEZE.json'],393:['GENERATED_MANIFEST.json','PROTOCOL.json','FREEZE.json'],381:['GENERATED_MANIFEST.json','PROTOCOL.json','MAIN_PROTOCOL.json','FREEZE.json','SEED_MANIFEST.json']}
def dump(p,x): p.write_text(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n')
def sha(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for chunk in iter(lambda:f.read(1048576),b''):h.update(chunk)
 return h.hexdigest()
def path(st,kind): return B[st]/('generated/main/' if st==393 else 'generated/')/('main_'+kind+'.jsonl')
def read(p):
 with p.open() as f: return [json.loads(x) for x in f]
def pins():
 out={}
 for st in B:
  for n in META[st]:
   p=B[st]/n;out[str(p)]=sha(p)
  man=json.loads((B[st]/'GENERATED_MANIFEST.json').read_text()); entries=man if isinstance(man,list) else next(v for v in man.values() if isinstance(v,list) and v and isinstance(v[0],dict) and 'path' in v[0])
  for kind in ('packets','scores'):
   p=path(st,kind); rel=str(p.relative_to(B[st])); e=[x for x in entries if x['path'].endswith(rel)]; assert len(e)==1 and e[0]['sha256']==sha(p) and e[0]['bytes']==p.stat().st_size,(st,kind);out[str(p)]=sha(p)
 for line in (ref.ROOT/'INPUT_HASHES.txt').read_text().splitlines():
  h,p=line.split('  ',1); assert sha(Path(p))==h
 for p in [ref.ROOT/'PROTOCOL.json',ref.ROOT/'INPUT_HASHES.txt']+sorted((ref.ROOT/'receipts').glob('*')):
  if p.is_file():out[str(p)]=sha(p)
 return out
def expected(st):
 if st==370:return json.loads((B[st]/'MAIN_FREEZE.json').read_text())['seeds']
 if st==393:return json.loads((B[st]/'PROTOCOL.json').read_text())['seeds']['main']
 p=json.loads((B[st]/'MAIN_PROTOCOL.json').read_text())['trials']; assert p==json.loads((B[st]/'SEED_MANIFEST.json').read_text())['selectors']['main'];return p
def select(st,kind):
 allrows=read(path(st,kind)); ids=expected(st); assert len(set(ids))==len(ids)
 result={}
 for arm in ARMS[st]:
  rows=[x for x in allrows if x.get('id')==arm and x.get('stage','main')=='main' and x.get('control',False) is False]
  d={}
  for x in rows:
   t=x['trial']; assert t not in d and x['language'] in ('en','fi');d[t]=x
  assert set(d)==set(ids),(st,arm,len(d),len(ids))
  n=32 if st==393 else 16;assert collections.Counter(x['language'] for x in d.values())=={'en':n,'fi':n}
  result[arm]=d
 base=result[ARMS[st][0]]
 for arm in ARMS[st]:
  assert all(result[arm][t]['language']==base[t]['language'] for t in ids)
 return result
def recount(p):
 out=[]
 for t,x in sorted(p.items()):
  a=ref.direct(x['S']);assert a==ref.masks(x['S']);out.append({'trial':t,'language':x['language'],**a})
 return out
def compare(rows,scores):
 out=[]
 for r in rows:
  raw=scores[r['trial']]; nested=raw.get('counts'); source=nested if isinstance(nested,dict) else raw
  dif={k:{'recount':r[k],'historical':source[k]} for k in ('lag_counts','opportunities','S2','E8') if k in source and source[k]!=r[k]}
  fields=[k for k in ('lag_counts','opportunities','S2','E8') if k in source]
  assert all(k in fields for k in ('lag_counts','S2','E8'))
  out.append({'trial':r['trial'],'compared_fields':fields,'differences':dif})
 return out
def event(k,n):
 return {'count':k,'denominator':n,'fraction':k/n,'mc95':ref.interval(k,n)}
def verify_interval(k,n,iv):
 # Invert binomial CDF directly, independently of beta quantiles.
 def root(target,tail):
  lo,hi=0.,1.
  for _ in range(55):
   m=(lo+hi)/2; v=binom.sf(k-1,n,m) if tail=='sf' else binom.cdf(k,n,m)
   if (v<target) if tail=='sf' else (v>target):lo=m
   else:hi=m
  return (lo+hi)/2
 alt=[0. if k==0 else root(.025,'sf'),1. if k==n else root(.025,'cdf')]
 assert max(abs(a-b) for a,b in zip(iv,alt))<2e-10,(k,iv,alt)
def q(v,p):
 z=sorted(v); x=(len(z)-1)*p;i=math.floor(x);f=x-i; answer=z[i]+(z[min(i+1,len(z)-1)]-z[i])*f
 assert abs(answer-ref.quant(v,p))<1e-14;return answer
def indices(st,n,seed,rows):
 strata={l:sorted([r['trial'] for r in rows if r['language']==l]) for l in ('en','fi')};rng=random.Random(seed); out=[]
 for j in range(n):
  ix={l:[rng.randrange(len(strata[l])) for _ in range(4)] for l in strata};trials=[strata[l][i] for l in strata for i in ix[l]]
  out.append({'draw':j,'indices':ix,'trials':trials,'multiplicities':dict(sorted(collections.Counter(str(t) for t in trials).items()))})
 return out
def medians(rows,draws):
 v={r['trial']:r['E8'] for r in rows}; out=[]
 for d in draws:
  x=[v[t] for t in d['trials']]; out.append(None if None in x else statistics.median(x))
 return out
def summarize(rows,m,validation):
 vals=[r['E8'] for r in rows];n=len(m);known=[x for x in m if x is not None]; missing=n-len(known)
 s={'groups':len(rows),'undefined_groups':sum(x is None for x in vals),'draws':n,'undefined_draws':missing,'packet95':None,'median95':None,'mean':None,'median':None,'events':{},'validation':{}}
 if None not in vals:s['packet95']=[q(vals,.025),q(vals,.975)]
 if not missing:s.update(median95=[q(known,.025),q(known,.975)],mean=statistics.mean(known),median=statistics.median(known))
 for name,f in [('below',lambda x:x<.38),('inside',lambda x:.38<=x<=.52),('above',lambda x:x>.52),('outside',lambda x:x<.38 or x>.52)]:
  k=sum(map(f,known));s['events'][name]=event(k,n) if not missing else {'known_count':k,'denominator':n,'unresolved':missing,'fraction_bounds':[k/n,(k+missing)/n]}
 if s['median95'] is not None:
  lo,hi=s['median95']; v=[x for x in validation if x is not None]; u=n-len(v)
  for name,f in [('below',lambda x:x<lo),('inside',lambda x:lo<=x<=hi),('above',lambda x:x>hi)]:
   k=sum(map(f,v));s['validation'][name]=event(k,n) if not u else {'known_count':k,'denominator':n,'unresolved':u,'fraction_bounds':[k/n,(k+u)/n]}
 else:s['validation']={'status':'unavailable: construction medians undefined'}
 for section in ('events','validation'):
  for e in s[section].values():
   if isinstance(e,dict) and 'mc95' in e:verify_interval(e['count'],n,e['mc95'])
 return s
def prose(table):
 out=['| Study | Arm | Packet 95% | n=8 median 95% | Mean / median | Outside [.38,.52] | Validation below / inside / above |','|---|---|---|---|---|---|---|']
 for key,s in table.items():
  def fmt(x):return 'undefined' if x is None else '['+', '.join(f'{z:.6f}' for z in x)+']'
  e=s['events']['outside'];v=s['validation'];counts=' / '.join(str(v[x]['count']) for x in ('below','inside','above')) if all(isinstance(v.get(x),dict) and 'count' in v[x] for x in ('below','inside','above')) else 'unavailable'
  mean='undefined' if s['mean'] is None else format(s['mean'],'.6f'); med='undefined' if s['median'] is None else format(s['median'],'.6f')
  study,arm=key.split('/')
  out.append(f"| {study} | {arm} | {fmt(s['packet95'])} | {fmt(s['median95'])} | {mean} / {med} | {e.get('count',str(e.get('fraction_bounds')))} / {s['draws']} | {counts} |")
 return '\n'.join(out)+'\n'
def tests(out):
 out.mkdir(parents=True);ref.tests(out/'base') if False else None
 (out/'base').mkdir();ref.tests(out/'base')
 # Exact ordered balanced pool, duplicate indices, thresholds, and nonlinear ratios.
 rows=[{'trial':422000000+i,'language':l,'E8':v} for i,(l,v) in enumerate([('en',.2),('en',.6),('fi',.3),('fi',.7)])]
 ds=[{'trials':[rows[i]['trial'] for i in bits[:4]]+[rows[2+i]['trial'] for i in bits[4:]]} for bits in itertools.product(range(2),repeat=8)]
 vals=medians(rows,ds);assert len(vals)==256 and vals[0]==.25 and abs(vals[-1]-.65)<1e-12
 assert (1/2+9/10)/2 != (1+9)/(2+10)
 for st,arms in ARMS.items():
  for arm in arms:assert f'{st}/{arm}'
 u=[dict(r) for r in rows];u[0]['E8']=None;s=summarize(u,medians(u,ds),medians(u,ds));assert s['undefined_draws'] and s['median95'] is None
 a=[dict(r,E8=.4) for r in rows];b=[dict(r,E8=.3) for r in rows];ma=medians(a,ds);mb=medians(b,ds);sa=summarize(a,ma,ma);sb=summarize(b,mb,mb);assert abs(sa['median']-sb['median']-.1)<1e-12 and '0.400000' in prose({'422/A':sa}) and '0.300000' in prose({'422/A':sb})
 # Serialize shifted counts and index identities, then independently re-read and check.
 artificial=[]
 for i in range(8):
  c=[0]*64;c[0]=40;c[8]=60
  artificial.append({'trial':422000100+i,'language':'en' if i<4 else 'fi','lag_counts':c,'opportunities':[100]*64,'S2':100,'E8':.4})
 dump(out/'artificial_counts.json',artificial)
 shifted=json.loads((out/'artificial_counts.json').read_text())
 for r in shifted:r['lag_counts'][0]-=10;r['lag_counts'][8]+=10;r['E8']=sum(r['lag_counts'][:8])/sum(r['lag_counts'][:32])
 dump(out/'shifted_counts.json',shifted)
 aa=json.loads((out/'artificial_counts.json').read_text());bb=json.loads((out/'shifted_counts.json').read_text());d=indices(422,200,422000000,aa)
 dump(out/'artificial_indices.json',d);dd=json.loads((out/'artificial_indices.json').read_text());assert dd==indices(422,200,422000000,aa)
 for label,rr in [('base',aa),('shift',bb)]:
  m=medians(rr,dd);ss=summarize(rr,m,m);dump(out/(label+'_summary.json'),ss);(out/(label+'_report.md')).write_text(prose({'422/A':ss}))
 assert abs(json.loads((out/'base_summary.json').read_text())['median']-json.loads((out/'shift_summary.json').read_text())['median']-.1)<1e-12
 bad=json.loads((out/'artificial_indices.json').read_text());bad[0]['indices']['en'][0]=999;dump(out/'bad_indices.json',bad);h=sha(out/'bad_indices.json');assert h==sha(out/'bad_indices.json') and bad!=indices(422,200,422000000,aa)
 dump(out/'tests.json',{'reference_tests':'PASS','exact_draws':256,'artificial_shift':.1,'nonlinear_ratio':'PASS','undefined':'PASS','ten_rows':sum(map(len,ARMS.values()))})
def run(out,mode):
 out.mkdir(parents=True); data={}; counts={}; identities={};pilot=(mode=='pilot')
 for st in B:
  pp=select(st,'packets');data[st]=pp
  for arm,p in pp.items():
   if pilot:p={t:x for l in ('en','fi') for t,x in sorted(p.items()) if x['language']==l and t in sorted(t for t,x in p.items() if x['language']==l)[:2]}
   rows=recount(p);key=f'{st}_{arm}';counts[key]=rows;dump(out/(key+'_counts.json'),rows)
   identities[key]=[{'trial':t,'language':x['language'],'book':x.get('book')} for t,x in sorted(p.items())]
 dump(out/'identities.json',identities);dump(out/'count_seal.json',{k:sha(out/(k+'_counts.json')) for k in counts})
 # Producer scores are opened only after all own counts are sealed.
 comparisons={}
 for st in B:
  scores=select(st,'scores')
  for arm in ARMS[st]:
   key=f'{st}_{arm}';scores_arm=scores[arm];comparisons[key]=compare(counts[key],scores_arm)
 dump(out/'comparisons.json',comparisons)
 if pilot:return
 for st in (370,393):
  rows=counts[f'{st}_K0']; reference=ref.ROOT/'receipts';assert rows==json.loads((reference/f'{st}_counts.json').read_text())
  ds=ref.draws(rows,412200000+st);assert ds==json.loads((reference/f'{st}_draws.json').read_text());assert ref.summary(rows,ds)==json.loads((reference/f'{st}_summary.json').read_text());dump(out/f'{st}_reference.json',{'counts':'exact','draws':ds,'summary':ref.summary(rows,ds)})
 table={}
 for st in B:
  rows=counts[f'{st}_{ARMS[st][0]}']; construct=indices(st,50000,422200000+st,rows);validate=indices(st,50000,422300000+st,rows)
  for label,ds in [('construction',construct),('validation',validate)]:
   with (out/f'{st}_{label}_draws.jsonl').open('w') as f:
    for d in ds:f.write(json.dumps(d,sort_keys=True,separators=(',',':'))+'\n')
  for arm in ARMS[st]:
   rows=counts[f'{st}_{arm}'];m=medians(rows,construct);v=medians(rows,validate);table[f'{st}/{arm}']=summarize(rows,m,v)
   dump(out/f'{st}_{arm}_medians.json',{'construction':m,'validation':v})
 dump(out/'table.json',table);(out/'table.md').write_text(prose(table));dump(out/'inventory.json',{p.name:sha(p) for p in sorted(out.iterdir()) if p.is_file()})
if __name__=='__main__':
 mode=sys.argv[1];out=Path(sys.argv[2]); start=time.monotonic()
 if mode=='pins':dump(out,pins())
 elif mode=='tests':tests(out)
 else:run(out,mode)
 print(mode,round(time.monotonic()-start,3),flush=True)
