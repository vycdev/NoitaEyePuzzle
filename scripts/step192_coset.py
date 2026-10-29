import itertools, json, random, time, hashlib, sys, math
from pathlib import Path
from scipy.stats import beta
R=Path('results/w1_e2_coset_certificate_screen_20261029'); G=R/'generated'; G.mkdir(parents=True,exist_ok=True)
K=(-5,1,2,8); SIZES=(20,21,22,20); SEED=192000000

def inv(m): return {v:k for k,v in m.items()}
def compose(a,b): return {x:a[y] for x,y in b.items() if y in a} # a after b
def differences(ms):
 out=[]
 for i,j in itertools.permutations(range(4),2):
  d=compose(inv(ms[i]),ms[j])
  if d: out.append((f'{i+1}{j+1}',K[j]-K[i],d))
 return out
# Word is application order; each signed difference is separately oriented.
def engine(ms, all_counts=False):
 ds=differences(ms); n=len(ds); best=None; counts={'words':0,'zero_words':0,'zero_domain_points':0,'commutators':0,'commutator_domain_points':0}
 def visit(word,exp,m):
  nonlocal best
  counts['words']+=1
  if exp==0:
   counts['zero_words']+=1; counts['zero_domain_points']+=len(m)
   bad=next((x for x in sorted(m) if m[x]!=x),None)
   if bad is not None:
    c={'kind':'zero','word':[ds[i][0] for i in word],'exponent':0,'start':bad,'end':m[bad]}
    if best is None or (len(word),c['word'])<(len(best['word']),best['word']): best=c
  if len(word)<4:
   for i,(_,e,d) in enumerate(ds):
    q=compose(d,m)
    if q: visit(word+(i,),exp+e,q)
 for i,(_,e,d) in enumerate(ds): visit((i,),e,d)
 for a in range(n):
  for b in range(n):
   # inverse of D_ij is D_ji; use actual inverted partial map
   seq=[ds[a][2],ds[b][2],inv(ds[a][2]),inv(ds[b][2])]
   m=seq[0]
   for d in seq[1:]: m=compose(d,m)
   counts['commutators']+=1; counts['commutator_domain_points']+=len(m)
   bad=next((x for x in sorted(m) if m[x]!=x),None)
   if bad is not None:
    ids=[ds[a][0],ds[b][0],ds[a][0][::-1],ds[b][0][::-1]]
    c={'kind':'commutator','word':ids,'exponent':0,'start':bad,'end':m[bad]}
    if best is None or (4,ids)<(len(best['word']),best['word']): best=c
 cycle=None
 for name,e,d in ds:
  if e%83:
   for x in sorted(d):
    if d[x]==x:
     cycle={'difference':name,'exponent':e,'label':x}; break
  if cycle: break
 return {'certificate':best,'cycle':cycle,'counts':counts,'differences':len(ds)}
# Independent checker directly walks maps: M_j then inverse M_i, no composition routine.
def check(ms,c):
 if not c:return True
 x=c['start']; trace=[x]; total=0
 for id in c['word']:
  i,j=int(id[0])-1,int(id[1])-1
  if x not in ms[j]:return False
  y=ms[j][x]; reverse={v:k for k,v in ms[i].items()}
  if y not in reverse:return False
  x=reverse[y]; trace.extend([y,x]); total+=K[j]-K[i]
 return total==0 and x==c['end'] and x!=c['start']
def trace(ms,c):
 x=c['start']; t=[]
 for id in c['word']:
  i,j=int(id[0])-1,int(id[1])-1; y=ms[j][x]; z={v:k for k,v in ms[i].items()}[y]; t.append({'difference':id,'input':x,'map_j_output':y,'inverse_i_output':z}); x=z
 return t
def power(p,k):
 if k<0: p=tuple(inv(dict(enumerate(p)))[i] for i in range(len(p))); k=-k
 r=tuple(range(len(p)))
 for _ in range(k):r=tuple(p[x] for x in r)
 return r
def maps(h,g,domains): return [{x:h[power(g,k)[x]] for x in dom} for k,dom in zip(K,domains)]
def full_cycle(r,n):
 a=list(range(n));r.shuffle(a);g=[0]*n
 for x,y in zip(a,a[1:]+a[:1]):g[x]=y
 return g
