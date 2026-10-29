#!/usr/bin/env python3
import os,sys,json,hashlib,random,math,statistics,subprocess,time,collections,itertools,datetime
from pathlib import Path
from instrument import gather,scatter
from detector_audit import fast,prefix,direct
from block_null import make,audit
O=Path(__file__).resolve().parent; G=O/'generated'; ROOT=O.parents[1]
START=1761788420 # replaced below by clock file
ARMS=('K0','LF4','TB3'); LENGTHS=[98,102,117,101,136,123,118,119,113]
def canon(x):
 def normalize(v):
  if isinstance(v,dict):return {str(k):normalize(w) for k,w in v.items()}
  if isinstance(v,(list,tuple)):return [normalize(w) for w in v]
  return v
 return json.dumps(normalize(x),sort_keys=True,separators=(',',':'),allow_nan=False)
def sha(x):return hashlib.sha256(canon(x).encode()).hexdigest()
def clock(stage,reserve=0):
 now=time.time();start=json.loads((O/'START.json').read_text())['epoch']; elapsed=now-start
 with (O/'CLOCK.jsonl').open('a') as f:f.write(canon({'stage':stage,'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'elapsed_seconds':elapsed})+'\n')
 if elapsed+reserve>=10800:raise RuntimeError('awake cap / reserved closeout')
def select(start,n):
 # Equal languages and as balanced as possible by residue/book; select first IDs in each residue.
 quota={r:(n//2//(3 if r<3 else 6)+(r%(3 if r<3 else 6)<n//2%(3 if r<3 else 6))) for r in range(9)}
 ids=[];x=start
 while any(quota.values()):
  r=x%9
  if quota[r]:ids.append(x);quota[r]-=1
  x+=1
 return ids

def graph(edges):
 parent={};origins=collections.Counter()
 def find(x):
  parent.setdefault(x,x)
  while parent[x]!=x: parent[x]=parent[parent[x]];x=parent[x]
  return x
 for a,b in edges:
  a,b=tuple(a),tuple(b)
  if a==b:continue
  origins[tuple(sorted((a,b)))]+=1
  x,y=find(a),find(b)
  if x!=y:parent[y]=x
 groups=collections.defaultdict(list)
 for x in parent:groups[find(x)].append(x)
 classes=sorted([sorted(v) for v in groups.values() if len(v)>1]);R=sum(map(len,classes));J=len(classes)
 return {'R':R,'J':J,'M':R-J,'classes':classes,'edges':len(origins),'edge_origins':sum(origins.values()),'sizes':dict(sorted(collections.Counter(map(len,classes)).items()))}
def oracle(edges):
 adj=collections.defaultdict(set)
 for a,b in edges:
  a,b=tuple(a),tuple(b)
  if a!=b:adj[a].add(b);adj[b].add(a)
 seen=set();cs=[]
 for v in sorted(adj):
  if v in seen:continue
  todo=[v];seen.add(v);part=[]
  while todo:
   u=todo.pop();part.append(u)
   for w in adj[u]:
    if w not in seen:seen.add(w);todo.append(w)
  if len(part)>1:cs.append(sorted(part))
 return sorted(cs)
def edges(H):return [((h['i'],h['start']+k),(h['j'],h['other_start']+k)) for h in H for k in range(h['length'])]
def opening(S):return [((i,t),(j,t)) for i in range(len(S)) for j in range(i+1,len(S)) for t in range(prefix(S[i],S[j]))]
def metrics(S,H):
 p=edges(H);op=opening(S); a=graph(p);b=graph(op);c=graph(p+op)
 for e,g in [(p,a),(op,b),(p+op,c)]:assert oracle(e)==g['classes']
 return {'passage':a,'opening':b,'union':c,'overlap_vertices':len({x for e in p for x in e}&{x for e in op for x in e})}
def factory(t):
 env={**os.environ,'EDIT_NAMESPACE':'305000000','NOITA_DATA_ROOT':str(ROOT),'UV_THREADPOOL_SIZE':'1','OMP_NUM_THREADS':'1','OPENBLAS_NUM_THREADS':'1','VECLIB_MAXIMUM_THREADS':'1','TMPDIR':str(G/'tmp'),'XDG_CACHE_HOME':str(G/'cache'),'PYTHONDONTWRITEBYTECODE':'1'}
 return json.loads(subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(O/'factory.cjs'),str(t)],env=env,check=True,capture_output=True,timeout=180).stdout)
def encode(x,variant=False):
 pt=[s[:] for s in x['pt']]
 if variant:
  motif=[0,1,2,3]*8
  for i in (0,1,2):pt[i][25:57]=motif
  assert len(set(motif))>=3 and len(motif)-len(set(motif))>=3
 for k in ('deck','read','S','regionF','regionN','favorites'):assert x['key8'][k]==x['key16'][k]
 out={}
 for arm,key,mode in [('K0',x['key8'],'K0'),('LF4',x['key8'],'LF4'),('TB3',x['key16'],'K0')]:
  S=[]
  for p in pt:
   c,g=gather(key,p,mode);d,h=scatter(key,p,mode);assert c==d and g==h and scatter(key,c,mode,True)[0]==p and gather(key,c,mode,True)[0]==p
   assert all(a!=b for a,b in zip(c,c[1:]));S.append(c)
  assert list(map(len,S))==LENGTHS
  out[arm]=S
 return out

def pack(t):
 x=factory(t);s=encode(x);return {'trial':t,'book':x['book'],'language':x['language'],'factory':x,'arms':s}
def records(groups):
 flat=[(g,a,g['arms'][a]) for g in groups for a in ARMS];hs=fast([s for _,_,s in flat]);rec=[]
 for (g,a,S),H in zip(flat,hs):
  T,info=make(S,H,g['trial'],a); NH=fast([T])[0];audit(S,T,H,info['permutation'])
  # The inherited blocks retain the original equality kernel and all intrinsic thresholds.
  for h in H:
   xs=S[h['i']][h['start']:h['end']];ys=S[h['j']][h['other_start']:h['other_end']];xt=T[h['i']][h['start']:h['end']];yt=T[h['j']][h['other_start']:h['other_end']]
   assert xt==[info['permutation'][v] for v in xs] and yt==[info['permutation'][v] for v in ys]
   assert len(xs)>=24 and len(xs)-len(set(xs))>=3 and 4*sum(a==b for a,b in zip(xs,ys))<=len(xs)
   assert all((xs[i]==xs[j])==(xt[i]==xt[j]) and (xs[i]==ys[j])==(xt[i]==yt[j]) for i in range(len(xs)) for j in range(len(xs)))
  om=metrics(S,H);nm=metrics(T,NH);wg=graph(edges(H));ug=graph(edges(H)+edges(NH));assert wg==om['passage'] and ug['R']>=wg['R'] and ug['M']>=wg['M'] and oracle(edges(H)+edges(NH))==ug['classes']
  for control,seq,h,m in [(False,S,H,om),(True,T,NH,nm)]:
   q={'trial':g['trial'],'book':g['book'],'language':g['language'],'arm':a,'control':control,'S':seq,'H':h,'graph':m}
   if control:q.update(null_info=info,witness_graph=wg,witness_union=ug)
   rec.append({'row':q,'sha256':sha(q)})
 return rec

def finalizer(path,ids,groups):
 rs=[json.loads(s) for s in Path(path).read_text().splitlines()];seen={}
 for z in rs:
  q=z['row'];key=(q['trial'],q['arm'],q['control'])
  if key in seen or sha(q)!=z['sha256']:raise ValueError('duplicate/hash')
  seen[key]=q
 if set(seen)!={(t,a,c) for t in ids for a in ARMS for c in (False,True)}:raise ValueError('missing IDs')
 for g in groups:
  if factory(g['trial'])!=g['factory'] or encode(g['factory'])!=g['arms']:raise ValueError('seed/physical')
 for q,H in zip((x['row'] for x in rs),fast([x['row']['S'] for x in rs])):
  if q['H']!=H or canon(q['graph'])!=canon(metrics(q['S'],H)):raise ValueError('detector/graph/layer')
  base=next(g for g in groups if g['trial']==q['trial'])
  if q['book']!=base['book'] or q['language']!=base['language']:raise ValueError('source metadata')
  if not q['control']:
   if q['S']!=base['arms'][q['arm']]:raise ValueError('original seed substitution')
  else:
   orig=seen[(q['trial'],q['arm'],False)];audit(orig['S'],q['S'],orig['H'],q['null_info']['permutation'])
   if canon(q['witness_graph'])!=canon(orig['graph']['passage']) or canon(q['witness_union'])!=canon(graph(edges(orig['H'])+edges(H))):raise ValueError('witness graph')
 return [z['row'] for z in rs]
def save(path,x):Path(path).write_text('\n'.join(canon(v) for v in x)+'\n')
def test_graph():
 vertices=list(range(5))
 es=list(itertools.combinations([(0,v) for v in vertices],2))
 for mask in range(1<<len(es)):
  e=[x for i,x in enumerate(es) if mask>>i&1];assert graph(e)['classes']==oracle(e)
 # Two classes merging into one must decrease J.
 a=[((0,0),(1,0)),((2,0),(3,0))];assert graph(a)['J']==2 and graph(a+[((1,0),(2,0))])['J']==1
 return 1<<len(es)
def report(rows):
 result={};eye={'R':363,'J':111,'M':252};rng=random.Random(354300000)
 for a in ARMS:
  for ctrl in (False,True):
   q=[r for r in rows if r['arm']==a and r['control']==ctrl];cell={}
   for k in ('R','J','M'):
    x=sorted(r['graph']['passage'][k] for r in q);v=eye[k]
    cell[k]={'median':statistics.median(x),'central95':[x[math.ceil(.025*len(x))-1],x[math.ceil(.975*len(x))-1]],'lt':sum(z<v for z in x),'eq':sum(z==v for z in x),'gt':sum(z>v for z in x)}
   cell['joint_R_J_ge']=sum(r['graph']['passage']['R']>=363 and r['graph']['passage']['J']>=111 for r in q)
   result[a+('/null' if ctrl else '/original')]=cell
 for a,b in itertools.combinations(ARMS,2):
  d=[]
  for q in rows:
   if q['arm']==a and not q['control']:
    other=next(z for z in rows if z['trial']==q['trial'] and z['arm']==b and not z['control']);d.append((q['language'],q['graph']['passage']['M']-other['graph']['passage']['M']))
  samples=[]
  for _ in range(2000):samples.append(statistics.mean([rng.choice([v for l,v in d if l==lang]) for lang in ('en','fi') for i in range(16)]))
  samples.sort();result[a+'-'+b]={'mean_M_difference':statistics.mean(v for l,v in d),'bootstrap95':[samples[49],samples[1949]]}
 (O/'SUMMARY.json').write_text(json.dumps(result,indent=2)+'\n')
 with (O/'GROUPS.csv').open('w') as f:
  f.write('trial,language,book,arm,control,R,J,M,windows,edges,origins,opening_R,opening_J,opening_M,overlap_vertices,accepted,changed\n')
  for q in rows:
   p=q['graph']['passage'];o=q['graph']['opening'];n=q.get('null_info',{});f.write(','.join(map(str,[q['trial'],q['language'],q['book'],q['arm'],int(q['control']),p['R'],p['J'],p['M'],len(q['H']),p['edges'],p['edge_origins'],o['R'],o['J'],o['M'],q['graph']['overlap_vertices'],n.get('accepted',''),n.get('changed_positions','')]))+'\n')

def main():
 mode=sys.argv[1];clock('before_'+mode,1200)
 if mode=='tests':
  n=test_graph();r=random.Random(354000001);packets=[]
  for z in range(8):
   S=[[r.randrange(83) for _ in range(70)] for _ in range(9)];a=[r.randrange(13) for _ in range(30)];S[0][8:38]=a;S[1][12:42]=[(x+17)%83 for x in a];packets.append(S)
  h=fast(packets)
  for S,H in zip(packets,h):assert sorted(H,key=lambda z:(z['i'],z['j'],z['offset'],z['start']))==sorted(direct(S),key=lambda z:(z['i'],z['j'],z['offset'],z['start']))
  print(canon({'exhaustive_graphs':n,'detector_carriers':len(h)}))
 elif mode=='pilot':
  ids=select(354010000,8);groups=[pack(t) for t in ids];save(G/'pilot_groups.jsonl',groups);rr=records(groups);save(G/'pilot_records.jsonl',rr);rows=finalizer(G/'pilot_records.jsonl',ids,groups)
  effects=[];correct=[];controls=[]
  for g in groups:
   S=encode(g['factory'],True)['K0'];H=fast([S])[0];v=metrics(S,H)['passage']['M'];base=next(q['graph']['passage']['M'] for q in rows if q['trial']==g['trial'] and q['arm']=='K0' and not q['control']);effects.append(v-base)
   correct.append(sum(1 for h in H if h['i'] in (0,1,2) and h['j'] in (0,1,2) and h['offset']==0 and h['start']<=25 and h['end']>=57))
   controls.append({'trial':g['trial'],'S':S,'H':H,'graph':metrics(S,H)})
  rng=random.Random(354030000);hits=0
  for _ in range(1000):
   sample=[rng.choice([v for v,g in zip(effects,groups) if g['language']=='en']) for i in range(16)]+[rng.choice([v for v,g in zip(effects,groups) if g['language']=='fi']) for i in range(16)]
   pos=sum(x>0 for x in sample);neg=sum(x<0 for x in sample);n=pos+neg
   p=min(1,2*sum(math.comb(n,k) for k in range(min(pos,neg)+1))/2**n);hits+=p<.01
  save(G/'pilot_controls.jsonl',controls)
  regen=[pack(t) for t in ids];assert canon(regen)==canon(groups);assert canon(records(regen))==canon(rr)
  result={'ids':ids,'effects':effects,'correct_spans_per_group':correct,'projected_detection':hits/1000,'records':len(rows),'gate_pass':hits>=800 and all(correct)}
  (O/'PILOT.json').write_text(json.dumps(result,indent=2)+'\n');print(canon(result))
 elif mode=='main':
  pilot=json.loads((O/'PILOT.json').read_text());assert pilot['gate_pass']
  ids=select(354100000,32);groups=[pack(t) for t in ids];save(G/'main_groups.jsonl',groups);rr=records(groups);save(G/'main_records.jsonl',rr)
  (O/'MAIN_SEAL.json').write_text(json.dumps({'records_sha256':hashlib.sha256((G/'main_records.jsonl').read_bytes()).hexdigest(),'groups_sha256':hashlib.sha256((G/'main_groups.jsonl').read_bytes()).hexdigest(),'inference_started':False},indent=2)+'\n')
  rows=finalizer(G/'main_records.jsonl',ids,groups);report(rows)
 elif mode=='rebuild':
  ids=select(354100000,32);groups=[json.loads(s) for s in (G/'main_groups.jsonl').read_text().splitlines()];rows=finalizer(G/'main_records.jsonl',ids,groups);assert canon(records(groups))==canon([json.loads(s) for s in (G/'main_records.jsonl').read_text().splitlines()]);report(rows)
 else:raise ValueError(mode)
 clock('after_'+mode)
if __name__=='__main__':main()
