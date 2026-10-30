import os
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','UV_THREADPOOL_SIZE'): os.environ[k]='1'
import json, pathlib, hashlib, time, datetime, subprocess, collections, itertools, random, math
P=pathlib.Path(__file__).resolve().parent; ROOT=P.parents[1]; G=P/'generated'; OLD=ROOT/'results/dice24_repeat_map_size_census_20261030'; SRC=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle-lane10/results/dice24_five_six_floor_fresh_20261030'); REF=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle-lane12/results/dice24_repeat_map_size_census_20261030')
START=int(os.environ.get('REDTEAM_START','1793356093')); LIMIT=10800
os.environ.update(TMPDIR=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'),NOITA_DATA_ROOT=str(ROOT),EDIT_NAMESPACE='523000000',PYTHONDONTWRITEBYTECODE='1')
L=[98,102,117,101,136,123,118,119,113]; N=sum(L); ARMS=['DICE24','K0','DICE24_NULL','K0_NULL']; KEYS=['R','J','M','singletons','classes','direct','closure']; BASE=[sum(L[:i]) for i in range(9)]
def check(s):
 t=time.time(); d={'stage':s,'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'elapsed':t-START}; print(d,flush=True)
 with (P/'CLOCK.jsonl').open('a') as f:f.write(json.dumps(d)+'\n')
 if t-START>=LIMIT:raise TimeoutError(s)
def save(path,obj):path.write_text(json.dumps(obj,sort_keys=True,indent=2,allow_nan=False)+'\n')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def lines(p):return [json.loads(x) for x in p.read_text().splitlines() if x]
def detect(seqs):return json.loads(subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(OLD/'detect.cjs')],input=json.dumps(seqs),text=True,capture_output=True,check=True).stdout)
def slow(S):
 cuts=[]
 for i,x in enumerate(S):
  cut=0
  for y in S[:i]:
   n=0
   while n<min(len(x),len(y)) and x[n]==y[n]:n+=1
   cut=max(cut,n)
  cuts.append(cut)
 hits=[]
 for i,j in itertools.combinations(range(len(S)),2):
  x,y=S[i],S[j]
  for off in range(1-len(x),len(y)):
   lo=max(cuts[i],cuts[j]-off,0,-off); hi=min(len(x),len(y)-off); last=-1
   for s in range(lo,hi-23):
    f={}; inv={}; e=s; same=0
    while e<hi:
     a,b=x[e],y[e+off]
     if (a in f and f[a]!=b) or (b in inv and inv[b]!=a):break
     f[a]=b; inv[b]=a; same+=a==b; e+=1
    length=e-s
    if e>last and length>=24 and same*4<=length and length-len(f)>=3:
     hits.append(dict(i=i,j=j,start=s,end=e,other_start=s+off,other_end=e+off,offset=off,length=length,strength=length-len(f),distinct=len(f),literal_equalities=same,arrows=sorted(map(list,f.items()))))
    last=max(last,e)
 return hits
def norm(h):return sorted(h,key=lambda x:(x['i'],x['j'],x['offset'],x['start']))
def extract(H):
 origins=collections.defaultdict(list)
 for z,h in enumerate(H):
  i,j,a,b,n=(h[k] for k in ('i','j','start','other_start','length'))
  if not (0<=i<j<9 and n>0 and 0<=a<a+n<=L[i] and 0<=b<b+n<=L[j] and h['end']==a+n and h['other_end']==b+n and h['offset']==b-a):raise ValueError('malformed span')
  for d in range(n):origins[(BASE[i]+a+d,BASE[j]+b+d)].append(z)
 return origins
def partition_edges(edges,n=N):
 p=list(range(n))
 def root(x):
  while x!=p[x]:p[x]=p[p[x]]; x=p[x]
  return x
 for a,b in edges:
  u,v=root(a),root(b)
  if u!=v:p[v]=u
 groups=collections.defaultdict(list)
 for x in range(n):groups[root(x)].append(x)
 return sorted(groups.values())
