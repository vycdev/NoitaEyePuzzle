import os
for k in ('OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','UV_THREADPOOL_SIZE'): os.environ[k]='1'
os.environ['PYTHONDONTWRITEBYTECODE']='1'
import json, time, datetime, pathlib, itertools, collections, random, hashlib, subprocess, sys
D=pathlib.Path(__file__).resolve().parent; ROOT=D.parents[1]; G=D/'generated'; SRC=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle-lane12/results/lf4_k0_corner_rate_precision_20261030/generated/main')
START=datetime.datetime.fromisoformat('2026-10-30T10:04:54+00:00'); GRID=list(itertools.product((4,6,8),(6,8,10),(35,45,55))); ANCH={(6,7,67,70,34),(7,8,33,32,33),(7,8,67,65,33),(1,2,28,33,28),(6,8,67,68,30)}
def clock(stage):
 now=datetime.datetime.now(datetime.timezone.utc); elapsed=(now-START).total_seconds(); assert elapsed<7200
 with (D/'CLOCK.jsonl').open('a') as f:f.write(json.dumps(dict(stage=stage,utc=now.isoformat(),elapsed=elapsed))+'\n')
 return elapsed
def save(name,x): (D/name).write_text(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n')
def read(p):return [json.loads(x) for x in p.read_text().splitlines() if x]
def raw(S):
 hits=[0]*64;opp=[0]*64
 for i in range(len(S)):
  for j in range(i+1,len(S)):
   a,b=S[i],S[j]; n=min(len(a),len(b)); d=next((x for x in range(n) if a[x]!=b[x]),None)
   if d is None or d==0:continue
   for t in range(d+1,min(n,d+65)):
    lag=t-d-1;opp[lag]+=1;hits[lag]+=int(a[t]==b[t])
 return hits,opp
def recount(S):
 hs=[0]*64;ns=[0]*64
 for a,b in itertools.combinations(S,2):
  eq=[x==y for x,y in zip(a,b)]
  if not eq or not eq[0] or all(eq):continue
  d=eq.index(False)
  for lag in range(1,65):
   if d+lag<len(eq):ns[lag-1]+=1;hs[lag-1]+=eq[d+lag]
 return hs,ns
def graph(S,H):
 adjacency=collections.defaultdict(list); maps=[];offsets=collections.defaultdict(set);extra=[]
 for index,p in enumerate(H):
  m=dict(p['arrows']);assert len(m)==len(p['arrows'])==len(set(m.values()))
  x,y=p['i'],p['j']; assert all(m[a]==b for a,b in zip(S[x][p['start']:p['end']],S[y][p['other_start']:p['other_end']]))
  maps.append(m);extra.append((x,y,p['start'],p['other_start'],p['length']) not in ANCH);offsets[x,y].add(p['offset'])
  adjacency[x].append((y,p['start'],p['end'],p['offset'],m,2*index));adjacency[y].append((x,p['other_start'],p['other_end'],-p['offset'],{v:k for k,v in m.items()},2*index+1))
 nc=0
 for i in range(len(maps)):
  for j in range(i+1,len(maps)):
   if not (extra[i] or extra[j]):continue
   f,g=maps[i],maps[j]
   nc+=sum(f[g[x]]!=g[f[x]] for x in f.keys()&g.keys() if g[x] in f and f[x] in g)
 best=conflicts=0
 for root,edges in adjacency.items():
  for b,lo,hi,sh,f,_ in edges:
   for c,l2,h2,s2,g,_ in adjacency[b]:
    if c==root:continue
    for target,l3,h3,s3,h,_ in adjacency[c]:
     if target!=root or sh+s2+s3!=0:continue
     left=max(lo,l2-sh,l3-sh-s2);right=min(hi,h2-sh,h3-sh-s2)
     if left>=right:continue
     vals=[h[g[f[x]]]==x for x in set(S[root][left:right])];conflicts+=vals.count(False)
     if all(vals):best=max(best,len(vals))
 count=nodes=0;unknown=False
 def visit(root,node,seen,shift,lo,hi,first,last,depth):
  nonlocal count,nodes,unknown
  nodes+=1
  if nodes>20000000:unknown=True;return
  for target,left,right,delta,m,eid in adjacency[node]:
   if eid==last^1:continue
   l=max(lo,left-shift);h=min(hi,right-shift)
   if l>=h:continue
   if target==root:
    if depth+1<=8 and shift+delta==0 and first<(eid^1):count+=1
   elif depth+1<8 and target>root and target not in seen:visit(root,target,seen|{target},shift+delta,l,h,first,eid,depth+1)
   if unknown or count>=69:return
 for root in range(len(S)):
  for target,lo,hi,shift,m,eid in adjacency[root]:
   if target>root:visit(root,target,{root,target},shift,lo,hi,eid,eid,1)
   if count>=69 or unknown:break
  if count>=69 or unknown:break
 return dict(passages=len(H),extras=sum(extra),max_offsets=max(map(len,offsets.values()),default=0),closures=count,closure_status='UNKNOWN' if unknown else 'AT_LEAST' if count>=69 else 'EXACT',noncommuting=nc,triangle_agreements=best,triangle_failures=conflicts)
def flags(r,cell):
 a,d,l=cell;h=r.get('lag_counts');o=r.get('opportunities'); s=sum(h[:32]) if h is not None else None;oa=sum(o[:4]) if o is not None else 0;od=sum(o[4:8]) if o is not None else 0;B=None if s is None else l<=s<=95; A=None if not oa or h is None else 144*sum(h[:4])<=a*oa;D0=None if not od or h is None else 144*sum(h[4:8])>=d*od
 J=r['passages']>=18 and r['extras']>=13 and r['closures']>=69 and r['closure_status']!='UNKNOWN' and r['noncommuting']>=119 and r['triangle_agreements']>=25 and r['triangle_failures']==0
 R=B is True and A is True and D0 is True and r['doubles']==0
 return dict(J=J,B=B,A=A,D=D0,R=R,C=J and R)
def physical(q):
 k=q['key'];n=len(k['deck']);inv=[]
 for action in k['actions']:
  z=[0]*n
  for i,x in enumerate(action):z[x]=i
  inv.append(z)
 def run(seq,decode):
  pos=[0]*n
  for site,x in enumerate(k['deck']):pos[x]=site
  hist=[];last=None;out=[]
  for value in seq:
   shift=sum(hist) if k['kind']=='LF4' else 0; sites=[k['read'][(shift-i)%len(k['read'])] if k['kind']=='LF4' else k['read'][i] for i in range(len(k['read']))]
   if last is not None and pos[last] in sites:sites[sites.index(pos[last])]=k['spare']
   a=sites.index(pos[value]) if decode else value;c=value if decode else pos.index(sites[a]);out.append(a if decode else c);pos=[inv[a][p] for p in pos]
   if k['kind']=='LF4':hist=(hist+[a])[-3:]
   last=c
  return out
 for p,s in zip(q['pt'],q['S']):assert run(p,False)==s and run(s,True)==p
 return sum(map(len,q['S']))
def measure(q):
 h,o=raw(q['S']);assert (h,o)==recount(q['S']);g=graph(q['S'],q['H']);g.update(lag_counts=h,opportunities=o,doubles=sum(a==b for s in q['S'] for a,b in zip(s,s[1:])),trial=q['trial'],id=q['id'],language=q['language'],book=q['book']);return g
def key(c):return ','.join(map(str,c))
def report(rows, status='PASS', boot=True):
 if status!='PASS':return {'status':status,'cells':{},'paired':{},'flips':{}}
 cells={};pairs={};flips={}; by={(r['trial'],r['id']):r for r in rows}; trials=sorted({r['trial'] for r in rows}); rng=random.Random(640);strata=collections.defaultdict(list)
 for t in trials:
  if (t,'K0') in by and (t,'LF4_TC6') in by:
   r=by[t,'K0'];strata[(r['language'],str(r['book']['id']))].append(t)
 samples=[[rng.choice(v) for v in strata.values() for _ in v] for __ in range(2000)] if boot and strata else []
 for cell in GRID:
  ck=key(cell);cells[ck]={};f={(r['trial'],r['id']):flags(r,cell) for r in rows}
  for lang in ('all','en','fi'):
   for arm in ('K0','LF4_TC6'):
    subset=[r for r in rows if r['id']==arm and (lang=='all' or r['language']==lang)]; vals=[f[r['trial'],arm] for r in subset]; J=sum(x['J'] for x in vals);C=sum(x['C'] for x in vals)
    patterns={''.join(map(str,p)):sum(tuple(int(x[v] is True) for v in ('B','A','D'))==p for x in vals) for p in itertools.product((0,1),repeat=3)}
    jp={''.join(map(str,p)):sum(x['J'] and tuple(int(x[v] is True) for v in ('B','A','D'))==p for x in vals) for p in itertools.product((0,1),repeat=3)}
    cells[ck][lang+' / '+arm]=dict(n=len(vals),J=J,R=sum(x['R'] for x in vals),C=C,C_given_J=C/J if J else None,patterns=patterns,patterns_given_J=jp,missing_B=sum(x['B'] is None for x in vals),missing_A=sum(x['A'] is None for x in vals),missing_D=sum(x['D'] is None for x in vals),conflict=sum(r['triangle_failures']>0 for r in subset),UNKNOWN=sum(r['closure_status']=='UNKNOWN' for r in subset),doubles=sum(r['doubles']>0 for r in subset))
  valid=[t for t in trials if (t,'K0') in f and (t,'LF4_TC6') in f]; diff=lambda ts: sum(int(f[t,'LF4_TC6']['C'])-int(f[t,'K0']['C']) for t in ts)/len(ts) if ts else None
  arr=sorted(diff(ts) for ts in samples);pairs[ck]=dict(n=len(valid),difference=diff(valid),interval95=[arr[int(.025*(len(arr)-1))],arr[int(.975*(len(arr)-1))]] if arr else None,LF_only=[t for t in valid if f[t,'LF4_TC6']['C'] and not f[t,'K0']['C']],K0_only=[t for t in valid if f[t,'K0']['C'] and not f[t,'LF4_TC6']['C']])
 for c in GRID:
  for dim in range(3):
   choices=((4,6,8),(6,8,10),(35,45,55))[dim];i=choices.index(c[dim]);
   if i==len(choices)-1:continue
   v=list(c);v[dim]=choices[i+1];v=tuple(v); changed=[]
   for r in rows:
    x,y=flags(r,c),flags(r,v)
    if x['C']!=y['C']:changed.append(dict(trial=r['trial'],id=r['id'],language=r['language'],before=x['C'],after=y['C'],changed_constraints=[z for z in ('B','A','D') if x[z]!=y[z]],failed_before=[z for z in ('B','A','D') if x[z] is not True],failed_after=[z for z in ('B','A','D') if y[z] is not True]))
   flips[key(c)+' -> '+key(v)]=changed
 return dict(status=status,cells=cells,paired=pairs,flips=flips,bootstrap=dict(seed=640,replicates=len(samples),strata={str(k):len(v) for k,v in strata.items()}))
def markdown(t):
 if t['status']!='PASS':return 'Status: '+t['status']+'\n'
 lines=['|a|d|l|K0 J|K0 R|K0 C|LF4 J|LF4 R|LF4 C|LF4 − K0|95% bootstrap|','|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|']
 for c in GRID:
  k=key(c);v=t['cells'][k];a=v['all / K0'];b=v['all / LF4_TC6'];p=t['paired'][k];f=lambda x:'undefined' if x is None else f'{x:.4f}'
  lines.append('|'+ '|'.join(map(str,c))+f"|{a['J']}|{a['R']}|{a['C']}|{b['J']}|{b['R']}|{b['C']}|{f(p['difference'])}|{p['interval95']}|")
 return '\n'.join(lines)+'\n'
def fixture():
 clock('controls_before'); base=dict(passages=18,extras=13,max_offsets=4,closures=69,closure_status='AT_LEAST',noncommuting=119,triangle_agreements=25,triangle_failures=0,doubles=0,lag_counts=[0]*64,opportunities=[36]*64)
 base['lag_counts'][0]=6;base['lag_counts'][4]=8;base['lag_counts'][8]=31
 for s in (34,35,44,45,54,55,95,96):
  r={**base,'lag_counts':base['lag_counts'].copy()};r['lag_counts'][8]+=s-45
  for c in GRID: assert flags(r,c)['B']==(c[2]<=s<=95)
 for gate,start in [('A',0),('D',4)]:
  for denom in (0,24,144):
   for h in range(4):
    r={**base,'lag_counts':base['lag_counts'].copy(),'opportunities':base['opportunities'].copy()};r['lag_counts'][start:start+4]=[h,0,0,0];r['opportunities'][start:start+4]=[denom,0,0,0]
    for c in GRID:assert flags(r,c)[gate] == (None if not denom else (144*h<=c[0]*denom if gate=='A' else 144*h>=c[1]*denom))
 assert flags({**base,'opportunities':None},(6,8,45))['A'] is None and flags({**base,'lag_counts':None},(6,8,45))['B'] is None and flags({**base,'lag_counts':None},(6,8,45))['R'] is False
 assert not flags({**base,'closure_status':'UNKNOWN'},(6,8,45))['J'] and not flags({**base,'triangle_failures':1},(6,8,45))['J'] and flags({**base,'max_offsets':0},(6,8,45))['J']
 assert flags(base,(6,8,45))['C']
 def strict_mutant(r,c):
  h,o=r['lag_counts'],r['opportunities'];return 144*sum(h[:4])<c[0]*sum(o[:4]) and 144*sum(h[4:8])>c[1]*sum(o[4:8])
 assert not strict_mutant(base,(6,8,45))
 above={**base,'lag_counts':base['lag_counts'].copy()};above['lag_counts'][8]+=51
 def no_upper_mutant(r,c):return sum(r['lag_counts'][:32])>=c[2]
 assert no_upper_mutant(above,(6,8,45)) and flags(above,(6,8,45))['B'] is False
 for field in ('passages','extras','closures','noncommuting','triangle_agreements'):
  below={**base,field:base[field]-1};assert not flags(below,(6,8,45))['J']
 missing={**base,'opportunities':None,'trial':1,'id':'K0','language':'en','book':{'id':1}}; missing_hits={**missing,'lag_counts':None,'trial':2};mr=report([missing,missing_hits],boot=False);assert mr['cells']['6,8,45']['all / K0']['missing_A']==2 and mr['cells']['6,8,45']['all / K0']['missing_B']==1 and 'undefined' in markdown(mr)
 assert markdown(report([],boot=True)) and markdown(report([],status='FAILED_CONTROL')).startswith('Status: FAILED_CONTROL') and report([],boot=True)['paired'][key(GRID[0])]['interval95'] is None
 env=dict(os.environ,EDIT_NAMESPACE='582000000',NOITA_DATA_ROOT=str(ROOT),TMPDIR=str(G),XDG_CACHE_HOME=str(G));subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(D/'discover_fixture.cjs'),str(G/'fixture.json')],cwd=ROOT,env=env,check=True)
 q=json.loads((G/'fixture.json').read_text());assert all(0<=x<83 for body in q['S'] for x in body) and all(x!=y for body in q['S'] for x,y in zip(body,body[1:]));hits,opp=raw(q['S']); expected=collections.Counter(lag for i,j,lag in q['expected']);assert hits[:32]==[expected.get(i,0) for i in range(1,33)] and (hits,opp)==recount(q['S']);assert sum(hits[:4])==6 and sum(hits[4:8])==8 and sum(hits[8:32])==31 and sum(hits[:32])==45
 r={**graph(q['S'],q['H']),'doubles':0,'lag_counts':hits,'opportunities':opp};assert flags(r,(6,8,45))['R'] and not flags(r,(4,8,45))['R'] and not flags(r,(6,10,45))['R'] and not flags(r,(6,8,55))['R']
 def wrong_lag_mutant(S):
  z=[0]*64
  for a,b in itertools.combinations(S,2):
   n=min(len(a),len(b));d=next((i for i in range(n) if a[i]!=b[i]),None)
   if d is not None and d>0:
    for lag in range(64):
     if d+lag<n:z[lag]+=a[d+lag]==b[d+lag]
  return z
 assert wrong_lag_mutant(q['S'])!=hits
 assert sum(flags(r,c)['R'] for c in GRID)==8
 rows=[]
 for i in range(256):
  h=base['lag_counts'].copy();h[0]=6 if i<32 else 4;h[8]+=6-h[0]
  rows.append({**base,'lag_counts':h,'trial':i,'id':'K0','language':'en','book':{'id':1}})
 assert sum(flags(r,(6,8,45))['C'] for r in rows)==256 and sum(flags(r,(4,8,45))['C'] for r in rows)==224
 # Adjacent 4->6 shifts all 256; 6->8 remains exactly stable.
 assert sum(flags(r,(8,8,45))['C'] for r in rows)==256
 save('CONTROLS.json',dict(status='PASS',S2_boundaries=[34,35,44,45,54,55,95,96],non144_and_missing=True,unknown_conflict_offset=True,mutants=['strict inequality','wrong lag','omitted upper 95'],literal_packet=dict(bodies=9,passages=len(q['H']),hits=45,early=6,late=8,flips=['a4','d10','l55']),pattern256={'4':224,'6':256,'8':256},writer_routes=['empty','missing','FAILED_CONTROL']));clock('controls_checkpoint')