def randset(r,positive=True,cycle=False):
 n=83; domains=[r.sample(range(n),s) for s in SIZES]
 if positive:
  h=r.sample(range(n),n);g=full_cycle(r,n) if cycle else r.sample(range(n),n)
  return maps(h,g,domains),{'domains':domains,'h':h,'g':g}
 ms=[dict(zip(d,r.sample(range(n),len(d)))) for d in domains]
 return ms,{'domains':domains,'maps':ms}
def interval(x,n):return [0 if x==0 else float(beta.ppf(.025,x,n-x+1)),1 if x==n else float(beta.ppf(.975,x+1,n-x))]
def save(name,obj): (R/name).write_text(json.dumps(obj,indent=2,sort_keys=True)+'\n')
def capability():
 t=time.monotonic(); rows={}; old_positive=False
 for n in (3,4):
  perms=list(itertools.permutations(range(n))); dom=[list(range(n)) if i%2==0 else list(range(n-1)) for i in range(4)]; count=0
  for h in perms:
   for g in perms:
    ms=maps(h,g,dom); z=engine(ms); assert not z['certificate']; count+=1
    if any(compose(ms[i],ms[j])!=compose(ms[j],ms[i]) for i,j in itertools.combinations(range(4),2)): old_positive=True
  rows[str(n)]={'positive_cases':count}
 assert old_positive
 perms=list(itertools.permutations(range(3))); feasible={tuple(tuple(m[x] for x in range(3)) for m in maps(h,g,[range(3)]*4)) for h in perms for g in perms}
 tp=fn=fp=tn=0
 for tup in itertools.product(perms,repeat=4):
  z=engine([dict(enumerate(p)) for p in tup]); reject=bool(z['certificate']); ok=tup in feasible
  assert check([dict(enumerate(p)) for p in tup],z['certificate'])
  if ok and reject:fp+=1
  elif ok:tn+=1
  elif reject:tp+=1
  else:fn+=1
 assert fp==0
 # Explicit inverse and domain trap, and planted impossible zero word.
 a={0:1,1:2};b={1:0}; assert compose(a,b)=={1:1} and compose(b,a)=={0:0}; assert compose(inv(a),a)=={0:0,1:1}
 bad=[{0:0,1:1,2:2},{0:1,1:2,2:0},{0:0,1:1,2:2},{0:0,1:1,2:2}]; z=engine(bad); assert z['certificate'] and check(bad,z['certificate'])
 # cycle and multicycle positives
 for g in ([1,2,3,0],[1,0,3,2]): assert not engine(maps(list(range(4)),g,[range(4)]*4))['certificate']
 return {'exhaustive':rows,'full_n3':{'feasible':len(feasible),'rejected_infeasible':tp,'unresolved_infeasible':fn,'false_reject':fp,'accepted_feasible':tn},'noncommuting_positive':old_positive,'traps':'pass','planted_contradiction':z['certificate'],'seconds':time.monotonic()-t}
def runbatch(r,n,cycle=False):
 packets=[]; results=[]; start=time.monotonic()
 for kind in ([True] if cycle else [True,False]):
  for _ in range(n):
   ms,source=randset(r,kind,cycle); z=engine(ms); assert check(ms,z['certificate']); packets.append(source); results.append({'positive':kind,'certificate':z['certificate'],'cycle':z['cycle']})
 return packets,results,time.monotonic()-start
def summary(rs):
 d={}
 for kind in (True,False):
  a=[z for z in rs if z['positive']==kind]
  if not a:continue
  x=sum(z['certificate'] is not None for z in a); d['positive' if kind else 'random']={'sets':len(a),'rejections':x,'exact_95_percent_interval':interval(x,len(a)),'lengths':{str(l):sum(z['certificate'] is not None and len(z['certificate']['word'])==l for z in a) for l in range(1,5)},'cycle_rejections':sum(z['cycle'] is not None for z in a)}
 return d
