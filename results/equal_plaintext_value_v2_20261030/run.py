#!/usr/bin/env python3
"""Step408 exact conditioned joint plants. One active worker, synthetic only."""
import os
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS'):os.environ[k]='1'
os.environ['PYTHONDONTWRITEBYTECODE']='1'
import ast,datetime,hashlib,itertools,json,math,random,statistics,subprocess,sys,time
from pathlib import Path
sys.dont_write_bytecode=True
H=Path(__file__).resolve().parent; ROOT=H.parents[1]; G=H/'generated';G.mkdir(exist_ok=True);(G/'tmp').mkdir(exist_ok=True)
os.environ['TMPDIR']=str(G/'tmp')
import counter332 as sat
import oracle331 as oracle
START=datetime.datetime.fromisoformat('2026-10-30T01:13:29+00:00'); END=START+datetime.timedelta(hours=4)
OLD=ROOT/'results/equal_plaintext_value_scaling_20261030'
# Extract only framing/predicate functions. Never import the old driver or its write destinations.
names=('shape','bank','atomic','holds','levels','filter_set','words_of')
tree=ast.parse((OLD/'study.py').read_text()); framing=ast.Module(body=[x for x in tree.body if isinstance(x,ast.FunctionDef) and x.name in names],type_ignores=[])
exec(compile(framing,'frozen391-framing','exec'))
def dump(p,x):p.write_text(json.dumps(x,indent=2,sort_keys=True,allow_nan=False)+'\n')
def digest(p):return {'bytes':p.stat().st_size,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()}
def clock(stage):
 now=datetime.datetime.now(datetime.timezone.utc);row={'stage':stage,'utc':now.isoformat(),'awake_s':(now-START).total_seconds(),'remaining_s':(END-now).total_seconds()}
 with (H/'CLOCK.jsonl').open('a') as f:f.write(json.dumps(row)+'\n')
 print(json.dumps(row),flush=True)
 if row['remaining_s']<600:raise TimeoutError('global cap, 600-second delivery reserve')
 return row

def nice():
 try:os.nice(10)
 except PermissionError:pass

def command(args,output,seconds=1200):
 t=time.monotonic()
 with output.open('w') as out,(output.with_suffix(output.suffix+'.log')).open('w') as err:
  p=subprocess.run([str(G/'sampler')]+list(map(str,args)),stdout=out,stderr=err,timeout=seconds,preexec_fn=nice)
 if p.returncode:raise RuntimeError({'command':args,'returncode':p.returncode,'error':output.with_suffix(output.suffix+'.log').read_text()[-2000:]})
 return time.monotonic()-t

def action_keys(n,A):return list(itertools.product(*[sat.enc.actions(n,bank(n,A),a) for a in range(A)]))
def fork_check(n,A):
 sh=shape(n);L=max(e[-1] for e in sh['opening'])+1;feasible=0;arities=set()
 for flat in itertools.product(range(A),repeat=3*L):
  w=[list(flat[b*L:(b+1)*L]) for b in range(3)]
  if not holds(w,sh['opening']):continue
  if any(w[0][e[-1]]==w[e[2]][e[-1]] for e in sh['opening']):continue
  trie={}
  for row in w:
   for t,a in enumerate(row):trie.setdefault(tuple(row[:t]),set()).add(a)
  ar=max(map(len,trie.values()));assert ar<=A;arities.add(ar);feasible+=1
 assert feasible
 return {'n':n,'A':A,'compatible_prefix_assignments':feasible,'fork_arities':sorted(arities),'pass':True}

def make_plant(n,A,mode,seed,row):
 vals=list(map(int,row.split()));drawid,keyid=vals[:2];key={'deck':vals[2:2+n],'actions':[list(x) for x in action_keys(n,A)[keyid]]}
 cursor=2+n;words=[]
 for L in shape(n)['lengths']:words.append(vals[cursor:cursor+L]);cursor+=L
 assert cursor==len(vals)
 base={'n':n,'reads':bank(n,A),'shuffle':list(range(1,n))+[0],'mode':mode,'words':words}
 cipher=sat.enc.gather(base,key);p={k:v for k,v in base.items() if k!='words'};p.update(cipher=cipher,equalities=[],known=[])
 sh=shape(n);assert holds(words,sh['opening']+sh['iso'])
 assert all(words[0][e[-1]]!=words[e[2]][e[-1]] for e in sh['opening'])
 assert all(cipher[b][i:i+L]!=cipher[d][j:j+L] for b,i,d,j,L in sh['iso'])
 assert all(x!=y for body in cipher for x,y in zip(body,body[1:]))
 sat.validate(p,{'key':key,'words':words})
 eq=atomic(sh['iso']);o=sh['opening'][0][-1];false=[]
 for b in range(3):
  for d in range(b+1,3):
   for i in range(len(words[b])):
    for j in range(len(words[d])):
     if words[b][i]!=words[d][j]:false.append([b,i,d,j,1])
 assert len(false)>=len(eq)
 trie={}
 for word in words:
  for t,a in enumerate(word):trie.setdefault(tuple(word[:t]),set()).add(a)
 assert max(map(len,trie.values()))<=A
 random.Random(seed+3000000).shuffle(false)
 return {'n':n,'A':A,'mode':mode,'seed':seed,'draw_id':drawid,'key_id':keyid,'shape':sh,'key':key,'words':words,'packet':p,'true_equalities':eq,'false_equalities':false[:len(eq)]}