def partition_spans(H):
 adj=[set() for _ in range(N)]
 for h in H:
  for d in range(h['length']):
   a=BASE[h['i']]+h['start']+d; b=BASE[h['j']]+h['other_start']+d
   adj[a].add(b);adj[b].add(a)
 remaining=set(range(N)); out=[]
 while remaining:
  start=min(remaining); remaining.remove(start); queue=[start]; comp=[]
  while queue:
   v=queue.pop(); comp.append(v)
   for u in adj[v]:
    if u in remaining:remaining.remove(u);queue.append(u)
  out.append(sorted(comp))
 return sorted(out)
def measurements(H):
 e=extract(H); c=partition_edges(e); assert c==partition_spans(H)
 h=collections.Counter(map(len,c)); r=sum(k*v for k,v in h.items() if k>1); j=sum(v for k,v in h.items() if k>1)
 return e,c,dict(R=r,J=j,M=r-j,singletons=h[1],classes=len(c),direct=len(e),closure=sum(len(x)*(len(x)-1)//2 for x in c),histogram={str(k):v for k,v in sorted(h.items())})
def coord(c):return [[next([i,x-BASE[i]] for i in range(8,-1,-1) if x>=BASE[i]) for x in part] for part in c]
def quant(a,p):return sorted(a)[max(0,math.ceil(len(a)*p)-1)] if a else None
def summarize(rows,B=2000):
 lookup={(x['trial'],x['id']):x for x in rows}; assert len(lookup)==len(rows)
 result={'groups':{},'paired':{}}; trials=sorted({x['trial'] for x in rows})
 for lang in ('all','en','fi'):
  for arm in ARMS:
   group=[x for x in rows if x['id']==arm and (lang=='all' or x['language']==lang)]; ok=[x for x in group if x['status']=='OK']; z={'n':len(group),'valid':len(ok),'FAIL':sum(x['status']=='FAIL' for x in group),'missing':sum(x['status']=='MISSING' for x in group),'undefined':sum(x['status']=='UNDEFINED' for x in group)}
   for k in KEYS:
    vals=[x[k] for x in ok]; z[k]={'min':min(vals) if vals else None,'q05':quant(vals,.05),'median':quant(vals,.5),'q95':quant(vals,.95),'max':max(vals) if vals else None,'histogram':dict(sorted(collections.Counter(map(str,vals)).items(),key=lambda q:int(q[0])))}
   hist=collections.Counter()
   for x in ok:hist.update(x['histogram'])
   z['component_size_histogram']=dict(sorted(hist.items(),key=lambda q:int(q[0])));result['groups'][lang+'/'+arm]=z
  for a,b in [('DICE24','DICE24_NULL'),('K0','K0_NULL'),('DICE24','K0')]:
   strata=collections.defaultdict(list)
   for t in trials:
    x=lookup.get((t,a));y=lookup.get((t,b))
    if x and y and x['status']==y['status']=='OK' and (lang=='all' or x['language']==lang):strata[(x['language'],str(x['book']['id']))].append((x,y))
   pairs=[p for group in strata.values() for p in group]; rng=random.Random(6582026); samples={k:[] for k in KEYS}
   for _ in range(B):
    draw=[rng.choice(g) for g in strata.values() for q in g]
    for k in KEYS:
     if draw:samples[k].append(sum(x[k]-y[k] for x,y in draw)/len(draw))
   result['paired'][lang+'/'+a+'-'+b]={k:{'n':len(pairs),'mean':sum(x[k]-y[k] for x,y in pairs)/len(pairs) if pairs else None,'bootstrap95':[quant(samples[k],.025),quant(samples[k],.975)]} for k in KEYS}
 return result
def writer(rows,base,B=2000,control=True,budget=True):
 if not control:raise ValueError('FAILED_CONTROL')
 if not budget:raise TimeoutError('budget stop')
 s=summarize(rows,B);save(base.with_suffix('.json'),s)
 text=['| Group | Metric | valid | 5% | median | 95% |','|---|---|---:|---:|---:|---:|']
 for name,z in s['groups'].items():
  for k in KEYS:text.append(f"| {name} | {k} | {z['valid']} | {z[k]['q05']} | {z[k]['median']} | {z[k]['q95']} |")
 text+=['','| Pair | Metric | n | mean | 95% bootstrap |','|---|---|---:|---:|---|']
 for name,z in s['paired'].items():
  for k in ('R','J','M'):text.append(f"| {name} | {k} | {z[k]['n']} | {z[k]['mean']} | {z[k]['bootstrap95']} |")
 base.with_suffix('.md').write_text('\n'.join(text)+'\n');return s
def row(q,h):return {k:q[k] for k in ('trial','id','language','book')}|{'status':'OK'}|measurements(h)[2]
def physical(q):
 key=q['key']; is_k0=q['id']=='K0'
 for plaintext,ciphertext in zip(q['pt'],q['S']):
  if is_k0:
   state=list(key['deck']); read=key['read']; spare=next(x for x in range(83) if x not in read)
  else:
   state=[]
   for voice,index in zip(key['voices'],key['initial']):
    for position in voice['mul'][index]:state.append(key['D'][voice['offset']+position])
   read=key['read_global']
  reconstructed=[]; previous=None
  for letter,symbol in zip(plaintext,ciphertext):
   shown=state.copy()
   if is_k0 and previous is not None:
    position=shown.index(previous)
    if position in read:shown[position],shown[spare]=shown[spare],shown[position]
   lookup=[shown[position] for position in read]
   assert len(lookup)==len(set(lookup)) and lookup[letter]==symbol
   reconstructed.append(lookup.index(symbol))
   action=key['actions'][letter];state=[state[position] for position in action];previous=symbol
  assert reconstructed==plaintext and len(plaintext)==len(ciphertext)
def nullcheck(q,parent):
 receipt=q['null_receipt']; permutation=receipt['P']
 assert sorted(permutation)==list(range(83)) and receipt['proposals']==2048 and len(receipt['attempts'])==9 and all(1<=n<=100000 for n in receipt['attempts'])
 for i,(original,control) in enumerate(zip(parent['S'],q['S'])):
  assert sorted(original)==sorted(control)
  assert not any(control[k]==control[k-1] for k in range(1,len(control)))
  for j,other in enumerate(parent['S']):
   if i==j:continue
   n=0
   while n<min(len(original),len(other)) and original[n]==other[n]:n+=1
   assert original[:n+1]==control[:n+1]
 for span in parent['H']:
  for side,start in (('i','start'),('j','other_start')):
   i=span[side];offset=span[start]
   for n in range(span['length']):assert q['S'][i][offset+n]==permutation[parent['S'][i][offset+n]]
def regen(jobs,ids,by,label,withslow):
 check(label+'_before'); t=time.monotonic();d=G/label;d.mkdir();save(d/'jobs.json',[x for x in jobs if x['trial'] in ids])
 with (d/'worker.log').open('w') as f:subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(P/'worker523.cjs'),str(d/'jobs.json'),str(d/'packets.jsonl'),str(START+LIMIT-1200)],cwd=ROOT,stderr=f,check=True,timeout=1800)
 packets=lines(d/'packets.jsonl');assert len(packets)==len(ids)*4
 for q in packets:
  assert q==by[q['trial'],q['id']]
  if q['control']:nullcheck(q,by[q['trial'],q['parent_id']])
  else:physical(q)
  if withslow:assert norm(slow(q['S']))==norm(q['H']);measurements(q['H'])
 check(label+'_after');return {'ids':ids,'carriers':len(packets),'seconds':time.monotonic()-t,'packet_equality':True,'physical_null_checks':True,'slow_discovery':withslow}
