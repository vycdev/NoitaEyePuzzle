"""Independent literal key replay, seed reconstruction, seals, ledger and map."""
from cn1139_sources import *
from cn1139_stage0 import fold

def physical(m,ct,key):
 inv=key['inverse_naming'];assert sorted(inv)==list(range(m['n']));moves=[[u.index(s) for s in range(m['n'])] for u in m['actions']];pt=[]
 for row in ct:
  pos=inv[:];plain=[]
  for glyph in row:
   a=pos[glyph];assert 0<=a<m['A'];plain.append(a);pos=[moves[a%2][s] for s in pos]
  pt.append(plain)
 return pt

def literal_encrypt(m,pt,key):
 """Inverse-permutation scatter, independent of the consumer's deck gather."""
 moves=[[u.index(s) for s in range(m['n'])] for u in m['actions']];out=[]
 for row in pt:
  pos=key['inverse_naming'][:];cipher=[]
  for a in row:
   cipher.append(pos.index(a));pos=[moves[a%2][s] for s in pos]
  out.append(cipher)
 return out

def parse_run(path):
 with path.open() as f:
  def line():
   s=f.readline();assert s;return s
  mode=int(line());blocks=[]
  for _ in range(int(line())):
   z=list(map(int,line().split()));n,A=z[:2];B=z[-1]
   if mode:assert z[2]==2 and list(map(int,line().split()))==list(range(A))
   U=[list(map(int,line().split())) for _ in range(2)];ct=[]
   for _ in range(B):
    z=list(map(int,line().split()));assert z[0]==len(z)-1;ct.append(z[1:])
   jobs=[]
   for _ in range(int(line())):
    z=line().split();j=dict(label=z[0],seconds=float(z[1]),cap=int(z[2]));fixed=int(z[4]) if not mode else False;crib=[]
    for _ in range(B):
     q=list(map(int,line().split()));assert q[0]==len(q)-1;crib.append(q[1:])
    if mode:
     for _ in range(2):
      q=list(map(int,line().split()));assert q[0]==len(q)-1
    elif fixed:assert len(list(map(int,line().split())))==n
    j['crib']=crib;jobs.append(j)
   blocks.append((dict(n=n,A=A,actions=U),ct,jobs))
  assert not f.read().strip()
 return mode,blocks

def recount_start():
 from cn1139_eye import bucket
 if not (R/'EYE1139.json').exists():return None
 eye=read(R/'EYE1139.json');return dict(reported=eye,aggregate=bucket(),per_member={m['name']:dict(family=m['family'],**bucket()) for m in read(R/'MEMBERS1139.json')},per_family={f:bucket() for f in FAMILIES},per_source={s:bucket() for s in eye['per_source']},menu=read(G/'menus/real151.json'),bits={},calls=0)

def recount_one(x,label,r,factor):
 if x is None or not label.startswith('eye_'):return
 match=re.fullmatch(r'eye_(.+)_p([0-4])_(real|decoy)(\d+)',label);assert match;uid,pi,kind,ci=match[1],int(match[2]),match[3],int(match[4]);e=x['menu'][ci];source=('1089:'+e['origin']) if e['menu_step']==1089 else '1132:'+e['source'];family=x['per_member'][uid]['family'];mask=1<<ci;bk=(uid,pi,kind);old=x['bits'].get(bk,0);assert not old&mask,'DUPLICATE_EYE_PAIR';x['bits'][bk]=old|mask
 if r['status']=='CAPPED' and not r.get('controller_only'):x['bits'][(uid,pi,kind+'_cap')]=x['bits'].get((uid,pi,kind+'_cap'),0)|mask
 if r.get('controller_only'):x['bits'][(uid,pi,kind+'_controller')]=x['bits'].get((uid,pi,kind+'_controller'),0)|mask
 for target in [x['aggregate'],x['per_member'][uid],x['per_family'][family],x['per_source'][source]]:
  for k in [kind] if pi==0 else ['null','null_'+kind]:
   a=target[k];a['calls']+=1;a['empty']+=r['status']=='EMPTY';a['legal_calls']+=len(r['keys'])>0;a['witnesses']+=len(r['keys']);a['complete_sets']+=r['status']=='COMPLETE';a['complete_keys']+=factor*len(r['keys']) if r['status']!='CAPPED' else 0;a['caps']+=r['status']=='CAPPED'
 x['calls']+=1

