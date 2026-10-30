import os
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','UV_THREADPOOL_SIZE'):os.environ[k]='1'
import json,hashlib,time,datetime,pathlib,random,collections,itertools,math,subprocess,sys
P=pathlib.Path(__file__).resolve().parent; ROOT=P.parents[1];G=P/'generated';SRC=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle-lane10/results/dice24_five_six_floor_fresh_20261030'); START=int(os.environ.get('CENSUS643_START','1793354695')); LIMIT=7200
os.environ.update(TMPDIR=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'),NOITA_DATA_ROOT=str(ROOT),EDIT_NAMESPACE='523000000',PYTHONDONTWRITEBYTECODE='1')
L=[98,102,117,101,136,123,118,119,113];N=[(i,j) for i,n in enumerate(L) for j in range(n)]; ARMS=('DICE24','K0','DICE24_NULL','K0_NULL'); MET=('R','J','M','singletons','classes','direct','closure')
def clock(stage):
 t=time.time(); rec={'stage':stage,'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'elapsed_seconds':t-START};print(rec,flush=True)
 with (P/'CLOCK.jsonl').open('a') as f:f.write(json.dumps(rec)+'\n')
 if t-START>=LIMIT:raise TimeoutError(stage)
def save(p,x):p.write_text(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def loadlines(p):return [json.loads(s) for s in p.read_text().splitlines() if s]
def canonical(S):return json.loads(subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(P/'detect.cjs')],input=json.dumps(S),capture_output=True,text=True,check=True,env=os.environ).stdout)
def slow(S):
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
    lo=max(cuts[i],cuts[j]-off,0,-off);hi=min(len(x),len(y)-off);prior=-1
    for s in range(lo,hi-23):
     f={};b={};eq=0;e=s
     while e<hi:
      a,c=x[e],y[e+off]
      if (a in f and f[a]!=c) or (c in b and b[c]!=a):break
      f[a]=c;b[c]=a;eq+=a==c;e+=1
     n=e-s
     if e>prior and n>=24 and 4*eq<=n and n-len(f)>=3:out.append(dict(i=i,j=j,start=s,end=e,other_start=s+off,other_end=e+off,offset=off,length=n,strength=n-len(f),distinct=len(f),literal_equalities=eq,arrows=sorted([list(q) for q in f.items()])))
     prior=max(prior,e)
 return out
def norm(h):return sorted(h,key=lambda x:(x['i'],x['j'],x['offset'],x['start']))
def edges(H):
 e=collections.defaultdict(list)
 for z,h in enumerate(H):
  i,j=h['i'],h['j'];a,b=h['start'],h['other_start'];n=h['length']
  assert i<j and a+n==h['end'] and b+n==h['other_end'] and b-a==h['offset'] and 0<=a<a+n<=L[i] and 0<=b<b+n<=L[j]
  for k in range(n):e[((i,a+k),(j,b+k))].append(z)
 return dict(e)
def union(E,nodes=N):
 parent={v:v for v in nodes}
 def find(v):
  while parent[v]!=v:parent[v]=parent[parent[v]];v=parent[v]
  return v
 for a,b in E:
  x,y=find(a),find(b)
  if x!=y:parent[y]=x
 groups=collections.defaultdict(list)
 for v in nodes:groups[find(v)].append(v)
 return sorted(sorted(x) for x in groups.values())
def bfs_spans(H,nodes=N):
 adj={v:set() for v in nodes}
 for h in H:
  for k in range(h['length']):
   a=(h['i'],h['start']+k);b=(h['j'],h['other_start']+k);adj[a].add(b);adj[b].add(a)
 seen=set();out=[]
 for v in nodes:
  if v in seen:continue
  seen.add(v);todo=[v];c=[]
  while todo:
   x=todo.pop();c.append(x)
   for y in adj[x]:
    if y not in seen:seen.add(y);todo.append(y)
  out.append(sorted(c))
 return sorted(out)
def bfs_edges(E,nodes):
 adj={v:set() for v in nodes}
 for a,b in E:adj[a].add(b);adj[b].add(a)
 seen=set();out=[]
 for v in nodes:
  if v in seen:continue
  seen.add(v);todo=[v];c=[]
  while todo:
   x=todo.pop();c.append(x)
   for y in adj[x]:
    if y not in seen:seen.add(y);todo.append(y)
  out.append(sorted(c))
 return sorted(out)
def metric(E,C):
 h=collections.Counter(map(len,C));r=sum(k*v for k,v in h.items() if k>1);j=sum(v for k,v in h.items() if k>1)
 return dict(R=r,J=j,M=r-j,singletons=h[1],classes=len(C),direct=len(E),closure=sum(len(c)*(len(c)-1)//2 for c in C),histogram={str(k):v for k,v in sorted(h.items())})
def graph(H):
 e=edges(H);c=union(e);assert c==bfs_spans(H);return e,c,metric(e,c)
def physical(q):
 k=q['key']
 for pt,ct in zip(q['pt'],q['S']):
  if q['id']=='K0':deck=k['deck'][:]; spare=min(set(range(83))-set(k['read']))
  else:deck=[k['D'][g['offset']+i] for g,start in zip(k['voices'],k['initial']) for i in g['mul'][start]]
  last=None
  for a,c in zip(pt,ct):
   if q['id']=='K0':
    shown=deck[:]
    if last is not None and shown.index(last) in k['read']:
     j=shown.index(last);shown[j],shown[spare]=shown[spare],shown[j]
    bank=[shown[i] for i in k['read']]
   else:bank=[deck[i] for i in k['read_global']]
   assert len(set(bank))==len(bank) and bank[a]==c and bank.index(c)==a
   deck=[deck[i] for i in k['actions'][a]];last=c
  assert len(pt)==len(ct)
def nullcheck(q,p):
 r=q['null_receipt'];P0=r['P'];assert sorted(P0)==list(range(83)) and r['proposals']==2048 and len(r['attempts'])==9 and all(1<=n<=100000 for n in r['attempts'])
 for i,(a,b) in enumerate(zip(p['S'],q['S'])):
  assert collections.Counter(a)==collections.Counter(b) and all(x!=y for x,y in zip(b,b[1:]))
  opening=max(next((k for k,(x,y) in enumerate(zip(a,s)) if x!=y),min(len(a),len(s))) for j,s in enumerate(p['S']) if i!=j);assert a[:opening+1]==b[:opening+1]
 for h in p['H']:
  for i,x in ((h['i'],h['start']),(h['j'],h['other_start'])):assert q['S'][i][x:x+h['length']]==[P0[v] for v in p['S'][i][x:x+h['length']]]
def quant(a,p):
 a=sorted(a);return a[max(0,math.ceil(p*len(a))-1)] if a else None
def report(rows,B=2000):
 by={(r['trial'],r['id']):r for r in rows};assert len(by)==len(rows)
 out={'groups':{},'paired':{}}; ts=sorted(set(r['trial'] for r in rows));langs=('all','en','fi')
 for lang in langs:
  for arm in ARMS:
   a=[r for r in rows if r['id']==arm and (lang=='all' or r['language']==lang)];valid=[r for r in a if r['status']=='OK'];z={'n':len(a),'valid':len(valid),'FAIL':sum(r['status']=='FAIL' for r in a),'missing':sum(r['status']=='MISSING' for r in a),'undefined':sum(r['status']=='UNDEFINED' for r in a)}
   for k in MET:
    x=[r[k] for r in valid];z[k]={'min':min(x) if x else None,'q05':quant(x,.05),'median':quant(x,.5),'q95':quant(x,.95),'max':max(x) if x else None,'histogram':dict(sorted(collections.Counter(map(str,x)).items(),key=lambda x:int(x[0])))}
   z['component_size_histogram']=dict(sorted(collections.Counter({str(k):sum(r['histogram'].get(str(k),0) for r in valid) for k in range(1,1028) if any(r['histogram'].get(str(k),0) for r in valid)}).items(),key=lambda x:int(x[0])));out['groups'][lang+'/'+arm]=z
 for lang in langs:
  for a,b in [('DICE24','DICE24_NULL'),('K0','K0_NULL'),('DICE24','K0')]:
   pairs=[(by[t,a],by[t,b]) for t in ts if (t,a) in by and (t,b) in by and (lang=='all' or by[t,a]['language']==lang) and by[t,a]['status']==by[t,b]['status']=='OK'];strata=collections.defaultdict(list)
   for x,y in pairs:strata[(x['language'],str(x['book']['id']))].append((x,y))
   rng=random.Random(6432026);samples={k:[] for k in MET}
   for _ in range(B):
    sample=[rng.choice(g) for g in strata.values() for i in g]
    for k in MET:
     if sample:samples[k].append(sum(x[k]-y[k] for x,y in sample)/len(sample))
   out['paired'][lang+'/'+a+'-'+b]={k:{'n':len(pairs),'mean':sum(x[k]-y[k] for x,y in pairs)/len(pairs) if pairs else None,'bootstrap95':[quant(samples[k],.025),quant(samples[k],.975)]} for k in MET}
 return out
def markdown(s):
 lines=['| Language | Arm | Metric | n | min | 5% | median | 95% | max | FAIL | missing | undefined |','|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|']
 for key,z in s['groups'].items():
  for k in MET:
   v=z[k];lines.append('| '+' | '.join(map(str,[*key.split('/'),k,z['valid'],v['min'],v['q05'],v['median'],v['q95'],v['max'],z['FAIL'],z['missing'],z['undefined']]))+' |')
 lines+=['','| Language and contrast | Metric | n | mean | 95% bootstrap |','|---|---|---:|---:|---|']
 for key,z in s['paired'].items():
  for k in ('R','J','M'):
   v=z[k];lines.append('| '+' | '.join(map(str,[key,k,v['n'],v['mean'],v['bootstrap95']]))+' |')
 return '\n'.join(lines)+'\n'
def writer(rows,base,B=2000,failed=False):
 if failed:raise ValueError('FAILED_CONTROL')
 s=report(rows,B);save(base.with_suffix('.json'),s);base.with_suffix('.md').write_text(markdown(s));return s
def rec(q,h):
 e,c,z=graph(h);return {k:q[k] for k in ('trial','id','language','book')}|{'status':'OK'}|z
def auth():
 clock('authentication_before');manifest=json.loads((SRC/'GENERATED_MANIFEST.json').read_text());filepins=[]
 for name in ('main.jobs.json','main.jsonl'):
  p=SRC/'generated'/name;e=next(x for x in manifest['files'] if x['path']=='generated/'+name);assert p.stat().st_size==e['bytes'] and sha(p)==e['sha256'];filepins.append({'path':str(p),'bytes':p.stat().st_size,'sha256':sha(p)})
 pins=[]
 for x in json.loads((SRC/'PIPELINE_INPUT_CLOSURE.json').read_text())['files']:
  p=ROOT/x['path'];ok=p.is_file() and p.stat().st_size==x['bytes'] and sha(p)==x['sha256'];pins.append({'path':x['path'],'match':ok})
 jobs=json.loads((SRC/'generated/main.jobs.json').read_text());q=loadlines(SRC/'generated/main.jsonl');by={(x['trial'],x['id']):x for x in q};assert len(jobs)==256 and len(q)==len(by)==512
 ts=sorted(set(x['trial'] for x in jobs));assert len(ts)==128 and set(by)=={(t,a) for t in ts for a in ARMS}
 blocks=[]
 for t in ts:
  a,b=(by[t,k] for k in ('DICE24','K0'));assert a['pt']==b['pt'] and a['book']==b['book'] and a['source_hash']==b['source_hash'] and a['language']==b['language'];blocks.append({'trial':t,'language':a['language'],'book':a['book'],'source_hash':a['source_hash'],'arms':{k:('FAIL' if by[t,k].get('FAIL') else 'OK') for k in ARMS}})
 assert collections.Counter(x['language'] for x in blocks)=={'en':64,'fi':64};assert all(x['stage']=='main' for x in q)
 save(P/'AUTHENTICATION.json',{'input_pins':filepins,'closure':pins,'closure_match':sum(x['match'] for x in pins),'closure_total':len(pins),'blocks':blocks,'missing':0,'fails':sum(x.get('FAIL',False) for x in q),'ledger_search':'No exact DICE24 repeat-map census found in IDEAS or research-map; step 631 is LF4/K0.'});clock('authentication_checkpoint');return q,jobs,by,ts,pins
def controls():
 clock('controls_before');nodes=list(range(5));pairs=list(itertools.combinations(nodes,2))
 for mask in range(1024):
  e=[p for i,p in enumerate(pairs) if mask>>i&1];assert union(e,nodes)==bfs_edges(e,nodes)
 for e,expect in [([(0,1),(1,2)],[[0,1,2],[3],[4]]), ([(0,1),(1,2),(0,2)],[[0,1,2],[3],[4]]), ([(0,1),(2,3),(1,2)],[[0,1,2,3],[4]]),([],[[0],[1],[2],[3],[4]])]:assert union(e,nodes)==expect
 def h(i,j,s,t,n):return dict(i=i,j=j,start=s,end=s+n,other_start=t,other_end=t+n,offset=t-s,length=n)
 hs=[h(0,1,10,15,25),h(0,1,10,15,25),h(1,2,15,8,25)];e,c,z=graph(hs);assert len(e)==50 and len(e[((0,10),(1,15))])==2 and (z['R'],z['J'],z['M'])==(75,25,50)
 # Exercise genuine incorrect algorithms against the same partition and edge checker.
 def label_mutant(H):return union(set(edges(H))|{((0,10),(0,11))})
 def opening_mutant(H):return union(set(edges(H))|{((0,0),(1,0))})
 def omitted_mutant(H):return union(set(list(edges(H))[:-1]))
 def duplicate_mutant(H):return sum(len(v) for v in edges(H).values())
 assert label_mutant(hs)!=c and opening_mutant(hs)!=c and omitted_mutant(hs)!=c and duplicate_mutant(hs)!=z['direct']
 rng=random.Random(6312026);packets=[[[rng.randrange(83) for _ in range(n)] for n in L] for _ in range(2)];core=[rng.randrange(12) for _ in range(35)];packets[0][0][30:65]=core;packets[0][1][40:75]=[(v+29)%83 for v in core]
 exp=[slow(s) for s in packets];fast=canonical(packets);assert all(norm(a)==norm(b) for a,b in zip(exp,fast));assert [len(h) for h in exp]==[1,0]; vals=[graph(h)[2] for h in exp];assert [(v['R'],v['J'],v['M']) for v in vals]==[(70,35,35),(0,0,0)]
 order=[1,0,2,3,4,5,6,7,8];swapped=[packets[0][i] for i in order];h2=canonical([swapped])[0];assert norm(h2)==norm(slow(swapped)) and exp[0][0]['offset']==10 and h2[0]['offset']==-10
 rows=[]
 for t in range(128):
  for arm in ARMS:
   # DICE positive; K0 negative, own null identical to respective original.
   v=vals[0 if arm in ('DICE24','DICE24_NULL') else 1];rows.append(dict(trial=t,id=arm,language='en' if t<64 else 'fi',book={'id':t%4},status='OK')|v)
 s=writer(rows,G/'fixture');assert s['groups']['all/DICE24']['R']['histogram']=={'70':128} and s['groups']['all/K0']['R']['histogram']=={'0':128} and s['paired']['all/DICE24-K0']['R']['mean']==70 and s['paired']['all/DICE24-K0']['R']['bootstrap95']==[70,70]
 fixture=[dict(rows[0],status='FAIL'),dict(rows[1],status='MISSING'),dict(rows[2],status='UNDEFINED'),rows[3]];v=writer(fixture,G/'failure_fixture',10);assert sum(v['groups']['all/'+a]['FAIL'] for a in ARMS)==1 and sum(v['groups']['all/'+a]['missing'] for a in ARMS)==1 and sum(v['groups']['all/'+a]['undefined'] for a in ARMS)==1
 writer([],G/'empty_fixture',10)
 try:writer(rows,G/'bad_fixture',10,True);raise AssertionError('FAILED_CONTROL accepted')
 except ValueError:pass
 save(P/'CONTROLS.json',{'status':'PASS','exhaustive_simple_five_node_graphs':1024,'explicit_partitions_path_triangle_bridge_empty':True,'duplicate_origins_overlaps_signed_orientation_and_role_permutation':True,'opening_exclusion':True,'actual_faulty_reducers_rejected':['label_merge','opening_edges','omitted_aligned_node','duplicate_edge_count'],'independent_nine_body_span_counts':[1,0],'fixture_metrics':vals,'128_block_fixture_shift_R_J_M':[70,35,35],'actual_json_markdown_bootstrap_writer_empty_missing_FAIL_undefined_and_FAILED_CONTROL':True});clock('controls_checkpoint')
def regenerate(jobs,ids,by,tag,slow_check=True):
 clock(tag+'_before'); t0=time.monotonic();d=G/tag;d.mkdir(exist_ok=False);js=[x for x in jobs if x['trial'] in ids];save(d/'jobs.json',js)
 with (d/'worker.log').open('w') as f:subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(P/'worker523.cjs'),str(d/'jobs.json'),str(d/'packets.jsonl'),str(START+LIMIT-600)],cwd=ROOT,env=os.environ,stdout=subprocess.DEVNULL,stderr=f,check=True,timeout=1800)
 q=loadlines(d/'packets.jsonl');assert len(q)==len(ids)*4
 for x in q:
  assert x==by[x['trial'],x['id']]
  if x.get('FAIL'):continue
  if x['control']:nullcheck(x,by[x['trial'],x['parent_id']])
  else:physical(x)
  if slow_check:assert norm(slow(x['S']))==norm(x['H']) and graph(x['H'])[1]==bfs_spans(x['H'])
 elapsed=time.monotonic()-t0;save(P/(tag.upper()+'.json'),{'trials':ids,'packets':len(q),'complete_packet_equality':True,'original_physical_and_protected_null_checks':True,'slow_discovery_and_independent_partition':slow_check,'seconds':elapsed});clock(tag+'_checkpoint');return elapsed
def main():
 q,jobs,by,ts,pins=auth();controls()
 clock('pilot_before');t0=time.monotonic();ids=[]
 for lang in ('en','fi'):ids+=sorted(t for t in ts if by[t,'K0']['language']==lang)[:2]
 sample=[by[t,a] for t in ids for a in ARMS]; H=canonical([x['S'] for x in sample]);rows=[]
 for x,h in zip(sample,H):
  assert not x.get('FAIL') and norm(h)==norm(x['H']);physical(x) if not x['control'] else nullcheck(x,by[x['trial'],x['parent_id']]);rows.append(rec(x,h))
 writer(rows,G/'pilot');pilotsec=time.monotonic()-t0
 # Actual seed-regeneration sample is charged separately.
 regen=regenerate(jobs,ids[:1],by,'pilot_regen');forecast=2*(pilotsec*32)+regen*8+1200;remaining=START+LIMIT-time.time();status='PASS' if forecast<=5400 and forecast<=remaining else 'UNPOWERED_RUNTIME';save(P/'PILOT.json',{'status':status,'trials':ids,'carriers':16,'seconds_full_writer':pilotsec,'seed_regeneration_one_block_seconds':regen,'forecast_seconds_twice_complete_plus_eight_block_validation_plus_reserve':forecast,'remaining_seconds':remaining,'physical_and_null_checks':True});clock('pilot_checkpoint')
 if status!='PASS':return
 clock('census_before');t0=time.monotonic(); ordered=sorted(q,key=lambda x:(x['trial'],x['id']));valid=[x for x in ordered if not x.get('FAIL')];Hs=canonical([x['S'] for x in valid]);hd={(x['trial'],x['id']):h for x,h in zip(valid,Hs)};rows=[];d=G/'main';d.mkdir(exist_ok=False)
 with (d/'graphs.jsonl').open('w') as f:
  for x in ordered:
   if x.get('FAIL'):rows.append({k:x[k] for k in ('trial','id','language','book')}|{'status':'FAIL'});continue
   h=hd[x['trial'],x['id']];assert norm(h)==norm(x['H']);e,c,z=graph(h);rows.append({k:x[k] for k in ('trial','id','language','book')}|{'status':'OK'}|z);f.write(json.dumps({'trial':x['trial'],'id':x['id'],'spans':h,'origins':[[a,b,v] for (a,b),v in sorted(e.items())],'partition':c},separators=(',',':'))+'\n')
 save(d/'rows.json',rows);s=writer(rows,P/'SUMMARY');clock('census_checkpoint')
 # Descriptive published vector is introduced only after synthetic summary exists.
 point={'R':363,'J':111,'M':252};p={}
 for lang in ('all','en','fi'):
  for arm in ARMS:
   group=[r for r in rows if r['id']==arm and (lang=='all' or r['language']==lang)];a=[r for r in group if r['status']=='OK'];z={}
   for k,v in point.items():
    n=sum(r[k]>=v for r in a);z[k]={'below':sum(r[k]<v for r in a),'equal':sum(r[k]==v for r in a),'above':sum(r[k]>v for r in a),'denominator':len(a),'worst_case_exceedance_bounds':[n,len(group)-len(a)+n]}
   n=sum(all(r[k]>=v for k,v in point.items()) for r in a);z['joint_R_J_M_at_least']={'count':n,'denominator':len(a),'worst_case_bounds':[n,n+len(group)-len(a)]};p[lang+'/'+arm]=z
 save(P/'PUBLISHED_POINT.json',{'point':point,'placement':p,'interpretation':'descriptive only; no multiplied ranks or Eye-origin p-value'});clock('reference_checkpoint')
 clock('independent_rebuild_before');out=G/'independent_rebuild';out.mkdir(exist_ok=False);graphs=loadlines(d/'graphs.jsonl');new=[]
 for x in graphs:
  c=bfs_spans(x['spans']);assert json.loads(json.dumps(c))==x['partition'];e=edges(x['spans']);z=metric(e,c);base=by[x['trial'],x['id']];new.append({k:base[k] for k in ('trial','id','language','book')}|{'status':'OK'}|z)
 for x in ordered:
  if x.get('FAIL'):new.append({k:x[k] for k in ('trial','id','language','book')}|{'status':'FAIL'})
 new.sort(key=lambda x:(x['trial'],x['id']));assert new==rows;s2=writer(new,out/'SUMMARY');assert s==s2 and (out/'SUMMARY.md').read_bytes()==(P/'SUMMARY.md').read_bytes();save(P/'VALIDATION.json',{'partitions':len(graphs),'independent_BFS_directly_from_raw_spans':True,'empty_owned_storage':True,'canonical_rows_json_markdown_bootstrap_match':True,'census_and_rebuild_seconds':time.monotonic()-t0});clock('independent_rebuild_checkpoint')
 ids=[]
 for lang in ('en','fi'):ids+=sorted(t for t in ts if by[t,'K0']['language']==lang)[:4]
 regenerate(jobs,ids,by,'validation_regen')
 clock('receipts_before');files=[]
 for p0 in sorted(G.rglob('*')):
  if p0.is_file():files.append({'path':str(p0.relative_to(ROOT)),'bytes':p0.stat().st_size,'sha256':sha(p0)})
 save(P/'GENERATED_MANIFEST.json',{'files':files,'bytes':sum(x['bytes'] for x in files)});clock('receipts_checkpoint')
if __name__=='__main__':main()
