#!/usr/bin/env python3
import json, hashlib, itertools, random, statistics, pathlib, sys, time, math
from collections import Counter, defaultdict
ROOT=pathlib.Path(__file__).resolve().parent
BASE=pathlib.Path('/Users/vycdev/code')
S1=BASE/'NoitaEyePuzzle-lane4/results/run13_offset_floor_theory_20261030/STAGE1.json'
PATHS={337:BASE/'NoitaEyePuzzle-lane3/results/marathon21_source_law_13run_20261029/generated/screen_packets.jsonl',345:BASE/'NoitaEyePuzzle-lane6/results/marathon21_source_law_independent_redteam_20261029/generated/screen_packets.jsonl'}
LENS=[98,102,117,101,136,123,118,119,113]
def digest(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def dumps(x): return json.dumps(x,sort_keys=True,separators=(',',':'),ensure_ascii=True)+'\n'
def save(p,x): p.parent.mkdir(parents=True,exist_ok=True); p.write_text(dumps(x))
def auth():
 s=json.loads(S1.read_text()); out=[]
 for x in s['authentication']:
  p=PATHS[x['step']]; assert str(p)==x['path']; h=digest(p); n=p.stat().st_size
  m=json.loads((p.parent.parent/'GENERATED_MANIFEST.json').read_text()); z=[v for v in m['files'] if v['path'].endswith('/generated/screen_packets.jsonl') or v['path']=='generated/screen_packets.jsonl']; assert len(z)==1 and z[0]['sha256']==h==x['sha256'] and z[0]['bytes']==n==x['bytes']; out.append({'step':x['step'],'sha256':h,'bytes':n})
 return out
def fork(a,b): return next((i for i,(x,y) in enumerate(zip(a,b)) if x!=y),None)
def direct(a,b,start):
 out=[]; beg=None
 for i in range(start,min(len(a),len(b))):
  if a[i]==b[i] and beg is None: beg=i
  if a[i]!=b[i] and beg is not None: out.append([beg,i-1]); beg=None
 if beg is not None: out.append([beg,min(len(a),len(b))-1])
 return out
def boolean(a,b,start):
 eq=[a[i]==b[i] for i in range(start,min(len(a),len(b)))]
 bounds=[i for i in range(len(eq)+1) if (eq[i-1] if i else False)!=(eq[i] if i<len(eq) else False)]
 assert len(bounds)%2==0
 return [[start+bounds[i],start+bounds[i+1]-1] for i in range(0,len(bounds),2)]
def runs(a,b,start):
 x=direct(a,b,start); assert x==boolean(a,b,start); return x
def mx(r): return max((b-a+1 for a,b in r),default=0)
def physical(k,pt):
 deck=k['deck']; n=len(deck); rd=k['read']; acts=k['actions']; A=len(rd)
 assert sorted(deck)==list(range(n)) and len(set(rd))==A and all(0<=r<n for r in rd) and len(acts)==A and all(sorted(x)==list(range(n)) for x in acts) and k['id'] in ('K0','LF4')
 spare=min(set(range(n))-set(rd)); d=deck[:]; history=[0]*k.get('H',0); prev=None; out=[]
 for a in pt:
  assert 0<=a<A
  sites=rd if k['id']=='K0' else [rd[(sum(history)-i)%A] for i in range(A)]
  emitted=d[sites[a]]
  if prev is not None:
   pos=d.index(prev)
   if pos in sites:
    if sites[a]==pos: emitted=d[spare]
    elif sites[a]==spare: emitted=d[pos]
  c=emitted; assert c!=prev; out.append(c); prev=c
  d=[d[j] for j in acts[a]]
  if k['id']=='LF4': history=history[1:]+[a]
 return out
def packet(q,step,verify=True):
 assert not q.get('control',False) and len(q['pt'])==len(q['S'])==9
 assert [len(x) for x in q['pt']]==LENS and [len(x) for x in q['S']]==LENS
 if verify:
  for p,c in zip(q['pt'],q['S']): assert physical(q['key'],p)==c
 rows=[]
 for i,j in itertools.combinations(range(9),2):
  p,q0=q['pt'][i],q['pt'][j]; c,d=q['S'][i],q['S'][j]
  fs,fc=fork(p,q0),fork(c,d)
  row={'pair':[i+1,j+1], 'source_fork':fs,'cipher_fork':fc}
  for name,f in [('source_forked',fs),('cipher_forked',fc)]:
   row[name]=None if f is None else {'source_runs':runs(p,q0,f+1),'cipher_runs':runs(c,d,f+1)}
   if f is not None:
    row[name]['source_max']=mx(row[name]['source_runs']); row[name]['cipher_max']=mx(row[name]['cipher_runs'])
  rows.append(row)
 return {'producer':step,'trial':q['trial'],'arm':q['id'],'language':q['language'],'pairs':rows}
def histogram(v):
 return [sum(a<=x<=b for x in v) for a,b in [(0,0),(1,1),(2,2),(3,3),(4,7),(8,12),(13,10**9)]]
def summary(v):
 if not v:return {'n':0}
 w=sorted(v)
 def quant(p): return w[round((len(w)-1)*p)]
 return {'n':len(v),'histogram':histogram(v),'min':w[0],'q25':quant(.25),'median':statistics.median(w),'q75':quant(.75),'max':w[-1]}
def tables(rows):
 groups=defaultdict(list)
 for r in rows: groups[(r['producer'],r['arm'],r['language'])].append(r)
 output={}
 for key,rs in sorted(groups.items()):
  rec={}
  for mode in ('source_forked','cipher_forked'):
   eligible=[p[mode] for r in rs for p in r['pairs'] if p[mode] is not None]
   each=[r['pairs'][0][mode] for r in rs if r['pairs'][0][mode] is not None]
   maxima=[(max((p[mode]['source_max'] for p in r['pairs'] if p[mode] is not None),default=None),max((p[mode]['cipher_max'] for p in r['pairs'] if p[mode] is not None),default=None)) for r in rs]
   cont=Counter(f"{p['source_max']},{p['cipher_max']}" for p in eligible)
   rec[mode]={'eligible_pairs':len(eligible),'missing_pairs':36*len(rs)-len(eligible),'pair_source':summary([p['source_max'] for p in eligible]),'pair_cipher':summary([p['cipher_max'] for p in eligible]),'contingency':dict(sorted(cont.items())), 'group_source':summary([x for x,y in maxima if x is not None]),'group_cipher':summary([y for x,y in maxima if y is not None]), 'e1w1_source':summary([p['source_max'] for p in each]), 'e1w1_cipher':summary([p['cipher_max'] for p in each])}
  output['/'.join(map(str,key))]={'groups':len(rs),**rec}
 return output
def bootstrap(rows):
 # Each producer resampled independently, within language, with trial-level clusters.
 result={}; indices={}; rng=random.Random(39620261030)
 for producer in sorted({r['producer'] for r in rows}):
  p=[r for r in rows if r['producer']==producer]; langs=sorted({r['language'] for r in p}); by={(lang,t):[r for r in p if r['language']==lang and r['trial']==t] for lang in langs for t in sorted({r['trial'] for r in p if r['language']==lang})}
  draws=[]; stats=defaultdict(list)
  for _ in range(2000):
   chosen=[]
   for lang in langs:
    ts=sorted(t for l,t in by if l==lang); chosen.extend((lang,rng.choice(ts)) for i in ts)
   draws.append(chosen)
   selected=[r for key in chosen for r in by[key]]
   for arm in sorted({r['arm'] for r in p}):
    armrows=[r for r in selected if r['arm']==arm]
    for kind in ('source','cipher'):
     vals=[max((x['source_forked'][kind+'_max'] for x in r['pairs'] if x['source_forked'] is not None),default=None) for r in armrows]; vals=[v for v in vals if v is not None]
     if vals:
      for name,value in [('median',statistics.median(vals))]+[(f'ge{t}',sum(v>=t for v in vals)/len(vals)) for t in (3,8,13)]: stats[(arm,kind,name)].append(value)
  indices[str(producer)]=draws
  result[str(producer)]={'trial_counts':{l:len([1 for ll,t in by if ll==l]) for l in langs},'intervals':{'/'.join(k):[sorted(v)[49],sorted(v)[1949]] for k,v in sorted(stats.items())}}
 return result,indices
def render(data):
 lines=['# Saved post-divergence aligned-run census — step 396','',f"{data['groups']} original nine-body packets; {data['pairs']} eligible source-forked pairs and {data['missing']} missing. Each pair uses its first source mismatch and begins one token later.",'', 'Bins: 0, 1, 2, 3, 4–7, 8–12, 13+. Values below are pair-level maxima; group and E1/W1 distributions, full contingency tables, sensitivity and bootstrap are in TABLES.json and BOOTSTRAP.json.', '', '| Producer / arm / language | groups | eligible pairs | source median / max | cipher median / max | source histogram | cipher histogram |','|---|---:|---:|---:|---:|---|---|']
 for k,v in data['tables'].items():
  s=v['source_forked']; a=s['pair_source']; b=s['pair_cipher']; lines.append(f"| {k} | {v['groups']} | {s['eligible_pairs']} | {a.get('median')} / {a.get('max')} | {b.get('median')} / {b.get('max')} | {a.get('histogram')} | {b.get('histogram')} |")
 lines += ['', 'The two independently implemented counters agree on every endpoint. The physical deck replay covers every original. Whole-trial bootstrap resamples preserve arms and stratify language within producer; 2,000 deterministic resamples give percentile intervals, not pair-independent uncertainty. These historical, selected synthetic packets are descriptive, not fresh validation or a population model. A zero observed 13-run count is finite evidence, not impossibility. No Eye fit, readable unknown text, hypothesis family, gate credit or new source draws.', '']
 return '\n'.join(lines)
def process(rows,out):
 out.mkdir(parents=True,exist_ok=True); tabs=tables(rows); boot,indices=bootstrap(rows)
 eligible=[p for r in rows for p in r['pairs'] if p['source_forked'] is not None]
 data={'groups':len(rows),'pairs':len(eligible),'missing':36*len(rows)-len(eligible),'tables':tabs,'overall_source':summary([p['source_forked']['source_max'] for p in eligible]),'overall_cipher':summary([p['source_forked']['cipher_max'] for p in eligible])}
 save(out/'ROWS.json',rows); save(out/'TABLES.json',data); save(out/'BOOTSTRAP.json',boot); save(out/'BOOTSTRAP_INDICES.json',indices); (out/'REPORT.md').write_text(render(data))
 return data
def audit(raw,rows,data):
 assert len(raw)==len(rows) and len({(r['producer'],r['trial'],r['arm']) for r in rows})==len(rows)
 for (step,q),r in zip(raw,rows): assert packet(q,step)==r
 assert data=={'groups':len(rows),'pairs':sum(p['source_forked'] is not None for r in rows for p in r['pairs']),'missing':sum(p['source_forked'] is None for r in rows for p in r['pairs']),'tables':tables(rows),'overall_source':summary([p['source_forked']['source_max'] for r in rows for p in r['pairs'] if p['source_forked'] is not None]),'overall_cipher':summary([p['source_forked']['cipher_max'] for r in rows for p in r['pairs'] if p['source_forked'] is not None])}
def instruments(out):
 count=0
 for n in range(7):
  for a in itertools.product(range(2),repeat=n):
   for b in itertools.product(range(2),repeat=n):
    f=fork(a,b)
    for start in range(n+1): assert direct(a,b,start)==boolean(a,b,start); count+=1
    if f is None: assert a==b
 for k in [0,1,3,12,13,14]:
  # All but E1/W1 use distinct disjoint tokens; instrument isolates a single planted run.
  pt=[[1000*i+t for t in range(n)] for i,n in enumerate(LENS)]; ct=[[2000*i+t for t in range(n)] for i,n in enumerate(LENS)]
  pt[1][0]=pt[0][0]; ct[1][0]=999999
  for t in range(2,2+k): pt[1][t]=pt[0][t]; ct[1][t]=ct[0][t]
  q={'id':'instrument','trial':k,'language':'en','pt':pt,'S':ct}
  r=packet(json.loads(dumps(q)),0,False); x=r['pairs'][0]; assert x['source_fork']==1 and x['cipher_fork']==0 and x['source_forked']['source_max']==k and x['source_forked']['cipher_max']==k
  assert x['source_forked']['source_runs']==([] if not k else [[2,k+1]])
  save(out/f'instrument_{k}.json',r)
  rr=json.loads((out/f'instrument_{k}.json').read_text()); assert rr==r
 # Physical full-sized instrument and semantic fault injection after serialization.
 key={'deck':[0,1,2],'read':[0,1],'actions':[[0,1,2],[0,1,2]],'id':'K0'}
 assert physical(key,[0,0,0])==[0,2,0]
 pt=[[t%2 for t in range(n)] for n in LENS]; q={'id':'physical','trial':0,'language':'en','pt':pt,'key':key,'S':[physical(key,p) for p in pt]}
 q=json.loads(dumps(q)); r=packet(q,0); data=process([r],out/'fault_baseline'); audit([(0,q)],[r],data)
 def rejects(fn):
  try: fn()
  except (AssertionError,ValueError,KeyError,IndexError): return
  raise AssertionError('fault accepted')
 bad=json.loads(dumps(q)); bad['key']['deck'][0]=bad['key']['deck'][1]; rejects(lambda:packet(bad,0))
 rejects(lambda:audit([(0,q),(0,q)],[r,r],data))
 badrow=json.loads(dumps(r)); badrow['pairs'][0]['source_fork']=7; rejects(lambda:audit([(0,q)],[badrow],data))
 baddata=json.loads(dumps(data)); baddata['groups']+=1; _=hashlib.sha256(dumps(baddata).encode()).hexdigest(); rejects(lambda:audit([(0,q)],[r],baddata))
 save(out/'INSTRUMENTS.json',{'binary_scan_cases':count,'lengths':LENS,'planted_maxima':[0,1,3,12,13,14],'status':'pass'})
def load():
 rows=[]; seen=set()
 for step,p in PATHS.items():
  with p.open() as f:
   for line in f:
    q=json.loads(line)
    if q.get('control',False):continue
    ident=(step,q['trial'],q['id']); assert ident not in seen; seen.add(ident); rows.append((step,q))
 assert len(rows)==384
 return rows
if __name__=='__main__':
 mode=sys.argv[1]; out=pathlib.Path(sys.argv[2]); start=time.monotonic()
 if mode=='controls':
  instruments(out)
  # Exercise full output and deterministic empty rebuild on synthetic full-sized records.
  rows=[json.loads((out/f'instrument_{k}.json').read_text()) for k in [0,1,3,12,13,14]]
  process(rows,out/'route1'); process(rows,out/'route2')
  assert all((out/'route1'/f).read_bytes()==(out/'route2'/f).read_bytes() for f in ['ROWS.json','TABLES.json','BOOTSTRAP.json','BOOTSTRAP_INDICES.json','REPORT.md'])
  print('controls pass',time.monotonic()-start)
 else:
  a=auth(); raw=load();
  if mode=='pilot':
   chosen={}
   for step,q in raw: chosen.setdefault((step,q['language']),[]).append(q['trial'])
   select={k:min(v) for k,v in chosen.items()}; raw=[(s,q) for s,q in raw if q['trial']==select[(s,q['language'])]]
  rows=[packet(q,s) for s,q in raw]; data=process(rows,out); audit(raw,rows,data); save(out/'AUTH.json',a)
  print(mode,len(rows),'seconds',time.monotonic()-start)