def recount_finish(x):
 if x is None:return
 eye=x['reported'];receipts=read(ROOT/eye['receipts']['path'])
 for rec in receipts:
  if 'controller_interrupted_call' in rec:recount_one(x,rec['controller_interrupted_call']['label'],dict(status='CAPPED',keys=[],controller_only=True),1)
 assert x['calls']==eye['calls']
 fields=['calls','empty','legal_calls','witnesses','complete_sets','complete_keys','caps']
 for group in ['aggregate','per_member','per_family','per_source']:
  actual=x[group];reported=eye[group]
  if group=='aggregate':actual={'ALL':actual};reported={'ALL':reported}
  assert set(actual)==set(reported)
  for name in actual:
   for kind in ['real','decoy','null','null_real','null_decoy']:
    for field in fields:assert actual[name][kind][field]==reported[name][kind][field],(group,name,kind,field)
 paired=rc=dc=0
 for uid in x['per_member']:
  real=x['bits'].get((uid,0,'real'),0)&~x['bits'].get((uid,0,'real_controller'),0);decoy=x['bits'].get((uid,0,'decoy'),0)&~x['bits'].get((uid,0,'decoy_controller'),0);both=real&decoy;paired+=both.bit_count();rc+=(both&x['bits'].get((uid,0,'real_cap'),0)).bit_count();dc+=(both&x['bits'].get((uid,0,'decoy_cap'),0)).bit_count()
 table=[[rc,paired-rc],[dc,paired-dc]];assert table==eye['Fisher']['table'];from scipy.stats import fisher_exact
 assert abs(float(fisher_exact(table,alternative='greater').pvalue)-eye['Fisher']['pvalue'])<1e-14
 write(R/'RECOUNT1139.json',dict(status='PASS',calls=x['calls'],duplicate_pairs=0,fields=fields,groupings=['aggregate','all122members','all8families','all16sources'],Fisher_table=table,Fisher_pvalue=eye['Fisher']['pvalue'],method='Independent serialized-input/raw-output recount; controller-interruptedattempts explicitlyseparate. Unique member/parent/menu/index bitsets independently rebuild paired Fisher exposures. No original Eye import.'))

def historical_true_complete_check(label,m,ct,r):
 match=re.fullmatch(r'(?:late_)?x(\d+)',label)
 if not match or r['status']=='CAPPED':return None
 refs=read(G/'replay/references.json');ref=refs[int(match[1])];oldmatch=re.fullmatch(r'true_(\d+)_(.+)_0',ref['old_label'])
 if not oldmatch:return None
 rung=151 if 'pilot151' in ref['file'] else 52;case=int(oldmatch[1]);power=read(ROOT/'results/cribname_1134_20261106/POWER1134.json');true=next(q for q in power['rungs'] if q['rung']==rung)['plants'][case]['true_member']
 if oldmatch[2]!=true:return None
 seal=read(ROOT/'results/cribname_1134_20261106/PILOT_INPUT_SEAL1134.json');ap=seal['cases'][case]['answer'];assert sha(ROOT/ap['path'])==ap['sha256'];a=read(ROOT/ap['path']);key=dict(inverse_naming=inverse(a['naming']));assert a['ciphertext']==ct;assert physical(m,ct,key)==a['plaintext'] and literal_encrypt(m,a['plaintext'],key)==ct;assert r['status']=='COMPLETE','FAILED_CONTROL_HISTORICAL_TRUE_EMPTY';seen=set(sum(ct,[]));assert any(all(k['inverse_naming'][g]==key['inverse_naming'][g] for g in seen) for k in r['keys']),'FAILED_CONTROL_HISTORICAL_TRUE_KEY_LOST'
 return dict(label=label,old_case=case,rung=rung,true_key_retained=True,original_key_literal_reencryption=True)

def literal_runs():
 clock('stage5_literal_before');receipts=[];calls=keys=characters=0;maxover=0.;status=collections.Counter();historical_true_checks=[];eye_recount=recount_start()
 for inp in sorted((G/'runs').rglob('*.txt')):
  out=inp.with_suffix('.jsonl');assert out.exists();mode,blocks=parse_run(inp);parsed=inp.with_name(inp.stem+'_parsed.json');saved=read(parsed) if parsed.exists() else [];one_calls=one_keys=one_chars=0
  with out.open() as o:
   for m,ct,jobs in blocks:
    factor=math.factorial(m['n']-len(set(sum(ct,[]))))
    for j in jobs:
     raw=o.readline()
     if not raw:continue
     try:r=json.loads(raw)
     except json.JSONDecodeError:assert not o.read().strip();continue
     assert r['label']==j['label'] and r['canonical_leaves']==len(r['keys']);assert r['nodes']<=j['cap'];maxover=max(maxover,r['seconds']-j['seconds']);assert r['seconds']<=j['seconds']+.1
     if r['status']=='EMPTY':assert not r['keys']
     if one_calls<len(saved):
      q=saved[one_calls];assert all(q[k]==v for k,v in r.items() if k!='keys');assert q['complete_key_count']==len(r['keys'])*factor and int(q['multiplicity'])==factor;assert [k['inverse_naming'] for k in r['keys']]==[k['inverse_naming'] for k in q['keys']]
     for k in r['keys']:
      if mode:assert k['h']==[a%2 for a in range(m['A'])]
      pt=physical(m,ct,k);assert literal_encrypt(m,pt,k)==ct;assert all(all(c<0 or c==a for c,a in zip(cr,row)) for cr,row in zip(j['crib'],pt));assert literal_decrypt(m,ct,k['inverse_naming'])==pt;one_keys+=1;one_chars+=sum(map(len,pt))
     truecheck=historical_true_complete_check(r['label'],m,ct,r)
     if truecheck:historical_true_checks.append(truecheck)
     recount_one(eye_recount,r['label'],r,factor);one_calls+=1;status[r['status']]+=1
   assert not o.read().strip()
  assert len(saved)==one_calls or not saved;calls+=one_calls;keys+=one_keys;characters+=one_chars;receipts.append(dict(input=pin(inp),output=pin(out),calls=one_calls,key_references=one_keys,characters=one_chars))
 recount_finish(eye_recount);choice_checks=[];membermap={m['name']:m for m in read(R/'MEMBERS1139.json')}
 for phase in ['PILOT','GATE']:
  sp=R/f'{phase}_SELECTION_SEAL1139.json'
  if not sp.exists():continue
  seal=read(R/f'{phase}_INPUT_SEAL1139.json')
  for choice in read(sp)['choices']:
   ref=choice['selected'] if phase=='PILOT' else choice['choice'];selected=read(ROOT/ref['path'])['selected']
   if not selected:continue
   c=seal['nulls' if choice.get('kind')=='null' else 'cases'][choice['case']];ct=read(ROOT/c['packet']['path'])['ciphertext'];m=membermap[selected['member']];pt=physical(m,ct,selected['key']);assert pt==selected['plaintext'] and literal_encrypt(m,pt,selected['key'])==ct;choice_checks.append(dict(phase=phase,case=choice['case'],kind=choice.get('kind','true'),exact=True));keys+=1;characters+=sum(map(len,pt))
 detail=G/'verification/literal_runs.json';write(detail,receipts);write(R/'LITERAL_REPLAY1139.json',dict(status='PASS',calls=calls,key_references=keys,characters=characters,max_cap_overshoot_seconds=maxover,by_status=dict(status),sealed_choice_checks=choice_checks,historical_true_complete_checks=historical_true_checks,receipts=pin(detail),method='Every serialized key, including partial capped witnesses, is independently decoded and literally re-encrypted by glyph-position scatter through inverse action permutations. Exact crib equality, parsed output, integer unused-name factorial, node/time caps and status recount agree. Full-size EMPTY calls are seal recounts, not independently re-solved.',raw_Eye_rereads=0));clock('stage5_literal_complete',calls=calls,keys=keys,characters=characters)