def controls():
 check('controls_before'); pairs=list(itertools.combinations(range(5),2))
 for mask in range(1024):
  edges=[e for n,e in enumerate(pairs) if mask>>n&1]; reach=[[i==j or (min(i,j),max(i,j)) in edges for j in range(5)] for i in range(5)]
  for k in range(5):
   for i in range(5):
    for j in range(5):reach[i][j]|=reach[i][k] and reach[k][j]
  expected=sorted({tuple(j for j in range(5) if reach[i][j]) for i in range(5)}); assert partition_edges(edges,5)==[list(x) for x in expected]
 expected_cases=[([],[[0],[1],[2],[3],[4]]), ([(0,1),(1,2)],[[0,1,2],[3],[4]]), ([(0,1),(1,2),(0,2)],[[0,1,2],[3],[4]]), ([(0,1),(2,3),(1,2)],[[0,1,2,3],[4]])]
 for ed,exp in expected_cases:assert partition_edges(ed,5)==exp
 def span(i,j,a,b,n):return dict(i=i,j=j,start=a,end=a+n,other_start=b,other_end=b+n,offset=b-a,length=n)
 spans=[span(0,1,10,15,25),span(0,1,10,15,25),span(1,2,15,8,25)];e,c,z=measurements(spans);assert len(e)==50 and len(e[(10,BASE[1]+15)])==2 and (z['R'],z['J'],z['M'])==(75,25,50)
 mutants={'label':partition_edges(list(e)+[(10,11)]),'opening':partition_edges(list(e)+[(0,BASE[1])]),'omit':partition_edges(list(e)[:-1]),'roles':partition_edges([(a%98,b%98) for a,b in e])}
 assert all(v!=c for v in mutants.values()) and sum(map(len,e.values()))!=len(e)
 try:measurements([span(0,1,97,0,3)]);raise AssertionError('malformed accepted')
 except ValueError:pass
 rng=random.Random(6312026); packets=[[[rng.randrange(83) for _ in range(n)] for n in L] for q in range(2)]; core=[rng.randrange(12) for _ in range(35)]; packets[0][0][30:65]=core;packets[0][1][40:75]=[(v+29)%83 for v in core]
 h=[slow(p) for p in packets]; assert all(norm(a)==norm(b) for a,b in zip(h,detect(packets))) and [len(x) for x in h]==[1,0];v=[measurements(x)[2] for x in h];assert [(x['R'],x['J'],x['M']) for x in v]==[(70,35,35),(0,0,0)]
 swap=[packets[0][i] for i in [1,0,2,3,4,5,6,7,8]]; assert norm(slow(swap))==norm(detect([swap])[0]) and h[0][0]['offset']==10 and slow(swap)[0]['offset']==-10
 rows=[dict(trial=t,id=a,language='en' if t<64 else 'fi',book={'id':t%4},status='OK')|v[0 if a in ('DICE24','DICE24_NULL') else 1] for t in range(128) for a in ARMS]
 s=writer(rows,G/'fixture');assert all(s['groups']['all/DICE24'][k]['histogram']=={str(val):128} and s['groups']['all/K0'][k]['histogram']=={'0':128} and s['paired']['all/DICE24-K0'][k]['mean']==val and s['paired']['all/DICE24-K0'][k]['bootstrap95']==[val,val] for k,val in zip(('R','J','M'),(70,35,35)))
 assert sum(all(x[k]>=z for k,z in zip(('R','J','M'),(70,35,35))) for x in rows if x['id']=='DICE24')==128
 writer([],G/'empty',10);f=[dict(rows[0],status='FAIL'),dict(rows[1],status='MISSING'),dict(rows[2],status='UNDEFINED'),rows[3]];s=writer(f,G/'failure',10);assert sum(s['groups']['all/'+a]['FAIL'] for a in ARMS)==1 and sum(s['groups']['all/'+a]['missing'] for a in ARMS)==1
 for kw in ({'control':False},{'budget':False}):
  try:writer(rows,G/'reject',10,**kw);raise AssertionError('writer accepted failure')
  except (ValueError,TimeoutError):pass
 save(P/'CONTROLS.json',{'status':'PASS','five_node_graphs_exhaustive':1024,'literal_partitions':expected_cases,'fixture_spans':h,'fixture_metrics':v,'duplicate_overlap_signed_role':True,'actual_mutants_rejected':['label','opening','omitted_position','collapsed_role','duplicate_edge_count'],'planned_128_fixture':'DICE24 and own null positive 70/35/35; K0 and own null zero; all 128 positive exceed, contrast means and intervals 70/35/35','writer_empty_zero_missing_FAIL_undefined_malformed_control_budget':True});check('controls_after')