def weights(n,A,mode,brute=False,limit=1200):
 path=G/f'weights_N{n}_A{A}_{mode}.txt'
 if path.exists():return path,0
 elapsed=command(['brute' if brute else 'weights',n,A,mode],path,limit)
 dump(path.with_suffix('.time.json'),{'whole_s':elapsed,'brute':brute,'n':n,'A':A,'mode':mode})
 return path,elapsed

def plants(n,A,mode,seed,count=1,limit=1200):
 wp,ws=weights(n,A,mode,False,limit);path=G/f'draws_{seed}_{mode}.txt';elapsed=command(['draw',n,A,mode,seed,count,wp],path,limit)
 pp=[make_plant(n,A,mode,seed+i,row) for i,row in enumerate(path.read_text().splitlines())]
 assert len(pp)==count
 return pp,ws+elapsed

def normalize(x):return tuple(map(normalize,x)) if isinstance(x,list) else x

def count(p,seconds=60,cap=20000):
 out=sat.solve(p,seconds,cap);assert out['status']!='ERROR',out
 sigs=[]
 for w in out['witnesses']:sat.validate(p,w);sigs.append(sat.signature(p,w['key'],w['words']))
 assert len(sigs)==len(set(sigs));return set(sigs),out

def assess(plant,sets,statuses):
 own=sat.signature(plant['packet'],plant['key'],plant['words']);rows=[];by={}
 for name,e,eq in levels(plant):
  s=sets[name];exact=statuses[name]['exact'];num=len(s)
  assert all(holds(x[2],eq) for x in s)
  if exact and not name.startswith('FALSE'):assert own in s
  if name.startswith('FALSE'):assert own not in s
  row={'level':name,'e':e,'classes':num,'named_texts':len({x[2] for x in s}),'exact':exact,'status':statuses[name]['status'],'bits':math.log2(num) if num else None,'planted':own in s}
  by[name]=row;rows.append(row)
 for prefix in ('E_iso_','FALSE_'):
  prev='E_open'
  for e in range(1,len(plant['true_equalities'])+1):
   name=prefix+str(e)
   if statuses[name]['exact'] and statuses[prev]['exact']:assert sets[name]<=sets[prev]
   prev=name
 if statuses['C0']['exact'] and statuses['E_open']['exact']:assert sets['C0']==sets['E_open']
 for row in rows:
  exact=by['C0']['exact'] and row['exact']
  row['gain_bits']=(by['C0']['bits']-row['bits'] if row['classes'] else 'infinity') if exact else None
  row['bits_per_equality']=row['gain_bits']/row['e'] if row['e'] and isinstance(row['gain_bits'],(int,float)) else None
 return rows

def route(plant,label,separate=False,seconds=60,cap=20000):
 t=time.monotonic();stem=f"{label}_{plant['seed']}_{plant['mode']}";pp=G/(stem+'_plant.json');op=G/(stem+'_sets.json');dump(pp,plant)
 p=plant['packet'];sets={};statuses={};raw=[]
 for name,e,eq in levels(plant):
  if name!='C0' and statuses['C0']['exact'] and not separate:
   s=filter_set(sets['C0'],eq);out={'status':'FILTERED_EXACT','count_exact':True,'whole_s':0}
  else:s,out=count({**p,'equalities':eq},seconds,cap)
  sets[name]=s;statuses[name]={'exact':out['count_exact'],'status':out['status'],'whole_s':out['whole_s']}
  raw.append({'level':name,**{k:v for k,v in out.items() if k!='witnesses'}})
 dump(op,{'sets':{k:sorted(v) for k,v in sets.items()},'statuses':statuses,'raw_metadata':raw})
 dump(G/(stem+'_seal.json'),{'plant':digest(pp),'output':digest(op)})
 rows=reload(stem)
 return rows,sets,statuses,time.monotonic()-t,stem

def reload(stem):
 pp=G/(stem+'_plant.json');op=G/(stem+'_sets.json');seal=json.loads((G/(stem+'_seal.json')).read_text());assert digest(pp)==seal['plant'] and digest(op)==seal['output']
 plant=json.loads(pp.read_text());sat.validate(plant['packet'],{'key':plant['key'],'words':plant['words']})
 obj=json.loads(op.read_text());sets={k:{normalize(x) for x in v} for k,v in obj['sets'].items()};rows=assess(plant,sets,obj['statuses']);dump(G/(stem+'_rows.json'),rows)
 return rows

def compare(a,b):
 return {'status':'AGREEMENT' if a==b else 'COUNTER_MISMATCH','left_only':len(a-b),'right_only':len(b-a)}

