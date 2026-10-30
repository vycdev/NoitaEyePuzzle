#!/usr/bin/env python3
import collections, hashlib, itertools, json, math, random, statistics, sys
from pathlib import Path
from scipy.stats import beta
ROOT=Path(__file__).resolve().parent
BASE={370:Path('/Users/vycdev/code/NoitaEyePuzzle-lane3/results/marathon22_s2_late_returns_20261030'),393:Path('/Users/vycdev/code/NoitaEyePuzzle-lane6/results/k0_s2_e8_joint_census_20261030')}
SEEDS={370:412200370,393:412200393}
def dump(p,x): p.write_text(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n')
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def direct(S):
 c=[0]*64; o=[0]*64
 for a,b in itertools.combinations(S,2):
  n=min(len(a),len(b)); d=0
  while d<n and a[d]==b[d]: d+=1
  if not 0<d<n: continue
  for lag in range(1,65):
   if d+lag<n:
    o[lag-1]+=1; c[lag-1]+=int(a[d+lag]==b[d+lag])
 return {'lag_counts':c,'opportunities':o,'S2':sum(c[:32]),'E8':sum(c[:8])/sum(c[:32]) if sum(c[:32]) else None}
def masks(S):
 counts=[0]*64; opp=[0]*64
 for a,b in itertools.combinations(S,2):
  eq=[x==y for x,y in zip(a,b)]; d=next((i for i,v in enumerate(eq) if not v),len(eq))
  if d==0 or d==len(eq): continue
  avail=eq[d+1:d+65]
  for i,v in enumerate(avail): counts[i]+=v; opp[i]+=1
 s=sum(counts[:32]); return {'lag_counts':counts,'opportunities':opp,'S2':s,'E8':sum(counts[:8])/s if s else None}
def select(rows,expected):
 out={}
 for x in rows:
  if x.get('id')!='K0' or x.get('control',False) is not False or x.get('stage','main')!='main': continue
  t=x['trial']; lang=x['language']
  if lang not in ('en','fi') or t in out: raise ValueError('language or duplicate')
  out[t]=x
 if set(out)!=set(expected) or len(expected)!=len(set(expected)): raise ValueError('missing or extra IDs')
 if any(not any(x['language']==l for x in out.values()) for l in ('en','fi')): raise ValueError('empty stratum')
 return out
def readlines(p): return [json.loads(l) for l in p.open()]
def verify_inputs():
 for line in (ROOT/'INPUT_HASHES.txt').read_text().splitlines():
  h,p=line.split('  ',1)
  if sha(Path(p))!=h: raise ValueError('input hash mismatch '+p)
 for study in BASE:
  b=BASE[study]; man=json.loads((b/'GENERATED_MANIFEST.json').read_text()); entries=man if isinstance(man,list) else next(v for v in man.values() if isinstance(v,list) and v and isinstance(v[0],dict) and 'path' in v[0])
  for kind in ('main_packets.jsonl','main_scores.jsonl'):
   rel=('generated/' if study==370 else 'generated/main/')+kind
   path=b/rel; matches=[e for e in entries if e['path'].endswith(rel)]
   if len(matches)!=1 or matches[0]['sha256']!=sha(path) or matches[0]['bytes']!=path.stat().st_size: raise ValueError('manifest mismatch')
def load(study):
 b=BASE[study]; rel='generated' if study==370 else 'generated/main'
 expected=json.loads((b/('MAIN_FREEZE.json' if study==370 else 'PROTOCOL.json')).read_text())['seeds']; expected=expected if study==370 else expected['main']
 packets=select(readlines(b/rel/'main_packets.jsonl'),expected)
 scores=select(readlines(b/rel/'main_scores.jsonl'),expected)
 n=16 if study==370 else 32
 if collections.Counter(x['language'] for x in packets.values())!={'en':n,'fi':n}: raise ValueError('stratum size')
 if any(scores[t]['language']!=p['language'] for t,p in packets.items()): raise ValueError('score language')
 return packets,scores
def recount(packets):
 out=[]
 for t,p in sorted(packets.items()):
  a=direct(p['S']); b=masks(p['S'])
  if a!=b: raise ValueError('reducer disagreement')
  out.append({'trial':t,'language':p['language'],**a})
 return out
def comparison(counts,scores):
 out=[]
 for r in counts:
  s=scores[r['trial']]; s=s.get('counts',s); dif={}
  for k in ('lag_counts','opportunities','S2','E8'):
   if k in s and s[k]!=r[k]: dif[k]={'recount':r[k],'historical':s[k]}
  out.append({'trial':r['trial'],'differences':dif})
 return out
def validate_counts(rows,packets):
 if len(rows)!=len(packets) or len({r['trial'] for r in rows})!=len(rows) or {r['trial'] for r in rows}!=set(packets): raise ValueError('count IDs')
 for r in rows:
  p=packets[r['trial']]
  if r['language']!=p['language'] or {k:r[k] for k in ('lag_counts','opportunities','S2','E8')}!=direct(p['S']): raise ValueError('altered counts')
def draws(rows,seed,n=200,indices=None,forced=None):
 strata={l:sorted((r for r in rows if r['language']==l),key=lambda r:r['trial']) for l in ('en','fi')}
 if not all(strata.values()) or len(rows)!=sum(map(len,strata.values())) or len({r['trial'] for r in rows})!=len(rows): raise ValueError('strata')
 rng=random.Random(seed); out=[]
 for j in range(n):
  ix=({l:[rng.randrange(len(strata[l])) for _ in range(4)] for l in strata} if forced is None else forced[j])
  if any(len(ix[l])!=4 or any(not isinstance(i,int) or i<0 or i>=len(strata[l]) for i in ix[l]) for l in strata): raise ValueError('index bounds')
  if indices is not None and ix!=indices[j]: raise ValueError('replay indices')
  picked=[strata[l][i] for l in strata for i in ix[l]]; vals=[r['E8'] for r in picked]
  mult=dict(sorted(collections.Counter(str(r['trial']) for r in picked).items()))
  out.append({'draw':j,'indices':ix,'trials':[r['trial'] for r in picked],'multiplicities':mult,'median':None if None in vals else statistics.median(vals)})
 return out
def quant(v,p):
 v=sorted(v); x=(len(v)-1)*p; i=int(x); f=x-i; return v[i]*(1-f)+v[min(i+1,len(v)-1)]*f
def interval(k,n): return [0.0 if k==0 else float(beta.ppf(.025,k,n-k+1)),1.0 if k==n else float(beta.ppf(.975,k+1,n-k))]
def summary(rows,ds):
 vals=[r['E8'] for r in rows if r['E8'] is not None]; v=[d['median'] for d in ds if d['median'] is not None]; n=len(ds); missing=n-len(v)
 s={'groups':len(rows),'undefined_groups':len(rows)-len(vals),'draws':n,'undefined_draws':missing,'defined_draws':len(v),'whole_group':None,'median_draw':None,'events':{}}
 if len(vals)==len(rows): s['whole_group']={'median':statistics.median(vals),'central95':[quant(vals,.025),quant(vals,.975)],'sorted':sorted(vals)}
 if not missing:
  s['median_draw']={'mean':statistics.mean(v),'median':statistics.median(v),'central95':[quant(v,.025),quant(v,.975)],'sorted':sorted(v)}
  for name,fn in [('below',lambda x:x<.38),('above',lambda x:x>.52),('outside',lambda x:x<.38 or x>.52)]:
   k=sum(map(fn,v)); s['events'][name]={'count':k,'denominator':n,'proportion':k/n,'mc95':interval(k,n)}
 else:
  for name,fn in [('below',lambda x:x<.38),('above',lambda x:x>.52),('outside',lambda x:x<.38 or x>.52)]:
   k=sum(map(fn,v)); s['events'][name]={'known_count':k,'denominator':n,'unresolved':missing,'proportion_bounds':[k/n,(k+missing)/n]}
 return s
def pipeline(out,packets,scores,seed):
 out.mkdir(parents=True,exist_ok=False)
 count=recount(packets); dump(out/'counts.json',count) # seal before historical comparison
 sealed=json.loads((out/'counts.json').read_text()); validate_counts(sealed,packets)
 dump(out/'comparisons.json',comparison(sealed,scores))
 ds=draws(sealed,seed); dump(out/'draws.json',ds)
 replay=json.loads((out/'draws.json').read_text()); draws(sealed,seed,indices=[x['indices'] for x in replay])
 s=summary(sealed,replay); dump(out/'summary.json',s)
 dump(out/'inventory.json', {p.name:sha(p) for p in sorted(out.iterdir()) if p.is_file()})
 (out/'report.md').write_text(prose(s))
def prose(s):
 if s['undefined_draws']: return f"INCOMPLETE: {s['undefined_draws']}/{s['draws']} medians undefined; event bounds retain all draws.\n"
 m=s['median_draw']; e=s['events']; return f"{s['groups']} groups, {s['undefined_groups']} undefined groups; n8 median central95 {m['central95']}, mean {m['mean']}, median {m['median']}; outside {e['outside']['count']}/{s['draws']}.\n"
def tests(tmp):
 for n in range(1,6):
  for a in itertools.product(range(2),repeat=n):
   for b in itertools.product(range(2),repeat=n):
    assert direct([a,b])==masks([a,b])==direct([[1-x for x in a],[1-x for x in b]])
 for lag in (1,8,9,32,33,64):
  a=[0]*67; b=[0,1]+[1]*65; b[1+lag]=0
  r=direct([a,b]); assert r['lag_counts'][lag-1]==1 and sum(r['lag_counts'])==1
  assert direct([a[:1+lag],b[:1+lag]])['opportunities'][lag-1]==0
 rows=[{'trial':412000000+i,'language':l,'E8':v} for i,(l,v) in enumerate([('en',.2),('en',.6),('fi',.3),('fi',.7)])]
 exact=collections.Counter(statistics.median([rows[i]['E8'] for i in bits[:4]]+[rows[2+i]['E8'] for i in bits[4:]]) for bits in itertools.product(range(2),repeat=8))
 forced=[{'en':list(bits[:4]),'fi':list(bits[4:])} for bits in itertools.product(range(2),repeat=8)]
 enum=collections.Counter(x['median'] for x in draws(rows,1,n=256,forced=forced))
 assert exact==enum and sum(exact.values())==256
 assert statistics.median([.1,.2,.3,.4,.5,.6,.7,.8])==.45
 assert sum(x<.38 or x>.52 for x in [.38,.52])==0
 artificial=[]
 for i in range(8):
  c=[0]*64;c[0]=40;c[8]=60
  artificial.append({'trial':412000010+i,'language':'en' if i<4 else 'fi','lag_counts':c,'opportunities':[100]*64,'S2':100,'E8':.4})
 p=tmp/'plant.json'; dump(p,artificial); a=json.loads(p.read_text()); b=json.loads(p.read_text())
 for r in b:r['lag_counts'][0]-=10;r['lag_counts'][8]+=10;r['E8']=.3
 dump(tmp/'plant_shift.json',b); b=json.loads((tmp/'plant_shift.json').read_text())
 da=draws(a,412200370); db=draws(b,412200370); assert all(abs(x['median']-y['median']-.1)<1e-12 for x,y in zip(da,db))
 u=[dict(x) for x in a]; u[0]['E8']=None; su=summary(u,draws(u,412200370)); assert su['undefined_draws'] and 'INCOMPLETE' in prose(su)
 try: draws(a,412200370,indices=[{'en':[99]*4,'fi':[0]*4}]*200); raise AssertionError('replay')
 except ValueError: pass
 for bad in ([dict(x,language='EN') for x in a], a+[a[0]]):
  try: draws(bad,1); raise AssertionError('bad strata')
  except ValueError: pass
 packets={}; scores={}
 for i in range(4):
  t=412000100+i; seq=[[0,1,0,1,0,1,0,1,0,1,0],[0,2,0,2,0,2,0,2,0,2,0]]
  packets[t]={'trial':t,'language':'en' if i<2 else 'fi','S':seq}; scores[t]={'trial':t,'language':packets[t]['language'],**direct(seq)}
 pipeline(tmp/'rebuild_a',packets,scores,412200370); pipeline(tmp/'rebuild_b',packets,scores,412200370)
 assert {p.name:p.read_bytes() for p in (tmp/'rebuild_a').iterdir()}=={p.name:p.read_bytes() for p in (tmp/'rebuild_b').iterdir()}
 valid=json.loads((tmp/'rebuild_a/counts.json').read_text())
 for bad in (valid[:-1],valid+[valid[0]], [dict(x,S2=x['S2']+1) if j==0 else x for j,x in enumerate(valid)]):
  dump(tmp/'corrupt.json',bad); h=sha(tmp/'corrupt.json'); assert h==sha(tmp/'corrupt.json')
  try: validate_counts(json.loads((tmp/'corrupt.json').read_text()),packets); raise AssertionError('corruption')
  except ValueError: pass
 badscores={k:dict(v) for k,v in scores.items()}; badscores[next(iter(scores))]['S2']+=1
 assert sum(bool(x['differences']) for x in comparison(valid,badscores))==1
 for nm in ('missing_a','missing_b'):
  q=tmp/nm; q.mkdir(); dump(q/'counts.json',u); dd=draws(json.loads((q/'counts.json').read_text()),412200370); dump(q/'draws.json',dd); ss=summary(u,json.loads((q/'draws.json').read_text())); dump(q/'summary.json',ss); (q/'report.md').write_text(prose(ss))
 assert {p.name:p.read_bytes() for p in (tmp/'missing_a').iterdir()}=={p.name:p.read_bytes() for p in (tmp/'missing_b').iterdir()}
 dump(tmp/'tests.json',{'short_binary_pairs':sum(4**n for n in range(1,6)),'instruments':[1,8,9,32,33,64],'exact_ordered_draws':256,'exact_distribution':{str(k):v for k,v in sorted(exact.items())},'plant_shift':.1,'plant_draws':200,'undefined_draws':su['undefined_draws'],'status':'PASS'})
def main():
 mode=sys.argv[1]; out=Path(sys.argv[2]); verify_inputs()
 if mode=='tests': out.mkdir(parents=True,exist_ok=False); tests(out); return
 if mode=='pilot':
  out.mkdir(parents=True,exist_ok=False); result={}
  for st in BASE:
   p,_=load(st); chosen={t:x for l in ('en','fi') for t,x in sorted(p.items()) if x['language']==l and t in sorted(k for k,v in p.items() if v['language']==l)[:2]}; result[st]=recount(chosen)
  dump(out/'pilot.json',result); return
 if mode=='run':
  out.mkdir(parents=True,exist_ok=False)
  for st in BASE:
   p,s=load(st); pipeline(out/str(st),p,s,SEEDS[st])
  return
 raise ValueError(mode)
if __name__=='__main__':main()
