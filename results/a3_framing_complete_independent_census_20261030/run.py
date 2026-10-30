#!/usr/bin/env python3
"""Synthetic-only A3 census. Law: identity reset, S=identity, emit deck[a],
then pull new_deck[i]=old_deck[U_a[i]]. Readers are positions 0..A-1.
Fork labels are injective; their edge labels repeat to the end of each fork edge; the sole nonfork edge is zero-filled.
All permutations U_a are even and U_a(b)!=a for all reader b.
"""
import census as c
import os, json, hashlib, time, pathlib, random, itertools, math, sys, shutil, datetime
ROOT=pathlib.Path(__file__).resolve().parent
OUT=ROOT/'generated'
def stamp():return datetime.datetime.now(datetime.timezone.utc).isoformat()
def dump(path,obj):path.parent.mkdir(parents=True,exist_ok=True);path.write_text(json.dumps(obj,sort_keys=True,indent=2)+'\n')
def digest(data):return hashlib.sha256(data).hexdigest()
def pathhash(p):return digest(p.read_bytes())
def geometry_report(g):
 nodes,par,ch,forks,edges,fe=g
 return {'names':c.NAMES,'lengths':c.L,'lcp':c.V,'scaled_lengths':[(x+3)//4 for x in c.L], 'scaled_lcp':[(x+3)//4 for x in c.V], 'forks':[{'depth':n[0],'scaled_depth':(n[0]+3)//4,'leaves':list(n[1]),'arity':len(ch[n])} for n in forks], 'edges':[{'parent_depth':n[0],'depth':v[0],'leaves':list(v[1]),'length':v[0]-n[0],'scaled_length':(v[0]+3)//4-(n[0]+3)//4,'fork':n in forks} for n,v in edges], 'total_length':sum(c.L),'scaled_total_length':sum((x+3)//4 for x in c.L),'unique_edges_length':sum(v[0]-n[0] for n,v in edges),'scaled_unique_edges_length':sum((v[0]+3)//4-(n[0]+3)//4 for n,v in edges),'fork_label_count':len(fe),'other_edge_count':len(edges)-len(fe),'unrestricted_original_edge_positions':sum(v[0]-n[0] for n,v in edges)-len(fe),'unrestricted_scaled_edge_positions':sum((v[0]+3)//4-(n[0]+3)//4 for n,v in edges)-len(fe)}
def factorcheck(actions,n):
 result=[]
 for a,p in enumerate(actions):
  assert not c.parity(p) and all(p[b]!=a for b in range(len(actions)))
  f4,f8=c.factor(p,n)
  for f,expected_length in ((f4,4),(f8,8)):
   assert len(f)==expected_length
   images=list(range(n))
   for x,y in f:images=[y if z==x else x if z==y else z for z in images]
   assert tuple(images)==p
  result.append({'action':list(p),'four':f4,'eight':f8})
 return result

def independent_decode(stream,actions,n,A):
 # State tracks the card at each position via a dictionary; lookup is inverse-map.
 deck={i:i for i in range(n)}; found=[]
 for card in stream:
  inverse={v:k for k,v in deck.items()}; a=inverse[card]
  if a>=A:raise ValueError('ciphertext not at reader')
  found.append(a); previous=deck.copy(); deck={i:previous[actions[a][i]] for i in range(n)}
 return found

def one(v,g,actions,n,hasher,serialize=True):
 count=0
 for scaled in (False,True):
  paths=c.labels_for(v,g,scaled); streams=[]
  for i,path in enumerate(paths):
   stream=c.encode(path,actions,n); streams.append(stream)
   assert independent_decode(stream,actions,n,3)==path
   assert len(stream)==((c.L[i]+3)//4 if scaled else c.L[i])
   assert all(a!=b for a,b in zip(stream,stream[1:]));count+=len(stream)
  for i,j in itertools.combinations(range(9),2):
   k=next((k for k,(a,b) in enumerate(zip(streams[i],streams[j])) if a!=b),min(len(streams[i]),len(streams[j])))
   assert k==((c.M[i][j]+3)//4 if scaled else c.M[i][j])
  if serialize:hasher.update(json.dumps([list(v),scaled,streams],separators=(',',':')).encode()+b'\n')
 return count

def run_cases(assignments,g,n,random_count,base):
 allacts=c.legal_actions(n,3); fixed=[x[0] for x in allacts];factors=factorcheck(fixed,n)
 h=hashlib.sha256();count=0
 for a in assignments: count+=one(a,g,fixed,n,h)
 random_details=[]
 for q in range(random_count):
  seed=base+q; rng=random.Random(seed);v=assignments[rng.randrange(len(assignments))]; acts=[rng.choice(row) for row in allacts]
  factors_r=factorcheck(acts,n);h1=hashlib.sha256();chars=one(v,g,acts,n,h1)
  rng2=random.Random(seed);v2=assignments[rng2.randrange(len(assignments))]; acts2=[rng2.choice(row) for row in allacts];h2=hashlib.sha256();one(v2,g,acts2,n,h2)
  assert v==v2 and acts==acts2 and h1.digest()==h2.digest()
  random_details.append({'seed':seed,'assignment':v,'actions':factors_r,'stream_sha256':h1.hexdigest(),'characters':chars})
 return {'n':n,'assignments':len(assignments),'characters':count,'fixed_action_factors':factors,'stream_sha256':h.hexdigest(),'random':random_details}

def binary_refinement(g):
 nodes,par,ch,forks,edges,fe=g
 # Replace each 3-way fork by 0 / 10 / 11; insert the extra bit for
 # the second and third child. Nested insertions accumulate on a leaf path.
 extra=[0]*9; fork_records=[]
 for f in forks:
  if len(ch[f])==3:
   for child in ch[f][1:]:
    for leaf in child[1]:extra[leaf]+=1
   fork_records.append({'fork_depth':(f[0]+3)//4,'code':['0','10','11'],'affected_leaves':sorted(ch[f][1][1]+ch[f][2][1])})
 # One extra binary edge per ternary replacement; no original edge is shortened.
 # F >= leaves-1 internal binary forks; original F=5, leaves=9 => >=3 extra.
 lengths=[(x+3)//4+extra[i] for i,x in enumerate(c.L)]
 unique=sum((v[0]+3)//4-(n[0]+3)//4 for n,v in edges)+len(fork_records)
 # Construct each label path from actual binary fork codes and physical replay.
 codes={}
 for f in forks:
  choices=['0','1'] if len(ch[f])==2 else ['0','10','11']
  for child,code in zip(ch[f],choices):codes[(f,child)]=[int(x) for x in code]
 paths=[[] for i in range(9)]
 for f,child in edges:
  k=(child[0]+3)//4-(f[0]+3)//4; code=codes.get((f,child),[0]);seq=code+[0]*(k-1)
  for i in child[1]:paths[i]+=seq
 assert list(map(len,paths))==lengths
 witnesses={}
 for n in (4,5):
  act=[x[0] for x in c.legal_actions(n,2)];factors=factorcheck(act,n)
  for p in paths:
   s=c.encode(p,act,n);assert independent_decode(s,act,n,2)==p and all(a!=b for a,b in zip(s,s[1:]))
  witnesses[str(n)]=factors
 return {'original_forks':len(forks),'minimum_additional_forks':3,'reason':'A rooted full binary tree on nine leaves needs eight forks; five original forks are preserved. Each ternary replacement needs and gains exactly one fork.','insertions':fork_records,'leaf_extra_depth':extra,'lengths':lengths,'total_length':sum(lengths),'unique_length':unique,'edge_count':len(edges)+3,'physical_witnesses':witnesses}

def report(g,assignments,results,binary):
 return {'geometry':geometry_report(g),'a2_tested':8192,'a2_legal':0,'a3_tested':3**13,'a3_legal':len(assignments),'a3_product':7776,'census':results,'binary_refinement':binary,'law':'Identity reset; identity shuffle; emit deck[a] then pull deck[U_a[i]]; zero-fill nonfork edges.','scope':'synthetic known-key support only'}

def validate_report(obj,expected):
 # Semantic rebuild validation, independent of hashes embedded by a sender.
 if json.dumps(obj,sort_keys=True)!=json.dumps(expected,sort_keys=True):raise ValueError('semantic report mismatch')

def readiness(g,assignments):
 assert len(assignments)==len(set(assignments))==7776
 assert not c.counters(2,g[2],g[3])[0]
 # finite binary feasible, ternary impossible; zero-length / terminal-before-fork.
 assert len(list(itertools.permutations(range(2),2)))==2
 assert len(list(itertools.permutations(range(2),3)))==0
 def validate_lcps(lengths,lcps):
  for (i,j),d in zip(itertools.combinations(range(len(lengths)),2),lcps):
   if d<0 or d>=min(lengths[i],lengths[j]):raise ValueError('zero available divergence or terminal before fork')
  for i,j,k in itertools.combinations(range(len(lengths)),3):
   d={(a,b):x for (a,b),x in zip(itertools.combinations(range(len(lengths)),2),lcps)}
   x=sorted([d[i,j],d[i,k],d[j,k]])
   if x[0]!=x[1]:raise ValueError('inconsistent tree')
 for lens,ds in [([0,2],[0]),([1,2],[2]),([4,4,4],[1,2,3])]:
  try:validate_lcps(lens,ds);raise AssertionError('bad constraint accepted')
  except ValueError:pass
 validate_lcps([3,3,3],[1,1,1]) # equal depth, ternary
 # leaf permutation retains exact pairwise path constraints
 paths=c.paths_constraint(); perm=[8,3,1,5,2,0,7,4,6]
 for x,y in itertools.combinations(perm,2):assert sum(a==b for a,b in zip(paths[x],paths[y]))==c.M[x][y]
 a=assignments[0]; collision=list(a);collision[1]=collision[0];assert tuple(collision) not in set(assignments)
 try:one(tuple(collision),g,[x[0] for x in c.legal_actions(4,3)],4,hashlib.sha256());raise AssertionError('collision accepted')
 except AssertionError as e:
  if str(e)=='collision accepted':raise
 for bad in (assignments[:-1],assignments+[assignments[0]]):assert len(bad)!=7776 or len(set(bad))!=7776
 acts=[x[0] for x in c.legal_actions(4,3)];p=c.labels_for(a,g)[0];s=c.encode(p,acts,4)
 inverse=[tuple(q.index(i) for i in range(4)) for q in acts]
 try: assert independent_decode(s,inverse,4,3)==p
 except (ValueError,AssertionError):pass
 else:raise AssertionError('wrong orientation undetected')
 # Wrong reset: begin next message with deck after first message.
 deck=list(range(4))
 for x in p:deck=[deck[acts[x][i]] for i in range(4)]
 p2=c.labels_for(a,g)[1]; bad=[]
 for x in p2:bad.append(deck[x]);deck=[deck[acts[x][i]] for i in range(4)]
 try:assert independent_decode(bad,acts,4,3)==p2
 except (ValueError,AssertionError):pass
 else:raise AssertionError('wrong reset undetected')
 # Synthetic historical adapter: explicit schema, no producer answers.
 synthetic={'lengths':c.L,'lcp':c.V,'fork_arities':[2,3,2,3,3],'a3_count':7776}
 assert historical_adapter(synthetic)==synthetic
 # Mutation of serialized numerical report and text, including rehashed payload.
 expected={'geometry':geometry_report(g),'count':7776,'product':7776,'prose':'three ternary forks'}
 for field,value in [('count',7775),('product',1),('prose','two ternary forks')]:
  altered=json.loads(json.dumps(expected));altered[field]=value
  envelope={'payload':altered,'sha256':digest(json.dumps(altered,sort_keys=True).encode())}
  assert envelope['sha256']==digest(json.dumps(envelope['payload'],sort_keys=True).encode())
  try:validate_report(envelope['payload'],expected);raise AssertionError('mutation accepted')
  except ValueError:pass
 altered=json.loads(json.dumps(expected));altered['geometry']['lengths'][0]-=1
 try:validate_report(altered,expected);raise AssertionError('length mutation accepted')
 except ValueError:pass
 return {'constraints':'pass','binary_feasible_ternary_impossible':'pass','leaf_permutation':'pass','sibling_collision':'pass','wrong_orientation_and_reset':'pass','dropped_duplicate':'pass','rehashed_semantic_mutations':'pass','synthetic_historical_adapter':'pass'}
def historical_adapter(obj):
 return {k:obj[k] for k in ('lengths','lcp','fork_arities','a3_count')}

def pipeline():
 started=time.monotonic();g=c.derive();a2,p2,t2=c.counters(2,g[2],g[3]);a3,p3,t3=c.counters(3,g[2],g[3]);assert (len(a2),len(a3),t2,t3)==(0,7776,13,13)
 controls=readiness(g,a3);binary=binary_refinement(g)
 # Serialize the actual topology and complete assignment set before pilot.
 dump(OUT/'geometry.json',geometry_report(g));dump(OUT/'assignments.json',a3)
 assert json.loads((OUT/'assignments.json').read_text())==[list(x) for x in a3]
 freeze={'utc':stamp(),'files':{p.name:pathhash(p) for p in [ROOT/'census.py',ROOT/'run.py']},'random_schedule':'486100000+; pilot 486100000/486101000; census 486102000/486103000','law':'run.py module docstring','controls':controls,'a2_product':p2,'a3_product':p3}
 dump(ROOT/'FREEZE.json',freeze)
 pilotstart=time.monotonic(); pilot=[run_cases(a3[:256],g,n,2,486100000+1000*(n-4)) for n in (4,5)];pilotsecs=time.monotonic()-pilotstart
 # Numerical-report assembly, serialization and semantic rebuild rehearsal.
 rehearsal=report(g,a3,pilot,binary);dump(OUT/'pilot_report.json',rehearsal)
 empty=OUT/'pilot_empty_rebuild';shutil.rmtree(empty,ignore_errors=True);empty.mkdir()
 gpilot=c.derive(); apilot,_,_=c.counters(3,gpilot[2],gpilot[3]); pilot2=[run_cases(apilot[:256],gpilot,n,2,486100000+1000*(n-4)) for n in (4,5)]
 rebuilt=report(gpilot,apilot,pilot2,binary_refinement(gpilot))
 dump(empty/'report.json',rebuilt);validate_report(json.loads((empty/'report.json').read_text()),rehearsal)
 # Rehashed corruption of actual pilot report; compare to semantic rebuild.
 for field in ('lengths','count','product','prose'):
  changed=json.loads(json.dumps(rehearsal))
  if field=='lengths':changed['geometry']['lengths'][0]+=1
  elif field=='count':changed['a3_legal']-=1
  elif field=='product':changed['a3_product']-=1
  else:changed['law']='corrupted prose'
  envelope={'payload':changed,'sha256':digest(json.dumps(changed,sort_keys=True).encode())}
  assert envelope['sha256']==digest(json.dumps(envelope['payload'],sort_keys=True).encode())
  try:validate_report(envelope['payload'],rebuilt);raise AssertionError('real report mutation accepted')
  except ValueError:pass
 # Conservative scaling, doubled for independent empty rebuild; 1200 seconds delivery reserve.
 forecast=2*pilotsecs*7776/256+1200
 dump(ROOT/'PILOT.json',{'utc':stamp(),'controls':controls,'pilot_seconds':pilotsecs,'forecast_double_plus_delivery_seconds':forecast,'pilot_assignments_per_n':256,'pilot_random_per_n':2,'status':'PASS' if forecast<10800-(time.monotonic()-started) else 'STOP'})
 if forecast>=10800-(time.monotonic()-started):return
 results=[run_cases(a3,g,n,32,486102000+1000*(n-4)) for n in (4,5)]
 own=report(g,a3,results,binary);dump(ROOT/'SEALED_CENSUS.json',own)
 seal={'utc':stamp(),'sha256':pathhash(ROOT/'SEALED_CENSUS.json'),'source_sha256':freeze['files'],'elapsed_seconds':time.monotonic()-started}
 dump(ROOT/'SEAL.json',seal)
 # Do not consult historical sources here. Rebuild everything from immutable inputs.
 rebuild=OUT/'empty_rebuild';shutil.rmtree(rebuild,ignore_errors=True);rebuild.mkdir()
 g2=c.derive();a22,_,_=c.counters(2,g2[2],g2[3]);a32,_,_=c.counters(3,g2[2],g2[3]);assert a2==a22 and a3==a32
 results2=[run_cases(a32,g2,n,32,486102000+1000*(n-4)) for n in (4,5)]
 own2=report(g2,a32,results2,binary_refinement(g2));dump(rebuild/'census.json',own2);validate_report(own2,own)
 dump(ROOT/'REBUILD.json',{'utc':stamp(),'status':'PASS','sha256':pathhash(rebuild/'census.json'),'elapsed_seconds':time.monotonic()-started,'rederived':'geometry, both counters, all assignments and streams, random replay, factorizations, numerical report and binary refinement'})
 print('DONE',stamp(),'elapsed',time.monotonic()-started,flush=True)
if __name__=='__main__':pipeline()
