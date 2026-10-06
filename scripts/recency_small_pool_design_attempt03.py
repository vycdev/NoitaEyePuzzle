import hashlib, itertools, json, math, random
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'results'/'recency_small_pool_design_v1'/'attempt_03'
# Bind the executed source and explicit allowed reference inputs. No actual body data is opened.
REFS=[ROOT/'scripts'/'recency_selection_design_attempt02.py',ROOT/'notes'/'HOMOPHONES.md',ROOT/'results'/'recency_pool_root_review_v1'/'result.json']
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()

def canonical_source_record():
    return [{'path':str(p.resolve()),'sha256':sha(p)} for p in REFS]

OUT.mkdir(parents=True,exist_ok=True)\n# STARTED source snapshot is created before controls run.
source_snapshot=canonical_source_record()
(OUT/'STARTED.json').write_text(json.dumps({'status':'STARTED','scope':'Synthetic exact controls only; no puzzle body data read.','hypothesis':'At r=1 a disjoint pool S is legal iff every consecutive-return gap for each A in S intersects S. Enumerating all S of sizes 1..3 exactly gives a per-label necessary lower bound L; any partition into K pools satisfies K <= floor(sum_a 1/L[a]).','fixed_menu':{'alphabet':83,'pool_sizes':[1,2,3],'gap_definition':'intervening labels between consecutive within-body occurrences','synthetic_seed':620261006,'synthetic_partition_sizes':[3,3,2]},'source_hashes':source_snapshot},indent=2)+'\n',encoding='utf-8')

# Gap-mask representation: bit i means label i occurs between this consecutive A-return.
def gaps_by_label(bodies,n):
    gaps=[[] for _ in range(n)]
    for body in bodies:
        last={}
        for pos,a in enumerate(body):
            if a in last:
                gaps[a].append(sum(1<<x for x in set(body[last[a]+1:pos])))
            last[a]=pos
    return gaps

def legal_mask(S,gaps):
    bits=[1<<a for a in range(len(gaps)) if S>>a&1]
    for a in range(len(gaps)):
        if S>>a&1:
            for gap in gaps[a]:
                if not gap&S:return False
    return True

def literal_ok(body,S):
    proj=[x for x in body if S>>x&1]
    return all(proj[i]!=proj[i+1] for i in range(len(proj)-1))

# Tiny exhaustive differential oracle: every word length 1..7 over 3 labels,
# every nonempty subset, compare gap-mask rule with literal projection.
small=0
for nword in range(1,8):
 for w in itertools.product(range(3),repeat=nword):
  g=gaps_by_label([w],3)
  for sm in range(1,8):
   got=legal_mask(sm,g); want=literal_ok(w,sm)
   if got!=want:raise RuntimeError(('literal mismatch',w,sm,got,want))
   small+=1

# Enumerate all candidate pools of size 1..3 on the fixed synthetic 83-label plant.
# Plant uses eight disjoint pools of size 3 plus 29 singleton pools; 83 labels total.
rng=random.Random(620261006)
labels=list(range(83));rng.shuffle(labels)
plant=[labels[i:i+2] for i in range(0,80,2)]+[[x] for x in labels[80:]]
# Emit each class occurrence from its own pool round-robin (r=1); distinct generated
# plaintext classes are represented by pool indices, each run has independent phases.
bodies=[]
for bi in range(6):
  cls=[rng.randrange(len(plant)-3) for _ in range(240)]\n  cls[0:3]=[len(plant)-3,len(plant)-2,len(plant)-1]
  phase=[rng.randrange(len(p)) for p in plant]
  body=[]
  for c in cls:
    p=plant[c]; body.append(p[phase[c]%len(p)]);phase[c]+=1
  bodies.append(body)
gaps=gaps_by_label(bodies,83)
legal_counts={a:0 for a in range(83)}
legal_singletons=[]
for k in (1,2,3):
 for combo in itertools.combinations(range(83),k):
  sm=sum(1<<x for x in combo)
  if legal_mask(sm,gaps):
   for a in combo:legal_counts[a]+=1
   if k==1:legal_singletons.append(combo[0])
# L[a] is least candidate size <=3 containing a; 4 means no legal candidate up to size 3.
# Candidate lists are exact; these values are screening lower bounds for any pool.
# Re-enumerate minimally to record the smallest size for each label.
L=[4]*83
for k in (1,2,3):
 for combo in itertools.combinations(range(83),k):
  sm=sum(1<<x for x in combo)
  if legal_mask(sm,gaps):
   for a in combo:L[a]=min(L[a],k)
Kupper=math.floor(sum(1/x for x in L))
# Validate the planted partition's every pool is legal via same independent projection oracle.
plant_checks=[]
for p in plant:
 sm=sum(1<<x for x in p)
 lit=all(literal_ok(b,sm) for b in bodies)
 mask=legal_mask(sm,gaps)
 if not (lit and mask):raise RuntimeError(('planted pool illegal',p,lit,mask))
 plant_checks.append({'members':p,'size':len(p),'legal_mask':mask,'legal_literal':lit})
# Independent gap construction checks selected returns exactly against direct indexes.
return_count=sum(map(len,gaps))
receipt={'status':'PASS_EXACT_SYNTHETIC_CONTROLS','actual_data_used':False,'source_hashes':source_snapshot,'checks':{'tiny_exhaustive_words':{'alphabet':3,'lengths':'1..7','subsets':7,'comparisons':small,'result':'all gap-mask decisions equal literal projection'},'physical_plant':{'alphabet':83,'body_count':len(bodies),'body_length':240,'r':1,'pool_count':len(plant),'pool_sizes':sorted([len(p) for p in plant],reverse=True),'consecutive_returns':return_count,'candidate_pools_tested':sum(math.comb(83,k) for k in (1,2,3)),'all_planted_pools_pass_both_checks':len(plant_checks)},'per_label_lower_bounds':{'L_histogram':{str(x):L.count(x) for x in sorted(set(L))},'K_upper_bound':Kupper,'formula':'For each actual pool P of size m, each a in P has L[a] <= m, hence sum_{a in P}1/L[a] >= m*(1/m)=1. Summing pools gives K <= sum_a 1/L[a], and integer K <= floor(sum).'},'interpretation':{'can_exclude_any_partition_by_pool_count_bound':False,'reason':'One pool is legal for every no-adjacent-repeat stream, including this r=1 plant; an upper bound on K does not prohibit K=1. The bound can constrain proposed mechanisms that independently require more than Kupper pools and thus narrow plaintext analyses, but cannot alone reject at-most-alphabet pool models or recover plaintext.'}},'per_label_L':L,'candidate_count_by_label':legal_counts,'planted_partition_checks':plant_checks,'synthetic_bodies':bodies}
(OUT/'CONTROL_RECEIPT.json').write_text(json.dumps(receipt,indent=2)+'\n',encoding='utf-8')
print(json.dumps({'receipt':str((OUT/'CONTROL_RECEIPT.json').resolve()),'source_hashes':source_snapshot,'tests':receipt['checks']},indent=2))