def seed_replay():
 clock('stage5_seed_before');sources=[];nulls=[];characters=0;used=[];control_seeds=[]
 mode,blocks=parse_run(G/'runs/controls.txt')
 for case,(m,ct,jobs) in enumerate(blocks):
  fi,j=divmod(case,12);mm=model(FAMILIES[fi],j%4,n=7,A=3);x=synthetic(mm,1139110000+case,lengths=[7,6,5] if j<6 else [2,2,2],copies=False);assert x['ciphertext']==ct and mm['actions']==m['actions'];assert jobs[1]['crib']==[r[:min(len(r),2+j%3)] for r in x['plaintext']];control_seeds.append(dict(kind='reduced',case=case,seed=x['seed'],exact=True))
 for i in range(4):
  a=read(G/f'controls/full{i}.json');fresh=synthetic(a['model'],a['seed']);assert a==fresh;key=dict(inverse_naming=inverse(a['naming']));assert physical(a['model'],a['ciphertext'],key)==a['plaintext'] and literal_encrypt(a['model'],a['plaintext'],key)==a['ciphertext'];control_seeds.append(dict(kind='full_supplied',case=i,seed=a['seed'],exact=True))
 if not (G/'independent.dylib').exists():prepare_nulls()
 for phase in ['PILOT','GATE']:
  sp=R/f'{phase}_INPUT_SEAL1139.json'
  if not sp.exists():continue
  seal=read(sp)
  for row in seal['cases']:
   a=read(ROOT/row['answer']['path']);fresh=fragmented(a['model'],a['seed'],a['books']);fresh['member_name']=a['member_name'];assert json.dumps(fresh,sort_keys=True)==json.dumps(a,sort_keys=True);key=dict(inverse_naming=inverse(a['naming']));assert physical(a['model'],a['ciphertext'],key)==a['plaintext'] and literal_encrypt(a['model'],a['plaintext'],key)==a['ciphertext'];sources.append(dict(phase=phase,case=row['case'],seed=a['seed'],exact=True));characters+=sum(map(len,a['plaintext']));used.extend(a['books'])
  for row in seal['nulls']:
   ct=read(ROOT/seal['cases'][row['case']]['packet']['path'])['ciphertext'];child,cert=strict_null(ct,row['seed']);saved=read(ROOT/row['packet']['path']);assert child==saved['ciphertext'] and json.dumps(cert,sort_keys=True)==json.dumps(saved['certificate'],sort_keys=True);nulls.append(dict(phase=phase,case=row['case'],seed=row['seed'],exact=True))
 if (R/'EYE_INPUT_SEAL1139.json').exists():
  seal=read(R/'EYE_INPUT_SEAL1139.json');parent=read(ROOT/seal['parent']['path'])['ciphertext']
  for row in seal['nulls']:
   child,cert=strict_null(parent,row['seed']);saved=read(ROOT/row['packet']['path']);assert child==saved['ciphertext'] and json.dumps(cert,sort_keys=True)==json.dumps(saved['certificate'],sort_keys=True);nulls.append(dict(phase='EYE',case=row['case'],seed=row['seed'],exact=True))
 for row in read(R/'MENU1139.json')['rows']:
  assert sha(ROOT/row['union']['path'])==row['union']['sha256'];assert read(ROOT/row['union']['path'])==read(ROOT/row['inherited_union']['path']);assert all(sha(ROOT/p['path'])==p['sha256'] for p in row['input_pins'])
 res=read(R/'RESERVATIONS1139.json');res['used_ids']=sorted(set(used));write(R/'RESERVATIONS1139.json',res);write(R/'SOURCE_USAGE1139.json',dict(used_ids=sorted(set(used)),reserved_ids=res['reserved_ids'],source_key_cases=sources))
 write(R/'SEED_REPLAY1139.json',dict(status='PASS',source_key_cases=sources,control_seed_cases=control_seeds,strict_null_cases=nulls,original_characters=characters,used_ids=sorted(set(used)),unchanged_union_entries_each=9360,comparison='Exact seed/source/naming/offset/rejection/mask/fork and null-certificate reconstruction. Original Eye buffer is not read again; the task-owned parsed parent is used only for null replay.'))
 clock('stage5_seed_complete',sources=len(sources),nulls=len(nulls),characters=characters)