def regenerate(jobs,tag):
 path=G/(tag+'_jobs.json');out=G/(tag+'_packets.jsonl');path.write_text(json.dumps(jobs));
 env=dict(os.environ,EDIT_NAMESPACE='582000000',NOITA_DATA_ROOT=str(ROOT),TMPDIR=str(G),XDG_CACHE_HOME=str(G));cmd=['node','--single-threaded','--v8-pool-size=1','-e','require(process.argv[1]).run(process.argv[2],process.argv[3],process.argv[4],false)',str(D/'worker617.cjs'),str(path),str(out),str(START.timestamp()+7100)]
 with (G/(tag+'_worker.log')).open('w') as log:subprocess.run(cmd,cwd=ROOT,env=env,check=True,stdout=subprocess.DEVNULL,stderr=log)
 return read(out)
def main():
 clock('authentication_before');manifest=json.loads((ROOT/'results/lf4_k0_corner_rate_precision_20261030/GENERATED_MANIFEST.json').read_text());expected={pathlib.Path(v['path']).name:v for v in manifest['files'] if '/generated/main/' in v['path']};auth=[]
 for name in ('jobs.json','packets.jsonl','scores.jsonl'):
  b=(SRC/name).read_bytes();h=hashlib.sha256(b).hexdigest();assert h==expected[name]['sha256'] and len(b)==expected[name]['bytes'];auth.append(dict(name=name,bytes=len(b),sha256=h))
 jobs=json.loads((SRC/'jobs.json').read_text());packets=read(SRC/'packets.jsonl');scores=read(SRC/'scores.jsonl');assert len(jobs)==len(packets)==len(scores)==512
 assert [(x['trial'],x['id']) for x in jobs]==[(x['trial'],x['id']) for x in packets]==[(x['trial'],x['id']) for x in scores];qs={(x['trial'],x['id']):x for x in packets};ss={(x['trial'],x['id']):x for x in scores};trials=list(dict.fromkeys(x['trial'] for x in jobs));assert len(trials)==256 and len(qs)==512
 for t in trials:
  x,y=qs[t,'K0'],qs[t,'LF4_TC6'];assert all(x['key'][k]==y['key'][k] for k in ('deck','read','core_pairs','core_attempts','trial')) and x['pt']==y['pt'] and x['book']==y['book'] and x['language']==y['language'] and not x['control'] and not y['control'] and x['stage']==y['stage']=='main'
 assert collections.Counter(qs[t,'K0']['language'] for t in trials)=={'en':128,'fi':128}
 save('AUTHENTICATION.json',dict(files=auth,blocks=256,originals=512,languages={'en':128,'fi':128},ordering_and_pair_source_identity=True,identical_grid_search='no identical grid found in IDEAS or research-map',canonical_discovery={'detector.cjs':hashlib.sha256((ROOT/'results/marathon31_delayed_commit_20261030/detector.cjs').read_bytes()).hexdigest(),'marathon8b_detector_20261029.cjs':hashlib.sha256((ROOT/'scripts/marathon8b_detector_20261029.cjs').read_bytes()).hexdigest()}));clock('authentication_checkpoint')
 fixture();chosen=[]
 for lang in ('en','fi'):chosen.extend([t for t in trials if qs[t,'K0']['language']==lang][:2])
 clock('pilot_before');t0=time.monotonic();p=[];chars=0
 for t in chosen:
  for arm in ('K0','LF4_TC6'):
   q=qs[t,arm];r=measure(q);p.append(r);chars+=physical(q)
   for k in ('lag_counts','opportunities','passages','extras','max_offsets','closures','closure_status','noncommuting','triangle_agreements','triangle_failures','doubles'):assert r[k]==ss[t,arm][k],(t,arm,k,r[k],ss[t,arm][k])
 tcount=time.monotonic()-t0;t0=time.monotonic();pr=report(p);markdown(pr);treport=time.monotonic()-t0
 t0=time.monotonic();reg=regenerate([j for j in jobs if j['trial']==chosen[0]],'pilot_regen');tregen=time.monotonic()-t0;assert reg==[q for q in packets if q['trial']==chosen[0]]
 elapsed=clock('pilot_checkpoint');forecast=2*(tcount*64+treport+tregen*8)+tcount*2+tregen*8+1200
 save('PILOT.json',dict(trials=chosen,characters=chars,measure_seconds=tcount,report_bootstrap_seconds=treport,one_block_regen_seconds=tregen,forecast_seconds=forecast,status='PASS' if forecast<5400 and forecast<7200-elapsed else 'BUDGET_STOP'))
 if forecast>=5400 or forecast>=7200-elapsed:return
 clock('census_before');t0=time.monotonic();rows=[]
 for q in packets:
  r=measure(q);s=ss[q['trial'],q['id']]
  for k in ('lag_counts','opportunities','passages','extras','max_offsets','closures','closure_status','noncommuting','triangle_agreements','triangle_failures','doubles'):assert r[k]==s[k],(q['trial'],q['id'],k,r[k],s[k])
  rows.append(r)
 (G/'rows.jsonl').write_text(''.join(json.dumps(r,sort_keys=True)+'\n' for r in rows));save('CENSUS_CHECKPOINT.json',dict(carriers=len(rows),seconds=time.monotonic()-t0));clock('census_checkpoint')
 clock('report_before');tab=report(rows);save('TABLES.json',tab);(D/'TABLES.md').write_text(markdown(tab));ref=tab['cells']['6,8,45'];assert (ref['all / K0']['J'],ref['all / LF4_TC6']['J'],ref['all / K0']['C'],ref['all / LF4_TC6']['C'])==(128,59,14,20);clock('report_checkpoint')
 clock('validation_before');sys.path.insert(0,str(ROOT/'results/lf4_k0_fresh_replication_20261030'));import counters570 as independent
 for q in packets:
  t,a=q['trial'],q['id'];r=ss[t,a];v=independent.count(q['S'],q['H'])
  for k in ('passages','extras','max_offsets','noncommuting','triangle_agreements','triangle_failures'):assert v[k]==r[k],(t,a,k)
  assert (v['closures']>=69)==(r['closures']>=69) and (v['closure_status']=='UNKNOWN')==(r['closure_status']=='UNKNOWN')
 selected=[]
 for lang in ('en','fi'):selected.extend([t for t in trials if qs[t,'K0']['language']==lang][:4])
 reg=regenerate([j for j in jobs if j['trial'] in selected],'validation_regen');orig=[q for q in packets if q['trial'] in selected];assert reg==orig
 chars=sum(physical(q) for q in reg)
 for q in reg:assert measure(q)==next(r for r in rows if r['trial']==q['trial'] and r['id']==q['id'])
 out=G/'rebuild';out.mkdir();again=report(read(G/'rows.jsonl'));(out/'tables.json').write_text(json.dumps(again,sort_keys=True,indent=2,allow_nan=False)+'\n');(out/'tables.md').write_text(markdown(again));assert again==json.loads((D/'TABLES.json').read_text()) and (out/'tables.md').read_text()==(D/'TABLES.md').read_text()
 save('VALIDATION.json',dict(status='PASS',independent_recount=512,lag_arrays=512,reference={'K0_J':128,'LF4_J':59,'K0_C':14,'LF4_C':20},regenerated_trials=selected,packets=16,characters=chars,canonical_full_packet_match=True,physical_replay=True,discovery_and_reductions=True,empty_storage_json_markdown_rebuild=True));clock('validation_checkpoint')
if __name__=='__main__':main()