def render(data):
 # This exact final-prose path is rehearsed before any pilot; missing stages stay explicit.
 verdict=data['verdict'];lines=['# Equal-plaintext value v2 — step408, October30,2026','',f'**{verdict}. No readable text appeared or was sought.**','',
 'Started 2026-10-30T01:13:29Z; four-hour measured-awake cap. One active worker and numerical pools of one. Synthetic inputs only; no Eye input file was read, hashed or fitted. The only Eye context is the owner-supplied published scalars.','',
 '## Exact target and sampler','',
 'The plant law is uniform over all joint (legal key, free-source assignment) pairs satisfying the unchanged step391 framing, copied prefixes, immediate opening divergence, and equal-plaintext/unequal-ciphertext passages. Every initial deck permutation and every named legal identity/oriented-three-cycle action tuple has the same unconditioned weight. Free inputs are iid uniform before copies and conditioning. No source or key retries occur. A key with zero feasible sources has exactly zero weight. There is no catalogue restriction.','',
 'Deck label permutation cannot change ciphertext equality, so feasible-source counts depend on named actions but not the initial deck. The exact counter enumerates each body prefix as a deterministic deck/history automaton, joins the copied plaintext fields, and counts three unequal ciphertext-block constraints by exact marginal inclusion/exclusion. Remaining suffixes are unconstrained and contribute A^tail. It draws an action tuple in proportion to its integer count, an independent uniform deck permutation, then samples the first body, the second body conditional on it, and the third body conditional on both by their exact remaining counts; suffix symbols are iid uniform. This is backward sampling in an acyclic factor model.','',
 'The two edges with equal opening length at N4/N5 specify body0/body1 and body0/body2 divergence; body1/body2 are allowed to share further input. They do not require a ternary fork. Compatible prefix assignments and each actual input trie are checked against arity A. All bodies reset deck, history and previous output. The physical fallback guarantees no adjacent ciphertext doubles. Counts quotient only absent card names; named letters, all actions and observed-card positions are retained.','',
 '## Stage receipts','']
 for title,key in [('Preparation','stage0'),('Sampler validation','sampler'),('Nested-count rehearsal','rehearsal'),('Power pilot and forecast','pilot'),('Main cells','main')]:
  lines += ['### '+title,'', '```json',json.dumps(data.get(key,{'status':'NOT_RUN'}),indent=2,sort_keys=True), '```','']
 lines += ['## Interpretation and preservation','',data.get('interpretation','Hand-fixture route only; no scientific inference.'),'',
 'The bits are reductions in finite joint support, not source entropy or recovered key bits. False cribs that empty a fibre have infinite count ratios. Capped counts are lower bounds and never become exact bits or empty-set evidence. The copied CNF/blocker shares historical encoding dependencies; independent physical enumeration supplies the separate small finite oracle, not an independently checked SAT proof certificate. No recovery gate, cipher SIGNAL, family-weight or Tier2 credit follows.','',
 'No Eye bit range is computed unless the final verdict is CRIB_LAW_ACCEPTED or CRIB_VALUE_NEGLIGIBLE. Extrapolating from N ≤ 7 would not be a proof. The owner recovery gate remains 98% plus proven ciphertext equivalence. Historical sources and receipts remain unchanged. No private fixture, prohibited live research paths, game/save/login, external contact/post, system or power setting, event logs, unrelated processes or other-clone write was used.','',
 'Compact receipts and source are in [results](../results/equal_plaintext_value_v2_20261030/); ignored bulk files are pinned in GENERATED_MANIFEST.json. Regeneration is in REPRODUCE.md.','',
 'NEXT: '+data.get('next','Complete the exact conditioned sampler validation before any power pilot.')]
 return '\n'.join(lines)+'\n'

def report(data,path=None):
 path=path or ROOT/'notes/EQUAL_PLAINTEXT_VALUE_V2_20261030.md';serialized=G/'report_input.json';dump(serialized,data);a=render(json.loads(serialized.read_text()));path.write_text(a);assert path.read_text()==render(json.loads(serialized.read_text()));return digest(path)

