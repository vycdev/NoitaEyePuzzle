from osf999_common import *
from osf999_laws import menu,free_r
from osf999_power import source,plant
from osf999_solver import run,score,check
from osf999_fixed_partition import partition
def null_plain(src,A,seed):
 rng=random.Random(seed);parent=list(range(1027))
 def root(i):
  while parent[i]!=i:parent[i]=parent[parent[i]];i=parent[i]
  return i
 def unite(a,b):parent[root(a)]=root(b)
 for i,j,n in TREE:
  for z in range(n):unite(OFF[i]+z,OFF[j]+z)
 for i,s,j,t,n in src['contexts']:
  for z in range(n):unite(OFF[i]+s+z,OFF[j]+t+z)
 neighbors=collections.defaultdict(set)
 for i,j,n in TREE:
  a,b=root(OFF[i]+n),root(OFF[j]+n);assert a!=b;neighbors[a].add(b);neighbors[b].add(a)
 names={}
 for z in range(1027):
  a=root(z)
  if a not in names:
   blocked={names[b]for b in neighbors[a]if b in names};names[a]=rng.choice([c for c in range(A)if c not in blocked])
 pt=split([names[root(i)]for i in range(1027)]);validate_framing(pt)
 for i,s,j,t,n in src['contexts']:assert pt[i][s:s+n]==pt[j][t:t+n]
 return pt,dict(type='IID letters on the same reset/copy equality components; fork inequalities retained',seed=seed,components=len(names),copy_contexts=len(src['contexts']),no_language=True)
def representatives(h):
 eye=read(R/'EYE_LAWS999.json');maps={m['id']:m for m in menu()};out=[]
 for A in[27,30]:
  good=[maps[z['map']]for z in eye['rows']if z['A']==A and z['capacity'if h==1 else'fallback_capacity']['label']=='CAPACITY_HOLDS']
  for key,items in itertools.groupby(sorted(good,key=lambda m:(m['kind'],m['reset'],m['r'],m['id'])),lambda m:(m['kind'],m['reset'])):
   m=list(items)[0];out.append(dict(id=f'H{h}_A{A}_'+m['id'],map=m,A=A,h=h,route='menu'))
 return out
def freeze():
 members=representatives(1);fallback=representatives(2)
 if not members:
  for A in[27,30]:
   z=read(R/'FREE_R999.json')['eye'][str(A)];r=z.get('upper_bound')
   if r:members.append(dict(id=f'FREE_A{A}_R{r}',map=dict(id=f'FREE_PLANT_{r}',kind='free',r=r,k=1,reset=True),A=A,h=1,route='free',r_status=z['label'],r_is_proven_minimum=z.get('minimum')==r))
 curves=[dict(id=f'CURVE_H{h}_A{A}_R{r}',map=dict(id='MOD'+str(r),kind='mod',r=r,k=1,reset=True),A=A,h=h,route='curve')for h,alphas in[(1,[27,30]),(2,[27])]for A in alphas for r in[2,5,8,12]]
 protocol=dict(members=members,fallback=fallback,curves=curves,plants=2,nulls=2,restarts=16,steps=200000,cap_seconds=15,free_partitions=2,free_capacity_cap_seconds=20,free_partition_solver_sha256=sha(ROOT/'scripts/osf999_fixed_partition.py'),free_partition_rule='Hard at-most-planted-r row bound; no extra states are fitted. First feasible partition per seed, canonical state naming by first predecessor. UNKNOWN gives no decoder call. Free routes at unproved Eye minima get no gate credit.',source_books={'A27':4980,'A30':11940},source_recipe_sha256=sha(ROOT/'scripts/osf999_source.py'),models=read(R/'PINS999.json')['models'],solver_sha256=sha(ROOT/'scripts/osf999_solver.cpp'),binary_sha256=sha(G/'solver.dylib'),wrapper_sha256=sha(ROOT/'scripts/osf999_solver.py'),null_policy='IID source letters on the same fixed reset/copy equality components, same random E prior and plaintext alphabet; all nulls capacity-feasible and legal. In addition report certified block-null capacity results from Stage1. Eye-parent nulls use unchanged997 builder/certificate in Stage4.',selection='One minimum-r representative per state-map kind/reset/alphabet that passes Eye capacity; family transfer is not gate credit for other maps. If no deterministic menu member, unknown free-g recovery is priced on plants at certified feasible Eye r, with minimum-status disclosed.',sealing='Whole pilot cohort outputs sealed before any grading; input-only solver does not receive answers. Procedural separation only, no independent-human blinding.',threshold='After pilot seal/grade, per A/h acceptance threshold=max(all optimized legal IID-null scores)+0.10. Gate eligibility requires both plants >=98%, exact legal re-encryption and score >= threshold. Curves diagnostic only; no gate on Eye-capacity-failing maps.',seed_namespace='999100000+1000*member_index+10*case; key+1, null+2, solver+3; free partition+4/+5',fallback_policy='Run all frozen fallback representatives after main, even if main is weak.',before_pilot_generation=True)
 write(R/'PILOT_FREEZE999.json',protocol);print(canon(dict(main=len(members),fallback=len(fallback),curves=len(curves))))