if __name__=='__main__':
 mode=sys.argv[1]
 if mode=='capability': save('CAPABILITY.json',capability())
 elif mode=='pilot':
  r=random.Random(SEED); p,z,t=runbatch(r,32); (G/'pilot.json').write_text(json.dumps(p));save('PILOT.json',{'summary':summary(z),'seconds':t,'forecast_main_seconds':t*4,'pass':sum(x['certificate'] is not None for x in z if x['positive'])==0 and sum(x['certificate'] is not None for x in z if not x['positive'])>=24}); (G/'rng.json').write_text(json.dumps(r.getstate()))
 elif mode=='main':
  def tup(x): return tuple(map(tup,x)) if isinstance(x,list) else x
  r=random.Random();r.setstate(tup(json.loads((G/'rng.json').read_text())));p,z,t=runbatch(r,128);q,w,u=runbatch(r,32,True);(G/'main.json').write_text(json.dumps(p));(G/'cycle.json').write_text(json.dumps(q));save('MAIN.json',{'summary':summary(z),'seconds':t,'cycle_positive':summary(w),'cycle_seconds':u})

def target_result(ms):
 z=engine(ms); assert check(ms,z['certificate']); c=z['certificate']
 if c: z['trace']=trace(ms,c)
 if z['cycle']:
  d=z['cycle']; i,j=int(d['difference'][0])-1,int(d['difference'][1])-1;x=d['label']; assert x in ms[j] and x in ms[i] and ms[j][x]==ms[i][x] and d['exponent']%83
 return z

def final_status(pilot): return 'PASS' if pilot['pass'] else 'TOO_WEAK'
if __name__=='__main__' and mode=='rehearsal':
 r=random.Random(1001); p,z,t=runbatch(r,2); assert summary(z)['positive']['sets']==2; assert final_status({'pass':False})=='TOO_WEAK' and final_status({'pass':True})=='PASS'
 ms=[{0:0,1:1,2:2},{0:1,1:2,2:0},{0:0,1:1,2:2},{0:0,1:1,2:2}]; assert target_result(ms)['trace']; assert target_result(maps(list(range(3)),list(range(3)),[range(3)]*4))['certificate'] is None
 save('REHEARSAL.json',{'aggregation_export_finalizer_and_both_certificate_branches':'pass','seconds':t})
if __name__=='__main__' and mode=='target':
 assert json.loads((R/'PILOT.json').read_text())['pass']
 base=Path('/Users/vycdev/code/NoitaEyePuzzle-lane14/results/passage_map_group_structure_20261029')
 pins={'MAPS.json':'e8ba8dbac7293e7adb1cb81c9c04c9e79966b3791e0d281429eddf9c83f132cc','PROTOCOL.json':'14f621e7622db4441c9ac8771db78ec50d9a977bc0368aa15a1952bfeffe5b6a','W1_E2_POWERS.json':'0788bfe30e9c7a466ee8c1f7799c081207db6e5a911414874820d48d10ad8e10'}
 for name,pin in pins.items(): assert hashlib.sha256((base/name).read_bytes()).hexdigest()==pin
 # Stream individual array objects, discard object zero without JSON decoding and stop after object four.
 objs=[]
 with (base/'MAPS.json').open() as f:
  depth=0; buf=[]; quoted=False; escape=False; index=-1
  while len(objs)<4:
   c=f.read(1); assert c
   if depth==0:
    if c=='{': depth=1;index+=1;buf=['{'] if index else []
    continue
   if index:buf.append(c)
   if quoted:
    if escape:escape=False
    elif c=='\\':escape=True
    elif c=='"':quoted=False
   elif c=='"':quoted=True
   elif c=='{':depth+=1
   elif c=='}':
    depth-=1
    if not depth and index:objs.append(json.loads(''.join(buf)))
 assert [o['id'] for o in objs]==[1,2,3,4]
 objs.sort(key=lambda o:o['offset']);assert [o['offset'] for o in objs]==[-25,5,10,40] and all(o['i']==1 and o['j']==2 for o in objs)
 ms=[dict(o['arrows']) for o in objs];assert tuple(map(len,ms))==SIZES and all(len(set(m.values()))==len(m) for m in ms)
 a,b=ms[0],ms[2]; assert b[a[17]]==0 and a[b[17]]==10
 old=json.loads((base/'W1_E2_POWERS.json').read_text()); assert old['offsets']==[-25,5,10,40]
 z=target_result(ms); z.update({'ids':[o['id'] for o in objs],'offsets':[o['offset'] for o in objs],'sizes':list(map(len,ms)),'old_witness':{'start':17,'minus25_then_plus10':0,'plus10_then_minus25':10},'pins':pins}); save('TARGET.json',z)
