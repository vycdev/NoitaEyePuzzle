"""Freeze, power gate, exact counter, compact analysis and checkpoint controller."""
import os,sys
sys.dont_write_bytecode=True
for k in ['OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','VECLIB_MAXIMUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS','UV_THREADPOOL_SIZE']:os.environ[k]='1'
import datetime as dt,hashlib,itertools,json,random,statistics,subprocess,time
from pathlib import Path
import numpy as np
from scipy.stats import mannwhitneyu
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'results/idea_marathon_6_20261029';GEN=OUT/'generated'
START=dt.datetime.fromisoformat('2026-10-29T04:54:06+00:00')
ENV=dict(os.environ,PYTHONDONTWRITEBYTECODE='1',TMPDIR=str(GEN/'tmp'),TMP=str(GEN/'tmp'),TEMP=str(GEN/'tmp'),NODE_OPTIONS='--v8-pool-size=1',NOITA_DATA_ROOT=str(ROOT))
FEATURES=['doubles','flatness','passages','max_offsets','closures','noncommuting','position_overlap_breaks']
def put(name,x):
 p=OUT/name;p.write_text(json.dumps(x,indent=2,allow_nan=False)+'\n')
def read(name):return json.loads((OUT/name).read_text())
def pin(p):
 b=p.read_bytes();return dict(path=str(p.relative_to(ROOT)),bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def clock(stage):
 now=dt.datetime.now(dt.timezone.utc);p=OUT/'CLOCK_BASE.json'
 if not p.exists():put(p.name,dict(monotonic=time.monotonic(),initial_charge=(now-START).total_seconds(),start_utc=START.isoformat()))
 b=read(p.name);elapsed=max((now-START).total_seconds(),time.monotonic()-b['monotonic']+b['initial_charge'])
 q=dict(stage=stage,utc=now.isoformat(),awake_seconds=elapsed,remaining_s=10800-elapsed)
 with (OUT/'CLOCK.jsonl').open('a') as f:f.write(json.dumps(q)+'\n')
 assert elapsed<10800,'Hard cap';return q
def freeze():
 clock('0 before catalogue freeze')
 for d in ['tmp','build','logs','solver','stage3']:(GEN/d).mkdir(parents=True,exist_ok=True)
 personas=['Bletchley bombe-menu cryptanalyst','Hagelin lug-and-pin mechanic','chess-engine search programmer','bioinformatics alignment specialist','CP-SAT modeller','reversible cellular-automaton designer']
 specs=[
 ('M01',0,'Affine right cocycle','Emit label[m*r[a]+v]; (m,v)<-(m*u[a],v+m*w[a]); choose legal affine maps forbidding every next-reader collision.','alias','Per-letter affine position actions already studied; scalar storage does not change the deck representation.','affine'),
 ('M02',1,'Reader-safe lug displacement','Emit D[r[a]], then shift D by a per-letter legal nonzero displacement.','alias','Existing per-letter cut/rotation and additive walk families.','cut'),
 ('M03',5,'Cubic moving chart','Emit D[r[a]], then Dnew[x]=D[(x+a+1)^3 mod83].','alias','Marathon1 idea08 used the same cubic permutation bank.','cubic'),
 ('M04',0,'Reversal commutator bank','Per letter random P and Q(x)=x+2+a; action=P Q P^-1 Q^-1 followed by the least legal output shift; emit before action.','new','Full-XGAK is the parent family, but no exact commutator-generated action prior was found. This is a restricted deck law, not a non-deck discovery.','commutator'),
 ('M05',1,'Word register chart','Three random charts; emit chart[era][r[a]+h], h+=w[a]; at space era+=base7 word hash mod3.','alias','U1 word-context chart selector is the existing mechanism; changed drift does not earn novelty.','context'),
 ('M06',3,'Content-defined sparse chart eras','As M05, but switch chart only at spaces whose base7 word hash is divisible by5.','new','Extends U1; sparse content-defined boundaries are an untested specified synchronization law.','boundary'),
 ('M07',5,'Run-edge translation','Emit label[r[a]+h+3*previous_letter], then h+=w[a].','new','Finite-memory family is old; this exact reversible additive carry with one-letter read-context was not screened.','finite memory'),
 ('M08',3,'De Bruijn read chart','One random83-permutation per previous letter; emit label[h+chart[previous][r[a]]], h+=w[a].','new','Not the prior random finite-gap/rank recipe; exact previous-letter chart plus additive carry has not run.','finite'),
 ('M09',3,'Two-base alignment hash','Emit label[r[a]+h+7*previous+11*second_previous], h+=w[a].','new','Explicit two-context carry encoder differs from fixed four-symbol sum-window witnesses.','sum-window'),
 ('M10',5,'Palindrome-triggered context','Emit label[r[a]+h+(17 if previous==second_previous else base7hash(previous2))], h+=w[a].','new','No palindrome-triggered context branch found in exact ledger/map audit.','palindrome'),
 ('M11',5,'Four-character synchronizing suffix','Emit label[r[a]+h+base7hash(last4)], h+=w[a].','new','Finite memory is a parent family; this invertible scalar read-context/carry law is new, not a family claim.','finite memory'),
 ('M12',1,'Two-register shear','Emit label[r[a]+h+v]; simultaneously h+= (a+1)*v+1, v+=a+1 mod83.','new','Two-register state and projected readout differ from per-letter one-coordinate affine actions.','shear'),
 ('M13',1,'Two plaintext pin wheels','Emit label[r[a]+h+11*[era mod7<3]+19*[run mod11<5]]; increment era if a mod3=0, run on a mod5=0 plus equal-letter run update; h+=w[a].','new','Irregular odometer U2 steps by words; these two plaintext-triggered pins are a distinct law.','odometer'),
 ('M14',0,'Word-hash alphabet phase','Same supplied-key rule as M05.','alias','Exact same M05 generator; retained as a zero-novelty duplicate.','context'),
 ('M15',1,'Context-dependent packet reversal','Emit D[r[a]]; reverse prefix length2+(previous+a) mod81, then rotate by1.','new','U4 uses preselected chart packet reversals; this update depends on the previous/current plaintext pair.','reversal'),
 ('M16',3,'Bounded phrase-cache charts','As M05, chart selected by insertion index of the just-finished word in a16-entry FIFO dictionary, mod3.','new','U3 copied grammar is source-only; no adaptive bounded phrase-cache encoder was found.','dictionary'),
 ('M17',2,'Transition-table splice','Emit D[r[a]]; move entry at(previous*A+a) mod83 to front, rotate1.','new','Recency family is old; previous/current-letter keyed splice differs from emitted-card/rank recipes.','recency'),
 ('M18',5,'Four-symbol moving sum','Emit label[r[a]+h+sum(last4)], h+=w[a].','alias','Earlier finite-memory sum-window/cancellation witnesses cover this mechanism concept; no novelty.','sum-window'),
 ('S01',2,'Observed-path action quotient','Enumerate legal action tuples; group by complete observed initial-origin path signature across reset bodies; check one representative but retain all members. Count tuple construction probes as well as tested classes.','new','Direct continuation of step72 NEXT; finite exact quotient, not permission to discard unobserved action differences.','action'),
 ('S02',4,'CP-SAT card paths with cycle symmetry','Shared action-index per letter and shared initial card positions; AllDifferent initial positions; allowed(action,old,new) tables for every card/time/reset; oriented cycles use minimum vertex first, so cyclic presentations removed.','new','Earlier symbolic permutation solvers and V1 are parents; this exact canonical action-index/card-path table formulation is new.','CP-SAT'),
 ('S03',3,'Reset-body support join','Build legal action-pair support masks separately for each reset body and intersect them, infer the shared initial bijection only after the join.','alias','Prior reset matching/constraint joins; no novelty claimed for generic meet-in-middle/join ordering.','matching'),
 ('S04',2,'Transposition cache on bound paths','Cache exact complete origin-path signature plus the packet constraint status; skip repeated signature checks, retain the first physically replayable representative.','alias','Memoization and nogoods are established; this is the S01 quotient without separate class materialization.','nogood'),
 ('S05',0,'Suffix-first menu check','For each full legal action tuple compute paths then bind observed initial origins in reverse time/body order.','alias','Lazy bidirectional card paths/ordering already studied; no novelty for this ordering alone.','bidirectional'),
 ('S06',0,'Repeated-letter bombe menus','Filter each action by all reset-prefix runs containing only that letter, using exact slot/card bijection constraints; then enumerate surviving tuple combinations across all bodies.','new','New exact single-letter power menus, rather than V1 one-step candidate propagation; repeated mixed words remain outside the filter.','repeated')]
 cat=[];texts={f:Path(f).read_text().splitlines() for f in ['notes/IDEAS.md','data/research-map.json']}
 for rank,(ident,persona,name,generator,novelty,overlap,term) in enumerate(specs,1):
  hits=[dict(path=f,line=i+1,text=s.strip()[:300]) for f,lines in texts.items() for i,s in enumerate(lines) if term.lower() in s.lower()][:14]
  cat.append(dict(id=ident,track=ident[0],rank=rank,persona=personas[persona],name=name,exact_generator=generator,novelty=novelty,overlap=overlap,audit_term=term,audit_hits=hits,
   repeat_rationale='Fixed per-letter permutation laws preserve repeated-word equality patterns exactly. Finite suffix laws synchronize after their memory length; cumulative additive carry differs by a constant across a repeated segment. Chart/cache/shear proposals may fail at internal chart changes or projected-state collisions; the frozen detector must decide.' if ident[0]=='M' else 'Exactness against independent exhaustive step72-style oracle; no Eye inputs.'))
 prior_files=['results/rapid_fire_marathon_2_20261025/CATALOG.json','results/rapid_fire_marathon_3_20261027/CATALOG.json','results/idea_marathon_4_20261027/CATALOG.json','results/idea_marathon_5_20261028/CATALOG.json']
 prior=set()
 def walk(x):
  if isinstance(x,dict):
   for k,v in x.items():
    if k=='persona' and isinstance(v,str):prior.add(v)
    else:walk(v)
  elif isinstance(x,list):
   for y in x:walk(y)
 for f in prior_files:walk(json.loads(Path(f).read_text()))
 assert not set(personas)&prior
 put('CATALOG.json',dict(personas=personas,prior_personas=sorted(prior),first_marathon='No role-based personas; its40-row note was inspected.',total=24,new=sum(q['novelty']=='new' for q in cat),ideas=cat,scope='Repository-scoped novelty; broad parent-family overlap is explicit; no worldwide novelty or new universal non-deck family claim.'))
 books=json.loads((ROOT/'results/fingerprint_catalogue_20261029/PROTOCOL.json').read_text())['source']['books']
 sources=['scripts/idea_marathon_6_20261029.cjs','scripts/repetition_counter_20261029.cpp','scripts/isomorph_selection_matched_20261028.cjs','scripts/repeat_map_redteam_synthetic_20261029.cjs','scripts/repetition_structure_20261029.cjs','scripts/fingerprint_catalogue_20261029.cjs','scripts/cycle3_r1r2_solver_20261029.cpp','scripts/cycle3_propagation_run_20261029.py','scripts/related_text_models_20261025.cjs','scripts/family_discrimination_20261027.cjs']
 put('PROTOCOL.json',dict(frozen_utc=dt.datetime.now(dt.timezone.utc).isoformat(),start_utc=START.isoformat(),hard_cap_s=10800,stage_caps_s=[1500,1200,4800,900,2400],stage_allocation_note='Maximum stage allocations sum beyond3h; global cap and600s closeout reserve take priority. Stages sequential; never wait for user.',seed=202610290654,source=dict(books=books,law='Unchanged step68 eyeVariant; in-body lag30/35 copies, cap30 motif, retain R1p.6 other copies, 12% edited manufactured opening tree.',pilot_namespace=16000000,screen_namespace=16100000,rule='First8trials with trial%9<3 and first8with trial%9>=3. All nine books represented across16plants; same trials paired across mechanisms.'),
   battery=FEATURES,detector='Unchanged step58 detector; >=24 length, strength>=3, <=25% literal equality; canonical cross-body passages only.',counter=dict(source='scripts/repetition_counter_20261029.cpp',max_cycle_length=8,seconds_per_packet=3,nodes=2000000000,early_above=False,cap_rule='Capped counts are lower bounds; no invented exact closure or SIGNAL from censored fingerprints.'),
   pilot=dict(mechanisms=['rotation','cycle3','xgak'],n_each=16,features=FEATURES,separation='Two-sided Mann-Whitney asymptotic with ties, constant/equal samples p1; Bonferroni14 =2survivor contrasts x7features; corrected p<.05 on >=1 feature.',repeat_gate='At least one of cycle3/xgak must recover>=50%of declared cross-body copy pairs pooled, each hit covers>=24motif coordinates; all16packing and roundtrip checks pass.',stop='If either separation or passage detection fails, STOP all TrackM, no Eye read; TrackS may continue.'),
   screen=dict(ids=[q['id'] for q in cat if q['track']=='M'],n_each=16,per_idea_cap_s=600,total_s=4800,ranking='Catalogue order: cheap scalar implementations and direct prior controls precede adaptive proposals; subjective cheapness/plausibility, not evidence.',flatness='Sum of per-packet Pearson83-bin flatness; compare4096 null bundles of16 uniform no-double streams with the exact shared opening trie; upper add-one p, Bonferroni18. Fixed null seed202610290655.',killed='Any adjacent double, noninvertible supplied-key roundtrip, flatness correctedp<.05, or pooled repeat recall<.5.',candidate='Not killed; all16roundtrip/no-double; flatness not rejected; pooled repeat recall>=.5; >=8of16have a defined noncommutator failure; zero within-passage column-pair conflicts.',unclear='Every completed idea not KILLED or CANDIDATE. Aliases retain verdict but0novelty; NOT_RUN gives0negative coverage.'),
   stage3=dict(only_candidates=True,eye_inputs=['data/derived/messages.json'],no_fit=True,features=FEATURES,n_plants=16,null='Certified block-preserving sampler:8chains x4096, burn262144,thin1024; unchanged allowed-matching target, fixed openings/counts/no doubles/A-E. Exact existing certified packets may be replayed if retained; otherwise generate within900s, abort incomplete.',seed=202610290656,cert='Rank/folded splitRhat<=1.01,bulkESS>=400 on all nonconstant statistical endpoint traces plus changed_positions; fixed count/doubles invariants exempt; constant non-invariant fails.',signal='Eyes inside empirical5th..95th percentile of every candidate feature AND two-sided inclusive add-one tail outside block null at Bonferroni126 correctedp<.05; null complete and certified, no capped features.',multiplicity=126,smallest_attainable_corrected_p=252/32769,cap_rule='Incomplete null/diagnostics =>UNCERTIFIED and noSIGNAL; retain partial draws; no extension beyond900s.'),
   solver=dict(ideas=[q['id'] for q in cat if q['track']=='S'],seed=202610290657,cases='24fresh N5 readers0/2 plus8fresh N7 readers0/2, A2,3bodies of9chars; every third packet damaged at one fixed seeded cell. Exhaustive legal action pairs, shared-deck matching oracle. Contradictory reset duplicate control included.',baseline=['default','V1'],exact='All statuses agree with exhaustive oracle, no UNKNOWN; every SAT returned key independently physically replayed. CP canonical cycle index is symmetry breaking, not extra restriction.',counts='Report DFS nodes and action/candidate/path-binding probes separately; quotient construction always charged. Ratios use sum across identical packets; no cross-unit branch-speed claim.',r1_gate='Only an exact idea with >=100x fewer comparable nodes or probes against BOTH default and V1 aggregates may run1fresh200-character R1 indication,300s cap. No rung/recovery-gate credit.',r1_namespace=16200000),code=[pin(ROOT/f) for f in sources],preservation=[pin(ROOT/'AGENTS.md')],scope='Tier1 synthetic research; Eye fingerprint only conditionalStage3. No keys/plaintext fitted, no owner-gate credit, no external research post.'))
 put('FREEZE.json',dict(catalog=pin(OUT/'CATALOG.json'),protocol=pin(OUT/'PROTOCOL.json'),checkpoint=clock('0 catalogue and protocol frozen checkpoint')))
 print(json.dumps(read('FREEZE.json')))
def verify():
 f=read('FREEZE.json');assert pin(OUT/'CATALOG.json')==f['catalog'];assert pin(OUT/'PROTOCOL.json')==f['protocol']
 for q in read('PROTOCOL.json')['code']:assert pin(ROOT/q['path'])==q,q['path']
def build():
 verify();clock('1 before counter build')
 p=subprocess.run(['clang++','-O3','-std=c++17','scripts/repetition_counter_20261029.cpp','-o',str(GEN/'build/counter')],env=ENV,text=True,capture_output=True);assert p.returncode==0,p.stderr
 (GEN/'logs/counter_build.log').write_text(p.stdout+p.stderr)
def serial(q):
 h=q['H'];return str(len(q['S']))+' '+str(len(h))+'\n'+'\n'.join(str(len(s))+' '+' '.join(map(str,s)) for s in q['S'])+'\n'+'\n'.join(' '.join(map(str,[a['i'],a['j'],a['start'],a['end'],a['offset'],0,len(a['arrows'])]+list(itertools.chain.from_iterable(a['arrows'])))) for a in h)+'\n'
def counters(stage):
 verify();clock(stage+' before exact counters');rows=[]
 for line in (GEN/(stage+'_packets.jsonl')).read_text().splitlines():
  q=json.loads(line);cp=subprocess.run([str(GEN/'build/counter'),'3','2000000000','8'],input=serial(q),env=ENV,text=True,capture_output=True,timeout=5)
  c=json.loads(cp.stdout);row={**q['row'],'closures':c['closures'],'counter':c};rows.append(row)
  if len(rows)%16==0:print(json.dumps(dict(completed=len(rows),id=q['id'],checkpoint=clock(stage+' counter '+str(len(rows))))),flush=True)
 put(stage.upper()+'_ROWS.json',rows);clock(stage+' exact counters checkpoint')
def pilot():
 verify();clock('1 before power assessment');rr=read('PILOT_ROWS.json');groups={k:[q for q in rr if q['id']==k] for k in ['rotation','cycle3','xgak']};tests=[]
 for target in ['cycle3','xgak']:
  for feature in FEATURES:
   a=[q[feature] for q in groups['rotation']];b=[q[feature] for q in groups[target]]
   p=1. if len(set(a+b))==1 else float(mannwhitneyu(a,b,alternative='two-sided',method='asymptotic').pvalue)
   tests.append(dict(target=target,feature=feature,rotation_median=statistics.median(a),survivor_median=statistics.median(b),raw_p=p,corrected_p=min(1,14*p)))
 summaries=[]
 for k,v in groups.items():
  found=sum(q['repeat']['found'] for q in v);total=sum(q['repeat']['total'] for q in v)
  summaries.append(dict(mechanism=k,n=len(v),roundtrips=sum(q['roundtrip'] for q in v),found=found,total=total,recall=found/total,doubles=sum(q['doubles'] for q in v),counter_complete=sum(q['counter']['status']=='ok' for q in v)))
 sep=any(q['corrected_p']<.05 for q in tests);repeat=any(q['mechanism']!='rotation' and q['recall']>=.5 and q['roundtrips']==16 for q in summaries)
 exact=all(q['counter_complete']==16 for q in summaries)
 put('PILOT.json',dict(pass_gate=sep and repeat and exact,separation=sep,repeat_detection=repeat,exact_counters=exact,tests=tests,mechanisms=summaries,checkpoint=clock('1 power checkpoint')))
 print(json.dumps(read('PILOT.json'),indent=2))
def flat_null():
 verify();clock('2 before uniform flatness null');rng=np.random.default_rng(202610290655);lengths=[98,102,117,101,136,123,118,119,113]
 prefix=json.loads(subprocess.check_output(['node','-e',"console.log(JSON.stringify(require('./scripts/related_text_models_20261025.cjs').PREFIX))"],env=ENV,text=True));assert len(prefix)==36
 pair=np.zeros((9,9),int);z=0
 for i in range(9):
  for j in range(i+1,9):pair[i,j]=pair[j,i]=prefix[z];z+=1
 # Generate trie nodes jointly: same prefix edges share one uniformly selected
 # label; sibling labels distinct, every next label excludes its parent.
 paths=[];children={};nextnode=1
 for i,n in enumerate(lengths):
  row=[]
  for t in range(n):
   prior=next((j for j in range(i) if pair[i,j]>t),None)
   if prior is not None:node=paths[prior][t]
   else:node=nextnode;nextnode+=1;parent=row[-1] if row else 0;children.setdefault(parent,[]).append(node)
   row.append(node)
  paths.append(row)
 vals=[]
 for batch in range(64):
  samples=1024;labels=np.zeros((samples,nextnode),dtype=np.int16)
  for parent,nodes in children.items():
   used=[]
   for node in nodes:
    a=rng.integers(0,83,samples);bad=a==labels[:,parent] if parent else np.zeros(samples,bool)
    for v in used:bad|=a==v
    while bad.any():
     a[bad]=rng.integers(0,83,int(bad.sum()));bad=a==labels[:,parent] if parent else np.zeros(samples,bool)
     for v in used:bad|=a==v
    labels[:,node]=a;used.append(a.copy())
  counts=np.zeros((samples,83),int)
  for path in paths:
   for node in path:counts[np.arange(samples),labels[:,node]]+=1
  mean=sum(lengths)/83;v=((counts-mean)**2/mean).sum(axis=1);vals.extend(v.tolist())
 bundles=np.array(vals).reshape(4096,16).sum(axis=1);np.save(GEN/'flatness_null.npy',bundles)
 put('FLATNESS_NULL.json',dict(n_bundles=4096,n_packets=65536,quantiles=np.quantile(bundles,[0,.5,.95,.99,1]).tolist(),file=pin(GEN/'flatness_null.npy'),checkpoint=clock('2 flatness null checkpoint')))
def summarize_m():
 verify();clock('2 before verdicts');rr=read('MECHANISMS_ROWS.json');null=np.load(GEN/'flatness_null.npy');rows=[]
 for idea in read('CATALOG.json')['ideas'][:18]:
  group=[q for q in rr if q['id']==idea['id']];found=sum(q['repeat']['found'] for q in group);total=sum(q['repeat']['total'] for q in group);stat=sum(q['flatness'] for q in group);p=(1+int((null>=stat).sum()))/4097;pc=min(1,18*p)
  doubles=sum(q['doubles'] for q in group);rt=sum(q['roundtrip'] for q in group);nc=sum(q['noncommuting']>0 for q in group);conf=sum(q['column_conflicts'] for q in group)
  killed=doubles>0 or rt<16 or pc<.05 or found/total<.5
  verdict='KILLED' if killed else 'CANDIDATE' if nc>=8 and conf==0 else 'UNCLEAR'
  rows.append(dict(id=idea['id'],name=idea['name'],novelty=idea['novelty'],verdict=verdict,n=len(group),doubles=doubles,roundtrips=rt,repeat_found=found,repeat_total=total,repeat_recall=found/total,noncommuting_packets=nc,column_conflicts=conf,flatness_stat=stat,flatness_p=p,flatness_corrected_p=pc,passages_median=statistics.median(q['passages'] for q in group),counter_complete=sum(q['counter']['status']=='ok' for q in group)))
 put('MECHANISMS.json',dict(rows=rows,counts={s:sum(q['verdict']==s for q in rows) for s in ['KILLED','UNCLEAR','CANDIDATE','SIGNAL','NOT_RUN']},checkpoint=clock('2 mechanism verdict checkpoint')));print(json.dumps(read('MECHANISMS.json'),indent=2))
if __name__=='__main__':
 {'freeze':freeze,'build':build,'pilot':pilot,'flat_null':flat_null,'summarize_m':summarize_m,'counter_pilot':lambda:counters('pilot'),'counter_mechanisms':lambda:counters('mechanisms')}[sys.argv[1]]()
