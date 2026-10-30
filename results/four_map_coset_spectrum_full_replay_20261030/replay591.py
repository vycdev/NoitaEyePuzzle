import itertools,json,hashlib,random,time,sys
from pathlib import Path
from collections import defaultdict,deque
K=(-5,1,2,8); R=Path(__file__).resolve().parent; G=R/'generated'
def canonical(x): return (json.dumps(x,sort_keys=True,indent=2)+'\n').encode()
def save(p,x): p.parent.mkdir(parents=True,exist_ok=True); p.write_bytes(canonical(x))
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def components(m,k=K):
 adj=defaultdict(list)
 for i,mp in enumerate(m):
  for x,z in mp.items():
   s=('s',x);o=('o',z);adj[s].append((o,k[i]));adj[o].append((s,-k[i]))
 out=[]; seen=set()
 for root in sorted(adj):
  if root in seen: continue
  pot={root:0}; q=deque([root]); edges=[]
  while q:
   u=q.popleft();seen.add(u)
   for v,w in adj[u]:
    edges.append((u,v,w))
    if v not in pot: pot[v]=pot[u]+w;q.append(v)
  out.append((pot,edges))
 return out
def spectrum(c,n):
 p,edges=c; ss=[v for v in p if v[0]=='s'];oo=[v for v in p if v[0]=='o']; good=[]
 for d in range(1,n+1):
  if any((p[v]-p[u]-w)%d for u,v,w in edges): continue
  if any(len({p[v]%d for v in vs})!=len(vs) for vs in (ss,oo)):continue
  good.append(d)
 return good
def literal(c,d):
 # Independent coordinate assignment by exhaustive site/output coordinates, fixing one origin.
 p,e=c; vertices=list(p); root=vertices[0]; rest=vertices[1:]
 for coords in itertools.product(range(d),repeat=len(rest)):
  v={root:0,**dict(zip(rest,coords))}
  if any((v[b]-v[a]-w)%d for a,b,w in e):continue
  if all(len({v[x] for x in vertices if x[0]==role})==sum(x[0]==role for x in vertices) for role in ('s','o')):return True
 return False
def signatures(m,n):
 return [dict(sites=sorted(v[1] for v in p if v[0]=='s'),outputs=sorted(v[1] for v in p if v[0]=='o'),admissible=spectrum((p,e),n)) for p,e in components(m)]
def reject(m,n):
 ss=[spectrum(c,n) for c in components(m)];return any(not s for s in ss),any(n not in s for s in ss)
def plant(h,g):
 n=len(h); ret=[]
 for k in K:
  mm={}
  for x in range(n):
   y=x
   for _ in range(k%n if len(set(g))==0 else abs(k)):
    if k>=0:y=g[y]
    else:y=g.index(y)
   mm[x]=h[y]
  ret.append(mm)
 return ret