def stage0():
 clock('stage0 before');t=time.monotonic()
 scope={'start_utc':START.isoformat(),'hard_awake_cap_s':14400,'workers':1,'random_namespace':'408000000+; prior391999000 and exposed positive391900502 are hand-fixture exceptions',
 'inputs':['AGENTS.md','notes/IDEAS.md','notes/pending/*_IDEAS_ROWS.md administrative only','notes/EQUAL_PLAINTEXT_VALUE_SCALING_20261030.md','notes/NESTED_CRIB_SIX_FIBRE_INDEPENDENT_REDTEAM_20261030.md','notes/EQUALITY_CRIB_N8_INDEPENDENT_REDTEAM_20261030.md','results/equal_plaintext_value_scaling_20261030/{study.py,counter332.py,oracle331.py,encoding308.py,cnf.py,physical.py,SCOPE.json,REPRODUCE.md,FAILURE_DIAGNOSIS.json,GENERATED_MANIFEST.json,generated/controls_391900502_K0_plant.json}'],
 'excluded_live_steps':[402,406,384,349,394,377],'published_eye_scalars':[363,111,252,867,1027],
 'source_pins':{name:digest(H/name) for name in ['sampler.cpp','run.py','counter332.py','oracle331.py','encoding308.py','cnf.py','physical.py']},'framing_ast_sha256':hashlib.sha256(ast.dump(framing).encode()).hexdigest()}
 dump(H/'SCOPE.json',scope)
 forks=[fork_check(n,A) for n,A in [(4,2),(4,3),(5,2),(5,3),(6,2),(6,3),(7,2),(7,3)]]
 # Exposed hand fixture only, not a new source sample or pilot.
 pp=H/'HAND_POSITIVE_PLANT.json';plant=json.loads(pp.read_text());plant['A']=2
 truth,raw,tested=oracle.physical(5,plant['packet']['cipher'],'K0',plant['words']);m=len(set(sum(plant['packet']['cipher'],[])));lens=list(map(len,plant['words']))
 physical={(tuple(s[:m]),tuple(tuple(s[m+a*5:m+(a+1)*5]) for a in range(2)),tuple(tuple(s[m+10+sum(lens[:b]):m+10+sum(lens[:b+1])]) for b in range(3))) for s in truth['C0']}
 rows,sets,statuses,sec,stem=route(plant,'hand_success',True)
 assert compare(physical,sets['C0'])['status']=='AGREEMENT';assert len(sets['C0'])==16 and len(sets['E_iso_3'])==4
 # Real cap and genuine contradictory-anchor empty branch, serialized through the common route.
 cr,cs,ct,_,capstem=route(plant,'hand_capped',False,60,1);assert not ct['C0']['exact']
 bad={**plant['packet'],'known':[[0,0,0],[0,0,1]]};empty,eo=count(bad,10,100);assert eo['count_exact'] and not empty
 dump(G/'hand_empty.json',{'packet':bad,'output':eo,'status':'EMPTY','count':0,'bits':None,'ratio':'infinity'})
 emptyreload=json.loads((G/'hand_empty.json').read_text());assert emptyreload['output']['status']=='EXHAUSTED' and not emptyreload['output']['witnesses']
 mismatch=compare(physical,sets['C0']-{next(iter(sets['C0']))});dump(G/'hand_mismatch.json',mismatch);assert json.loads((G/'hand_mismatch.json').read_text())['status']=='COUNTER_MISMATCH'
 diag=json.loads((OLD/'FAILURE_DIAGNOSIS.json').read_text());lists=[sat.enc.actions(5,[0,2],a) for a in range(2)];ix=[lists[a].index(diag['key']['actions'][a]) for a in range(2)]
 command(['fixed',5,2,'K0',*ix],G/'hand_infeasible.txt');assert int((G/'hand_infeasible.txt').read_text())==0
 fixture={'verdict':'FAILED_CONTROL','stage0':{'success':{'C0':16,'true':4},'capped':{'exact':False,'bound':'>=1'},'empty':emptyreload,'mismatch':mismatch,'infeasible_key':{'seed':391999000,'exact_feasible_sources':0}},'sampler':{'status':'NOT_RUN'},'rehearsal':{'status':'NOT_RUN'},'pilot':{'status':'NOT_RUN'},'main':{'status':'NOT_RUN'},'interpretation':'Serialized hand-fixture test of every outcome and final prose; no failed research gate.'}
 report(fixture,G/'hand_full_report.md');assert all(x in (G/'hand_full_report.md').read_text() for x in ['COUNTER_MISMATCH','infinity','FAILED_CONTROL','NOT_RUN','exact_feasible_sources'])
 out={'pass':True,'forks':forks,'success_classes':[16,4],'physical_keys':tested,'real_count_cap':True,'genuine_UNSAT_empty':True,'counter_mismatch_detected':mismatch,'infeasible_seed391999000_exact_count':0,'full_report_rebuilt':True,'final_prose_route_rehearsed':True,'whole_s':time.monotonic()-t}
 dump(H/'STAGE0.json',out);clock('stage0 checkpoint');return out