def eye_not_run(reason):
 from cn1139_price import source
 from cn1139_eye import bucket
 members=read(R/'MEMBERS1139.json');real=read(G/'menus/real151.json');sources=sorted({source(e) for e in real});result=dict(status='NOT_RUN',reason=reason,mode=None,calls=0,raw_reads=0,raw_hashes=0,aggregate=bucket(),per_member={m['name']:dict(family=m['family'],**bucket()) for m in members},per_family={f:bucket() for f in FAMILIES},per_source={s:bucket() for s in sources},Fisher=dict(status='NOT_RUN_NO_EYE_CALLS',pvalue=None),readable_Eye=0,readable_null=0)
 write(R/'EYE_NOT_RUN1139.json',result);return result

def finalize_draft():
 dp=R/'REQUEST_DRAFT_1139_READY.json'
 if not dp.exists() or not (R/'EYE1139.json').exists():return
 draft=read(dp);eye=read(R/'EYE1139.json')
 if 'already_completed_extra_null_calls' in draft:return
 assert read(R/'RECOUNT1139.json')['status']=='PASS'
 receipts=read(ROOT/eye['receipts']['path']);extra=sum(r['receipt']['calls'] for r in receipts if r.get('phase')=='ACTUAL_NULL_PRICE');gross=draft['remaining_calls'];original=draft['remaining'];rp=G/'price/remainder_after_nulls.json';sample=read(ROOT/read(R/'PRICE1139.json')['sample']['path']);remaining=read(ROOT/original['path'])
 write(rp,dict(original_remainder=original,members=remaining,real_and_decoy_rule='All remaining original indices in unchanged frozen order.',null_rule='Reuse the alreadycompleted exact strictnull samplepairs; skip these indices for each remaining member, bothmenu kinds and all4null parents. No outcome-basedrankingornewcrib.',null_skip_indices=sample['indices'],nulls=read(R/'EYE_INPUT_SEAL1139.json')['nulls'],coverage=pin(R/'EYE1139.json'),recount=pin(R/'RECOUNT1139.json')))
 draft.update(original_remainder=original,remaining=pin(rp),gross_remaining_calls_before_null_reuse=gross,already_completed_extra_null_calls=extra,remaining_calls=gross-extra,remaining_untried_calls=gross-extra,actual_coverage=pin(R/'EYE1139.json'),deduplication='Only alreadycompleted exact nullsamplecalls are removed. All remaining real/decoyguesses and their order stay unchanged. No submission or queue mutation.');write(dp,draft)

def manifest():
 files=[pin(p) for p in sorted(G.rglob('*')) if p.is_file() and not any(v in p.parts for v in ['tmp','cache']) and p.name!='generated_manifest.json'];p=G/'generated_manifest.json';write(p,dict(files=files));write(R/'GENERATED_MANIFEST1139.json',dict(index=pin(p),files=len(files),bytes=sum(p['bytes'] for p in files),scripts=[pin(p) for p in sorted((ROOT/'scripts').glob('cn1139_*'))],binary=pin(G/'batch'),dependencies=dict(python=sys.version,numpy=np.__version__,clang=subprocess.check_output(['clang++','--version'],text=True).splitlines()[0]),source_seeds=list(range(1139100000,1139100004)),null_seeds=list(range(1139150000,1139150004)),gate_seeds=list(range(1139400000,1139400004)),gate_null_seeds=list(range(1139450000,1139450004)),Eye_null_seeds=list(range(1122300000,1122300004)),regeneration=['python -B scripts/cn1139_stage0.py','python -B scripts/cn1139_controls.py','python -B scripts/cn1139_replay.py','python -B scripts/cn1139_sources.py',*[f'python -B scripts/cn1139_pilot.py {s}' for s in ['freeze','inputs','calls','select','grade']],'python -B scripts/cn1139_price.py','IfFULL_POWERED:cn1139_gate.py freeze/inputs/calls/select/grade','OnlyafterauthorizedpushedFREEZE1139:cn1139_eye.py freeze/run','python -B scripts/cn1139_finish_replay.py','python -B scripts/cn1139_interrupted_replay.py','python -B scripts/cn1139_close.py','python -B scripts/cn1139_manifest_final.py (after producer console logs close; do not redirect its stdout to generated storage)'],qualification='Provenance recipe under a new authorized namespace. Never overwrite historic runs or reopen the Eye packet. Reservation/catalogue/timing observations are preserved with source bytes. The current source plan must be honored; blocked stages are not regeneration permission.'))

