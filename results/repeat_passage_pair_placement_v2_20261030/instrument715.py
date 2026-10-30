#!/Users/vycdev/eyeloop/venv/bin/python
import os
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','UV_THREADPOOL_SIZE'): os.environ[k]='1'
os.environ['PYTHONDONTWRITEBYTECODE']='1'
import collections, datetime, fractions, hashlib, itertools, json, math, pathlib, random, sys, time, subprocess, shutil
D=pathlib.Path(__file__).resolve().parent; G=D/'generated'; ROOT=D.parents[1]; BASE=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle/results/repeat_map_delay_tension_20261030')
START=datetime.datetime.fromisoformat('2026-10-30T13:04:52+00:00'); LIMIT=10800
ARMS=('K0','R_6_3','R_8_0','R_6_2','R_4_3'); NAMES=('east1','west1','east2','west2','east3','west3','east4','west4','east5'); PAIRS=tuple(itertools.combinations(range(9),2)); PAIRIX={p:i for i,p in enumerate(PAIRS)}
def clock(stage):
 now=datetime.datetime.now(datetime.timezone.utc); elapsed=(now-START).total_seconds()
 with (D/'CLOCK.jsonl').open('a') as f:f.write(json.dumps({'stage':stage,'utc':now.isoformat(),'elapsed_seconds':elapsed})+'\n')
 print(stage,round(elapsed,1),flush=True)
 if elapsed>LIMIT:raise TimeoutError(stage)