def validation():
 clock('stage1 before');assert json.loads((H/'STAGE0.json').read_text())['pass'];t=time.monotonic();rows=[]
 from scipy.stats import chisquare
 for cell,(n,A) in enumerate([(4,2),(4,3),(5,2)]):
  for mode in ('K0','LF4'):
   wp,sec=weights(n,A,mode,True,1200);wrows=[list(map(int,line.split())) for line in wp.read_text().splitlines()];total=sum(r[1] for r in wrows)
   seed=408010000+100*cell+(mode=='LF4');drawpath=G/f'validation_{n}_{A}_{mode}.txt';dt=command(['draw',n,A,mode,seed,20000,wp],drawpath,600)
   observed=[0]*len(wrows);coord=[0]*A;checked=0;deckobs={};jointobs={}
   for line in drawpath.read_text().splitlines():
    p=make_plant(n,A,mode,seed,line);observed[p['key_id']]+=1;coord[p['words'][0][0]]+=1;checked+=1
    dk=tuple(p['key']['deck']);deckobs[dk]=deckobs.get(dk,0)+1
    group=dk if n==4 else dk[0];jk=(p['key_id'],group);jointobs[jk]=jointobs.get(jk,0)+1
   assert checked==20000
   positive=[(r[1],observed[r[0]]) for r in wrows if r[1]];expected=[20000*w/total for w,o in positive]
   assert all(observed[r[0]]==0 for r in wrows if not r[1]);assert min(expected)>=5
   actionp=float(chisquare([o for w,o in positive],expected).pvalue)
   groups=list(itertools.permutations(range(n))) if n==4 else list(range(n))
   joint=[(jointobs.get((r[0],g),0),20000*r[1]/total/len(groups)) for r in wrows if r[1] for g in groups]
   assert min(e for o,e in joint)>=5
   keyp=float(chisquare([o for o,e in joint],[e for o,e in joint]).pvalue)
   deckp=float(chisquare([deckobs.get(d,0) for d in itertools.permutations(range(n))]).pvalue)
   cexp=[20000*sum(r[2+a] for r in wrows)/total for a in range(A)];cp=float(chisquare(coord,cexp).pvalue)
   assert keyp>.001 and cp>.001 and actionp>.001 and deckp>.001,(n,A,mode,keyp,cp,actionp,deckp)
   sh=shape(n);T=[max(e[1]+e[-1] for e in sh['iso'] if e[0]==0),sh['lengths'][1]-1,sh['lengths'][2]-1];tail=sum(sh['lengths'])-sum(T)
   row={'n':n,'A':A,'mode':mode,'keys_action_tuples':len(wrows),'zero_source_action_tuples':sum(r[1]==0 for r in wrows),'exact_conditioned_prefix_pairs':total,'tail':tail,'exact_joint_key_source_count':total*A**tail*math.factorial(n),'draws':checked,'all_feasible_reencrypt':True,'brute_count_mismatches':0,'key_marginal_p':keyp,'key_test_groups':'full action tuple and full deck permutation' if n==4 else 'full action tuple and first deck card; full deck marginal tested separately','action_marginal_p':actionp,'deck_marginal_p':deckp,'source_coordinate0_p':cp,'smallest_expected_key_bin':min(e for o,e in joint),'weights_and_brute_s':json.loads(wp.with_suffix('.time.json').read_text())['whole_s'],'draw_s':dt}
   rows.append(row);dump(H/'SAMPLER_VALIDATION.json',{'pass':True,'cells':rows,'whole_s':time.monotonic()-t});clock(f'stage1 {n} {A} {mode} checkpoint')
   if time.monotonic()-t>3000:raise TimeoutError('stage1 50-minute cap')
 clock('stage1 checkpoint');return rows

def rehearsal():
 clock('stage2 before');assert len(json.loads((H/'SAMPLER_VALIDATION.json').read_text())['cells'])==6;t=time.monotonic();rows=[]
 for n in (5,6):
  for mode in ('K0','LF4'):
   pp,sampling_s=plants(n,2,mode,408200000+1000*n+100*(mode=='LF4'),3)
   for plant in pp:
    p=plant['packet'];truth,raw,tested=oracle.physical(n,p['cipher'],mode,plant['words']);m=len(set(sum(p['cipher'],[])));lens=list(map(len,p['cipher']))
    phys={(tuple(s[:m]),tuple(tuple(s[m+a*n:m+(a+1)*n]) for a in range(2)),tuple(tuple(s[m+2*n+sum(lens[:b]):m+2*n+sum(lens[:b+1])]) for b in range(3))) for s in truth['C0']}
    rr,sets,statuses,sec,stem=route(plant,'rehearsal',True)
    for name,e,eq in levels(plant):
     expected=filter_set(phys,eq);cmp=compare(expected,sets[name]);assert statuses[name]['exact'] and cmp['status']=='AGREEMENT'
    row={'n':n,'A':2,'mode':mode,'seed':plant['seed'],'levels':len(rr),'set_differences':0,'true_nested_planted':True,'false_excludes_plant':True,'classes':[r['classes'] for r in rr],'rows':rr,'counter_s':sec,'sampler_batch_s':sampling_s,'physical_keys':tested,'stem':stem};rows.append(row)
    dump(H/'REHEARSAL.json',{'pass':True,'fibres':len(rows),'set_comparisons':sum(r['levels'] for r in rows),'set_differences':0,'rows':rows,'whole_s':time.monotonic()-t});clock(f"stage2 {plant['seed']} {mode} checkpoint")
    if time.monotonic()-t>1800:raise TimeoutError('stage2 30-minute cap')
 return rows

def bootstrap_interval(values,seed,draws=20000,size=None):
 import numpy as np
 x=np.array(values,dtype=float);assert len(x)>0 and np.all(np.isfinite(x))
 rng=np.random.default_rng(seed);n=size or len(x)
 means=x[rng.integers(0,len(x),size=(draws,n))].mean(axis=1)
 lo,hi=map(float,np.quantile(means,[.025,.975]));return [lo,hi]