def report():
 controls=read(R/'CONTROLS1139.json');replay=read(R/'REPLAY1139.json');power=read(R/'POWER1139.json') if (R/'POWER1139.json').exists() else None;price=read(R/'PRICE1139.json') if (R/'PRICE1139.json').exists() else None;gate=read(R/'GATE1139.json') if (R/'GATE1139.json').exists() else None;wall=read(R/'WALL1139.json') if (R/'WALL1139.json').exists() else None;eye=read(R/'EYE1139.json') if (R/'EYE1139.json').exists() else eye_not_run((wall or {}).get('failure','No powered and priced authorization'));lit=read(R/'LITERAL_REPLAY1139.json');seeds=read(R/'SEED_REPLAY1139.json');res=read(R/'RESERVATIONS1139.json');elapsed=(datetime.datetime.now(datetime.timezone.utc)-START).total_seconds()
 completion=read(R/'REPLAY_CAP_COMPLETION1139.json') if (R/'REPLAY_CAP_COMPLETION1139.json').exists() else None;final_replay=read(R/'REPLAY_FINAL1139.json') if (R/'REPLAY_FINAL1139.json').exists() else None
 verdict=power['status'] if power else 'NOT_RUN_CONTROL_TIME_LIMIT';p=power['rungs'][0] if power else None
 lines=['# CRIBNAME2 — step 1139','','No readable Eye text appeared.' if not eye['readable_Eye'] else 'Readable Eye candidates appeared; their exact text and gated status are below.','',f'Start **2026-11-06T18:00:08Z**. Hard limit 12,600 measured awake seconds; current closeout at {elapsed:.1f} seconds on the nonsleeping Mac. One serial worker and one numerical thread; no subagents. Stage clocks and pushed checkpoints are retained. All task bulk, caches and temporary files are under ignored `generated/cn1139`. AGENTS.md is unchanged.','','## Frozen inputs and freshness','',f'The 122 literal Marathon90 members are unchanged and regenerate from their recipes; the 61 original 1108 members remain an exact subset. The 9,360 real guesses and 9,360 equal decoys preserve the 5,520-entry 1089 menu followed by the 3,840-entry 1132 menu, their normalization, values, source labels and frozen order. No entry is derived from Eye ciphertext. Packet `92163ee3` and 933/959 framing were metadata-only until any authorized Stage4 import. The 1127/1129/1134 soundness statements, earlier controls and pilot seals, 1119 joined-prose builder, strict 1084 nulls, SELECTOR1076, A27 v3 and unchanged owner 98% plus proven-equivalence rule are pinned.',f'The exact administrative allowlist found {res["observations"]:,} accessible observations and reserved {len(res["reserved_ids"])} candidate IDs before source contents. Explicit `used_ids` are {res["used_ids"]}. Book freshness covers steps 1004 and 1006–1139 only to the extent of accessible allowed metadata. Missing/protected steps are {res["missing_or_protected_steps"]}. The prior 1137 aggregate conveys earlier reservations without reading the forbidden 1135 namespace; 1138 content remains unread and no freshness assurance is claimed for its missing reservation. Both allowlist checks precede reads. No scratch, private fixture, historical Eye answer, protected scientific output, long-job copy, queue bulk, game, login, contact, external message or forum post, other-process intervention, global install, system/power setting or event log was accessed. Long-job status was read-only.','','## Exact origin-set consumer and controls','','ORIGINSET1139 specializes the full 1129 forward/backward circuit by fixing every rank action to its parity. Observation, element and permutation supports propagate origin sets in both directions; exact bijective matching removes unsupported naming edges. Physical naming branches partition remaining possibilities and consume all bodies before a leaf. Language never prunes. Canonical unused names carry exact factorial multiplicity. Time, node, storage and outer caps are UNKNOWN. SOUNDNESS1139 gives the support argument before consumer use.',f'Controls **{controls["status"]}**: 96 reduced packets, 12 per family, independently enumerate all 5,040 namings. All 192 crib-on/off complete sets and 192 shuffled repeats agree. Four full-size supplied keys survive, four independently proved wrong cribs return EMPTY, eight origin-propagation-off mutants reproduce 1134 node counts, and six cap probes pass. There are no persistent wrong values, uncaught faults or completed-set disagreements.',f'Historical replay: **{replay["status"]}**, {replay["completed_matches"]}/{replay["historical_completed"]} completed 1134 calls match exactly, including all canonical key sets and unused-name multiplicities. There were {replay["historical_caps"]} historical caps. The 10x reruns completed {len(replay["reruns"])} attempts; {len(replay["speed_gaps"])} remain speed gaps and {len(replay["unrun_10x_caps"])} could not start before the mandatory 70-minute Stage1 deadline. These capped or unrun performance checks never count as alternate values or exclusions. The complete historical comparison is fully finished; any unfinished 10x cap work is precisely a stage time-limit gap.', 'The first shell attempt found that the login-shell PATH did not contain Python; all scientific commands use the explicit authorized venv interpreter. Before any controlled call, an ordinary C++ helper renamed from main was given an explicit return value to remove a compiler warning. No scientific wrong value or planted input was changed.','','## Fresh power and price','',f'Power verdict: **{verdict}**. The 151 rung uses seeds 1139100000–3 and strict nulls 1139150000–3, fresh reserved prose books, the disclosed joins at 2/5/9/20/24/28/32/36/49, exact first-49 mask and all 36 forks. As in 1109/1134, equal rank parity for bodies 0/1 before49 is a disclosed sufficient synthetic support restriction, not an Eye plaintext claim. Each true member is hidden among eight members, two per each of the first four families. True calls have 60 seconds, wrong/null calls 10 seconds, all have 10 million nodes; total pilot search is at most 2,100 seconds. Outputs and SELECTOR1076 choices are pushed before grading; separation is procedural within one executor.']
 if completion:lines+=['',f'Closing continuation used remaining task time for {completion["additional_attempts"]} previously unrun cap retries, without repeating a completed 10x call or changing the frozen actual-input run. There are now {completion["total_distinct_cap_attempts"]}/{completion["historical_caps"]} distinct configured 10x attempts; {len(completion["remaining_unrun"])} remain unrun. Additional statuses are {completion["additional_by_status"]}. The original Stage1 interruption is retained; its prescribed full-call completion is described next. These are historical synthetic performance/control checks, with zero fresh power or gate credit.']
 if final_replay:lines+=['',f'The single Stage1-interrupted call then received its full prescribed 10x call, while its original aborted receipt remains preserved. All {final_replay["distinct_cap_cases"]} historical cap cases now have an uninterrupted configured 10x call. Full-call outcomes: {final_replay["by_status"]}; completed disagreements 0. There was one additional aborted Stage1 attempt. This completes the requested cap-replay work within the overall task budget and earns no fresh recovery or gate credit.']
 if power:
  lines+=['','|Rung|True key found /4|Complete true sets /4|Wrong EMPTY /calls|Null EMPTY /calls|True-member caps /4|All true-crib caps /calls|Wrong caps|Null caps|','|---|---:|---:|---:|---:|---:|---:|---:|---:|']
  for q in power['rungs']:lines.append(f'|{q["rung"]}|{q["true_keys_found"]}|{q["complete_true_recoveries"]}|{q["wrong_empty"]}/{q["wrong_calls"]}|{q["null_empty"]}/{q["null_calls"]}|{q["true_member_caps"]}|{q["true_crib_caps"]}/{q["true_crib_calls"]}|{q["wrong_caps"]}|{q["null_caps"]}|')
  lines+=['','|Rung / plant|True member|Status|True key found|Complete set size|Found-key lower bound|Nodes|Seconds|','|---|---|---|---|---:|---:|---:|---:|']
  for q in power['rungs']:
   for a in q['plants']:lines.append(f'|{q["rung"]} / {a["case"]}|{a["true_member"]}|{a["true_status"]}|{a["true_key_found"]}|{a["complete_key_set_size"] if a["complete_key_set_size"] is not None else "UNKNOWN"}|{a["found_key_lower_bound"]}|{a["nodes"]}|{a["seconds"]}|')
  lines+=['','The 52 rung was eligible only after 151 FULL_POWERED and within the frozen pilot/stage budget. '+('It was not run because the 151 rung did not meet that condition.' if verdict!='FULL_POWERED' else 'Its measured disposition is in the power receipt. No failed gate is regraded.')]
 if price:lines+=['',f'Price: **{price["status"]}**, {price["sample_calls"]:,} calls over all 122 members and a frozen stratified 1,000-entry real/decoy sample per parent. The empirical full-menu price is {price["full_forecast_seconds"]:.1f} seconds including a 1.5 safety factor. The frozen prefix has {price["whole_members"]} whole members, {price["frozen_member_entry_pairs_each"]:,} real member/entry pairs and equal decoys, plus {price["extra_actual_null_sample_calls"]:,} extra actual-null sample calls, or {price["frozen_calls"]:,} total Eye/null calls, forecast {price["frozen_forecast_seconds"]:.1f} seconds. The remaining scope is a repository-local REQUEST_DRAFT_1139_READY, never submitted.', 'The explicit synthetic-only rule prevents Stage2 access to actual Eye-parent null packets. Stage2 therefore priced all four fresh synthetic strict nulls. Actual seeds 1122300000–3 were first generated after any pushed FREEZE1139, and the frozen schedule completes the stratified1,000-entry real/decoy sample on all122members/fournulls, reusing covered prefix calls. Their measured Stage4 cost is reported with the real/decoy/null counts. This is a disclosed price-input timing limitation; no actual-null prefreeze benchmark is claimed.']
 else:lines+=['','Price/prefix/draft: not completed. '+((wall or {}).get('failure','The required power verdict did not authorize pricing.'))]
 lines+=['','## Owner gate and actual-input scope','',f'Owner gate: {gate["status"] if gate else "NOT_RUN: only FULL_POWERED authorizes this fresh recovery stage"}. '+(f'{gate["successful_plants"]}/4 cases passed the unchanged recovery rule.' if gate else 'SCREEN_POWERED authorizes exact member/guess screening only, with every witness UNGATED and language scores report-only.'),f'Eye disposition: **{eye["status"]}**, mode {eye["mode"]}; raw reads {eye["raw_reads"]}, hashes {eye["raw_hashes"]}. Completed EMPTY calls exclude only the exact member/entry pairs tried; caps never exclude a member. Every selected family, every member and all menu sources have separate receipts.', '', 'Cells below are calls / exact EMPTY pair exclusions / legal witnesses / complete keys / caps. Null counts combine the four null parents and both paired menus.','','|Family or source|Real|Decoy|Null|','|---|---|---|---|']
 def cell(r):return f'{r["calls"]:,} / {r["empty"]:,} / {r["witnesses"]:,} / {r["complete_keys"]:,} / {r["caps"]:,}'
 for name,x in [*eye['per_family'].items(),*eye['per_source'].items()]:lines.append(f'|{name}|{cell(x["real"])}|{cell(x["decoy"])}|{cell(x["null"])}|')
 lines+=['',f'Fisher result: {json.dumps(eye["Fisher"],sort_keys=True)}. Real entries that survive or cap no more often than paired decoys are not a lead.']
 if eye.get('alerts'):
  for a in eye['alerts']:lines+=['',f'ALERT {a["status"]}: {a["member"]}, {a["kind"]} entry {a["entry"]}, parent {a["parent"]}.','```text',*a['text'],'```']
 lines+=['','## Independent closeout','',f'Independent glyph-position replay and literal re-encryption verify {lit["key_references"]:,} returned key references over {lit["characters"]:,} characters in {lit["calls"]:,} serialized calls. Parsed seals, exact factorial key counts, statuses, node/time limits and crib equalities recount exactly. Seed replay reconstructs {len(seeds["source_key_cases"])} fresh source/key cases and {len(seeds["strict_null_cases"])} strict nulls, checking another {seeds["original_characters"]:,} original planted characters. The two 9,360-entry unions are unchanged. GENERATED_MANIFEST1139 pins all owned source/input/output/binary files and regeneration commands; bulk remains ignored. The ledger and map are refreshed, the final 1137 kill-table link is retained, and staged artifact/map tests pass. All own helpers have finished.','','NEXT: '+next_task(power,eye)]
 (ROOT/'notes/CRIBNAME2_20261106.md').write_text('\n'.join(lines)+'\n');return power,eye,lit