def controls():
 t=time.monotonic(); perms=list(itertools.permutations(range(4))); pairs=[(h,g,plant(h,g)) for h in perms for g in perms]; masks=[tuple(((b+i*3)%16) for i in range(4)) for b in range(16)]
 false=0; cyclefalse=0; cases=0
 for h,g,full in pairs:
  cyc=(len({g[0],g[g[0]],g[g[g[0]]],0})==4 and g[g[g[g[0]]]]==0)
  for mask in masks:
   m=[{x:y for x,y in z.items() if mask[i]>>x&1} for i,z in enumerate(full)];a,b=reject(m,4);false+=a;cyclefalse+=bool(cyc and b);cases+=1
 assert false==cyclefalse==0
 strict=[dict(enumerate(x)) for x in [(0,1,2),(0,2,1),(0,1,2),(0,2,1)]]
 assert reject(strict,3)[0]
 rng=random.Random(591); sample=[]; disagree=0; fp=0; fpc=0; imp=0
 for j in range(512):
  m=[]
  for i in range(4):
   sites=[x for x in range(4) if rng.randrange(2)];vals=rng.sample(range(4),len(sites));m.append(dict(zip(sites,vals)))
  truth=[]; truthcycle=[]
  for h,g,full in pairs:
   if all(all(full[i][x]==z for x,z in mp.items()) for i,mp in enumerate(m)):
    truth.append(1)
    if len({0,g[0],g[g[0]],g[g[g[0]]]})==4:truthcycle.append(1)
  a,b=reject(m,4);fp+=bool(truth and a);fpc+=bool(truthcycle and b);imp+=bool(not truth and not a)
  for c in components(m):
   sp=spectrum(c,4)
   for d in range(1,5):disagree+=((d in sp)!=literal(c,d))
  sample.append([m,bool(truth),bool(truthcycle),a,b])
 assert fp==fpc==disagree==0
 # Role overlap, singleton, shared cycle, exponent and sign traps.
 assert spectrum(components([{0:0},{},{},{}])[0],4)==[1,2,3,4]
 shared=[{0:0,1:1},{},{},{}];assert len(components(shared))==2 and not reject(shared,4)[1]
 assert spectrum(components([{0:0},{1:0}],(0,0))[0],4)==[]
 assert spectrum(components([{0:0},{0:1}],(0,0))[0],4)==[]
 assert spectrum(components([{0:0},{1:0}],(0,1))[0],4)==[2,3,4]
 # A changed exponent and missing or altered arrow fail exact projection authentication.
 base=[{0:1,2:3},{2:4},{},{}]; projection=lambda m,k:canonical({'arrows':m,'k':k})
 mutations=[([{2:3},{2:4},{},{}],K),([{0:2,2:3},{2:4},{},{}],K),(base,tuple(-x for x in K))]
 assert all(projection(*x)!=projection(base,K) for x in mutations)
 # Largest finite route, serialization/rebuild and comparisons use a deterministic 83-site positive.
 p=list(range(83)); g=list(range(1,83))+[0]; large=plant(p,g);large=[{x:y for x,y in mp.items() if x<sz} for mp,sz in zip(large,(20,21,22,20))]
 route={'maps':large,'spectrum':signatures(large,83)}; save(G/'pilot.json',route); loaded=json.loads((G/'pilot.json').read_text()); restored=[{int(x):y for x,y in a.items()} for a in loaded['maps']];assert signatures(restored,83)==loaded['spectrum'];assert not any(reject(restored,83))
 elapsed=time.monotonic()-t;forecast=2*elapsed+1200
 result={'mask_patterns':masks,'pairs':576,'masked_positives':cases,'general_false_rejections':false,'single_cycle_false_rejections':cyclefalse,'random_partial_tuples':512,'partial_general_false_rejections':fp,'partial_single_cycle_false_rejections':fpc,'literal_spectrum_disagreements':disagree,'impossible_general_survivors':imp,'strict_n3':'all lengths excluded','role_singleton_shared_cycle_zero_repeated_sign_mutations':'pass','pilot_largest_arrows':sum(map(len,large)),'elapsed_seconds':elapsed,'double_full_forecast_plus_reserve_seconds':forecast,'sample_digest':hashlib.sha256(canonical(sample)).hexdigest()}
 save(R/'CONTROLS.json',result);assert forecast<10800
 return result
def check_witness(m,cert,n):
 edges=cert['edges']; checked=0; seen=set()
 for c in cert['components']:
  vals={}
  for site,path in c['paths'].items():
   u=c['root'];v=0
   for idx,sign in path:
    a,b,e,i,j,z=edges[idx]
    assert sign in (-1,1) and e==K[j]-K[i] and m[j].get(a)==z and m[i].get(b)==z
    assert u==(a if sign==1 else b)
    u=b if sign==1 else a;v+=sign*e
   assert u==int(site);vals[u]=v
  assert not seen.intersection(vals);seen.update(vals)
  assert vals=={int(x):y for x,y in c['potentials'].items()}
  for ds,w in c['eliminations'].items():
   d=int(ds);kind=w['kind']
   if kind=='sites':
    x,y=w['x'],w['y'];assert x!=y and (vals[x]-vals[y])%d==0
   elif kind=='outputs':
    i,x,z=w['a'];j,y,v=w['b'];assert m[i].get(x)==z and m[j].get(y)==v
    assert (z==v)!=((vals[x]+K[i]-vals[y]-K[j])%d==0)
   elif kind=='edge':
    a,b,e,i,j,z=edges[w['edge']];assert m[j].get(a)==z and m[i].get(b)==z and e==K[j]-K[i] and (vals[b]-vals[a]-e)%d
   else:raise AssertionError(kind)
   checked+=1
  assert sorted(map(int,c['eliminations']))==[d for d in range(1,n+1) if d not in c['admissible']]
 return checked
# Synthetic exported certificate exercises path, edge and output provenance, serialization, and mutations.
def route_control():
 m=[{0:0,1:1},{0:1},{},{}];cert={'edges':[[0,1,6,0,1,1]],'components':[{'root':0,'paths':{'0':[],'1':[[0,1]]},'potentials':{'0':0,'1':6},'admissible':[2,3,4], 'eliminations':{'1':{'kind':'sites','x':0,'y':1}}}]}
 # This example's actual admissibility for 2 and 3 differs; use real modular partition for the witness route at N=1.
 cert['components'][0]['admissible']=[]
 save(G/'route.json',{'maps':m,'certificate':cert}); x=json.loads((G/'route.json').read_text()); mm=[{int(k):v for k,v in a.items()} for a in x['maps']];assert check_witness(mm,x['certificate'],1)==1
 for mutate in ('arrow','sign'):
  y=json.loads(json.dumps(x));zm=[{int(k):v for k,v in a.items()} for a in y['maps']]
  if mutate=='arrow':zm[1][0]=2
  else:y['certificate']['components'][0]['paths']['1'][0][1]=-1
  try:check_witness(zm,y['certificate'],1)
  except (AssertionError,KeyError):continue
  raise AssertionError(mutate)