def make_jobs():
 f=read(R/'PILOT_FREEZE999.json');jobs=[]
 for j,memb in enumerate(f['curves']+f['members']+f['fallback']):
  for i in range(4):
   seed=999100000+1000*j+10*i;A=memb['A'];src=source(A,seed);pt=src['plaintext'];nullinfo=None
   if i>=2:pt,nullinfo=null_plain(src,A,seed+2)
   m=dict(memb['map'])
   if memb['route']=='free':m['map']=[x%m['r']for x in random.Random(seed+8).sample(range(83),83)]
   ct,E=plant(pt,m,A,seed+1,memb['h']);name=memb['id']+'_'+str(i)
   public_map={k:v for k,v in m.items()if k!='map'}if memb['route']=='free'else m
   inp=dict(name=name,member=memb['id'],route=memb['route'],ciphertext=ct,map=public_map,A=A,h=memb['h'],seed=seed+3)
   answer=dict(plaintext=pt,encoding=E,true_map=m,source=src,kind='plant'if i<2 else'null',null_certificate=nullinfo,true_score=score(pt,A))
   write(G/'inputs'/(name+'.json'),inp);write(G/'answers'/(name+'.json'),answer);jobs.append(name)
 write(R/'PILOT_INPUTS999.json',dict(jobs=jobs,inputs={n:sha(G/'inputs'/(n+'.json'))for n in jobs},answer_commitments={n:sha(G/'answers'/(n+'.json'))for n in jobs},generated_before_solving=True))
def solve_one(name):
 f=read(R/'PILOT_FREEZE999.json');inp=read(G/'inputs'/(name+'.json'));m=inp['map'];runs=[];attempts=[]
 if inp['route']=='free':
  partitions=[]
  for j in range(f['free_partitions']):
   z=partition(inp['ciphertext'],inp['A'],m['r'],inp['seed']+j+1,f['free_capacity_cap_seconds'])
   attempts.append(dict(z,seed=inp['seed']+j+1))
   if 'partition'in z:
    mm=dict(id='RECOVERED_FREE',kind='free',r=m['r'],k=1,reset=True,map=z['partition']);partitions.append((mm,z))
  for j,(mm,z)in enumerate(partitions):
   rr=run(inp['ciphertext'],mm,inp['A'],inp['seed']+j,h=inp['h'],restarts=f['restarts'],steps=f['steps'],cap=f['cap_seconds']);rr['recovered_map']=mm;rr['partition_status']={k:v for k,v in z.items()if k in['status','r_bound','states_used','seconds']};runs.append(rr)
 else:runs=[run(inp['ciphertext'],m,inp['A'],inp['seed'],h=inp['h'],restarts=f['restarts'],steps=f['steps'],cap=f['cap_seconds'])]
 selected=max(runs,key=lambda z:z.get('score',-1e100))if runs else dict(status='NO_PARTITION',score=-1e100)
 out=dict(name=name,selected=selected,runs=runs,partition_attempts=attempts,input_sha256=sha(G/'inputs'/(name+'.json')));write(G/'outputs'/(name+'.json'),out)
 return dict(name=name,status=selected['status'],score=selected.get('score'),seconds=sum(z.get('seconds',0)for z in runs)+sum(z.get('seconds',0)for z in attempts),calls=len(runs),partition_calls=len(attempts),proposals=sum(z.get('proposals',0)for z in runs),output_sha256=sha(G/'outputs'/(name+'.json')))
