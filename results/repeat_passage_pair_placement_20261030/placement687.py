#!/Users/vycdev/eyeloop/venv/bin/python
"""Frozen step 687 pair placement. All samples are complete source blocks."""
import os
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','UV_THREADPOOL_SIZE'): os.environ[k]='1'
import collections,datetime,hashlib,itertools,json,math,pathlib,random,sys,time,re
import numpy as np
D=pathlib.Path(__file__).resolve().parent; G=D/'generated'; BASE=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle/results/repeat_map_delay_tension_20261030'); ROOT=D.parents[1]
ARMS=['K0','R_6_3','R_8_0','R_6_2','R_4_3']; PAIRS=list(itertools.combinations(range(9),2)); IX={p:i for i,p in enumerate(PAIRS)}
def save(p,x): pathlib.Path(p).write_text(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n')
def load(p): return json.loads(pathlib.Path(p).read_text())
def rows(p):
 with open(p) as f:
  for line in f: yield json.loads(line)
def clock(stage):
 now=datetime.datetime.now(datetime.timezone.utc); elapsed=(now-datetime.datetime.fromisoformat('2026-10-30T11:39:32+00:00')).total_seconds();
 with open(D/'CLOCK.jsonl','a') as f:f.write(json.dumps(dict(stage=stage,utc=now.isoformat(),elapsed=elapsed))+'\n')
 print(stage,elapsed,flush=True)
 if elapsed>9600: raise TimeoutError(stage)
def sha(p):
 h=hashlib.sha256()
 with open(p,'rb') as f:
  for b in iter(lambda:f.read(1048576),b''):h.update(b)
 return h.hexdigest()
def direct(H):
 c=[0]*36; seen=set()
 for h in H:
  i,j=h['i'],h['j']; assert 0<=i<9 and 0<=j<9 and i!=j
  a,b=sorted((i,j)); ends=((i,h['start'],h['end']),(j,h['other_start'],h['other_end'])); ident=tuple(sorted(ends)); assert ident not in seen;seen.add(ident)
  assert h['end']-h['start']==h['other_end']-h['other_start']==h['length']>0
  c[IX[a,b]]+=1
 return c
def alternate(H):
 normalized=[]
 for h in H:
  endpoints=sorted(((h['i'],h['start'],h['end']),(h['j'],h['other_start'],h['other_end'])))
  assert endpoints[0][0]!=endpoints[1][0]
  normalized.append(tuple(endpoints))
 assert len(set(normalized))==len(normalized)
 return [sum(1 for a,b in normalized if (a[0],b[0])==pair) for pair in PAIRS]
def stats(v):
 assert len(v)==36 and all(isinstance(x,int) and x>=0 for x in v)
 p=sum(v); b=max(v);return p,sum(x>0 for x in v),b,(b/p if p else None)
def quant(v,p):
 a=sorted(v);return a[max(0,math.ceil(p*len(a))-1)] if a else None
def measure(v,target):
 n=len(v)
 if not n:return dict(n=0,below=0,equal=0,above=0,q=None,band=[None,None],inside=None,resolution=None)
 lo=sum(x<target for x in v);eq=sum(x==target for x in v);band=[quant(v,.025),quant(v,.975)]
 return dict(n=n,below=lo,equal=eq,above=n-lo-eq,q=(lo+eq/2)/n,band=band,inside=band[0]<=target<=band[1],resolution=1/n)
def validate(v,expected=None):
 ids=[(r['trial'],r['id']) for r in v];assert len(ids)==len(set(ids))
 if expected is not None: assert set(ids)==set(expected)
 for r in v:
  assert r['id'] in ARMS and r['language'] in ('en','fi') and isinstance(r['corner'],bool) and len(r['vector'])==36
  p,a,b,f=stats(r['vector']); assert [p,a,b]==[r['P'],r['A'],r['B']] and f==r['F']
  assert r['book_language']==r['language']
 by=collections.defaultdict(list)
 for r in v:by[r['trial']].append(r)
 for block in by.values(): assert len({(r['language'],r['book'],r['source_hash']) for r in block})==1
def output(v):
 validate(v); out={}
 for arm in ARMS:
  out[arm]={}
  for lang in ('all','en','fi'):
   allv=[r for r in v if r['id']==arm and (lang=='all' or r['language']==lang)]; c=[r for r in allv if r['corner']];fs=[r['F'] for r in c if r['P']];
   out[arm][lang]=dict(total=len(allv),corners=len(c),undefined_F=sum(r['P']==0 for r in c),A=measure([r['A'] for r in c],8),F=measure([r['F'] for r in c if r['P']],2/9),context={k: [quant([r[k] for r in c],p) for p in (.025,.5,.975)] for k in ('P','B')},overall={k:[quant([r[k] for r in allv],p) for p in (.025,.5,.975)] for k in ('P','A','B')},overall_undefined_F=sum(r['P']==0 for r in allv),books={str(book):dict(n=len(z),median_A=quant([r['A'] for r in z],.5),median_F=quant([r['F'] for r in z if r['P']],.5)) for book in sorted(set(r['book'] for r in allv)) for z in [[r for r in c if r['book']==book]]})
 return out
def md(out):
 lines=['| Arm | Scope | Corners | A: below / equal / above; q; 95% band | F: n; below / equal / above; q; 95% band |','|---|---|---:|---|---|']
 for arm in ARMS:
  for lang in ('all','en','fi'):
   x=out[arm][lang];a=x['A'];f=x['F'];fmt=lambda z: 'undefined' if z['q'] is None else f"{z['below']} / {z['equal']} / {z['above']}; {z['q']:.6f}; {z['band']}"
   lines.append(f"| {arm} | {lang} | {x['corners']} | {fmt(a)} | {f['n']}; {fmt(f)} |")
 return '\n'.join(lines)+'\n'
def bootstrap(v,seed=6872026,n=2000):
 # One multinomial draw per full book/block stratum, shared by every arm.
 by=collections.defaultdict(dict)
 for r in v:by[(r['language'],r['book'])].setdefault(r['trial'],{})[r['id']]=r
 rng=np.random.default_rng(seed); names=[(a,l,k) for a in ARMS for l in ('all','en','fi') for k in ('A','F')]; totals=np.zeros((n,len(names),3),dtype=np.int64)
 for (lang,book),blocks in sorted(by.items()):
  trials=list(blocks); size=len(trials); weights=rng.multinomial(size,[1/size]*size,size=n)
  for col,(arm,scope,k) in enumerate(names):
   if scope not in ('all',lang):continue
   cats=np.zeros((size,3),dtype=np.int64)
   for i,t in enumerate(trials):
    r=blocks[t].get(arm)
    if r is None or not r['corner'] or (k=='F' and not r['P']):continue
    val=r[k];target=8 if k=='A' else 2/9;cats[i,0 if val<target else 1 if val==target else 2]=1
   totals[:,col,:]+=weights@cats
 out={}
 for col,(arm,scope,k) in enumerate(names):
  z=totals[:,col,:]; denom=z.sum(axis=1); mask=denom>0;q=(z[mask,0]+z[mask,1]/2)/denom[mask];out[f'{arm}/{scope}/{k}']=dict(undefined=int((~mask).sum()),q_interval=[quant(q.tolist(),.025),quant(q.tolist(),.975)])
 return out

def controls():
 def h(i,j,s,t,length=24):return dict(i=i,j=j,start=s,end=s+length,other_start=t,other_end=t+length,length=length)
 H=[h(0,1,0,0),h(0,1,30,30),h(2,3,0,0)];expected=[0]*36;expected[IX[0,1]]=2;expected[IX[2,3]]=1
 assert direct(H)==alternate(H)==expected
 rev=[dict(x,i=x['j'],j=x['i'],start=x['other_start'],end=x['other_end'],other_start=x['start'],other_end=x['end']) for x in H];assert direct(rev)==alternate(rev)==expected
 assert stats([0]*36)==(0,0,0,None)
 def record(t,v,arm='K0',corner=True,lang='en'): p,a,b,f=stats(v);return dict(trial=t,id=arm,language=lang,book_language=lang,book=1400,source_hash=str(t),corner=corner,vector=v,P=p,A=a,B=b,F=f)
 tie=[4,4,4,2,1,1,1,1]+[0]*28;assert stats(tie)==(18,8,4,2/9)
 v=[record(i,tie.copy()) for i in range(32)];assert output(v)['K0']['all']['A']['q']==output(v)['K0']['all']['F']['q']==.5
 low=[1]*8+[0]*28; high=[9]+[1]*7+[0]*28
 assert output([record(i,low) for i in range(32)])['K0']['all']['F']['q']==1
 assert output([record(i,high) for i in range(32)])['K0']['all']['F']['q']==0
 equal=[8,8,8,4,2,2,2,2]+[0]*28;assert stats(equal)[3]==stats(tie)[3] and stats(equal)[0]!=18
 assert output([record(1,tie,corner=False)])['K0']['all']['F']['q'] is None
 assert stats(expected)[3]==2/3 and (24+24)/(24+24+240)!=2/3
 for change in ('duplicate','missing','identity','denominator','arm','language','corner'):
  x=json.loads(json.dumps(v)); expectedids=[(r['trial'],r['id']) for r in v]
  if change=='duplicate':x.append(x[0])
  if change=='missing':x.pop()
  if change=='identity':x[0]['vector'][0]+=1
  if change=='denominator':x[0]['P']+=1
  if change=='arm':x[0]['id']='wrong'
  if change=='language':x[0]['language']='fi'
  if change=='corner':x[0]['corner']=False;assert output(x)!=output(v);continue
  try:validate(x,expectedids);raise RuntimeError('mutation survived '+change)
  except AssertionError:pass
 assert json.loads(json.dumps(output(v),sort_keys=True))==output(v); assert md(output(v))==md(output(json.loads(json.dumps(v))))
 return {'status':'PASS','fixtures':'two same pair, separate pairs, orientation, empty, F ties, unequal denominators, character weight','mutations':['duplicate','missing','identity/count','denominator','arm','language','corner'],'full_allocation_fixture':32,'note':'Corner mutation changes actual consumer output; external metadata authentication required to detect its corruption.'}
if __name__=='__main__':
 command=sys.argv[1];clock(command+'_before')
 if command=='controls':save(D/'CONTROLS.json',controls())
 elif command=='authenticate':
  manifest=load(BASE/'GENERATED_MANIFEST.json');wanted=['generated/main/jobs.json','generated/main/packets.jsonl','generated/main/rows.jsonl','generated/codec_specs.json']; entries=[]
  for rel in wanted:
   m=next(x for x in manifest['files'] if x['path'].endswith(rel));p=BASE/rel;actual=sha(p);assert p.stat().st_size==m['bytes'] and actual==m['sha256'];entries.append(dict(path=str(p),bytes=p.stat().st_size,sha256=actual))
  target=load(BASE/'TARGET_RECOUNT.json');v=[target['pair_passages'][f'{i},{j}'] for i,j in PAIRS];assert stats(v)==(18,8,4,2/9)
  save(D/'INPUTS.json',dict(status='PASS',files=entries,target_table=v,target_stats=dict(P=18,A=8,B=4,F=2/9),detector='Saved canonical H; cross-body only; maximal accepted windows; opening cuts excluded. Archived worker requires two canonical detectors to agree.',corner='archived group_corner: 632/644 five floors, S2 and occupancy; independently rebuild in validation',allocation=load(BASE/'PROTOCOL_661.json')['main_counts'],source='Nine public books, pinned in 661 generated manifest; shared trial source/key core across arms',ordering=ARMS))
 elif command in ('pilot','census'):
  jobs=load(BASE/'generated/main/jobs.json');rs={(r['id'],r['trial']):r for r in rows(BASE/'generated/main/rows.jsonl')}; assert len(rs)==len(jobs)==45056
  wanted=None
  if command=='pilot':
   candidates=collections.defaultdict(list); allocated={(q['trial'],q['id']) for q in jobs}
   for r in rs.values():
    if r['id']=='K0' and (r['trial'],'R_4_3') in allocated:candidates[(r['language'],r['book']['id'])].append(r['trial'])
   wanted=set(t for key in sorted(candidates) for t in candidates[key][:2]); assert len(wanted)==18
  v=[];start=time.monotonic()
  for line in open(BASE/'generated/main/packets.jsonl'):
   if wanted is not None:
    match=re.search(r'\"trial\":(\d+)',line); assert match
    if int(match.group(1)) not in wanted:continue
   p=json.loads(line)
   r=rs[p['id'],p['trial']];assert p['book']==r['book'] and p['language']==r['language'] and len(p['H'])==r['passages'];x=direct(p['H']);assert x==alternate(p['H']);P,A,B,F=stats(x)
   v.append(dict(trial=p['trial'],id=p['id'],language=p['language'],book_language=p['book']['language'],book=p['book']['id'],source_hash=p['source_hash'],corner=r['group_corner'],vector=x,P=P,A=A,B=B,F=F))
   if wanted is not None and len(v)==90:break
  expected=[(q['trial'],q['id']) for q in jobs if wanted is None or q['trial'] in wanted];validate(v,expected);seconds=time.monotonic()-start
  save(G/(command+'_vectors.json'),v);out=output(v);save(G/(command+'_output.json'),out);(G/(command+'_tables.md')).write_text(md(out));
  if command=='pilot':save(D/'PILOT.json',dict(blocks=sorted(wanted),packets=len(v),seconds=seconds,books=sorted({r['book'] for r in v}),controls=controls(),projection_seconds=2*seconds*45056/len(v),reserve_seconds=1200,limitation='Exposed saved blocks; synthetic full-allocation control demonstrates shift; no natural separation required.'))
  else:save(D/'PLACEMENTS.json',out);(D/'TABLES.md').write_text(md(out));save(D/'CENSUS.json',dict(status='PASS',packets=len(v),both_routes_agree=True,seconds=seconds))
 elif command=='bootstrap':
  v=load(G/'census_vectors.json');t=time.monotonic();o=bootstrap(v);save(D/'BOOTSTRAP.json',dict(seed=6872026,resamples=2000,method='whole blocks within language/book, identical draws across paired arms; corner subset recomputed',results=o,seconds=time.monotonic()-t))
 elif command=='rebuild':
  v=load(G/'census_vectors.json');out=output(v);assert out==load(D/'PLACEMENTS.json');assert md(out)==(D/'TABLES.md').read_text();assert bootstrap(v)==load(D/'BOOTSTRAP.json')['results'];save(D/'REBUILD.json',dict(status='PASS',method='canonical JSON values exact; Markdown byte equality; all 2000 rank resamples rebuilt from compact vectors',rounding='JSON full precision; Markdown six decimals'))
 clock(command+'_checkpoint')