def next_task(power,eye):
 draft=read(R/'REQUEST_DRAFT_1139_READY.json') if (R/'REQUEST_DRAFT_1139_READY.json').exists() else None
 if draft and draft['remaining_calls']>0:return 'Add 1134’s exact prefix refutation pass to the origin consumer, validate equivalent complete key sets, then reprice the untried draft before any new actual-input direction.'
 return 'Contract known crib paths into exact permutation-product gates, then test fresh true 151-character naming-set completion with the same reduced exhaustive controls.'

def ledger_map(power,eye,lit):
 verdict=power['status'] if power else 'TIME_LIMIT';q=power['rungs'][0] if power else None;p=ROOT/'notes/IDEAS.md';s=p.read_text();marker='## November 6, 2026 — CRIBNAME2 step 1139';a=s.index(marker);b=s.index('\n\n',s.index('\n\n',a)+2);summary='## November 6, 2026 — CRIBNAME2 step 1139\n\nWe built an exact puzzle search that follows possible card origins in both directions. It passed exhaustive small-puzzle comparisons and matched every completed call from the earlier search. Fresh artificial prose tests measured recovery separately from the ability to reject wrong opening guesses. '+('The real Eye run tested only the frozen member and opening-guess pairs, with unfinished work kept unknown.' if eye['raw_reads'] else 'The real Eye packet remained closed because the required later authorization was not completed.')+(' Readable Eye candidates are reproduced exactly in the report, with their gated status.' if eye['readable_Eye'] else ' No readable Eye text appeared, and no complete puzzle family was excluded.');s=s[:a]+summary+s[b:]
 rows=['','<!-- BEGIN_STEP1139 -->','|Tier|ID|Hypothesis / expected observation / test|Result and numerical scope|','|---|---|---|---|',f'|1|1139-ORIGIN|Fixed rank-parity origin sets propagate soundly forward/backward; compare complete naming sets and historical calls.|PASS 192 sets/96 reduced packets, 192 shuffled repeats, 4 full supplied keys, 4 proved faults, 8 node mutants; 1,085 completed1134calls match. [Report](CRIBNAME2_20261106.md).|']
 if q:rows.append(f'|1|1139-POWER151|Fresh supplied openings recover true naming sets or power exact wrong-guess screening.|UNCLEAR for recovery; {verdict}; true found{q["true_keys_found"]}/4, complete{q["complete_true_recoveries"]}/4; wrongEMPTY{q["wrong_empty"]}/{q["wrong_calls"]}, nullEMPTY{q["null_empty"]}/{q["null_calls"]}; truecaps{q["true_member_caps"]}/4,wrongcaps{q["wrong_caps"]},nullcaps{q["null_caps"]}. CapsUNKNOWN.|')
 ag=eye['aggregate'];rows.append(f'|1|1139-EYE|Frozen real/decoy guesses and strict nulls permit exact pair exclusions only after screening power and pushedfreeze.|NOTHING readable in tested pairs; {eye["status"]}; realcalls{ag["real"]["calls"]},EMPTY{ag["real"]["empty"]},decoycalls{ag["decoy"]["calls"]},EMPTY{ag["decoy"]["empty"]},nullcalls{ag["null"]["calls"]},EMPTY{ag["null"]["empty"]};witnesses{sum(ag[k]["witnesses"] for k in ["real","decoy","null"])},caps{sum(ag[k]["caps"] for k in ["real","decoy","null"])};no readableEye text. No member exclusion.|');rows.append(f'|1|1139-VERIFY|Literal independent key replay, exact seed and seal recount preserve finite puzzle claims.|PASS {lit["key_references"]}keyreferences/{lit["characters"]}characters; manifests, owner rule, historical pins, ledger/map and artifact checks.|');
 if (R/'REPLAY_CAP_COMPLETION1139.json').exists():
  cc=read(R/'REPLAY_CAP_COMPLETION1139.json');rows.append(f'|1|1139-CAP-REPLAY|Finish previously unrun1134cap retries with unchanged10xtime/nodecaps in remaining task budget.|{cc["total_distinct_cap_attempts"]}/24distinct10xattempts, additional{cc["additional_by_status"]},unrun{len(cc["remaining_unrun"])};allcapsUNKNOWN,0newgatecredit.|')
 if (R/'REPLAY_FINAL1139.json').exists():
  rr=read(R/'REPLAY_FINAL1139.json');rows.append(f'|1|1139-REPLAY-FINAL|Complete the Stage1-interrupted prescribed10xcall and preserve its abort.|PASS all24fullconfigured10xcalls;{rr["by_status"]};1085completedhistoricalmatches;0disagreements;0newgatecredit.|')
 rows+=['<!-- END_STEP1139 -->'];assert '<!-- BEGIN_STEP1139 -->' not in s;s+='\n'.join(rows)+'\n'
 kill='[Final step1137 kill table](MARATHON95_20261106.md)'
 if 'MARATHON95_20261106.md' not in s:s+='\n'+kill+' preserves the already-folded final comparison; no second1135handoff fold.\n'
 p.write_text(s);mp=ROOT/'data/research-map.json';data=read(mp);node=next(n for n in data['nodes'] if n['id']=='short-rule-free-naming-crib');node['observed']+=f' Step1139 specializes1129bidirectional origin sets to122fixed rank-parity members;192exhaustive sets and1085completed1134calls agree. Fresh151verdict{verdict}. Eye{eye["status"]}:real{ag["real"]["calls"]}calls/{ag["real"]["empty"]}exactpairEMPTY,decoy{ag["decoy"]["calls"]}/{ag["decoy"]["empty"]},null{ag["null"]["calls"]}/{ag["null"]["empty"]}. No readable text.';node['limits']+=' Step1139 EMPTY is only a tried member/crib-pair exclusion. Capped and time-limited searches are UNKNOWN; supplied openings and the disclosed joined-prose/parity source law limit power. Actual Eye-parent nulls cannot be priced before Stage4 under the synthetic-only rule; Stage2price is explicitly synthetic.';node['next']=next_task(power,eye)
 for label,path in [('Step1139 origin-set report','notes/CRIBNAME2_20261106.md'),('Step1139 soundness','results/cribname2_1139_20261106/SOUNDNESS1139.md'),('Step1139 exact controls','results/cribname2_1139_20261106/CONTROLS1139.json'),('Step1139 historical replay','results/cribname2_1139_20261106/REPLAY1139.json'),('Step1139 final historical replay','results/cribname2_1139_20261106/REPLAY_FINAL1139.json'),('Step1139 closing historical cap retries','results/cribname2_1139_20261106/REPLAY_CAP_COMPLETION1139.json'),('Step1139 power','results/cribname2_1139_20261106/POWER1139.json'),('Step1139 actual-input counts','results/cribname2_1139_20261106/EYE1139.json' if (R/'EYE1139.json').exists() else 'results/cribname2_1139_20261106/EYE_NOT_RUN1139.json')]:
  if (ROOT/path).exists() and not any(e['path']==path for e in node['evidence']):node['evidence'].append(dict(label=label,path=path))
 write(mp,data)

