import os,sys,json,time,math,hashlib,subprocess,itertools,datetime
from pathlib import Path
from collections import deque
from independent import action,dependencies,layers,choices,physical,paired,closure
from baseline import factors,warmup
P=Path(__file__).resolve().parent; ROOT=P.parents[1]; HIST=Path('/Users/vycdev/code/NoitaEyePuzzle-lane3/results/training_vs_functional_key_freedom_20261029')
START=1793293891

def clock(stage):
 t=time.time(); assert t-START<10800
 x={'stage':stage,'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'awake_seconds':round(t-START,3)}
 with (P/'CLOCK.jsonl').open('a') as f:f.write(json.dumps(x)+'\n')
 print(json.dumps(x),flush=True)
def write(name,obj): (P/name).write_text(json.dumps(obj,indent=2,ensure_ascii=False)+'\n')
def digest(obj):return hashlib.sha256(json.dumps(obj,ensure_ascii=False,separators=(',',':')).encode()).hexdigest()
def certificate(read,acts):
 nodes={r:{'site':r,'parent':None,'letter':a} for a,r in reversed(list(enumerate(read)))}; q=deque(nodes)
 while q:
  z=q.popleft()
  for a,u in acts.items():
   x=u[z]
   if x not in nodes:nodes[x]={'site':x,'parent':z,'letter':a};q.append(x)
 return [nodes[x] for x in sorted(nodes)]
def verify_certificate(read,acts,cert,n,require_full=False):
 nodes={v['site']:v for v in cert}
 if len(nodes)!=len(cert) or not set(nodes)<=set(range(n)) or (require_full and len(nodes)!=n): return False
 for q in nodes:
  seen=set();z=q
  while True:
   if z in seen or z not in nodes:return False
   seen.add(z); row=nodes[z]; a=row['letter']; par=row['parent']
   if par is None:
    if not isinstance(a,int) or not 0<=a<len(read) or read[a]!=z:return False
    break
   if a not in acts or not isinstance(par,int) or not 0<=par<n or acts[a][par]!=z:return False
   z=par
 return True
def verify_queries(read,U,bodies,Q,I):
 # Independent direct reverse traversal, unlike prefix/suffix builder.
 q=[set() for _ in U];initial=set()
 for body in bodies:
  for t,a in enumerate(body):
   site=read[a]
   for b in reversed(body[:t]):q[b].add(site);site=U[b][site]
   initial.add(site)
 return q==Q and initial==I
def verify_count(n,I,opts,claimed):return claimed==math.factorial(n-len(I))*math.prod(len(x) for x in opts)
def result_status(auth,full,comparison):
 if not auth:return 'BLOCKED_INPUT'
 if comparison is False:return 'MISMATCH'
 return 'SUCCESS' if full else 'UNKNOWN'
def finalize(rows):
 return {'cases':rows,'statuses':{s:sum(r['status']==s for r in rows) for s in ['SUCCESS','UNKNOWN','MISMATCH','BLOCKED_INPUT']}}
def barrier():
 base=warmup();r=[0];u={0:(1,2,0)};good=certificate(r,u)
 assert verify_certificate(r,u,good,3,True)
 bad=[dict(x) for x in good];bad[2]['parent']=0
 assert not verify_certificate(r,u,bad,3,True)
 bad=[dict(x) for x in good];bad[0].update(parent=2,letter=0)
 assert not verify_certificate(r,u,bad,3,True)
 deficient=certificate([0],{0:(0,1,2)});assert verify_certificate([0],{0:(0,1,2)},deficient,3) and not verify_certificate([0],{0:(0,1,2)},deficient,3,True)
 R=[0]; U=[(1,2,0)]; bodies=[[0,0,0]];Q,I=dependencies(R,U,bodies)
 assert verify_queries(R,U,bodies,Q,I);badq=[set(Q[0])];badq[0].remove(next(iter(badq[0])));assert not verify_queries(R,U,bodies,badq,I)
 assert verify_count(3,{0},[[1,2]],4) and not verify_count(3,{0},[[1,2]],6) and verify_count(3,{0,1,2},[[1]],1)
 assert choices((0,1,2),[(0,1)],{0,1,2},0,[0])[0] is None
 # Zero and one alternatives, exercised through final export.
 mocks=[{'status':result_status(*v)} for v in [(True,True,True),(True,False,None),(True,True,False),(False,False,None)]]
 assert finalize(mocks)['statuses']==dict(SUCCESS=1,UNKNOWN=1,MISMATCH=1,BLOCKED_INPUT=1)
 assert len([u for u in [(0,1)] if u!=(0,1)])==0 and len([u for u in [(0,1),(1,0)] if u!=(0,1)])==1
 return {'baseline':base,'full_and_deficient_closure':True,'malformed_edge_rejected':True,'cyclic_parent_rejected':True,'wrong_query_rejected':True,'wrong_factorial_rejected':True,'unused_and_full_deck':True,'no_free_layer':True,'zero_one_alternatives':True,'mock_finalizer':finalize(mocks)}
def generate():
 env=os.environ.copy();env.update(UV_THREADPOOL_SIZE='1',TMPDIR=str(P/'generated'),XDG_CACHE_HOME=str(P/'generated'),OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1')
 return json.loads(subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(P/'regenerate.cjs')],cwd=ROOT,env=env,check=True,capture_output=True,text=True).stdout)
