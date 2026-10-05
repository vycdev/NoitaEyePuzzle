import importlib.util, itertools, json, random, sys, traceback
from collections import defaultdict

if sys.flags.optimize != 0: raise RuntimeError('optimized Python forbidden for this audit')
ROOT='results/variable_unit_lazy_domains_independent_v2'
def load(name):
    spec=importlib.util.spec_from_file_location(name, f'{ROOT}/{name}_frozen.py')
    mod=importlib.util.module_from_spec(spec); spec.loader.exec_module(mod); return mod
new=load('candidate'); old=load('baseline')

def substrings(s,m):
    return {s[i:j] for i in range(len(s)) for j in range(i+1,min(len(s),i+m)+1)}

def direct_label_feasible(label,unit,bodies,texts,m):
    if not 1 <= len(unit) <= m: return False
    for body,text in zip(bodies,texts):
        if label not in body: continue
        def walk(i,pos):
            if i==len(body): return True
            choices=(unit,) if body[i]==label else tuple(substrings(text[pos:],m))
            return any(text.startswith(x,pos) and walk(i+1,pos+len(x)) for x in choices)
        if not any(walk(0,start) for start in range(len(text)+1)): return False
    return True

def domain_fixture(bodies,texts,m):
    indexes={s:new.occurrence_index(s,m) for s in set(texts)}
    rows=[]
    for b in bodies:
        row=defaultdict(list)
        for i,c in enumerate(b):row[c].append(i)
        rows.append(dict(row))
    pred,metrics=new.make_unit_predicate(bodies,texts,m,indexes,rows)
    labels=sorted({c for b in bodies for c in b})
    count=0
    candidates=set().union(*(substrings(t,m) for t in texts))
    candidates|={'x','xx','xxx','z','zz'}
    for c in labels:
        for u in sorted(candidates):
            a=pred(c,u); b=direct_label_feasible(c,u,bodies,texts,m)
            if a!=b: raise AssertionError(('domain mismatch',bodies,texts,m,c,u,a,b))
            count+=1
    # Explicit cache behavior
    before=metrics['lazy_domain_cache_hits']; pred(labels[0],next(iter(candidates))); pred(labels[0],next(iter(candidates)))
    if metrics['lazy_domain_cache_hits']<=before: raise AssertionError('memo cache not exercised')
    return count

def brute_chain(indices,positions,width,body_len,source_len,maxw):
    def rec(step,last):
        if step==len(indices):
            return last+width+(body_len-indices[-1]-1)<=source_len
        gap=indices[step]-indices[step-1]-1
        return any(width+gap<=p-last<=width+maxw*gap and rec(step+1,p) for p in positions)
    if not indices: return True
    return any(p>=indices[0] and rec(1,p) for p in positions)

chain_cases=0
for body_len in range(1,6):
  for indices in itertools.combinations(range(body_len), min(body_len,3)):
    for source_len in range(0,8):
      for positions in itertools.combinations(range(source_len), min(source_len,3)):
        for width in (1,2,3):
          for maxw in (1,2,3):
            got=new.chain_possible(indices,list(positions),width,body_len,source_len,maxw)
            ref=brute_chain(indices,positions,width,body_len,source_len,maxw)
            if got!=ref: raise AssertionError(('chain mismatch',indices,positions,width,body_len,source_len,maxw,got,ref))
            chain_cases+=1

def oracle(bodies,texts,m):
    labels=sorted({c for b in bodies for c in b})
    cand=sorted(set().union(*(substrings(t,m) for t in texts)))
    if any(not cand for _ in labels): return False
    chosen={}
    def visit(k):
        if k==len(labels):
            return all(any(''.join(chosen[c] for c in b) in t for t in [texts[i]]) for i,b in enumerate(bodies))
        c=labels[k]
        for u in cand:
            chosen[c]=u
            if visit(k+1): return True
        chosen.pop(c,None); return False
    return visit(0)

rng=random.Random(20261005)
# Fixed targeted fixtures: absent label in body, duplicate/homophone, width/end fit.
fixtures=[
 ([[0,1,0],[1,0]],['abacaba','babaca'],3),
 ([[0,0],[1,0,1]],['xyxy','yxyx'],2),
 ([[0,1,2]],['abcdefghi'],3),
 ([[0,1],[1,0]],['ab','ba'],1),
 ([[0,1,0]],['abxaba'],3),
 ([[0,0,0]],['ababab'],2),
]
domain_total=0
solver_cases=[]
for case in fixtures: domain_total += domain_fixture(*case); solver_cases.append(case)
for z in range(120):
    m=1+rng.randrange(3); nb=1+rng.randrange(3)
    bodies=[];texts=[]
    for _ in range(nb):
        n=1+rng.randrange(5)
        bodies.append([rng.randrange(3) for _ in range(n)])
        texts.append(''.join(rng.choice('abc') for _ in range(rng.randrange(1,9))))
    case=(bodies,texts,m); domain_total += domain_fixture(*case); solver_cases.append(case)

solver_results=[]
for i,(bodies,texts,m) in enumerate(solver_cases):
    truth=oracle(bodies,texts,m)
    nr=new.solve(bodies,texts,max_unit_length=m,node_cap=100000)
    oldr=old.solve(bodies,texts,max_unit_length=m,node_cap=100000)
    if nr['status']=='UNKNOWN_NODE_CAP' or oldr['status']=='UNKNOWN_NODE_CAP':
        solver_results.append({'i':i,'truth':truth,'candidate':nr['status'],'baseline':oldr['status']}); continue
    if (nr['status']=='MATCHED_FINITE_SOURCE') != truth: raise AssertionError(('candidate oracle mismatch',i,bodies,texts,m,nr,truth))
    if (oldr['status']=='MATCHED_FINITE_SOURCE') != truth: raise AssertionError(('baseline oracle mismatch',i,bodies,texts,m,oldr,truth))
    if nr['status']!=oldr['status']: raise AssertionError(('baseline status mismatch',i,nr['status'],oldr['status']))
    if nr['status']=='MATCHED_FINITE_SOURCE': new.verify(bodies,texts,nr,m); old.verify(bodies,texts,oldr,m)
    solver_results.append({'i':i,'truth':truth,'candidate':nr['status'],'baseline':oldr['status']})

result={'status':'PASS','python_optimize':sys.flags.optimize,'seed':20261005,'chain_comparisons':chain_cases,'domain_predicate_comparisons':domain_total,'solver_cases':len(solver_cases),'solver_capped':sum(1 for r in solver_results if 'UNKNOWN' in r['candidate'] or 'UNKNOWN' in r['baseline']),'candidate_baseline_oracle_agreements':sum(1 for r in solver_results if r['candidate']!='UNKNOWN_NODE_CAP' and r['baseline']!='UNKNOWN_NODE_CAP'),'fixed_fixtures':6,'random_cases':120,'solver_summary':{'matches':sum(r['candidate']=='MATCHED_FINITE_SOURCE' for r in solver_results),'exclusions':sum(r['candidate']=='EXCLUDED_FINITE_SOURCE' for r in solver_results)}}
with open(f'{ROOT}/audit_results.json','w',encoding='utf-8') as f: json.dump(result,f,ensure_ascii=False,indent=2)
print(json.dumps(result,ensure_ascii=False))