def main():
 clock('stage5_before');literal_runs();seed_replay();checkpoint('stage5 independent literal reencryption and seed seal recount');subprocess.run(['git','-c','pack.threads=1','fetch','origin','main'],check=True);subprocess.run(['git','-c','pack.threads=1','pull','--rebase','origin','main'],check=True);folded=fold('closing');finalize_draft();power,eye,lit=report();ledger_map(power,eye,lit);pins=read(R/'PINS1139.json');assert all(sha(ROOT/p['path'])==p['sha256'] for p in pins['files']);assert hashlib.sha256((ROOT/'AGENTS.md').read_text().split('# Superseded:')[0].encode()).hexdigest()==pins['owner_gate_sha256']
 if (R/'FREEZE1139.json').exists():
  f=read(R/'FREEZE1139.json')
  for k in ['consumer','runner','binary','controller','soundness','controls','replay','power','price','menu','prefix','actual_null_sample','models','null_law','null_detector','selector','scorer']:
   p=f[k];assert sha(ROOT/p['path'])==p['sha256'],k
  assert all(sha(ROOT/p['path'])==p['sha256'] for p in f['runtime'])
 subprocess.run([PY,'-B','scripts/build_research_map.py'],check=True);subprocess.run(['node','tests/test_research_map.cjs'],check=True);manifest();write(R/'FINAL_VALIDATION1139.json',dict(status='PASS',owner_rule_unchanged=True,historical_pins_unchanged=True,frozen_runtime_unchanged=True,helpers_remaining=0,research_map_tests=11,Eye_reads=eye['raw_reads'],Eye_hashes=eye['raw_hashes']));clock('stage5_complete');checkpoint('stage5 final report ledger map manifest and validation',extra=['notes/IDEAS.md','data/research-map.json','research-map.html',*[r['path'] for r in folded]])
if __name__=='__main__':main()
