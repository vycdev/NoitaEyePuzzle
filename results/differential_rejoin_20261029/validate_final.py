import os
for k in ['OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS']:os.environ[k]='1'
import collections,datetime as dt,hashlib,importlib.util,json,math,random,sys,time
from pathlib import Path
O=Path(__file__).resolve().parent;G=O/'generated';P=json.loads((O/'PROTOCOL.json').read_text());R=json.loads((O/'PILOT.json').read_text());start=time.monotonic()
def h(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def clock(s):
 now=dt.datetime.now(dt.timezone.utc);base=json.loads((O/'CLOCK.jsonl').read_text().splitlines()[0]);q={'stage':s,'utc':now.isoformat(),'charged_seconds':max((now-dt.datetime.fromisoformat(P['start_utc'])).total_seconds(),base['charged_seconds']+time.monotonic()-base['monotonic'])}
 with (O/'CLOCK.jsonl').open('a') as f:f.write(json.dumps(q)+'\n')
 print(q,flush=True)
 if q['charged_seconds']>=12600:raise RuntimeError('cap')
def seed(stage,i,stream):return int.from_bytes(hashlib.sha256(json.dumps([104000000,stage,i,stream],separators=(',',':')).encode()).digest()[:8],'big')
def auc(y,p):
 c=collections.defaultdict(lambda:[0,0])
 for a,b in zip(y,p):c[b][a]+=1
 win=0.;neg=0
 for score,(n,p) in sorted(c.items()):win+=p*(neg+n/2);neg+=n
 pos=sum(y)
 return win/(pos*(len(y)-pos)) if pos and len(y)>pos else None
clock('final_validation_before')
draft=json.loads((O/'STAGE_D_DRAFT.SEAL.json').read_text());assert draft['draft_only'] and not draft['executed'] and h(O/'STAGE_D_DRAFT.md')==draft['sha256']
addendum=json.loads((O/'EQUIVALENCE_METRIC_ADDENDUM.json').read_text());assert h(O/'equivalence_audit.py')==addendum['audit_code_sha256']
assert h(O/'PROTOCOL.json')==(O/'PROTOCOL.sha256').read_text().split()[0]
for row in json.loads((O/'SOLVER_COMMITMENT.json').read_text())['files']:assert h(row['path'])==row['sha256']
plants=[json.loads(x) for x in (G/'plants.jsonl').read_text().splitlines()]
assert len({p['trial'] for p in plants})==8 and len({(p['book']['id'],p['book']['start']) for p in plants})==8
eq=json.loads((O/'EQUIVALENCE_AUDIT.json').read_text());assert eq['primary_reading_unchanged']==R['reading'] and all(x['pass'] for x in eq['positive_controls'])
assert hashlib.sha256((O/'EQUIVALENCE_AUDIT.json').read_bytes()).hexdigest()==R['equivalence_audit']['sha256']
for q in eq['rows']:assert set(map(int,q['true_to_predicted_letter']))==set(range(len(plants[q['plant']]['alphabet']))) and set(q['true_to_predicted_letter'].values())==set(range(len(plants[q['plant']]['alphabet'])))
seals={(s['plant'],s['mode'],s['fit']):s for s in map(json.loads,(O/'OUTPUT_SEALS.jsonl').read_text().splitlines())}
assert len(seals)==len(R['fits'])
module=Path('/Users/vycdev/code/NoitaEyePuzzle-lane2/scripts/finite_m_redteam_20261029.py');spec=importlib.util.spec_from_file_location('fresh98',module);F=importlib.util.module_from_spec(spec);spec.loader.exec_module(F)
physical_models=0;physical_chars=0;physical_doubles=0;pool_positions=0;completion=[];rows=[]
for fit in R['fits']:
 i,mode,fi=fit['plant'],fit['mode'],fit['fit'];p=plants[i];inp=G/f'fit_{i}_{mode}_{fi}.txt';out=G/f'fit_{i}_{mode}_{fi}.json';seal=seals[i,mode,fi];assert h(inp)==seal['input_sha256'] and h(out)==seal['sha256']==fit['output_sha256'];z=json.loads(out.read_text());assert z['physical_prediction_check'] and z['legal_all_pool'];assert p['book']['id'] not in fit['language_model']['model_books'] and fit['language_model']['book']!=p['book']['id']
 tok=iter(inp.read_text().split());A=int(next(tok));mm=int(next(tok));cap=float(next(tok));ss=int(next(tok));assert A==len(p['alphabet']) and mm=='KEU'.index(mode) and cap==6 and ss==seed('solver',p['trial'],f'{mode}:{fi}');lens=[int(next(tok)) for _ in range(9)];pt=[[int(next(tok)) for _ in range(n)] for n in lens];ng=int(next(tok));groups=[[int(next(tok)) for _ in range(n)] for n in lens];lm=[float(next(tok)) for _ in range(A*A)];assert int(next(tok))==36
 rr=random.Random(seed('split',p['trial'],'shared'));nr=random.Random(seed('null',p['trial'],f'{mode}:{fi}'));ys=[];test=[];pair_specs=[]
 for a in range(9):
  for b in range(a+1,9):
   ia,ib,d,n=[int(next(tok)) for _ in range(4)];assert ia==a and ib==b and n==min(lens[a],lens[b]);actual_d=next(t for t in range(n) if p['pt'][a][t]!=p['pt'][b][t]);assert d==actual_d;true=[int(p['ct'][a][t]==p['ct'][b][t]) for t in range(d+1,n)];tr=set(rr.sample(range(len(true)),3*len(true)//4));target=true[:]
   if fi:nr.shuffle(target)
   assert sum(target)==sum(true);labels=[int(next(tok)) for _ in true];assert labels==[v if j in tr else -1 for j,v in enumerate(target)];ys.extend(target);test.extend(j not in tr for j in range(len(true)));pair_specs.append((a,b,d,n))
 assert next(tok,None) is None
 score=auc([y for y,t in zip(ys,test) if t],[x for x,t in zip(z['predictions'],test) if t]);assert abs(score-fit['auc'])<1e-12;pool_positions+=len(ys)*z['pool_size']
 if mode=='K':assert pt==p['pt']
 if mode=='E':
  for t in range(max(lens)):
   for a in range(9):
    for b in range(a+1,9):
     if t<min(lens[a],lens[b]):assert (groups[a][t]==groups[b][t])==(p['pt'][a][t]==p['pt'][b][t])
 if fi in [0,1]:
  U=[]
  for es in z['best_swaps']:
   t=list(range(83))
   for a,b in es:t[a],t[b]=t[b],t[a]
   U.append([(x+1)%83 for x in t])
  k={'D':list(range(83)),'R':z['best_read'],'U':U};ct=F.encode(z['best_plaintext'],k);assert F.decode(ct,k)==z['best_plaintext'];dd=sum(a==b for row in ct for a,b in zip(row,row[1:]));assert dd==0;physical_models+=1;physical_chars+=sum(map(len,ct));physical_doubles+=dd
  # A top8 mean prediction must include the independently checked best model's vote.
  best=[int(ct[a][t]==ct[b][t]) for a,b,d,n in pair_specs for t in range(d+1,n)]
  assert all(v-1e-8<=s*z['pool_size']<=z['pool_size']-1+v+1e-8 for s,v in zip(z['predictions'],best))
  if fi==0:
   forward={};backward={};conflicts=0
   for xs,ys0 in zip(ct,p['ct']):
    for x,y in zip(xs,ys0):
     if (x in forward and forward[x]!=y) or (y in backward and backward[y]!=x):conflicts+=1
     else:forward[x]=y;backward[y]=x
   completion.append({'plant':i,'mode':mode,'initial_label_completion_possible':conflicts==0,'observed_conflicts':conflicts,'note':'Only checks whether this fixed best candidate admits any global initial labelling; no additional fit/search.'})
 rows.append({'plant':i,'mode':mode,'fit':fi,'heldout_AUC_exact':True,'train_mask_and_19_null_shuffle_replayed':True,'output_and_input_seal_exact':True,'test_labels_absent':True,'plant_book_excluded':True})
# Independently reconstruct all true generating transpositions.
for p in plants:
 for es,U in zip(p['true_swaps'],p['key']['actions']):
  t=list(range(83))
  for a,b in es:t[a],t[b]=t[b],t[a]
  assert [p['key']['S'][x] for x in t]==U
base=json.loads((O/'BASIC_VALIDATION.json').read_text());rng=json.loads((O/'RNG_CHECK.json').read_text());assert base['pass'] and rng['pass']
summary={mode:{'run':sum(r['mode']==mode for r in R['rows']),'successes':sum(r['mode']==mode and r['real_heldout_AUC']>max(r['null_AUCs']) for r in R['rows'])} for mode in 'KEU'}
assert all(summary[m]['successes']==R['summary'][m]['successes'] for m in 'KEU')
reading='NO TRACTION' if R['futility_stopped'] or summary['K']['successes']<6 else 'PROMISING' if summary['E']['successes']>=4 else 'KNOWN-TEXT ONLY';assert reading==R['reading']
result={'pass':True,'basic':base,'MT19937_64_draws_exact':rng['draws'],'fits_checked':len(rows),'heldout_AUCs_independently_exact':len(rows),'all_input_output_seals_exact':True,'all_train_masks_and_null_shuffles_exact':True,'heldout_return_labels_passed_to_solver':0,'true_keys_passed_to_solver':0,'all_LOBO_model_book_lists_verified':True,'native_two_physical_deck_predicate_checks':pool_positions,'independent_step98_best_model_roundtrips':physical_models,'independent_step98_best_model_characters':physical_chars,'independent_step98_best_model_doubles':physical_doubles,'true_swap_factory_replays_exact':8,'equivalence_positive_controls':len(eq['positive_controls']),'maximum_exact_actions_all_alignments':max(q['maximum_exact_action_count_over_all_allowed_alignments'] for q in eq['rows']),'source_windows_and_trials_distinct':8,'stage_D_seal_exact_and_unexecuted':True,'source_book_counts':dict(collections.Counter(p['book']['id'] for p in plants)),'full_initial_label_completion':completion,'complete_key_plaintext_recoveries':sum(x['initial_label_completion_possible'] for x in completion),'summary_recomputed':summary,'frozen_reading_recomputed':reading,'rows':rows,'seconds':time.monotonic()-start,'readability_scope':'K is supplied text. E/U guesses are initialized from public natural text, including null guesses; their readable seed material is not cipher recovery and cannot satisfy the owner gate unreadable-null rule. No recovered readable plaintext or recovery-gate credit.'}
(O/'VALIDATION.json').write_text(json.dumps(result,indent=2,allow_nan=False)+'\n');clock('final_validation_after');print({k:result[k] for k in ['pass','fits_checked','complete_key_plaintext_recoveries','seconds']})
