import json,sys,os,time,hashlib,math,subprocess,itertools,datetime
from pathlib import Path
from independent import *
P=Path(__file__).resolve().parent; ROOT=P.parents[1]; HIST=Path('/Users/vycdev/code/NoitaEyePuzzle-lane3/results/training_vs_functional_key_freedom_20261029'); START=1793291316
# Wall time is awake time on this Mac as specified by the owner.
def clock(s):
 now=time.time(); assert now-START<10800
 x={'stage':s,'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'elapsed_seconds':round(now-START,3)}
 with (P/'CLOCK.jsonl').open('a') as f:f.write(json.dumps(x)+'\n')
 print(json.dumps(x),flush=True)
def read(name):return json.loads((HIST/name).read_text())
def factors(k,m):
 if k['pairs'] is not None:return k['pairs']
 n=len(k['D']); inv=[0]*n
 for i,x in enumerate(k['S']):inv[x]=i
 result=[]
 for u in k['U']:
  target=[inv[x] for x in u]; row=list(range(n)); swaps=[]
  for i,v in enumerate(target):
   if row[i]!=v:
    j=row.index(v);row[i],row[j]=row[j],row[i];swaps.append([i,j])
  assert row==target and len(swaps)<=m and (m-len(swaps))%2==0
  while len(swaps)<m:swaps.extend([[0,1],[0,1]])
  result.append(swaps)
 return result

def warmup():
 assert capability()==7776
 # Full and deficient common closures; exhaustive pair tests of Cartesian examples.
 r=(0,1); ident=(0,1,2); cycle=(1,2,0); perms=list(itertools.permutations(range(3)))
 checked=0
 for common in [cycle,ident]:
  keys=[(d,r,(common,u)) for d in [ident,(0,2,1)] for u in perms if all(u[x]!=1 for x in r)]
  full=len(closure(r,[(0,common)]))==3
  for a,b in itertools.combinations(keys,2):
   w,_=paired(a,b); eq,_=complete_decks(a,b); assert (w is None)==eq
   if full: assert w is not None
   checked+=1
 # Corruption guards: skipped later swap, faulty factorial, and nonexistent rooted edge.
 Q={1}; pairs=[(0,1),(1,2)]; assert layers(Q,pairs,3)[0]!={1}
 assert math.factorial(3)!=3
 cert=closure(r,[(0,cycle)]); assert len(cert)==3 and cycle[0]!=0
 # Gauge plus invisible component and reversal witness.
 k=((0,1,2),r,(cycle,ident));g=(2,0,1);inv=tuple(g.index(i) for i in range(3))
 d=tuple(k[0][inv[i]] for i in range(3)); rr=tuple(g[x] for x in r); uu=tuple(tuple(g[u[inv[i]]] for i in range(3)) for u in k[2]);assert paired(k,(d,rr,uu))[0] is None
 x=((0,1,2,3),(0,1),((0,1,2,3),(0,1,2,3))); y=((0,1,3,2),(0,1),((0,1,3,2),(0,1,2,3)));assert paired(x,y)[0] is None
 # Noncommuting word-order trap and late distinction.
 a=((0,1,2,3),(0,1),((1,2,3,0),(1,0,2,3)))
 b=((0,1,2,3),(0,1),((1,2,3,0),(1,0,3,2)))
 assert physical(*a,[1,0,1])!=physical(*b,[1,0,1]) and physical(*a,[0,1,1])==physical(*b,[0,1,1])
 a=((0,1,2,3,4),(0,),((1,2,3,4,0),)); b=((0,1,2,3,4),(0,),((1,2,3,0,4),))
 assert len(paired(a,b)[0])==5
 # Distinct recipes can coincide after cancellation; count actions, not recipes.
 assert action((0,1,2),[(0,1),(0,1)])==action((0,1,2),[(1,2),(1,2)])
 # Simultaneous independent untouched swaps.
 d=(0,1,2,3); rr=(0,1); base=(d,rr,((0,1,2,3),(0,1,2,3))); other=(d,rr,((0,1,3,2),(0,1,3,2)))
 assert all(physical(*base,w)==physical(*other,w) for length in range(5) for w in itertools.product(range(2),repeat=length))
 return {'exhaustive_banks':7776,'cartesian_pairs':checked,'gauge':True,'invisible':True,'noncommuting_reversal':True,'late_distinction_length':5,'duplicate_recipes':True,'simultaneous_replacements':True,'corruption_guards':True}

def run(data,only=False):
 counts={x['id']:x for x in read('CLASS_COUNTS.json')['cases']}; cs={x['id']:x for x in read('CENSUS.json')['cases']}; inj={x['id']:x for x in read('INJECTION_CERTIFICATES.json')['cases']}; ws=read('WITNESSES.json')['witnesses']; rows=[]
 for item in data['rows'][:1 if only else 12]:
  t=time.monotonic(); p=item['packet'];k=item['key'];k['pairs']=factors(k,p['m']); n=p['N']; D=tuple(k['D']); r=tuple(k['r']); U=tuple(map(tuple,k['U'])); S=tuple(k['S']); bodies=[b['pt'] for b in p['known']]; c=counts[p['id']]; cc=c['counts']; clock('before_'+p['id'])
  assert all(len(ps)==p['m'] and action(S,ps)==U[a] and all(U[a][q]!=r[a] for q in r) for a,ps in enumerate(k['pairs']))
  Q,I=dependencies(r,U,bodies); assert sorted(I)==cc['initial_query_sites']; opts=[];common=[]
  for a,ps in enumerate(k['pairs']):
   old=cc['letters'][a];ls=layers(Q[a],ps,n); j,free,options=choices(S,ps,Q[a],r[a],r)
   assert sorted(Q[a])==old['action_query_sites'] and list(map(len,ls))==old['layer_query_sizes'] and free==old['free_layers'] and j==old['selected_layer']
   if j is None: options=[(None,U[a])]
   assert len(options)==old['distinct_actions'] and all(all(u[q]==U[a][q] for q in Q[a]) for _,u in options)
   opts.append(options)
   if len(options)==1:
    assert options[0][1]==U[a]; common.append(a)
  number=math.factorial(n-len(I))*math.prod(map(len,opts));assert str(number)==cc['exact_restricted_class_count']
  paths=closure(r,[(a,U[a]) for a in common]);assert len(paths)==n and common==inj[p['id']]['common_letters']
  # Verify each published parent chain ends at a reader, with no loops.
  nodes={v['site']:v for v in inj[p['id']]['closure']};assert len(nodes)==n
  for q in nodes:
   seen=set();z=q
   while nodes[z]['parent'] is not None:
    assert z not in seen;seen.add(z); row=nodes[z]; a=row['letter'];z=row['parent'];assert a in common and U[a][z]==row['site']
   assert r[nodes[z]['letter']]==z
  keys=[(D,r,U)]; desc=[{'kind':'base'}];unused=sorted(set(range(n))-I)
  if len(unused)>=2:
   d=list(D);x,y=unused[:2];d[x],d[y]=d[y],d[x];keys.append((tuple(d),r,U));desc.append({'kind':'initial_deck','sites':[x,y]})
  # Round robin, ignoring the base action; compare complete descriptor arrays.
  pools=[[(pair,u) for pair,u in options if u!=U[a]] for a,options in enumerate(opts)]; indexes=[0]*len(r)
  while len(keys)<129:
   changed=False
   for a,pool in enumerate(pools):
    i=indexes[a]
    if i<len(pool) and len(keys)<129:
     pair,u=pool[i]; indexes[a]+=1;changed=True;v=list(U);v[a]=u;keys.append((D,r,tuple(v)));desc.append({'kind':'layer','letter':a,'layer':cc['letters'][a]['selected_layer'],'pair':list(pair),'rank':i})
   if not changed:break
  assert desc==c['menu'],(p['id'],desc[:3],c['menu'][:3]); assert len(keys)==cs[p['id']]['menu_keys']
  for key,record in zip(keys,desc):
   if record['kind']=='layer':
    a=record['letter']; ps=[list(x) for x in k['pairs'][a]];ps[record['layer']]=record['pair']
    assert len(ps)==p['m'] and action(S,ps)==key[2][a] and all(key[2][a][x]!=r[a] for x in r)

  # Joint extreme exercises arbitrary simultaneous replacements and unused D.
  jU=tuple(next((u for _,u in opts[a] if u!=U[a]),U[a]) for a in range(len(r))); jd=keys[1][0] if len(unused)>=2 else D
  joint=(jd,r,jU); assert all(physical(*joint,b['pt'])==tuple(b['ct']) for b in p['known'])
  probes=cs[p['id']]['probes']; signatures=[]
  for key in keys:
   assert all(physical(*key,b['pt'])==tuple(b['ct']) for b in p['known'])
   signatures.append(tuple(physical(*key,w) for w in probes))
  digest=hashlib.sha256(json.dumps(signatures,separators=(',',':'),ensure_ascii=False).encode()).hexdigest()
  assert digest==cs[p['id']]['response_table_sha256']
  assert len(set(signatures))==cs[p['id']]['distinct_signatures']==len(keys)
  greedy=cs[p['id']]['greedy_probes'];assert len({tuple(sig[i] for i in greedy) for sig in signatures})==len(keys)
  ww=[w for w in ws if w['id']==p['id']]
  for w in ww:
   a,b=keys[w['left']],keys[w['right']]; word=w['word']; actual=[list(physical(*a,word)),list(physical(*b,word))]; assert actual==w['outputs'] and actual[0]!=actual[1]
   # Breadth layers give independent minimum; a different tie word is allowed.
   best,_=paired(a,b);assert best is not None and len(best)==len(word)
  rows.append({'id':p['id'],'count':str(number),'bits':math.log2(number),'queries':sum(map(len,Q)),'initial_sites':len(I),'common':len(common),'closure':len(paths),'keys':len(keys),'probes':len(probes),'witnesses':len(ww),'elapsed':round(time.monotonic()-t,3)})
  clock('checkpoint_'+p['id'])
 return rows
if __name__=='__main__':
 clock('before_capability'); cap=warmup();clock('after_capability');(P/'CAPABILITY_188.json').write_text(json.dumps(cap,indent=2)+'\n')
 clock('before_authentication'); env=os.environ.copy();env.update(NOITA_DATA_ROOT=str(ROOT),UV_THREADPOOL_SIZE='1',TMPDIR=str(P/'generated'),XDG_CACHE_HOME=str(P/'generated'),OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1')
 data=json.loads(subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(P/'regenerate.cjs')],cwd=ROOT,env=env,check=True,capture_output=True,text=True).stdout)
 assert data['reads']==read('AUTHENTICATION.json')['dependency_reads'] and [x['authentication'] for x in data['rows']]==read('AUTHENTICATION.json')['inputs'];clock('after_authentication')
 rows=run(data,sys.argv[1:] == ['pilot']);(P/('PILOT_188.json' if sys.argv[1:]==['pilot'] else 'RESPONSE_AUDIT_188.json')).write_text(json.dumps(rows,indent=2)+'\n');clock('finished')