def execute():
 from concurrent.futures import ThreadPoolExecutor,as_completed
 jobs=read(R/'PILOT_INPUTS999.json')['jobs'];normal=[n for n in jobs if read(G/'inputs'/(n+'.json'))['route']!='free'];free=[n for n in jobs if n not in normal];calls=[]
 # CP-SAT free-map calls own both worker slots; never overlap them.
 for name in free:
  calls.append(solve_one(name));clock('pilot_free_checkpoint',name=name,score=calls[-1]['score']);write(R/'PILOT_CALLS_PROGRESS999.json',calls)
 with ThreadPoolExecutor(max_workers=2)as pool:
  futs={pool.submit(solve_one,n):n for n in normal}
  for fu in as_completed(futs):
   calls.append(fu.result());clock('pilot_checkpoint',name=calls[-1]['name'],score=calls[-1]['score']);write(R/'PILOT_CALLS_PROGRESS999.json',calls)
 write(R/'PILOT_SEAL999.json',dict(calls=calls,sealed_before_grading=True,utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),outputs={n:sha(G/'outputs'/(n+'.json'))for n in jobs},inputs_sha256=sha(R/'PILOT_INPUTS999.json')))
def grade():
 seal=read(R/'PILOT_SEAL999.json');rows=[]
 for name in read(R/'PILOT_INPUTS999.json')['jobs']:
  assert sha(G/'outputs'/(name+'.json'))==seal['outputs'][name]
  inp=read(G/'inputs'/(name+'.json'));ans=read(G/'answers'/(name+'.json'));out=read(G/'outputs'/(name+'.json'))['selected'];p=out.get('plaintext',[]);correct=sum(a==b for a,b in zip(flatten(p),flatten(ans['plaintext'])));valid=out.get('checks',{}).get('valid',False)
  rows.append(dict(name=name,member=inp['member'],route=inp['route'],A=inp['A'],h=inp['h'],r=inp['map']['r'],kind=ans['kind'],correct=correct,total=1027,accuracy=correct/1027,score=out.get('score'),true_score=ans['true_score'],valid=valid,equivalent_residuals=valid,exact=correct==1027,proposals=out.get('proposals',0),output_sha256=seal['outputs'][name]))
 thresholds={}
 for A,h in sorted({(z['A'],z['h'])for z in rows}):
  nulls=[z['score']for z in rows if z['kind']=='null'and z['A']==A and z['h']==h and z['score']is not None];thresholds[f'{A}_{h}']=max(nulls)+.10
 f=read(R/'PILOT_FREEZE999.json');eligible=[];summaries=[]
 for memb in f['members']+f['fallback']+f['curves']:
  rr=[z for z in rows if z['member']==memb['id']];threshold=thresholds[f'{memb["A"]}_{memb["h"]}'];plants=[z for z in rr if z['kind']=='plant'];nulls=[z for z in rr if z['kind']=='null'];recover=sum(z['accuracy']>=.98 and z['valid']and z['score']>=threshold for z in plants);ok=recover==2 and all(z['score']<threshold for z in nulls)
  summary=dict(member=memb['id'],r=memb['map']['r'],A=memb['A'],h=memb['h'],route=memb['route'],plant_correct=[z['correct']for z in plants],plant_scores=[z['score']for z in plants],null_scores=[z['score']for z in nulls],threshold=threshold,recovered=recover,label='PILOT_RECOVERS'if ok else'PILOT_WEAK');summaries.append(summary)
  if ok and memb['route']!='curve'and(memb['route']!='free'or memb.get('r_is_proven_minimum')):eligible.append(memb)
 write(R/'PILOT999.json',dict(rows=rows,summaries=summaries,thresholds=thresholds,eligible=eligible,sealed_before_grading=True,no_eye_decode=True));print(canon(dict(eligible=[z['id']for z in eligible],summaries=summaries)))
if __name__=='__main__':stage('stage2_pilot_'+sys.argv[1],dict(freeze=freeze,make=make_jobs,run=execute,grade=grade)[sys.argv[1]])