def load(p):return json.loads(pathlib.Path(p).read_text())
def save(p,x):pathlib.Path(p).write_text(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n')
def lines(p):
 with open(p) as f:
  for line in f:yield json.loads(line)
def pin(p):
 h=hashlib.sha256()
 with open(p,'rb') as f:
  for b in iter(lambda:f.read(1048576),b''):h.update(b)
 return {'path':str(p),'bytes':p.stat().st_size,'sha256':h.hexdigest()}
def direct(h):
 out=[0]*36; seen=set()
 for x in h:
  i,j=x['i'],x['j']; assert i in range(9) and j in range(9) and i!=j
  a=(i,x['start'],x['end']); b=(j,x['other_start'],x['other_end']); assert a[2]-a[1]==b[2]-b[1]==x['length']>0 and min(a[1],b[1])>=0
  z=tuple(sorted((a,b))); assert z not in seen,('duplicate window',z);seen.add(z);out[PAIRIX[tuple(sorted((i,j)))]]+=1
 return out
def traverse(h):
 endpoints=[]
 for x in h:
  ends=sorted([(x['i'],x['start'],x['end']),(x['j'],x['other_start'],x['other_end'])]);assert ends[0][0]!=ends[1][0] and all(0<=e[0]<9 and 0<=e[1]<e[2] for e in ends)
  assert ends[0][2]-ends[0][1]==ends[1][2]-ends[1][1]==x['length'];endpoints.append(tuple(ends))
 assert len(set(endpoints))==len(endpoints)
 return [sum(a[0]==i and b[0]==j for a,b in endpoints) for i,j in PAIRS]
def stats(v):
 assert len(v)==36 and all(type(x)==int and x>=0 for x in v)
 return sum(v),sum(x>0 for x in v),max(v)
def corner(r):
 floors=(r['passages']>=18,r['extras']>=13,r['closures']>=69,r['noncommuting']>=119,r['triangle_agreements']>=25)
 a=r['lag_counts'];o=r['opportunities']; assert len(a)==len(o)==64 and all(0<=x<=y for x,y in zip(a,o)); assert r['S2']==sum(a[:32])
 assert r['closure_status'] in ('EXACT','AT_LEAST','UNKNOWN')
 return all(floors) and r['closure_status']!='UNKNOWN' and r['triangle_failures']==0 and 45<=sum(a[:32])<=95 and sum(a[:4])*144<=6*sum(o[:4]) and sum(a[4:8])*144>=8*sum(o[4:8]) and sum(o[:4])>0 and sum(o[4:8])>0
def rank(values,target):
 if not values:return {'n':0,'below':0,'equal':0,'above':0,'midrank':None,'band':[None,None]}
 v=sorted(values); n=len(v);lo=sum(x<target for x in v);eq=sum(x==target for x in v)
 def serial(x):return [x.numerator,x.denominator] if isinstance(x,fractions.Fraction) else x
 return {'n':n,'below':lo,'equal':eq,'above':n-lo-eq,'midrank':(2*lo+eq)/(2*n),'band':[serial(v[math.ceil(.025*n)-1]),serial(v[math.ceil(.975*n)-1])]}
def summarize(data,target):
 out={}
 for arm in ARMS:
  out[arm]={}
  for scope in ('all','en','fi'):
   r=[x for x in data if x['arm']==arm and (scope=='all' or x['language']==scope)]; c=[x for x in r if x['corner']]; fs=[fractions.Fraction(x['B'],x['P']) for x in c if x['P']]
   pairs=[]
   for i,t in enumerate(target):pairs.append(rank([x['v'][i] for x in c],t))
   out[arm][scope]={'total':len(r),'corners':len(c),'undefined_F':len(c)-len(fs),'A':rank([x['A'] for x in c],8),'F':rank(fs,fractions.Fraction(2,9)),'P':dict(sorted(collections.Counter(str(x['P']) for x in c).items(),key=lambda x:int(x[0]))),'B':dict(sorted(collections.Counter(str(x['B']) for x in c).items(),key=lambda x:int(x[0]))),'pairs':pairs}
 return out
def bootstrap(data,seed=7152026,n=2000):
 import numpy as np
 blocks={}
 for x in data:blocks.setdefault(x['trial'],{})[x['arm']]=x
 strata=collections.defaultdict(list)
 for t,rs in blocks.items():
  z=next(iter(rs.values()));strata[(z['language'],z['book'],tuple(a for a in ARMS if a in rs))].append(t)
 cats=np.zeros((n,30,3),dtype=np.int64); rng=np.random.default_rng(seed)
 for (lang,book,pattern),trials in sorted(strata.items()):
  trials.sort();m=len(trials); weights=rng.multinomial(m,np.full(m,1/m),size=n)
  mat=np.zeros((m,90),dtype=np.int8)
  for i,t in enumerate(trials):
   for ai,a in enumerate(ARMS):
    x=blocks[t].get(a)
    if x is None or not x['corner']:continue
    for si,scope in enumerate(('all','en','fi')):
     if scope not in ('all',lang):continue
     for fi in (0,1):
      if fi and not x['P']:continue
      cmp=(x['A']>8)-(x['A']<8) if fi==0 else (9*x['B']>2*x['P'])-(9*x['B']<2*x['P'])
      mat[i,((ai*3+si)*2+fi)*3+cmp+1]=1
  cats+= (weights@mat).reshape(n,30,3)
 results={}
 for ai,a in enumerate(ARMS):
  for si,s in enumerate(('all','en','fi')):
   for fi,f in enumerate(('A','F')):
    z=cats[:,(ai*3+si)*2+fi,:];den=z.sum(axis=1); vals=sorted((2*int(v[0])+int(v[1]))/(2*int(d)) for v,d in zip(z,den) if d)
    results[f'{a}/{s}/{f}']={'undefined':n-len(vals),'interval':[vals[math.ceil(.025*len(vals))-1],vals[math.ceil(.975*len(vals))-1]] if vals else [None,None]}
 return results,cats.tolist(),{str(k):len(v) for k,v in sorted(strata.items())}
def render(out,target):
 s=['| Arm | Scope | Total | Corner | P=0 | A below/equal/above; midrank; band | F below/equal/above; midrank; band |','|---|---|---:|---:|---:|---|---|']
 for arm in ARMS:
  for scope in ('all','en','fi'):
   x=out[arm][scope]
   def f(z):return f"{z['below']}/{z['equal']}/{z['above']}; {z['midrank']}; {z['band']}"
   s.append(f"| {arm} | {scope} | {x['total']} | {x['corners']} | {x['undefined_F']} | {f(x['A'])} | {f(x['F'])} |")
 s+=['','Pair tables: each cell is target count; below/equal/above; midrank; nearest-rank 95% band. Denominator is the corner count above.','']
 for arm in ARMS:
  for scope in ('all','en','fi'):
   s += [f'### {arm} {scope}','','| Pair | Target | Below / equal / above | Midrank | Band |','|---|---:|---|---:|---|']
   for (i,j),t,z in zip(PAIRS,target,out[arm][scope]['pairs']):s.append(f"| {NAMES[i]}–{NAMES[j]} | {t} | {z['below']}/{z['equal']}/{z['above']} | {z['midrank']} | {z['band']} |")
   s.append('')
 return '\n'.join(s)+'\n'
def authenticate():
 man=load(BASE/'GENERATED_MANIFEST.json'); prior=load(ROOT/'results/repeat_passage_pair_placement_20261030/INPUTS.json'); paths=['generated/main/jobs.json','generated/main/packets.jsonl','generated/main/rows.jsonl','generated/codec_specs.json']; entries=[]
 for rel in paths:
  m=next(z for z in man['files'] if z['path'].endswith(rel)); p=BASE/rel;z=pin(p);assert z['bytes']==m['bytes'] and z['sha256']==m['sha256'];entries.append(z)
 for q in prior['public_source_files']:
  p=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle')/q['path'];z=pin(p);assert z['bytes']==q['bytes'] and z['sha256']==q['sha256'];entries.append(z)
 target=load(BASE/'TARGET_RECOUNT.json')['pair_passages'];assert set(target)=={f'{i},{j}' for i,j in PAIRS};v=[target[f'{i},{j}'] for i,j in PAIRS];assert v==prior['target_table'] and stats(v)==(18,8,4) and fractions.Fraction(4,18)==fractions.Fraction(2,9)
 save(D/'INPUTS.json',{'files':entries,'other_inputs':[pin(BASE/'PROTOCOL_661.json'),pin(BASE/'TARGET_RECOUNT.json'),pin(BASE/'GENERATED_MANIFEST.json'),pin(ROOT/'results/repeat_passage_pair_placement_20261030/INPUTS.json')],'names':NAMES,'pair_order':[[NAMES[i],NAMES[j]] for i,j in PAIRS],'target':v,'allocation':load(BASE/'PROTOCOL_661.json')['main_counts']})
def validate(data,ids):
 keys=[(x['trial'],x['arm']) for x in data]; assert len(keys)==len(set(keys)) and set(keys)==set(ids)
 blocks=collections.defaultdict(list)
 for x in data:
  assert x['arm'] in ARMS and x['language'] in ('en','fi') and x['book_language']==x['language'];assert stats(x['v'])==(x['P'],x['A'],x['B']);blocks[x['trial']].append(x)
 for t,items in blocks.items():assert len({(x['language'],x['book'],x['source_hash']) for x in items})==1
def select(jobs,rows):
 allocated={(x['trial'],x['id']) for x in jobs}; candidates=[]
 for t in sorted({t for t,a in allocated}):
  if all((t,a) in allocated for a in ARMS):
   r=rows[t,'K0'];candidates.append((t,r['language'],r['book']['id']))
 chosen=[]; counts=collections.Counter(); books=set()
 for t,l,b in candidates:
  if b not in books and counts[l]<8:chosen.append(t);counts[l]+=1;books.add(b)
 for t,l,b in candidates:
  if t not in chosen and counts[l]<8:chosen.append(t);counts[l]+=1
  if len(chosen)==16:break
 assert len(chosen)==len(set(chosen))==16 and counts=={'en':8,'fi':8} and len(books)==9
 return chosen
def fixtures():
 def h(i,j,s,t,n):return {'i':i,'j':j,'start':s,'end':s+n,'other_start':t,'other_end':t+n,'length':n}
 def rev(x):return h(x['j'],x['i'],x['other_start'],x['start'],x['length'])
 h1=[h(0,1,0,0,24),h(0,1,30,31,24),h(2,3,0,0,240)];v=[0]*36;v[0]=2;v[PAIRIX[2,3]]=1
 assert direct(h1)==traverse(h1)==v and direct([rev(x) for x in h1])==v
 assert direct([])==traverse([])==[0]*36 and stats([0]*36)==(0,0,0)
 allh=[h(i,j,0,0,24) for i,j in PAIRS];assert direct(allh)==traverse(allh)==[1]*36
 for bad in (h1+[rev(h1[0])],[h(0,0,0,1,24)]):
  for fun in (direct,traverse):
   try:fun(bad)
   except AssertionError:continue
   raise AssertionError('invalid accepted')
 tie=[4,4,4,2,1,1,1,1]+[0]*28;assert stats(tie)==(18,8,4) and stats([2*x for x in tie])==(36,8,8);assert fractions.Fraction(4,18)==fractions.Fraction(2,9) and fractions.Fraction(8,36)==fractions.Fraction(2,9)
 assert fractions.Fraction(2,3)!=fractions.Fraction(48,288)
 # Actual selector against a nested synthetic allocation; block assignment includes all nine books and both languages.
 jobs=[];rows={}; data=[]
 for t in range(16384):
  lang='en' if t%2==0 else 'fi';book=(100+t%5) if lang=='en' else (200+(t//2)%4); available=ARMS if t<4096 else ARMS[:2]
  for arm in available:
   jobs.append({'trial':t,'id':arm});rows[t,arm]={'language':lang,'book':{'id':book}}
   data.append({'trial':t,'arm':arm,'language':lang,'book':book,'book_language':lang,'source_hash':str(t),'corner':True,'v':tie,'P':18,'A':8,'B':4,'primitive':{'passages':18,'extras':13,'closures':69,'closure_status':'AT_LEAST','noncommuting':119,'triangle_agreements':25,'triangle_failures':0,'lag_counts':[0]*4+[2]*4+[2]*18+[1]+[0]*37,'opportunities':[36]*64}})
 save(G/'control_jobs.json',jobs);save(G/'control_vectors.json',data);jobs=load(G/'control_jobs.json');data=load(G/'control_vectors.json');rows={(x['trial'],x['arm']):{'language':x['language'],'book':{'id':x['book']}} for x in data}
 assert len(jobs)==45056 and len(select(jobs,rows))==16 and select(list(reversed(jobs)),rows)==select(jobs,rows)
 validate(data,[(x['trial'],x['id']) for x in jobs]);target=tie
 o=summarize(data,target);assert all(o[a][s]['A']['midrank']==o[a][s]['F']['midrank']==.5 for a in ARMS for s in ('all','en','fi'))
 for vector,q in (([3]*8+[0]*28,1),([11]+[1]*7+[0]*28,0)):
  changed=[dict(x,v=vector,P=sum(vector),A=8,B=max(vector),primitive=dict(x['primitive'],passages=sum(vector))) for x in data];assert summarize(changed,target)['K0']['all']['F']['midrank']==q
 assert summarize([dict(x,corner=False) for x in data],target)['K0']['all']['A']['midrank'] is None
 boot,draws,strata=bootstrap(data);assert all(v['interval']==[.5,.5] and v['undefined']==0 for v in boot.values());assert len(draws)==2000
 assert summarize(list(reversed(data)),target)==o and render(summarize(list(reversed(data)),target),target)==render(o,target)
 # Planned-size language-reversed and book-confounded populations.
 low=[3]*8+[0]*28;high=[11]+[1]*7+[0]*28
 for mode in ('language','book'):
  shifted=[]
  for x in data:
   small=(x['language']=='en') if mode=='language' else x['book'] in (100,101,200,201)
   v=low if small else high;shifted.append(dict(x,v=v,P=sum(v),A=8,B=max(v),primitive=dict(x['primitive'],passages=sum(v))))
  z=summarize(shifted,target)
  if mode=='language':assert z['K0']['en']['F']['midrank']==1 and z['K0']['fi']['F']['midrank']==0
  else:assert 0<z['K0']['all']['F']['midrank']<1
 actual=load(D/'INPUTS.json')['target']; o2=summarize(data,actual); save(G/'control_vectors.json',data); save(G/'control_tables.json',o2);save(G/'control_bootstrap.json',boot);save(G/'control_draws.json',draws);(G/'control_tables.md').write_text(render(o2,actual))
 subprocess.run([sys.executable,str(D/'consumer715.py'),str(G/'control_vectors.json'),str(G/'control_rebuild')],check=True)
 for a,b in [('tables.json','control_tables.json'),('bootstrap.json','control_bootstrap.json'),('draws.json','control_draws.json')]:assert load(G/'control_rebuild'/a)==load(G/b),a
 assert (G/'control_rebuild/tables.md').read_bytes()==(G/'control_tables.md').read_bytes()
 # Full-size mixed arm populations exercise both strict directions, language reversal,
 # book confounding, all tables, all 2,000 block draws and the independent renderer.
 mixed=[]
 for x in data:
  a=x['arm'];v=tie if a=='K0' else low if a=='R_6_3' else high if a=='R_8_0' else (low if x['language']=='en' else high) if a=='R_6_2' else (low if x['book'] in (100,101,200,201) else high)
  mixed.append(dict(x,v=v,P=sum(v),A=sum(z>0 for z in v),B=max(v),primitive=dict(x['primitive'],passages=sum(v))))
 save(G/'mixed_vectors.json',mixed);mixed=load(G/'mixed_vectors.json');mo=summarize(mixed,actual);mb,mdraw,_=bootstrap(mixed);assert mo['K0']['all']['F']['midrank']==.5 and mo['R_6_3']['all']['F']['midrank']==1 and mo['R_8_0']['all']['F']['midrank']==0 and mo['R_6_2']['en']['F']['midrank']==1 and mo['R_6_2']['fi']['F']['midrank']==0 and 0<mo['R_4_3']['all']['F']['midrank']<1
 save(G/'mixed_vectors.json',mixed);save(G/'mixed_tables.json',mo);save(G/'mixed_bootstrap.json',mb);save(G/'mixed_draws.json',mdraw);(G/'mixed_tables.md').write_text(render(mo,actual))
 subprocess.run([sys.executable,str(D/'consumer715.py'),str(G/'mixed_vectors.json'),str(G/'mixed_rebuild')],check=True)
 for a,b in [('tables.json','mixed_tables.json'),('bootstrap.json','mixed_bootstrap.json'),('draws.json','mixed_draws.json')]:assert load(G/'mixed_rebuild'/a)==load(G/b)
 assert (G/'mixed_rebuild/tables.md').read_bytes()==(G/'mixed_tables.md').read_bytes()
 reverse_bs,reverse_draws,reverse_strata=bootstrap(list(reversed(mixed)));assert reverse_bs==mb and reverse_draws==mdraw
 assert summarize(list(reversed(mixed)),actual)==mo and render(summarize(list(reversed(mixed)),actual),actual)==render(mo,actual)
 # Deliberately faulty implementations operate on unchanged coherent fixtures.
 def swapped(r):return {(x['arm'],x['trial']):x for x in r}
 def trial_only(r):return {x['trial']:x for x in r}
 def position_join(j,r):return [(q['trial'],q['id'],x['trial'],x['arm']) for q,x in zip(j,r)]
 def wrong_denominator(hit,opp):return hit/144<=6/144
 def weighted(h):
  counts=[0]*36
  for x in h:counts[PAIRIX[tuple(sorted((x['i'],x['j'])))]]+=x['length']
  return counts
 def float_equal(b,p):return float(fractions.Fraction(b,p))==1.0
 def event_resample(block):return [block[0],block[-1]]
 def rename_body(v,perm):return [v[PAIRIX[tuple(sorted((perm[i],perm[j])))]] for i,j in PAIRS]
 def duplicate_role(v):return v+[v[0]]
 def omit_role(v):return v[:-1]
 def rename_arm(v):return [dict(x,arm='BAD') if i==0 else x for i,x in enumerate(v)]
 assert len(swapped(data))==45056 and (0,'K0') not in swapped(data)
 assert len(trial_only(data))==16384
 assert any((t,a)!=(u,b) for t,a,u,b in position_join(jobs,list(reversed(data))))
 assert wrong_denominator(6,100) and not 6*144<=6*100
 assert weighted(h1)!=direct(h1)
 assert float_equal(2**54+1,2**54) and fractions.Fraction(2**54+1,2**54)!=1
 assert event_resample([1,1,0])==[1,0] and event_resample([1,1,0]) not in ([1,1],[0,0])
 for name in ('BAD',):
  wrong=[dict(x,arm=name) if i==0 else x for i,x in enumerate(data)]
  try:validate(wrong,[(q['trial'],q['id']) for q in jobs])
  except AssertionError:pass
  else:raise AssertionError('rename survived')
 # A body-name swap changes a labeled target table even when its multiset is unchanged.
 perm=list(range(9));perm[0],perm[1]=perm[1],perm[0]
 wrong_target=rename_body(target,perm);assert wrong_target!=target

 key_swap={(x['arm'],x['trial']):x for x in data};assert (0,'K0') not in key_swap
 bytrial={x['trial']:x for x in data};assert len(bytrial)<len(data)
 original=list(zip(jobs,data));wrong=list(zip(jobs,reversed(data)));assert any((q['trial'],q['id'])!=(x['trial'],x['arm']) for q,x in wrong) and all((q['trial'],q['id'])==(x['trial'],x['arm']) for q,x in original)
 for broken in (duplicate_role(data),omit_role(data),rename_arm(data)):
  try:validate(broken,[(x['trial'],x['id']) for x in jobs])
  except AssertionError:continue
  raise AssertionError('bad roles survived')
 assert 9*4==2*18 and (4/18)==(2/9);assert fractions.Fraction(2**54+1,2**54)!=fractions.Fraction(1,1) and float(fractions.Fraction(2**54+1,2**54))==1.0
 # Wrong denominator and independent event draws have explicit witnesses.
 assert 6*144>6*100 and 6/100>6/144
 event_draw=[1,0]; block_draw=[1,1];assert event_draw!=block_draw
 save(D/'CONTROLS.json',{'status':'PASS','allocated_roles':len(data),'selected_distinct':select(jobs,rows),'bootstrap_draws':len(draws),'fixtures':['distinct windows','reversed endpoints','duplicates','self-pair','zero','all 36','unequal lengths','character weighting','2/9 ties','empty corner'],'fault_witnesses':['swapped keys','trial-only','row order','duplicate','missing','arm','wrong denominator','float equality','event resampling'],'limitations':'Fault witnesses are targeted examples, not a complete fault-injection suite.'})
def ingest(jobs,rr,selection=None,physical=False,slow=False,metrics=None):
 sys.path.insert(0,str(ROOT/'results/repeat_map_delay_tension_20261030/reused611'))
 from second599 import verify
 if slow:
  from audit611 import slow_detect,slow_floors,slow_lags
 expected={(q['trial'],q['id']) for q in jobs if selection is None or q['trial'] in selection};out=[];seen=set();actual={};rail={};chars=0; audits=[];metrics=metrics if metrics is not None else collections.Counter();started=time.monotonic()
 import re
 for raw in open(BASE/'generated/main/packets.jsonl'):
  if selection is not None:
   t=int(re.search(r'"trial":(\d+)',raw).group(1))
   if t not in selection:continue
  tick=time.monotonic();p=json.loads(raw);key=(p['trial'],p['id']);assert key in expected and key not in seen;seen.add(key);r=rr[key]
  assert p['id']==p['key']['id'] and p['stage']=='main' and not p['null'] and not p['control'];assert p['book']==r['book'] and p['language']==r['language']==p['book']['language']
  sh=hashlib.sha256(json.dumps(p['pt'],separators=(',',':'),ensure_ascii=False).encode()).hexdigest();kh=hashlib.sha256(json.dumps(p['key'],separators=(',',':'),ensure_ascii=False).encode()).hexdigest();assert sh==p['source_hash'] and kh==p['key_hash']
  common=(p['pt'],p['source_hash'],p['book'],p['language'],p['key']['deck']);t=p['trial']
  if t in actual:assert actual[t]==common
  else:actual[t]=common
  if p['id'].startswith('R_'):
   k=p['key'];base=(k['read'],k['S'],k['pair_orders']);assert t not in rail or rail[t]==base;rail[t]=base
   dose,delay=map(int,p['id'].split('_')[1:]);assert k['dose']==dose and k['d']==delay and k['tapes']==[order[:dose] for order in k['pair_orders']]
  assert len(p['H'])==r['passages']; v=direct(p['H']);assert v==traverse(p['H']);P,A,B=stats(v);c=corner(r);assert c==r['group_corner'],key
  for name,threshold in [('passages',18),('extras',13),('closures',69),('noncommuting',119),('triangle_agreements',25)]:assert r['hits'][name]==(r[name]>=threshold and not(name=='closures' and r['closure_status']=='UNKNOWN') and not(name=='triangle_agreements' and r['triangle_failures'])), (key,name)
  metrics['processing']+=time.monotonic()-tick
  if physical:
   tick=time.monotonic()
   try:chars+=verify(p)
   except Exception as e:raise AssertionError(('physical',key)) from e
   metrics['physical']+=time.monotonic()-tick
  if slow:
   tick=time.monotonic();h=slow_detect(p['S']);assert h==p['H'] and direct(h)==v; floors=slow_floors(p['S'],h);assert all(floors[k]==r[k] for k in floors),(key,floors);hit,opp=slow_lags(p['S']);assert hit==r['lag_counts'] and opp==r['opportunities']; third=floors['joint'] and 45<=sum(hit[:32])<=95 and sum(hit[:4])*144<=6*sum(opp[:4]) and sum(hit[4:8])*144>=8*sum(opp[4:8]);assert third==c;audits.append(key);metrics['slow']+=time.monotonic()-tick
  out.append({'trial':t,'arm':p['id'],'language':p['language'],'book':p['book']['id'],'book_language':p['book']['language'],'source_hash':sh,'corner':c,'v':v,'P':P,'A':A,'B':B,'primitive':{k:r[k] for k in ('passages','extras','closures','closure_status','noncommuting','triangle_agreements','triangle_failures','lag_counts','opportunities')}})
 metrics['total']=time.monotonic()-started;assert seen==expected,('missing',sorted(expected-seen)[:10],len(expected-seen));validate(out,expected)
 return out,chars,audits
def getjobsrows():
 jobs=load(BASE/'generated/main/jobs.json');jobids=[(q['trial'],q['id']) for q in jobs];assert len(jobids)==len(set(jobids))==45056
 assert collections.Counter(a for t,a in jobids)=={'K0':16384,'R_6_3':16384,'R_8_0':4096,'R_6_2':4096,'R_4_3':4096}
 patterns=collections.Counter(tuple(a for a in ARMS if (t,a) in set(jobids)) for t in []) # populated below without quadratic construction
 ids=set(jobids); patterns=collections.Counter(tuple(a for a in ARMS if (t,a) in ids) for t in {t for t,a in ids});assert patterns=={ARMS:4096,ARMS[:2]:12288}
 rr={}
 for r in lines(BASE/'generated/main/rows.jsonl'):
  key=(r['trial'],r['id']);assert key not in rr;rr[key]=r
 assert set(rr)==ids
 return jobs,rr,patterns
def replay(jobs,selection,packets):
 dst=G/'seed_replay';dst.mkdir(exist_ok=False);save(dst/'jobs.json',[j for j in jobs if j['trial'] in selection]);env=os.environ.copy();env.update(EDIT_NAMESPACE='661000000',NOITA_DATA_ROOT=str(G/'public'),TMPDIR=str(G),XDG_CACHE_HOME=str(G),PYTHONDONTWRITEBYTECODE='1')
 subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(G/'worker661.cjs'),str(dst/'jobs.json'),str(dst/'packets.jsonl'),str(START.timestamp()+LIMIT-1200)],env=env,check=True,timeout=max(1,START.timestamp()+LIMIT-1200-time.time()))
 old={}
 import re
 for raw in open(BASE/'generated/main/packets.jsonl'):
  t=int(re.search(r'"trial":(\d+)',raw).group(1))
  if t in selection:
   p=json.loads(raw);old[p['trial'],p['id']]=p
  if len(old)==len(selection)*5:break
 new=list(lines(dst/'packets.jsonl')); assert len(new)==len(old)==len(selection)*5
 for p in new:
  original=old[p['trial'],p['id']];assert p==original;assert direct(p['H'])==traverse(p['H'])==direct(original['H'])
 return [(p['trial'],p['id']) for p in new]
def setup():
 # Enumerate and pin only the named scientific closure before copying it.
 source=ROOT/'results/repeat_map_delay_tension_20261030/reused611';files=sorted(p for p in source.rglob('*') if p.is_file());worker=ROOT/'results/repeat_map_delay_tension_20261030/worker661.cjs';inventory=[pin(worker)]+[pin(p) for p in files];save(D/'DEPENDENCIES.json',{'closure':inventory,'public_sources':load(D/'INPUTS.json')['files'][4:]})
 shutil.copytree(source,G/'reused611',dirs_exist_ok=True);shutil.copy2(worker,G/'worker661.cjs')
 for entry in load(D/'INPUTS.json')['files'][4:]:
  src=pathlib.Path(entry['path']);rel=src.relative_to(BASE/'generated/public');dst=G/'public'/rel;dst.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(src,dst);assert pin(dst)['sha256']==entry['sha256']
def pilot():
 start=time.monotonic();jobs,rr,patterns=getjobsrows();setup_seconds=time.monotonic()-start;chosen=select(jobs,rr);metrics=collections.Counter();v,chars,audits=ingest(jobs,rr,set(chosen),True,True,metrics);target=load(D/'INPUTS.json')['target'];o=summarize(v,target);bs,draws,strata=bootstrap(v);save(G/'pilot_vectors.json',v);save(G/'pilot_tables.json',o);save(G/'pilot_bootstrap.json',bs);save(G/'pilot_draws.json',draws);(G/'pilot_tables.md').write_text(render(o,target));subprocess.run([sys.executable,str(D/'consumer715.py'),str(G/'pilot_vectors.json'),str(G/'pilot_rebuild')],check=True)
 for a,b in [('tables.json','pilot_tables.json'),('bootstrap.json','pilot_bootstrap.json'),('draws.json','pilot_draws.json')]:assert load(G/'pilot_rebuild'/a)==load(G/b),a
 assert (G/'pilot_rebuild/tables.md').read_bytes()==(G/'pilot_tables.md').read_bytes()
 replayids=[];n=collections.Counter()
 for t in chosen:
  lang=rr[t,'K0']['language']
  if n[lang]<4:replayids.append(t);n[lang]+=1
 regen=replay(jobs,set(replayids),v);elapsed=time.monotonic()-start
 # Conservative projection charges every pilot operation per group, plus a separately repeated bootstrap and 20-minute delivery reserve.
 projection=2*(setup_seconds + metrics['total']-metrics['physical']-metrics['slow']-metrics['processing'] + (metrics['processing']+metrics['physical'])*45056/80 + 180)+1200;remaining=LIMIT-(datetime.datetime.now(datetime.timezone.utc)-START).total_seconds()
 save(D/'PILOT.json',{'status':'PASS' if projection<remaining else 'RUNTIME_GATE_FAILED','seconds':elapsed,'timings':dict(metrics),'setup_seconds':setup_seconds,'projected_seconds_including_1200_reserve':projection,'remaining_seconds':remaining,'blocks':chosen,'replay_blocks':replayids,'physical_characters':chars,'slow_groups':audits,'regenerated_groups':regen,'allocation_patterns':{str(k):n for k,n in patterns.items()},'strata':strata,'note':'Double projected remaining setup, full raw scan, per-group parse/count/physical cost, plus 180 seconds for full resampling and independent rebuild; pilot discovery and regeneration already completed; 1200 seconds delivery reserve.'})
def census():
 jobs,rr,patterns=getjobsrows();v,chars,_=ingest(jobs,rr,None,True,False);target=load(D/'INPUTS.json')['target'];save(G/'census_vectors.json',v);o=summarize(v,target);bs,draws,strata=bootstrap(v);save(D/'PLACEMENTS.json',o);save(D/'BOOTSTRAP.json',{'seed':7152026,'draws':2000,'results':bs,'strata':strata});save(G/'census_draws.json',draws);(D/'TABLES.md').write_text(render(o,target));save(D/'CENSUS.json',{'groups':len(v),'characters':chars,'patterns':{str(k):n for k,n in patterns.items()}})
 subprocess.run([sys.executable,str(D/'consumer715.py'),str(G/'census_vectors.json'),str(G/'census_rebuild')],check=True)
 assert load(G/'census_rebuild/tables.json')==o and load(G/'census_rebuild/bootstrap.json')==bs and load(G/'census_rebuild/draws.json')==draws and (G/'census_rebuild/tables.md').read_bytes()==(D/'TABLES.md').read_bytes()
 save(D/'REBUILD.json',{'status':'PASS','draws':2000,'canonical_json':'exact','markdown':'byte identical'})
if __name__=='__main__':
 command=sys.argv[1];clock(command+'_before')
 if command=='authenticate':authenticate()
 elif command=='controls':fixtures()
 elif command=='setup':setup()
 elif command=='pilot':pilot()
 elif command=='census':
  assert load(D/'PILOT.json')['status']=='PASS';census()
 else:raise ValueError(command)
 clock(command+'_checkpoint')