def work_units(n,A):
 # Conservative operation proxy: full body automata plus the unfiltered two-body join.
 sh=shape(n);o=max(1,n//3);k=o;o2=max(1,o//2)
 T=[o+2+k,n+4,n+5]
 keys=math.prod(len(sat.enc.actions(n,bank(n,A),a)) for a in range(A))
 return keys*(sum(A**v*n for v in T)+A**T[0]*A**(T[1]-o-k)*8*max(1,A-1))

def pilot():
 clock('stage3 before');re=json.loads((H/'REHEARSAL.json').read_text());assert re['pass'] and re['fibres']==12
 t=time.monotonic();freeze={'seeds':{'K0':408300000,'LF4':408300100},'n':6,'A':3,'plants_per_reader':2,
 'seconds_per_C0':90,'class_cap':20000,'positive_control':'stage0 exposed 16->4 exact drop',
 'bootstrap':'20,000 resamples of size8 from the two pilot plant values separately per reader, 95% percentile interval; half-width=(high-low)/2',
 'forecast':'2x measured source-counter costs scaled by explicit operation proxy plus 2x worst measured per-fibre worker cost, all readers and cells; 900s delivery reserve',
 'gate':'max bootstrap half-width <= .25 and complete pilot and 2x forecast fits both global and 90-minute main budgets',
 'main_budget_s':5400,'source_pins':{x:digest(H/x) for x in ['run.py','sampler.cpp']}}
 dump(H/'PILOT_FREEZE.json',freeze);outrows=[];sampler_s={};counter_s=[];stems=[]
 for mode in ('K0','LF4'):
  clock('stage3 '+mode+' source counter before')
  pp,ss=plants(6,3,mode,freeze['seeds'][mode],2,1200);sampler_s[mode]=ss
  for plant in pp:
   rr,sets,statuses,sec,stem=route(plant,'pilot',False,90,20000);stems.append(stem);counter_s.append(sec)
   assert all(s['exact'] for s in statuses.values()),'pilot count incomplete'
   outrows.append({'mode':mode,'seed':plant['seed'],'rows':rr,'whole_counter_s':sec,'stem':stem})
   dump(H/'PILOT_CHECKPOINT.json',{'rows':outrows,'sampler_s':sampler_s});clock('stage3 pilot fibre checkpoint')
   if time.monotonic()-t>1800:raise TimeoutError('stage3 30-minute cap')
 dump(H/'PILOT_SEAL.json',{'stems':stems,'outputs':{s:digest(G/(s+'_sets.json')) for s in stems}})
 calibration=[]
 for mi,mode in enumerate(('K0','LF4')):
  values=[next(r['bits_per_equality'] for r in p['rows'] if r['level']=='E_iso_6') for p in outrows if p['mode']==mode]
  ci=bootstrap_interval(values,408310000+mi,size=8);calibration.append({'mode':mode,'pilot_bits_per_equality':values,'expected_n8_bootstrap95':ci,'half_width':(ci[1]-ci[0])/2})
 cells=[(n,A) for n in (5,6,7) for A in (2,3)]
 # N6/A3 tables are already available. Small A2 tables are also reusable from rehearsal.
 missing=[(n,A,mode) for n,A in cells for mode in ('K0','LF4') if not (G/f'weights_N{n}_A{A}_{mode}.txt').exists()]
 base=max(sampler_s.values());source_forecast=sum(base*work_units(n,A)/work_units(6,3) for n,A,mode in missing)
 # Include rebuilding selected-key source tables and full route serialization, not only solver queries.
 key6=math.prod(len(sat.enc.actions(6,bank(6,3),a)) for a in range(3))
 draw_forecast=8*sum(base*work_units(n,A)/work_units(6,3)*key6/math.prod(len(sat.enc.actions(n,bank(n,A),a)) for a in range(A)) for n,A in cells for mode in ('K0','LF4'))
 counter_forecast=max(counter_s)*96*4 # extra N7 encoding-cost factor, on top of 2x safety
 forecast=2*(source_forecast+draw_forecast+counter_forecast)
 optional_source=sum(base*work_units(n,4)/work_units(6,3) for n in (5,6,7) for mode in ('K0','LF4'))
 optional_forecast=2*(optional_source+max(counter_s)*48*8)
 available=(END-datetime.datetime.now(datetime.timezone.utc)).total_seconds()-900
 include_a4=forecast+optional_forecast<=available
 if include_a4:cells += [(n,4) for n in (5,6,7)];forecast+=optional_forecast
 maxhw=max(c['half_width'] for c in calibration)
 passed=maxhw<=.25 and forecast<=available
 required_n=max(8,math.ceil(8*(maxhw/.25)**2)) if maxhw else 8
 result={'pass':passed,'verdict':'PROCEED' if passed else 'PILOT_STOP','rows':outrows,'sampler_s':sampler_s,'counter_s':counter_s,'calibration':calibration,'max_half_width':maxhw,'forecast_s_at_2x':forecast,'available_s':available,'source_forecast_before_2x':source_forecast,'draw_forecast_before_2x':draw_forecast,'counter_forecast_before_2x':counter_forecast,'optional_A4_additional_s_at_2x':optional_forecast,'include_A4':include_a4,'main_cells':cells,'required_n_for_half_width_025_approx':required_n,'positive_control_exact_bits':2,'positive_control_detected':True,'whole_s':time.monotonic()-t,
 'calibration_limit':'n=2 per reader gives an unstable empirical bootstrap; zero observed variance does not establish zero population variance.'}
 dump(H/'PILOT.json',result);clock('stage3 checkpoint');return result

def apply_budget_amendment():
 # The initial in-flight pilot used an inherited 90-minute main cap. The task sets
 # only the four-hour total cap. Preserve that provisional receipt and apply the
 # recorded correction, without changing any sample, count, calibration or forecast.
 original=H/'PILOT_INITIAL_BUDGET.json'
 if not original.exists():original.write_bytes((H/'PILOT.json').read_bytes())
 p=json.loads(original.read_text())
 # Dimensional correction: a selected-key draw costs a fraction of the complete
 # all-key table build. Use its directly measured cost per pilot plant; never
 # charge a complete all-key build to each selected-key draw.
 draw_per_plant=max((p['sampler_s'][mode]-json.loads((G/f'weights_N6_A3_{mode}.time.json').read_text())['whole_s'])/2 for mode in ('K0','LF4'))
 key6=math.prod(len(sat.enc.actions(6,bank(6,3),a)) for a in range(3))
 corrected=8*sum(draw_per_plant*work_units(n,A)/work_units(6,3)*key6/math.prod(len(sat.enc.actions(n,bank(n,A),a)) for a in range(A)) for n,A in p['main_cells'] for mode in ('K0','LF4'))
 p['draw_forecast_before_2x']=corrected
 p['forecast_s_at_2x']=2*(p['source_forecast_before_2x']+corrected+p['counter_forecast_before_2x'])
 p['available_s']=(END-datetime.datetime.now(datetime.timezone.utc)).total_seconds()-900
 p['pass']=p['max_half_width']<=.25 and p['forecast_s_at_2x']<=p['available_s']
 p['verdict']='PROCEED' if p['pass'] else 'PILOT_STOP';p['budget_amendment']='PILOT_BUDGET_AMENDMENT.json'
 p['forecast_correction']={'measured_selected_key_draw_s_per_plant':draw_per_plant,'initial_draw_forecast_before_2x':json.loads(original.read_text())['draw_forecast_before_2x'],'reason':'Replace an erroneous all-key/per-key dimensional factor with directly measured selected-key draw cost. All provisional results remain preserved; no new plants or main data.'}
 dump(H/'PILOT.json',p);return p

def mainrun():
 clock('stage4 before');p=json.loads((H/'PILOT.json').read_text());assert p['pass'];t=time.monotonic()
 main_budget=(END-datetime.datetime.now(datetime.timezone.utc)).total_seconds()-900
 config={'cells':p['main_cells'],'plants_per_cell_per_reader':8,'readers':['K0','LF4'],'namespace':408400000,
 'law':'DeltaB(e)=min(c*e*log2(A),B0)','fit':'unweighted least squares across all A2 plants and true nested levels, separately K0 primary/LF4 comparison; c>=0',
 'test':'every A3/A4 cell at every true equality level must have predicted mean bits/equality inside its calibrated 95% bootstrap interval',
 'interval':'20,000 percentile bootstrap replicates per cell; expand the interval around the mean to at least the maximum pilot expected-n8 half-width; report raw and calibrated bounds',
 'minimum_half_width':p['max_half_width'],'censor_rule':'report all; any incomplete count prevents a law verdict and yields PILOT_STOP',
 'negligible':'every K0 final-level calibrated upper95 < .15 bits/equality; assessed before accepted-law verdict',
 'seconds_per_C0':90,'class_cap':20000,'budget_s':main_budget,'source_pins':{x:digest(H/x) for x in ['run.py','sampler.cpp']}}
 dump(H/'MAIN_FREEZE.json',config);rows=[];stems=[];sampling=[]
 for n,A in config['cells']:
  for mi,mode in enumerate(config['readers']):
   clock(f'stage4 N{n} A{A} {mode} before')
   pp,ss=plants(n,A,mode,408400000+10000*n+100*A+mi*1000,8,max(1,(END-datetime.datetime.now(datetime.timezone.utc)).total_seconds()-900));sampling.append({'n':n,'A':A,'mode':mode,'seconds':ss})
   for plant in pp:
    rr,sets,statuses,sec,stem=route(plant,'main',False,90,20000)
    rows.append({'n':n,'A':A,'mode':mode,'seed':plant['seed'],'rows':rr,'counter_s':sec,'stem':stem});stems.append(stem)
    dump(H/'MAIN_CHECKPOINT.json',{'rows':rows,'sampling':sampling});clock('stage4 fibre checkpoint')
    if time.monotonic()-t>main_budget:raise TimeoutError('main global budget with 900-second delivery reserve')
 dump(H/'MAIN_SEAL.json',{'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'outputs':{s:digest(G/(s+'_sets.json')) for s in stems}})
 # Rebuild every numerical row from sealed disk before fitting or judging the law.
 for r in rows:assert reload(r['stem'])==r['rows']
 cells=[];idx=0
 for n,A in config['cells']:
  for mode in config['readers']:
   rs=[r for r in rows if (r['n'],r['A'],r['mode'])==(n,A,mode)];assert len(rs)==8
   final='E_iso_'+str(len(atomic(shape(n)['iso'])));by=[{x['level']:x for x in r['rows']} for r in rs]
   exact=all(d['C0']['exact'] and d[final]['exact'] for d in by);values=[d[final]['bits_per_equality'] for d in by] if exact else []
   entry={'n':n,'A':A,'mode':mode,'plants':8,'C0_bits':[d['C0']['bits'] if d['C0']['exact'] else None for d in by],'censor_rate':sum(not d['C0']['exact'] for d in by)/8,'shared_opening_gain':[d['E_open']['gain_bits'] for d in by],'bits_per_equality':statistics.mean(values) if exact else None,'values':values,'levels':[]}
   for e in range(1,len(atomic(shape(n)['iso']))+1):
    vals=[d['E_iso_'+str(e)]['bits_per_equality'] for d in by];ok=all(isinstance(v,(int,float)) for v in vals)
    if ok:
     raw=bootstrap_interval(vals,408500000+idx);mean=statistics.mean(vals);hw=config['minimum_half_width'];ci=[min(raw[0],max(0,mean-hw)),max(raw[1],mean+hw)]
    else:raw=ci=None;mean=None
    entry['levels'].append({'e':e,'mean':mean,'raw_bootstrap95':raw,'calibrated_bootstrap95':ci});idx+=1
   entry['bootstrap95']=entry['levels'][-1]['calibrated_bootstrap95'];cells.append(entry)
 from scipy.optimize import minimize_scalar
 fits=[];allpass=True
 for mode in config['readers']:
  training=[]
  for r in rows:
   if r['mode']!=mode or r['A']!=2:continue
   d={x['level']:x for x in r['rows']}
   if not d['C0']['exact']:continue
   for x in r['rows']:
    if x['level'].startswith('E_iso_') and x['exact']:training.append((x['e'],d['C0']['bits'],x['gain_bits']))
  def loss(c):return sum((min(c*e,B)-gain)**2 for e,B,gain in training)
  upper=max((B/e for e,B,gain in training),default=0)+1
  opt=minimize_scalar(loss,bounds=(0,upper),method='bounded');choices=[(loss(0),0),(loss(opt.x),float(opt.x)),(loss(upper),upper)];best,c=min(choices)
  checks=[]
  for cell in cells:
   if cell['mode']!=mode or cell['A']==2:continue
   for level in cell['levels']:
    e=level['e'];Bs=cell['C0_bits'];pred=statistics.mean(min(c*e*math.log2(cell['A']),B)/e for B in Bs) if all(B is not None for B in Bs) else None;ci=level['calibrated_bootstrap95'];ok=pred is not None and ci is not None and ci[0]-1e-12<=pred<=ci[1]+1e-12
    checks.append({'n':cell['n'],'A':cell['A'],'e':e,'prediction_bits_per_equality':pred,'interval':ci,'pass':ok});allpass &= ok
  fits.append({'mode':mode,'c':c,'squared_error':best,'A2_training_points':len(training),'heldout':checks})
 censored=any(c['censor_rate'] for c in cells);negligible=all(c['bootstrap95'] is not None and c['bootstrap95'][1]<.15 for c in cells if c['mode']=='K0')
 verdict='PILOT_STOP' if censored else 'CRIB_VALUE_NEGLIGIBLE' if negligible else 'CRIB_LAW_ACCEPTED' if allpass else 'LAW_REJECTED'
 eye=None
 if verdict in ('CRIB_LAW_ACCEPTED','CRIB_VALUE_NEGLIGIBLE'):
  bounds=[c['bootstrap95'] for c in cells if c['mode']=='K0'];eye={'equalities':252,'bit_range':[252*min(x[0] for x in bounds),252*max(x[1] for x in bounds)],'comparison':'414 + (144 to 240) per letter: 4302 to 6894 at A27, 4734 to 7614 at A30','warning':'Order-of-magnitude toy placement only; extrapolating from N<=7 is not a proof.'}
 result={'verdict':verdict,'cells':cells,'fits':fits,'eye_range':eye,'sampling':sampling,'whole_s':time.monotonic()-t,'sealed_then_rebuilt':True};dump(H/'MAIN.json',result);clock('stage4 checkpoint');return result

if __name__=='__main__':
 try:
  if sys.argv[1]=='stage0':stage0()
  elif sys.argv[1]=='validation':validation()
  elif sys.argv[1]=='rehearsal':rehearsal()
  elif sys.argv[1]=='pilot':pilot()
  elif sys.argv[1]=='main':mainrun()
  else:raise ValueError(sys.argv[1])
 except BaseException as e:
  dump(H/'FAILED_CONTROL.json',{'error':repr(e),'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'stage':sys.argv[1]});raise