def main():
 check('authentication_before'); pins=json.loads((OLD/'PIPELINE_INPUT_CLOSURE.json').read_text())['files'];assert all((ROOT/x['path']).is_file() and (ROOT/x['path']).stat().st_size==x['bytes'] and sha(ROOT/x['path'])==x['sha256'] for x in pins)
 manifest=json.loads((ROOT/'results/dice24_five_six_floor_fresh_20261030/GENERATED_MANIFEST.json').read_text()); info=[]
 for name in ('main.jobs.json','main.jsonl'):
  p=SRC/'generated'/name; pin=next(x for x in manifest['files'] if x['path']=='generated/'+name);assert p.stat().st_size==pin['bytes'] and sha(p)==pin['sha256'];info.append(pin)
 assert sha(SRC/'generated/main.jsonl')=='b1f730bbfb06e4c9303746b42143848e04f0cf483f25e803d4572f3b27f95cea'
 jobs=json.loads((SRC/'generated/main.jobs.json').read_text());packets=lines(SRC/'generated/main.jsonl');by={(q['trial'],q['id']):q for q in packets};ts=sorted({q['trial'] for q in packets});assert len(jobs)==256 and len(packets)==len(by)==512 and len(ts)==128 and set(by)=={(t,a) for t in ts for a in ARMS}
 blocks=[]
 for t in ts:
  q=[by[t,a] for a in ARMS];assert all(x['stage']=='main' and not x.get('FAIL') for x in q);assert all(x['book']==q[0]['book'] and x['language']==q[0]['language'] and x['source_hash']==q[0]['source_hash'] for x in q);assert q[0]['pt']==q[1]['pt'] and all([len(s) for s in x['S']]==L for x in q);blocks.append({k:q[0][k] for k in ('trial','book','language','source_hash')})
 assert collections.Counter(x['language'] for x in blocks)=={'en':64,'fi':64}
 for name in ('graphs.jsonl','rows.json'):
  rel='results/dice24_repeat_map_size_census_20261030/generated/main/'+name; x=next(x for x in json.loads((REF/'GENERATED_MANIFEST.json').read_text())['files'] if x['path']==rel);p=REF/'generated/main'/name;assert p.stat().st_size==x['bytes'] and sha(p)==x['sha256']
 save(P/'AUTHENTICATION.json',{'input_pins':info,'closure_matches':len(pins),'blocks':blocks,'carriers':len(packets),'missing':0,'FAIL':0,'reference_generated_manifest_pins_match':True});check('authentication_after');controls()
 check('pilot_before');ids=[]
 for lang in ('en','fi'):ids.extend([t for t in ts if by[t,'K0']['language']==lang][:2])
 selected=[by[t,a] for t in ids for a in ARMS];start=time.monotonic();hs=detect([q['S'] for q in selected]);rs=[]
 for q,h in zip(selected,hs):
  assert norm(h)==norm(q['H'])==norm(slow(q['S']));physical(q) if not q['control'] else nullcheck(q,by[q['trial'],q['parent_id']]);rs.append(row(q,h))
 writer(rs,G/'pilot'); pilot=time.monotonic()-start; rr=regen(jobs,ids[:1],by,'pilot_regen',True); forecast=2*(pilot*32+rr['seconds']*8)+1200;remaining=START+LIMIT-time.time();save(P/'PILOT.json',{'ids':ids,'carriers':16,'measurement_writer_slow_physical_null_seconds':pilot,'regeneration':rr,'twice_projection_plus_1200_reserve':forecast,'remaining':remaining,'status':'PASS' if forecast<remaining else 'STOP'});check('pilot_after');assert forecast<remaining
 check('census_before'); ordered=sorted(packets,key=lambda x:(x['trial'],x['id'])); hs=detect([q['S'] for q in ordered]);rows=[];graphpath=G/'graphs.jsonl'
 with graphpath.open('w') as f:
  for q,h in zip(ordered,hs):
   assert norm(h)==norm(q['H']);e,c,z=measurements(h);rows.append({k:q[k] for k in ('trial','id','language','book')}|{'status':'OK'}|z)
   origins=[[[next([i,a-BASE[i]] for i in range(8,-1,-1) if a>=BASE[i]),next([i,b-BASE[i]] for i in range(8,-1,-1) if b>=BASE[i])],v] for (a,b),v in sorted(e.items())]
   f.write(json.dumps({'trial':q['trial'],'id':q['id'],'spans':h,'origins':origins,'partition':coord(c)},separators=(',',':'))+'\n')
 save(G/'rows.json',rows);summary=writer(rows,P/'SUMMARY');check('census_after')
 point=dict(R=363,J=111,M=252);placement={}
 for lang in ('all','en','fi'):
  for a in ARMS:
   group=[x for x in rows if x['id']==a and (lang=='all' or x['language']==lang)];valid=[x for x in group if x['status']=='OK'];d={}
   for k,v in point.items():
    d[k]={'below':sum(x[k]<v for x in valid),'equal':sum(x[k]==v for x in valid),'above':sum(x[k]>v for x in valid),'denominator':len(valid),'bounds_at_least':[sum(x[k]>=v for x in valid),sum(x[k]>=v for x in valid)+len(group)-len(valid)]}
   n=sum(all(x[k]>=v for k,v in point.items()) for x in valid);d['joint']={'count':n,'denominator':len(valid),'bounds':[n,n+len(group)-len(valid)]};placement[lang+'/'+a]=d
 save(P/'PUBLISHED_POINT.json',{'point':point,'placement':placement});check('comparison_before')
 refrows=json.loads((REF/'generated/main/rows.json').read_text()); rg=lines(REF/'generated/main/graphs.jsonl'); own=lines(graphpath); refby={(x['trial'],x['id']):x for x in rg}; mismatches=[]
 for x in own:
  y=refby.get((x['trial'],x['id']));
  if y is None or x['partition']!=y['partition'] or norm(x['spans'])!=norm(y['spans']):mismatches.append([x['trial'],x['id']])
 assert rows==refrows and not mismatches
 prior=json.loads((REF/'SUMMARY.json').read_text());assert summary['groups']==prior['groups']
 for key in summary['paired']:
  for k in KEYS:
   assert summary['paired'][key][k]['n']==prior['paired'][key][k]['n'] and summary['paired'][key][k]['mean']==prior['paired'][key][k]['mean']
 check('comparison_after')
 ids=[]
 for lang in ('en','fi'):
  candidates=[t for t in ts if by[t,'K0']['language']==lang]; seen=set()
  for t in candidates:
   book=str(by[t,'K0']['book']['id'])
   if book not in seen:ids.append(t);seen.add(book)
   if len(seen)==4:break
  for t in candidates:
   if sum(by[x,'K0']['language']==lang for x in ids)>=4:break
   if t not in ids:ids.append(t)
 assert len(ids)==8 and len(set(ids))==8
 validation=regen(jobs,ids,by,'validation_regen',True)
 check('consumer_before');d=G/'consumer';d.mkdir();rebuilt=[]
 for graph in own:
  q=by[graph['trial'],graph['id']]; h=graph['spans']; p=partition_spans(h); assert coord(p)==graph['partition']; e=extract(h); hist=collections.Counter(map(len,p)); r=sum(k*v for k,v in hist.items() if k>1);j=sum(v for k,v in hist.items() if k>1)
  rebuilt.append({k:q[k] for k in ('trial','id','language','book')}|{'status':'OK','R':r,'J':j,'M':r-j,'singletons':hist[1],'classes':len(p),'direct':len(e),'closure':sum(len(c)*(len(c)-1)//2 for c in p),'histogram':{str(k):v for k,v in sorted(hist.items())}})
 assert rebuilt==rows and writer(rebuilt,d/'SUMMARY')==summary and (d/'SUMMARY.md').read_bytes()==(P/'SUMMARY.md').read_bytes();save(P/'VALIDATION.json',{'verdict':'REPEAT_MAP_REPLICATES','all_512_rows_partitions_spans_match':True,'deterministic_tables_match':True,'bootstrap_method_same_seed_distinct':True,'regeneration':validation,'consumer_reconstruction':True,'mismatches':mismatches});check('consumer_after')
 files=[]
 for p in sorted(G.rglob('*')):
  if p.is_file():files.append({'path':str(p.relative_to(ROOT)),'bytes':p.stat().st_size,'sha256':sha(p)})
 save(P/'GENERATED_MANIFEST.json',{'files':files,'bytes':sum(x['bytes'] for x in files)});check('finished')
if __name__=='__main__':main()