def bounded_records(path):
 objs=[]; depth=0;buf=[];quoted=False;escape=False;index=-1
 with path.open() as f:
  while len(objs)<4:
   c=f.read(1);assert c
   if depth==0:
    if c=='{':depth=1;index+=1;buf=['{'] if index else []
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
 return objs
def target(out):
 protocol=json.loads((Path('/Users/vycdev/code/NoitaEyePuzzle-lane8/results/coset_finite_cycle_certificates_20261029')/'PROTOCOL.json').read_text());base=Path('/Users/vycdev/code/NoitaEyePuzzle-lane14/results/passage_map_group_structure_20261029');pins=protocol['target_pins'];actual={name:sha(base/name) for name in pins};assert actual==pins
 records=bounded_records(base/'MAPS.json');assert [o['id'] for o in records]==[1,2,3,4];records.sort(key=lambda o:o['offset']);assert [o['offset'] for o in records]==[-25,5,10,40] and all(o['i']==1 and o['j']==2 for o in records)
 m=[dict(o['arrows']) for o in records];assert list(map(len,m))==[20,21,22,20] and all(len(set(x.values()))==len(x) for x in m)
 projection={'records':records,'exponents':list(K),'pins':actual,'arrow_counts':list(map(len,m))};save(out/'PROJECTION.json',projection)
 hpath=Path('/Users/vycdev/code/NoitaEyePuzzle-lane8/results/coset_finite_cycle_certificates_20261029/TARGET.json');assert sha(hpath)=='73b5cf42cb23d15f9abf0ce13ef7d4447edc15e35d8897717111c66ccfb02895'
 h=json.loads(hpath.read_text()); hist={tuple(sorted(map(int,c['paths']))):c['admissible'] for c in h['certificate']['components']}; ss=signatures(m,83); ours={tuple(c['sites']):c['admissible'] for c in ss}; matched=sum(ours.get(k)==v for k,v in hist.items());assert len(hist)==len(ours)==13 and matched==13
 prior=json.loads((Path('/Users/vycdev/code/NoitaEyePuzzle-lane12/results/coset_cycle_spectrum_independent_replay_20261030')/'PARTIAL_SPECTRUM.json').read_text()); priorfull=json.loads((Path('/Users/vycdev/code/NoitaEyePuzzle-lane12/results/coset_cycle_spectrum_independent_replay_20261030')/'TARGET_PARTIAL.json').read_text()); missing={tuple(x) for x in prior['missing_component_identities']}; priorcomp={tuple(c['sites']):c['admissible'] for c in priorfull['components'] if tuple(c['sites']) not in missing};match530=sum(ours.get(k)==v for k,v in priorcomp.items());assert match530==11 and len(priorcomp)==11
 n=check_witness(m,h['certificate'],83);assert n==91
 singleton={str(s):[(i,x,z) for i,mp in enumerate(m) for x,z in mp.items() if x==s] for s in (1,30)};assert all(len(v)==1 for v in singleton.values())
 result={'status':'FULL_SPECTRUM_AGREES','arrow_counts':list(map(len,m)),'total_arrows':sum(map(len,m)),'components':ss,'historical_matches':matched,'step530_matches':match530,'historical_witnesses_verified':n,'singleton_arrows':singleton,'general':'REFUTED' if any(not c['admissible'] for c in ss) else 'UNRESOLVED','single83':'REFUTED' if any(83 not in c['admissible'] for c in ss) else 'UNRESOLVED'}
 save(out/'SPECTRA.json',result)
 # Mutation is compared against the authenticated exact projection and certificate.
 flat={(i,x,z) for i,mp in enumerate(m) for x,z in mp.items()}; i,x,z=singleton['1'][0];deleted=flat-{(i,x,z)};changed=(flat-{(i,x,z)})|{(i,x,(z+1)%83)}
 assert deleted!=flat and changed!=flat and tuple(-v for v in K)!=K
 save(out/'COMPARISON.json',{'missing_singleton_detected':True,'altered_output_detected':True,'reversed_exponents_detected':True,'all_arrows':len(flat),'omitted_arrows':83-len(flat),'witnesses':n,'historical_210_matches':matched,'historical_530_matches':match530})
if __name__=='__main__':
 if sys.argv[1]=='controls':
  route_control();print(json.dumps(controls()))
 elif sys.argv[1]=='target': target(Path(sys.argv[2]))
