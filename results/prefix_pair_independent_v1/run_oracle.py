import importlib.util,itertools,json,random,sys

ROOT='results/prefix_pair_independent_v1'
def load_candidate():
 spec=importlib.util.spec_from_file_location('candidate_frozen',ROOT+'/candidate_frozen.py')
 mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod);return mod

def rotate_update(deck,q):
 # Literal complete-deck operation: reverse positions 0..q, then rotate right one.
 rev=tuple(reversed(deck[:q+1]))+deck[q+1:]
 return rev[-1:]+rev[:-1]

def literal_oracle(n,cipher,pair,domains,initial_pairs=None):
 starts=sorted(set((a,b) for a in range(n) for b in range(n) if a!=b)) if initial_pairs is None else sorted(set(tuple(x) for x in initial_pairs))
 starts=set(starts);supported_starts=set();rank_supported=[set() for _ in cipher]
 choices=[sorted(set(d)) for d in domains]
 for deck0 in itertools.permutations(range(n)):
  pos0={label:i for i,label in enumerate(deck0)};start=(pos0[pair[0]],pos0[pair[1]])
  if start not in starts:continue
  for ranks in itertools.product(*choices):
   deck=deck0;valid=True
   for i,(c,q) in enumerate(zip(cipher,ranks)):
    pos={label:j for j,label in enumerate(deck)}
    if c==pair[0]:ok=(q==pos[pair[0]])
    elif c==pair[1]:ok=(q==pos[pair[1]])
    else:ok=(q!=pos[pair[0]] and q!=pos[pair[1]])
    if not ok:valid=False;break
    deck=rotate_update(deck,q)
   if valid:
    supported_starts.add(start)
    for i,q in enumerate(ranks):rank_supported[i].add(q)
 return {'status':'FEASIBLE_PAIR' if supported_starts else 'INFEASIBLE_PAIR',
  'initial_pairs_supported':[list(x) for x in sorted(supported_starts)],
  'rank_supports':[sorted(x) for x in rank_supported]}

def check_case(candidate,case):
 n,cipher,pair,domains,initial=case
 got=candidate.solve_pair(n,cipher,pair,domains,initial_pairs=initial,transition_cap=2_000_000)
 want=literal_oracle(n,cipher,pair,domains,initial)
 for key in ('status','initial_pairs_supported','rank_supports'):
  if got.get(key)!=want[key]:raise RuntimeError(('oracle mismatch',case,key,got.get(key),want[key]))
 if got.get('partial_support_discarded') is not False:raise RuntimeError(('complete case marked partial',got))
 return got,want

def plant_case(rng):
 n=4;pair=(0,3);deck=list(range(n));rng.shuffle(deck);initial=tuple(next(i for i,x in enumerate(deck) if x==p) for p in pair)
 cipher=[];domains=[];ranks=[]
 for _ in range(5):
  q=rng.randrange(n);cipher.append(deck[q]);domains.append([q]);ranks.append(q);deck=rotate_update(tuple(deck),q)
 return (n,cipher,pair,domains,[initial]),initial,ranks

def main():
 if sys.flags.optimize:raise RuntimeError('optimized Python forbidden')
 c=load_candidate()
 fixed=[
  (2,[],(0,1),[],None),
  (3,[2],(0,1),[[1]],None),
  (3,[0,0,2,0,1,2],(0,1),[[2,0,1],[1,0],[2],[2,1,0],[2,0],[1,2]],None),
  (4,[1,3,1,0,2],(2,0),[[3,2],[0,2,1],[2,1],[0,3,1],[1,0]],[ (1,3),(2,0),(3,1) ]),
  (3,[1,2,0],(0,1),[[2],[0,1],[1,2]],[(1,2)]),
  (3,[0],(0,1),[[1]],[(0,1)]),
  (3,[2],(0,1),[[0,1]],[(0,1)]),
  (2,[0,1,0,1],(0,1),[[0,1],[0,1],[0,1],[0,1]],None),
 ]
 results=[]
 for case in fixed:results.append(check_case(c,case)[0])
 seed=681205;rng=random.Random(seed);random_count=40
 for _ in range(random_count):
  n=rng.randrange(2,5);pair=tuple(rng.sample(range(n),2));length=rng.randrange(0,5)
  cipher=[rng.randrange(n) for _ in range(length)]
  domains=[]
  for _i in range(length):
   vals=[q for q in range(n) if rng.randrange(2)]
   domains.append(vals)
  initial=None
  if rng.randrange(2):
   allp=[(a,b) for a in range(n) for b in range(n) if a!=b]
   rng.shuffle(allp);initial=allp[:rng.randrange(0,min(5,len(allp))+1)]
  results.append(check_case(c,(n,cipher,pair,domains,initial))[0])
 # A literal full-deck path must be included in all event-local supports.
 plant,plant_initial,plant_ranks=plant_case(random.Random(202606))
 planted_result,_=check_case(c,plant)
 if list(plant_initial) not in planted_result['initial_pairs_supported']:raise RuntimeError('planted initial pair omitted')
 for i,q in enumerate(plant_ranks):
  if q not in planted_result['rank_supports'][i]:raise RuntimeError(('planted rank omitted',i,q))
 # Cap is UNKNOWN and cannot leak partial/complete claims.
 cap_case=(3,[2,0,1],(0,1),[[0,1,2],[0,1,2],[0,1,2]],None)
 capped=c.solve_pair(*cap_case,transition_cap=1)
 if capped.get('status')!='UNKNOWN_CAP' or capped.get('initial_pairs_supported')!=[] or capped.get('rank_supports')!=[] or capped.get('partial_support_discarded') is not True:
  raise RuntimeError(('cap semantics incorrect',capped))
 out={'status':'PASS','seed':seed,'fixed_cases':len(fixed),'random_cases':random_count,'oracle_cases':len(fixed)+random_count+1,
  'physical_planted_path':'PASS','cap_unknown_empty_supports':'PASS','case_result_counts':{
   'feasible':sum(x['status']=='FEASIBLE_PAIR' for x in results),'infeasible':sum(x['status']=='INFEASIBLE_PAIR' for x in results)},
  'oracle':'Enumerated every full deck permutation consistent with initial pair support and every rank sequence from event domains; simulated literal prefix-reverse then right-rotate on the complete deck. At each observation tracked-label emission required q at that tracked card; every other ciphertext label required q distinct from both tracked positions.',
  'scope':'Synthetic only; exact pair relaxation with all nontracked observations treated as anonymous nonemissions. No Eye/input/corpus/private data.'}
 with open(ROOT+'/result.json','w',encoding='utf-8',newline='\n') as f:json.dump(out,f,indent=2);f.write('\n')
 print(json.dumps(out,indent=2))
if __name__=='__main__':main()
