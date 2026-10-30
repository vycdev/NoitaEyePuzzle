import os
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','UV_THREADPOOL_SIZE'): os.environ[k]='1'
os.environ['PYTHONDONTWRITEBYTECODE']='1'; os.environ['EDIT_NAMESPACE']='582000000'
import sys,json,hashlib,datetime,time,subprocess,random,itertools,collections,statistics,math,pathlib
D=pathlib.Path(__file__).resolve().parent; ROOT=D.parents[1]; G=D/'generated'; G.mkdir(exist_ok=True)
os.environ['TMPDIR']=str(G/'tmp'); os.environ['XDG_CACHE_HOME']=str(G/'cache'); os.environ['NOITA_DATA_ROOT']=str(ROOT)
START=datetime.datetime.fromisoformat('2026-10-30T09:36:39+00:00'); LIMIT=10800
L=[98,102,117,101,136,123,118,119,113]; BASE=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle-lane12/results/lf4_k0_corner_rate_precision_20261030/generated/main')
def clock(stage):
 n=datetime.datetime.now(datetime.timezone.utc); e=(n-START).total_seconds(); print(stage,e,flush=True)
 with (D/'CLOCK.jsonl').open('a') as f:f.write(json.dumps({'stage':stage,'utc':n.isoformat(),'elapsed_seconds':e})+'\n')
 if e>=LIMIT-1200:raise TimeoutError('delivery reserve reached')
def write(name,x): (D/name).write_text(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def load(p):return [json.loads(x) for x in p.read_text().splitlines() if x]
def canonical(S):
 p=subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(D/'detect.cjs')],input=json.dumps(S),capture_output=True,text=True,check=True,env=os.environ,timeout=600)
 return json.loads(p.stdout)
def slow(S):
 # Independent enumerate every possible start, extend the injective pattern until its first conflict.
 cuts=[]
 for i,x in enumerate(S):
  best=0
  for y in S[:i]:
   k=0
   while k<min(len(x),len(y)) and x[k]==y[k]:k+=1
   best=max(best,k)
  cuts.append(best)
 out=[]
 for i in range(len(S)):
  for j in range(i+1,len(S)):
   x,y=S[i],S[j]
   for off in range(1-len(x),len(y)):
    lo=max(cuts[i],cuts[j]-off,0,-off); hi=min(len(x),len(y)-off); prior=-1
    for s in range(lo,hi-23):
     f={}; b={}; eq=0; e=s
     while e<hi:
      a,c=x[e],y[e+off]
      if (a in f and f[a]!=c) or (c in b and b[c]!=a):break
      f[a]=c;b[c]=a;eq+=a==c;e+=1
     n=e-s
     if e>prior and n>=24 and 4*eq<=n and n-len(f)>=3:
      out.append(dict(i=i,j=j,start=s,end=e,other_start=s+off,other_end=e+off,offset=off,length=n,strength=n-len(f),distinct=len(f),literal_equalities=eq,arrows=sorted([list(q) for q in f.items()])))
     prior=max(prior,e)
 return out
def edges(H):
 origins=collections.defaultdict(list)
 for z,h in enumerate(H):
  assert h['i']<h['j'] and h['length']==h['end']-h['start']==h['other_end']-h['other_start'] and h['other_start']-h['start']==h['offset']
  assert 0<=h['start']<h['end']<=L[h['i']] and 0<=h['other_start']<h['other_end']<=L[h['j']]
  for t in range(h['length']):origins[tuple(sorted(((h['i'],h['start']+t),(h['j'],h['other_start']+t))))].append(z)
 return dict(origins)
def reduce_union(E,nodes):
 parent={v:v for v in nodes}
 def find(v):
  while parent[v]!=v:parent[v]=parent[parent[v]];v=parent[v]
  return v
 for a,b in E:
  x,y=find(a),find(b)
  if x!=y:parent[y]=x
 g=collections.defaultdict(list)
 for v in nodes:g[find(v)].append(v)
 return sorted([sorted(z) for z in g.values()])