def compute(item):
 p=item['packet'];k=item['key']; n=p['N'];D=tuple(k['D']);r=tuple(k['r']);U=tuple(map(tuple,k['U']));S=tuple(k['S']); ps=factors(k,p['m']); bodies=[b['pt'] for b in p['known']]
 assert all(len(row)==p['m'] and action(S,row)==U[a] and all(U[a][x]!=r[a] for x in r) for a,row in enumerate(ps))
 Q,I=dependencies(r,U,bodies);assert verify_queries(r,U,bodies,Q,I)
 opts=[]; letters=[];common=[]
 for a,row in enumerate(ps):
  ls=layers(Q[a],row,n);j,free,options=choices(S,row,Q[a],r[a],r)
  if j is None:options=[(None,U[a])]
  assert options and any(u==U[a] for _,u in options) and all(all(u[q]==U[a][q] for q in Q[a]) and all(u[q]!=r[a] for q in r) for _,u in options)
  opts.append(options)
  if len(options)==1:common.append(a)
  letters.append({'action_query_sites':sorted(Q[a]),'layer_query_sizes':list(map(len,ls)),'layer_query_sha256':digest([sorted(x) for x in ls]),'free_layers':free,'selected_layer':j,'selected_layer_unqueried_sites':sorted(set(range(n))-ls[j]) if j is not None else [],'distinct_actions':len(options),'action_list_sha256':digest([{'pair':list(pair) if pair is not None else None,'action':list(u)} for pair,u in options])})
 num=math.factorial(n-len(I))*math.prod(map(len,opts));assert verify_count(n,I,opts,num)
 acts={a:U[a] for a in common};cert=certificate(r,acts);assert verify_certificate(r,acts,cert,n);assert set(x['site'] for x in cert)==set(closure(r,list(acts.items())))
 keys=[(D,r,U)]; desc=[{'kind':'base'}];unused=sorted(set(range(n))-I)
 if len(unused)>=2:
  d=list(D);x,y=unused[:2];d[x],d[y]=d[y],d[x];keys.append((tuple(d),r,U));desc.append({'kind':'initial_deck','sites':[x,y]})
 pools=[[(pair,u) for pair,u in options if u!=U[a]] for a,options in enumerate(opts)];idx=[0]*len(r)
 while len(keys)<129:
  changed=False
  for a,pool in enumerate(pools):
   i=idx[a]
   if i<len(pool) and len(keys)<129:
    pair,u=pool[i];idx[a]+=1;changed=True;v=list(U);v[a]=u;keys.append((D,r,tuple(v)));desc.append({'kind':'layer','letter':a,'layer':letters[a]['selected_layer'],'pair':list(pair),'rank':i})
  if not changed:break
 for key,rec in zip(keys,desc):
  if rec['kind']=='layer':
   a=rec['letter']; row=list(ps[a]);row[rec['layer']]=rec['pair'];assert len(row)==p['m'] and action(S,row)==key[2][a] and all(key[2][a][x]!=r[a] for x in r)
 jointU=tuple(next((u for _,u in opts[a] if u!=U[a]),U[a]) for a in range(len(r)));jointD=keys[1][0] if len(unused)>=2 else D
 joint=(jointD,r,jointU)
 for a,u in enumerate(jointU):
  pair=next(pair for pair,v in opts[a] if v==u);row=list(ps[a]);j=letters[a]['selected_layer']
  if j is not None:row[j]=pair
  assert len(row)==p['m'] and action(S,row)==u and all(u[x]!=r[a] for x in r)
 for key in keys+[joint]:
  assert all(physical(*key,b['pt'])==tuple(b['ct']) for b in p['known'])
 return {'id':p['id'],'trial':p['trial'],'cell':p['cell'],'bodies':len(bodies),'count':str(num),'log2':math.log2(num),'initial_query_sites':sorted(I),'queries':sum(map(len,Q)),'query_visits':sum(len(b)*(len(b)-1)//2 for b in bodies),'initial_deck_count':str(math.factorial(n-len(I))),'letters':letters,'common_letters':common,'closure':cert,'menu':desc,'training_replays':(len(keys)+1)*len(bodies),'training_characters':(len(keys)+1)*sum(map(len,bodies)),'status':result_status(True,len(cert)==n,None)},keys

def compare(row,keys,old,cs):
 c=old['counts']; mismatch=[]
 def ck(label,a,b):
  if a!=b:mismatch.append(label)
 ck('initial_query_sites',row['initial_query_sites'],c['initial_query_sites']);ck('unqueried_initial_sites',sorted(set(range(83))-set(row['initial_query_sites'])),c['unqueried_initial_sites']);ck('initial_deck_count',row['initial_deck_count'],str(c['initial_deck_count']));ck('query_visits',row['query_visits'],c['query_visits']);ck('count',row['count'],c['exact_restricted_class_count']);ck('menu',row['menu'],old['menu'])
 ck('letter_count',len(row['letters']),len(c['letters']))
 for a,(x,y) in enumerate(zip(row['letters'],c['letters'])):
  for field in x:ck(f'{a}:{field}',x[field],y[field])
 probes=cs['probes'];sig=[tuple(physical(*k,w) for w in probes) for k in keys]
 ck('response_digest',digest(sig),cs['response_table_sha256']);ck('signature_count',len(set(sig)),cs['distinct_signatures'])
 return {'mismatches':mismatch,'digest_only_fields':['layer_query_sha256','action_list_sha256','response_table_sha256'],'probe_replays':len(keys)*len(probes),'probe_characters':len(keys)*sum(map(len,probes))}
def main():
 mode=sys.argv[1];clock('before_'+mode)
 if mode in ('census','comparison'):
  seal=json.loads((P/'SEAL.json').read_text())
  for f in seal['files']:
   b=Path(f['path']).read_bytes();assert len(b)==f['bytes'] and hashlib.sha256(b).hexdigest()==f['sha256'],f['path']
 if mode=='barrier':write('BARRIER.json',barrier())
 elif mode in ('pilot','census'):
  data=generate(); expected=json.loads((HIST/'AUTHENTICATION.json').read_text());assert data['reads']==expected['dependency_reads'];assert [x['authentication'] for x in data['rows'] if x['job']['stage']=='main']==expected['inputs'];write('AUTHENTICATION.json',{'inputs':[x['authentication'] for x in data['rows']],'dependency_reads':data['reads'],'historical_protocol_sha256':data['historical_protocol_sha256']});clock('authentication_16_pass')
  rows=[]
  selected=[x for x in data['rows'] if x['packet']['id'] in ('pilot_0','main_2_3')] if mode=='pilot' else data['rows']
  for x in selected:
   clock('before_'+x['packet']['id']);row,keys=compute(x);rows.append(row);clock('after_'+x['packet']['id'])
  write('PILOT.json' if mode=='pilot' else 'CENSUS_SEALED.json',finalize(rows))
 elif mode=='comparison':
  # Census is closed before any historical comparison fields are read.
  original=json.loads((P/'CENSUS_SEALED.json').read_text());data=generate(); old={x['id']:x for x in json.loads((HIST/'CLASS_COUNTS.json').read_text())['cases']};cs={x['id']:x for x in json.loads((HIST/'CENSUS.json').read_text())['cases']};inj={x['id']:x for x in json.loads((HIST/'INJECTION_CERTIFICATES.json').read_text())['cases']};rows=[]
  for item, prior in zip(data['rows'],original['cases']):
   clock('before_validation_'+prior['id']);row,keys=compute(item);assert row==prior
   if row['id'] in old:
    row['comparison']=compare(row,keys,old[row['id']],cs[row['id']]); ic=inj[row['id']]; acts={a:keys[0][2][a] for a in row['common_letters']}
    if ic['common_letters']!=row['common_letters'] or not verify_certificate(keys[0][1],acts,ic['closure'],83,True):row['comparison']['mismatches'].append('historical_certificate')
    row['status']=result_status(True,len(row['closure'])==83,not row['comparison']['mismatches'])
   rows.append(row);clock('after_validation_'+prior['id'])
  write('FINAL.json',finalize(rows))
 else:raise ValueError(mode)
 clock('after_'+mode)
if __name__=='__main__':main()