def reduce_bfs(E,nodes):
 adj={v:set() for v in nodes}
 for a,b in E:adj[a].add(b);adj[b].add(a)
 seen=set();out=[]
 for v in nodes:
  if v in seen:continue
  seen.add(v); stack=[v]; group=[]
  while stack:
   p=stack.pop();group.append(p)
   for q in adj[p]:
    if q not in seen:seen.add(q);stack.append(q)
  out.append(sorted(group))
 return sorted(out)
def metrics(E,C):
 hist=collections.Counter(map(len,C));R=sum(k*v for k,v in hist.items() if k>=2);J=sum(v for k,v in hist.items() if k>=2)
 return dict(R=R,J=J,M=R-J,singletons=hist[1],classes=len(C),direct=len(E),closure=sum(len(c)*(len(c)-1)//2 for c in C),histogram={str(k):v for k,v in sorted(hist.items())})
N=[(i,j) for i,n in enumerate(L) for j in range(n)]
def graph(H):
 e=edges(H); c=reduce_union(e,N); b=reduce_bfs(e,N);assert c==b
 return e,c,metrics(e,c)
def physical(q):
 k=q['key']; A=len(k['read'])
 for plain,cipher in zip(q['pt'],q['S']):
  D0=k['deck'][:];history=[];last=-1;out=[];decoded=[]
  for x,y in zip(plain,cipher):
   shift=sum(history); sites=[k['read'][a if k['kind']=='K0' else (shift-a)%A] for a in range(A)]
   faces=[D0[p] for p in sites]
   if last in faces:faces[faces.index(last)]=D0[k['spare']]
   assert len(set(faces))==A
   a=faces.index(y);decoded.append(a);out.append(faces[x]);assert a==x
   D0=[D0[p] for p in k['actions'][a]];history=(history+[a])[-3:] if k['kind']=='LF4' else [];last=y
  assert decoded==plain and out==cipher
def normalize(h):return sorted(h,key=lambda x:(x['i'],x['j'],x['offset'],x['start']))
def authenticate():
 clock('authentication_before'); manifest=json.loads((ROOT/'results/lf4_k0_corner_rate_precision_20261030/GENERATED_MANIFEST.json').read_text()); entries={pathlib.Path(x['path']).name:x for x in manifest['files'] if '/main/' in x['path']}; files=[]
 for name in ('jobs.json','packets.jsonl','scores.jsonl'):
  p=BASE/name;v=entries[name];assert p.stat().st_size==v['bytes'] and sha(p)==v['sha256'];files.append({'path':str(p),'bytes':p.stat().st_size,'sha256':sha(p)})
 jobs=json.loads((BASE/'jobs.json').read_text());a=load(BASE/'packets.jsonl'); scores=load(BASE/'scores.jsonl');key=lambda q:(q['trial'],q['id']); aj={key(q):q for q in a};sj={key(q):q for q in scores}; assert len(jobs)==len(a)==len(scores)==len(aj)==len(sj)==512 and {key(q) for q in jobs}==set(aj)==set(sj)
 counts=collections.Counter((q['language'],q['id']) for q in a);assert counts=={(l,f):128 for l in ('en','fi') for f in ('K0','LF4_TC6')};trials=sorted({q['trial'] for q in a});assert len(trials)==256
 for t in trials:
  x,y=aj[t,'K0'],aj[t,'LF4_TC6']; assert x['stage']==y['stage']=='main' and not x['control'] and not y['control'] and x['pt']==y['pt'] and x['book']==y['book'] and x['source_hash']==y['source_hash'] and x['language']==y['language']
  for q in (x,y):assert [len(z) for z in q['S']]==L==[len(z) for z in q['pt']]
 pins=['results/lf4_k0_corner_rate_precision_20261030/GENERATED_MANIFEST.json','results/lf4_k0_corner_rate_precision_20261030/INPUTS.json','results/lf4_k0_corner_rate_precision_20261030/REPRODUCE.md','scripts/marathon8b_detector_20261029.cjs','scripts/related_text_models_20261025.cjs']
 write('AUTHENTICATION.json',{'files':files,'pins':[{'path':p,'sha256':sha(ROOT/p),'bytes':(ROOT/p).stat().st_size} for p in pins],'trials':trials,'blocks':256,'carriers':512,'counts':{str(k):v for k,v in counts.items()},'book_and_ids':[{'trial':t,'language':aj[t,'K0']['language'],'book':aj[t,'K0']['book']} for t in trials],'lengths':L})
 clock('authentication_checkpoint');return a
def render(rows):
 if not rows:return 'No records.\n'
 if any(any(k not in r or r[k] is None for k in ('R','J','M')) for r in rows):raise ValueError('undefined graph metric')
 return '|R|J|M|\n|---|---|---|\n'+''.join(f"|{r['R']}|{r['J']}|{r['M']}|\n" for r in rows)
def controls():
 clock('controls_before'); nodes=list(range(5)); pairs=list(itertools.combinations(nodes,2))
 for mask in range(1024):
  e=[p for i,p in enumerate(pairs) if mask>>i&1]; assert reduce_union(e,nodes)==reduce_bfs(e,nodes)
 def m(e):return metrics(set(tuple(sorted(x)) for x in e),reduce_union(e,nodes))
 for e,expected in [([(0,1),(1,2)],(3,1,2,2,3)), ([(0,1),(2,3)],(4,2,2,2,2)), ([(0,1),(2,3),(0,1)],(4,2,2,2,2)), ([(0,1),(1,2),(0,2)],(3,1,2,3,3)), ([(0,1),(2,3),(1,2)],(4,1,3,3,6)), ([],(0,0,0,0,0))]:
  z=m(e);assert tuple(z[k] for k in ('R','J','M','direct','closure'))==expected
 # Execute faulty reducers and reject each against the independent comparator.
 edge=[(0,1),(1,2)];truth=reduce_bfs(edge,nodes)
 faulty={'equal_ciphertext_labels':reduce_union(edge+[(0,3)],nodes),'opening_added':reduce_union(edge+[(2,4)],nodes),'edge_count_as_rank':len([(0,1),(1,2),(0,2)]),'drop_transitive_bridge':reduce_union([(0,1)],nodes)}
 assert faulty['equal_ciphertext_labels']!=truth and faulty['opening_added']!=truth and faulty['edge_count_as_rank']!=m([(0,1),(1,2),(0,2)])['M'] and faulty['drop_transitive_bridge']!=truth
 # Both offset signs, reversed body content, overlap, duplicate origin, and layer separation.
 def h(i,j,s,t,n):return dict(i=i,j=j,start=s,end=s+n,other_start=t,other_end=t+n,offset=t-s,length=n)
 hh=[h(0,1,10,15,25),h(0,1,10,15,25),h(1,2,15,8,25)];e,c,z=graph(hh);assert len(e)==50 and len(e[((0,10),(1,15))])==2 and z['R']==75 and z['J']==25 and z['M']==50
 opening={((0,0),(1,0)):[0]};assert metrics(e,c)!=metrics({**e,**opening},reduce_union({**e,**opening},N))
 # A nine-body positive and negative carrier, with complete slow spans obtained before fast discovery.
 rng=random.Random(6312026); packets=[[[rng.randrange(83) for _ in range(n)] for n in L] for _ in range(2)]
 core=[rng.randrange(12) for _ in range(35)];packets[0][0][30:65]=core;packets[0][1][40:75]=[(x+29)%83 for x in core]
 expected=[slow(s) for s in packets];assert any(h['i']==0 and h['j']==1 and h['start']<=30 and h['end']>=65 for h in expected[0]); assert len(expected[1])==0
 fast=canonical(packets)
 assert all(normalize(a)==normalize(b) for a,b in zip(expected,fast))
 rows=[]
 for s,h in zip(packets,fast):
  e,c,z=graph(h);rows.append(z);assert reduce_bfs(e,N)==c
 serialized=json.dumps(rows,allow_nan=False);assert json.loads(serialized)==rows and render(rows).count('|')>0
 assert render([])=='No records.\n'
 for bad in ([{}],[{'R':None,'J':0,'M':0}]):
  try:render(bad);raise AssertionError('missing was accepted')
  except ValueError:pass
 try:json.dumps({'bad':float('nan')},allow_nan=False);raise AssertionError('nan accepted')
 except ValueError:pass
 # Real writer failures: directory used as file, and encoder rejects unsupported objects.
 try:(G/'tmp').write_text('x');raise AssertionError('directory writer accepted')
 except IsADirectoryError:pass
 try:json.dumps({'bad':object()});raise AssertionError('unsupported object accepted')
 except TypeError:pass
 write('CONTROLS.json',{'exhaustive_graphs':1024,'graph_cases':6,'faulty_reducers_rejected':list(faulty),'overlap_duplicate_offsets_layers':True,'full_nine_body_slow_fast_span_counts':[len(x) for x in expected],'full_nine_body_graph_rows':rows,'empty_missing_undefined_and_writer_failures':True,'scope_note':'Fault injections are graph-level checker fixtures; the summary pipeline was exercised with the complete positive and negative detector outputs.'});clock('controls_checkpoint')
def pilot(a):
 clock('pilot_before');t0=time.monotonic(); by={(x['trial'],x['id']):x for x in a};ids=[]
 for lang in ('en','fi'):
  ids += sorted(t for t,f in by if f=='K0' and by[t,f]['language']==lang)[:2]
 q=[by[t,f] for t in ids for f in ('K0','LF4_TC6')]; hs=canonical([x['S'] for x in q]); rows=[]
 for x,h in zip(q,hs):
  assert normalize(h)==normalize(x['H']);physical(x);e,c,z=graph(h);rows.append(z)
  for span in h:
   assert len(x['S'][span['i']][span['start']:span['end']])==len(x['S'][span['j']][span['other_start']:span['other_end']])==span['length']
 assert len(json.loads(json.dumps(rows)))==8 and render(rows)
 elapsed=time.monotonic()-t0
 write('PILOT.json',{'trials':ids,'carriers':8,'physical_characters':8216,'canonical_spans_and_two_graphs_match':True,'seconds':elapsed,'forecast_seconds_two_full_carrier_passes':elapsed*128,'reserve_seconds':1200,'runtime_caveat':'Forecast includes discovery and graph work only; seed regeneration and slow validation are separately timed before main.'});clock('pilot_checkpoint');return ids,elapsed
def quant(xs,p):
 xs=sorted(xs);return xs[max(0,math.ceil(p*len(xs))-1)] if xs else None
def summary(rows,draws=2000):
 out={};keys=('R','J','M','singletons','classes','direct','closure')
 for lang in ('all','en','fi'):
  out[lang]={}
  for fam in ('K0','LF4_TC6'):
   a=[r for r in rows if r['id']==fam and (lang=='all' or r['language']==lang)];v={}
   for k in keys:
    xs=[q[k] for q in a if q.get(k) is not None];v[k]={'n':len(xs),'missing':len(a)-len(xs),'min':min(xs) if xs else None,'q05':quant(xs,.05),'median':quant(xs,.5),'q95':quant(xs,.95),'max':max(xs) if xs else None}
   v['histogram_pooled']=dict(collections.Counter({str(i):sum(r['histogram'].get(str(i),0) for r in a) for i in range(1,1028) if any(r['histogram'].get(str(i),0) for r in a)}));out[lang][fam]=v
 by={(r['trial'],r['id']):r for r in rows}; ts=sorted({r['trial'] for r in rows}); strata=collections.defaultdict(list)
 for t in ts:
  if (t,'K0') not in by or (t,'LF4_TC6') not in by:continue
  r=by[t,'K0'];strata[(r['language'],r['book']['id'])].append(t)
 rng=random.Random(631000);bs={k:[] for k in keys}
 if strata:
  for _ in range(draws):
   sample=[rng.choice(g) for g in strata.values() for _ in g]
   for k in keys:bs[k].append(sum(by[t,'LF4_TC6'][k]-by[t,'K0'][k] for t in sample)/len(sample))
 out['paired']={k:{'n':sum(map(len,strata.values())),'mean':sum(by[t,'LF4_TC6'][k]-by[t,'K0'][k] for g in strata.values() for t in g)/sum(map(len,strata.values())),'bootstrap95':[quant(bs[k],.025),quant(bs[k],.975)]} for k in keys} if strata else {}
 return out
def record(q,h):
 e,c,z=graph(h);return {**{k:q[k] for k in ('id','trial','language','book')},**z}
def replay(a):
 clock('seed_replay_before');t0=time.monotonic(); by={(x['trial'],x['id']):x for x in a};ids=[]
 for lang in ('en','fi'):ids+=sorted(t for t,f in by if f=='K0' and by[t,f]['language']==lang)[:4]
 g=G/'replay';g.mkdir(exist_ok=True);jp=g/'jobs.json'; dest=g/'packets.jsonl';
 if dest.exists():dest.unlink()
 jp.write_text(json.dumps([{'id':f,'trial':t,'stage':'main'} for t in ids for f in ('K0','LF4_TC6')]))
 with (g/'worker.log').open('w') as log:
  subprocess.run(['node','--single-threaded','--v8-pool-size=1','-e','require(process.argv[1]).run(process.argv[2],process.argv[3],process.argv[4],false)',str(D/'replay_worker.cjs'),str(jp),str(dest),str(START.timestamp()+LIMIT-1200)],cwd=ROOT,check=True,stdout=subprocess.DEVNULL,stderr=log,env=os.environ,timeout=600)
 q=load(dest);assert len(q)==16
 for x in q:
  assert x==by[x['trial'],x['id']];physical(x);h=slow(x['S']);assert normalize(h)==normalize(x['H']); assert graph(h)[1]==graph(x['H'])[1]
 elapsed=time.monotonic()-t0;write('REPLAY.json',{'trials':ids,'carriers':len(q),'characters':len(q)*1027,'actual_seed_regeneration_packet_identity':True,'physical_replay':True,'independent_slow_complete_spans_and_partitions':True,'seconds':elapsed});clock('seed_replay_checkpoint');return elapsed
def markdown(s):
 lines=['| Language | Family | Metric | n | min | 5% | median | 95% | max | missing |','|---|---|---|---:|---:|---:|---:|---:|---:|---:|']
 for lang in ('all','en','fi'):
  for fam in ('K0','LF4_TC6'):
   for k in ('R','J','M','singletons','classes','direct','closure'):
    z=s[lang][fam][k];lines.append('| '+' | '.join(map(str,[lang,fam,k,z['n'],z['min'],z['q05'],z['median'],z['q95'],z['max'],z['missing']]))+' |')
 return '\n'.join(lines)+'\n'
def summary_controls():
 clock('full_summary_controls_before');rng=random.Random(6312026);packets=[[[rng.randrange(83) for _ in range(n)] for n in L] for _ in range(2)]; core=[rng.randrange(12) for _ in range(35)];packets[0][0][30:65]=core;packets[0][1][40:75]=[(x+29)%83 for x in core]
 expected=[slow(x) for x in packets];h=canonical(packets);assert all(normalize(x)==normalize(y) for x,y in zip(expected,h));rows=[]
 for i in range(2):
  for arm in ('K0','LF4_TC6'):
   rows.append(record({'id':arm,'trial':i,'language':'en' if i==0 else 'fi','book':{'id':i}},h[i]))
 t=time.monotonic();s=summary(rows);text=markdown(s); raw=json.dumps(s,sort_keys=True,allow_nan=False);assert json.loads(raw)==s;assert s['en']['K0']['R']['median']==rows[0]['R']>0 and s['fi']['K0']['R']['median']==0 and len(s['paired'])==7 and len(text)>100
 d=G/'tmp';(d/'control_summary.json').write_text(raw+'\n');(d/'control_summary.md').write_text(text)
 assert json.loads((d/'control_summary.json').read_text())==s and (d/'control_summary.md').read_text()==text
 # The actual summary writer rejects missing/undefined records, and output path failures.
 try:summary([{'id':'K0','trial':1,'language':'en','book':{'id':1},'R':None}],1);raise AssertionError('bad input accepted')
 except (TypeError,KeyError):pass
 try:(d/'control_summary.json'/'child').write_text(raw);raise AssertionError('bad path accepted')
 except (NotADirectoryError,FileNotFoundError):pass
 write('SUMMARY_CONTROLS.json',{'positive_and_negative_span_counts':[len(x) for x in h],'positive_R':rows[0]['R'],'negative_R':rows[2]['R'],'full_summary_json_markdown_bootstrap':True,'missing_and_write_failure_rejected':True,'summary_seconds':time.monotonic()-t,'ordering':'Initial pilot was a premature timing precheck, before this full writer rehearsal. No inference or runtime decision was made from it; final pilot is rerun after the completed control.'});clock('full_summary_controls_checkpoint')
def runmain(a):
 clock('main_before'); t0=time.monotonic();q=sorted(a,key=lambda x:(x['trial'],x['id']));H=canonical([x['S'] for x in q]);rows=[];g=G/'main';g.mkdir(exist_ok=True)
 with (g/'graphs.jsonl').open('w') as f:
  for x,h in zip(q,H):
   assert normalize(h)==normalize(x['H']);e,c,z=graph(h);r={**{k:x[k] for k in ('id','trial','language','book')},**z};rows.append(r)
   f.write(json.dumps({'trial':x['trial'],'id':x['id'],'spans':h,'edge_origins':[[a,b,o] for (a,b),o in sorted(e.items())],'classes':c},separators=(',',':'))+'\n')
 (g/'rows.json').write_text(json.dumps(rows,sort_keys=True,separators=(',',':'))+'\n');s=summary(rows);write('SUMMARY.json',s);(D/'TABLES.md').write_text(markdown(s));clock('main_checkpoint')
 clock('rebuild_before'); records=load(g/'graphs.jsonl'); rebuilt=[]
 for x,z in zip(q,records):
  assert (x['trial'],x['id'])==(z['trial'],z['id']);e=edges(z['spans']);c=reduce_bfs(e,N);assert json.loads(json.dumps(c))==z['classes'];m=metrics(e,c);rebuilt.append({**{k:x[k] for k in ('id','trial','language','book')},**m})
 assert rebuilt==rows and summary(rebuilt)==s and markdown(summary(rebuilt))==(D/'TABLES.md').read_text();write('VALIDATION.json',{'carriers':len(q),'bfs_exact_partitions_match':True,'raw_canonical_spans_used':True,'complete_serialized_rows_and_fixed_seed_bootstrap_and_markdown_match':True,'seconds_total':time.monotonic()-t0});clock('rebuild_checkpoint')
 point={'R':363,'J':111,'M':252};placement={}
 for fam in ('K0','LF4_TC6'):
  r=[x for x in rows if x['id']==fam];p={}
  for k,v in point.items():p[k]={'below':sum(x[k]<v for x in r),'equal':sum(x[k]==v for x in r),'above':sum(x[k]>v for x in r),'denominator':len(r)}
  p['joint_componentwise_at_or_above']={'count':sum(all(x[k]>=v for k,v in point.items()) for x in r),'denominator':len(r)};placement[fam]=p
 write('PUBLISHED_POINT.json',{'point':point,'comparison':placement,'interpretation':'descriptive empirical counts, no Eye-origin p-value; componentwise joint count is one explicitly stated vector ordering'});clock('published_placement_checkpoint')
def supplemental():
 clock('supplemental_before');nodes=[(0,i) for i in range(5)];base={(nodes[0],nodes[1]),(nodes[1],nodes[2])};labels=[7,8,9,7,10];opening={(nodes[2],nodes[4])}
 def faulty_label(e):
  return reduce_union(set(e)|{(nodes[i],nodes[j]) for i in range(5) for j in range(i+1,5) if labels[i]==labels[j]},nodes)
 def faulty_open(e):return reduce_union(set(e)|opening,nodes)
 def faulty_rank(e):return len(set(e))
 def faulty_bridge(e):return reduce_union(set(e)-{(nodes[1],nodes[2])},nodes)
 truth=reduce_bfs(base,nodes);tri=base|{(nodes[0],nodes[2])}
 assert faulty_label(base)!=truth and faulty_open(base)!=truth and faulty_rank(tri)!=metrics(tri,reduce_bfs(tri,nodes))['M'] and faulty_bridge(base)!=truth
 rng=random.Random(6312027); s=[[rng.randrange(83) for _ in range(n)] for n in L];core=[rng.randrange(10) for _ in range(30)];s[0][31:61]=core;s[1][42:72]=[(v+17)%83 for v in core];order=[1,0,2,3,4,5,6,7,8];t=[s[i] for i in order]
 a,b=canonical([s,t]);assert normalize(a)==normalize(slow(s)) and normalize(b)==normalize(slow(t));assert any(x['i']==0 and x['j']==1 and x['offset']>0 for x in a) and any(x['i']==0 and x['j']==1 and x['offset']<0 for x in b)
 write('SUPPLEMENTAL_CONTROLS.json',{'actual_four_faulty_reducers_rejected':True,'body_order_change_and_both_offset_signs_slow_vs_fast':True,'ordering':'Run after main; earlier checks injected equivalent edge faults but did not execute all four real faulty reducer functions or the body reorder.'});clock('supplemental_checkpoint')
def receipts():
 clock('receipts_before');rows=json.loads((G/'main/rows.json').read_text());by={(r['trial'],r['id']):r for r in rows}; pairs=[]
 for t in sorted({r['trial'] for r in rows}):
  a,b=by[t,'LF4_TC6'],by[t,'K0'];pairs.append({'trial':t,'language':a['language'],'book':a['book'],**{k:a[k]-b[k] for k in ('R','J','M','singletons','classes','direct','closure')}})
 (G/'main/paired_differences.json').write_text(json.dumps(pairs,sort_keys=True,separators=(',',':'))+'\n')
 inp=json.loads((ROOT/'results/lf4_k0_corner_rate_precision_20261030/INPUTS.json').read_text()); pins=[]
 for x in inp['files']:
  p=ROOT/x['path'];ok=p.is_file() and p.stat().st_size==x['bytes'] and sha(p)==x['sha256'];pins.append({'path':x['path'],'status':'MATCH' if ok else 'MISSING_OR_MISMATCH'})
 write('INPUT_PIN_CHECK.json',{'files':pins,'matching':sum(x['status']=='MATCH' for x in pins),'total':len(pins),'note':'Checking dependencies after seed replay; this supplements rather than changes the prior cohort manifest authentication.'})
 dep=['scripts/marathon8b_detector_20261029.cjs','scripts/related_text_models_20261025.cjs','scripts/anomaly_scan_20261025.cjs','results/lf4_k0_corner_rate_precision_20261030/worker582.cjs','results/lf4_k0_corner_rate_precision_20261030/machines582.cjs']
 write('DEPENDENCY_PINS.json',[{'path':p,'sha256':sha(ROOT/p),'bytes':(ROOT/p).stat().st_size} for p in dep]);
 manifest=[]
 for p in sorted(G.rglob('*')):
  if p.is_file():manifest.append({'path':str(p.relative_to(ROOT)),'bytes':p.stat().st_size,'sha256':sha(p)})
 write('GENERATED_MANIFEST.json',{'files':manifest,'bytes':sum(x['bytes'] for x in manifest)});clock('receipts_checkpoint')
