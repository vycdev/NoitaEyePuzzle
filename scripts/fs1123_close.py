"""Close a failed control gate without pilot or Eye access."""
from fs1123_solver import *
def stop():
 clock('stage1_failed_control_stop')
 c=read(R/'CONTROLS1123.json');assert c['status']=='FAILED_CONTROL'
 full=read(G/'outputs/control_full0.json')
 write(R/'STOP1123.json',dict(status='FAILED_CONTROL_STOP',rule='TASK Stage1: FAILED_CONTROL stops the step.',reduced_set_comparisons_passed=len(c['reduced']),reduced_keys=sum(r['keys'] for r in c['reduced']),primary_full0=dict(status=full['status'],keys=full['accepted_keys'],cp_status=full['cp_status'],seconds=full['seconds']),failure='The first full-size supplied-key conjunction asserted independent status SAT. Primary COMPLETE/1 is recorded, so the failed conjunct was the independent Z3 SAT check. Its returned status/reason were not serialized before assertion; UNSAT versus UNKNOWN is therefore not distinguished in the retained receipt. No retry after the mandatory stop.',receipt_defect='The control harness should persist each independent result before asserting it. This is proposed next work, not repaired/retried science in this stopped task.',blocked_stages=dict(pilot='Not called: FAILED_CONTROL rule forbids progression',Eye='Not imported: FREEZE1123 not written or pushed',gate='Not called',decode='Not called'),Eye_reads=0,readable_text=False))
 checkpoint('stage1 FAILED_CONTROL stop before pilot freeze or Eye import')

def literal_check(model,w,ct,n,switch):
 # Independent literal forward card movement and forward public chart.
 dd=w['D'];sig=w['naming'];q=w['key'];pt=w['text']
 assert sorted(sig)==list(range(n)) and len(set(dd))==len(dd) and all(0<d<n for d in dd)
 for b,(plain,cipher) in enumerate(zip(pt,ct)):
  at=q;actual=[]
  for t,a in enumerate(plain):
   for _ in range(dd[a]):at+=1;at-=n if at==n else 0
   physical=at if t<switch else chart(model,b,n)[at]
   actual.append(sig[physical])
  assert actual==cipher
 return sum(map(len,pt))
def close():
 clock('stage5_close_before');c=read(R/'CONTROLS1123.json');assert c['status']=='FAILED_CONTROL'
 rows=[];chars=0;keys=0;seedrows=[]
 for row in c['reduced']:
  x=read(ROOT/row['artifact']['path']);n=x['n'];A=x['A'];rng=random.Random(x['seed']);books=books_for(x['model'],x['rung'],n,A);dd=tuple(sorted(rng.sample(range(1,n),A))) if books is None else rng.choice(books);q=rng.randrange(n);sig=list(range(n));rng.shuffle(sig);pt=[[rng.randrange(A) for _ in range(k)] for k in [8,9,10]]
  assert list(dd)==x['D'] and q==x['q'] and sig==x['naming'] and pt==x['plaintext'];assert encode_d(x['model'],q,pt,sig,dd,n,x['switch'])==x['ciphertext']
  count=0
  for line in (ROOT/row['call']['all_keys']['path']).read_text().splitlines():chars+=literal_check(x['model'],json.loads(line),x['ciphertext'],n,x['switch']);count+=1
  assert count==row['keys'];keys+=count;rows.append(dict(label=row['call']['label'],keys=count,characters=count*sum(map(len,pt)),all_literal_exact=True));seedrows.append(dict(seed=x['seed'],exact=True))
 # The first full supplied-key call completed before its independent assertion.
 o=read(G/'outputs/control_full0.json');rng=random.Random(1123110000);dd=steps('CUBIC');q=rng.randrange(83);sig=list(range(83));rng.shuffle(sig);pt=[[rng.randrange(27) for _ in range(k)] for k in L];ct=encode_d('CUBIC',q,pt,sig,dd);count=0
 for line in (G/'outputs/control_full0.keys.jsonl').read_text().splitlines():chars+=literal_check('CUBIC',json.loads(line),ct,83,49);count+=1
 assert count==o['accepted_keys']==1;keys+=count;rows.append(dict(label='control_full0',keys=count,characters=sum(L),all_literal_exact=True));seedrows.append(dict(seed=1123110000,exact=True))
 # Development R0 prechecks are separately labelled, no control/gate credit.
 dev=[]
 for label in ['test_replay','test_replay_support']:
  op=G/f'outputs/{label}.json'
  if not op.exists():continue
  obj=read(op);old=read(ROOT/'generated/wd1121/controls/replay1117_0.json');cc=0
  for line in (G/f'outputs/{label}.keys.jsonl').read_text().splitlines():chars+=literal_check('CUBIC',json.loads(line),old['ciphertext'],83,49);cc+=1
  assert cc==obj['accepted_keys'];keys+=cc;dev.append(dict(label=label,status=obj['status'],keys=cc,seconds=obj['seconds'],all_literal_exact=True,control_credit=0))
 op=G/'outputs/test_R1_16.json'
 if op.exists():
  obj=read(op);ct=read(ROOT/'generated/wd1121/inputs/ADD_BITREVERSE_16_pilot_0_plant.json')['ciphertext'];cc=0
  for line in (G/'outputs/test_R1_16.keys.jsonl').read_text().splitlines():chars+=literal_check('BITREVERSE',json.loads(line),ct,83,49);cc+=1
  assert cc==obj['accepted_keys'];keys+=cc;dev.append(dict(label='test_R1_16',status=obj['status'],keys=cc,seconds=obj['seconds'],build_seconds=obj['build_seconds'],all_literal_exact=True,control_credit=0))
 write(R/'REENCRYPTION1123.json',dict(status='PASS',key_records=keys,characters=chars,rows=rows,development=dev,distinctness='Records across packets and repeated development runs, not global distinct keys.',no_Eye_access=True))
 write(R/'SEED_REPLAY1123.json',dict(status='PASS',draws=len(seedrows),rows=seedrows,scope='Every generated scientific control packet; no pilot/gate plants generated.'))
 pins=read(R/'PINS1123.json');pres=[]
 for p in pins['files']:
  assert sha(ROOT/p['path'])==p['sha256'];pres.append(p)
 owner=(ROOT/'AGENTS.md').read_text().split('# Superseded:')[0];assert hashlib.sha256(owner.encode()).hexdigest()==pins['owner_rule_sha256']
 write(R/'PRESERVATION1123.json',dict(status='PASS',pins_checked=len(pres),owner_rule_unchanged=True,Eye_reads=0,forbidden_namespaces_accessed=False,protected_ledgers_modified=False))
 books=[]
 for m in pins['models']:
  books.append(dict(model=m,R0=len(books_for(m,'R0')),R1=len(books_for(m,'R1')),R2=len(books_for(m,'R2')),R3=len(books_for(m,'R3')),BANK_literal=len(catalogue(m,'BANK')),R4_ordered_count=math.factorial(82)//math.factorial(55),R4_quotient_count=math.comb(82,27),Eye_verdict='NOT_RUN_FAILED_CONTROL',null_rate=None,core=None))
 write(R/'RUNG_DISPOSITION1123.json',dict(status='STOPPED_BEFORE_PILOT',rows=books,nesting='R3 is AFFINE union literal1121BANK; documented before controls.',quotient='Only R4: source-symbol permutation,27! per orbit; sorted D representative; q and sigma retained.',EXCLUDES=None,POWERED=None,owner_gate_passes=0,Eye_decodes=0))
 table='\n'.join('|'+str(r['i'])+'|'+r['model']+'|'+r['rung']+'|'+str(r['A'])+'|'+str(r['keys'])+'|'+format(r['call']['seconds'],'.3f')+'|' for r in c['reduced'])
 devtext='; '.join(x['label']+': '+x['status']+', '+str(x['keys'])+' keys, '+format(x['seconds'],'.3f')+'s' for x in dev)
 text=f'''# FREESTEP1123 — symbolic hidden step codebook\n\nNo readable text appeared. **FAILED_CONTROL: mandatory stop before pilot or Eye access.**\n\nStarted2026-11-06T12:42:02Z on the owner Mac; at most two one-thread workers. The stage0 administrative pins/reservations were pushed before implementation controls. Freshness used exact administrative paths, asserted the repaired allowlist before content access, and excluded running1120/1122,1119,1066protected aliases and long-job paths. It is conditional on accessible committed metadata; missing/protected descriptors do not confer freshness. No fresh source book content was fetched. [Reservations](../results/freestep_1123_20261106/RESERVATIONS1123.json).\n\nThe owned CP-SAT model jointly assigns common reset, full inverse glyph naming and an ordered shared codebook; it uses exact modular edge membership, injectivity, and the1117public body charts switching at49. No passage or LETTER_TICK equations enter. R0 has1codebook; R1 has56ADD offsets; R2 has4592AFFINE codebooks. The requested nesting conflicts with the literal65536BANK list: it does not contain R2. R3 therefore uses the prospectively disclosed70127-entry union. R4 permits every27-element nonzero subset, with exactly one sorted representative for each27!source-symbol relabelling orbit. No coordinate/q/sigma symmetry is removed. [Soundness](../results/freestep_1123_20261106/SOUNDNESS1123.md).\n\nThe1081literal two-position argument excludes a *prescribed parent plaintext* when a repeated directed edge requires different source ranks. Ciphertext alone prescribes no source ranks, so that certificate is not a universal ciphertext exclusion. No Eye facts were reconstructed from it.\n\nTwelve reduced n=5packets with3or4symbols match independent exhaustive enumeration over all q, full sigma and applicable D exactly. The four R4 checks additionally lift every sorted representative through all3!or4!source relabellings and match exhaustive ordered BANK sets. No scientific mismatch occurred in those comparisons. The implemented CP all-solution callbacks deduplicate keys, but the requested explicit key-nogood exhaustion check remains unimplemented; see the post-stop soundness addendum.\n\n|Case|Recipe|Rung|Symbols|Keys|Seconds|\n|---|---|---|---|---|---|\n{table}\n\nThe first supplied-key full-size plant completed SAT with exactly1key in{o['seconds']:.3f}s; its1027characters independently reencrypt exactly. The harness then failed its required independent Z3 SAT assertion. The returned Z3 status/reason were not serialized before the assertion, so the retained evidence does **not distinguish UNSAT from UNKNOWN**. This is a control and receipt failure, not a demonstrated cipher exclusion. The supplied legal key is independently verified at closeout. The harness defect is preserved rather than silently repaired/retried after the explicit FAILED_CONTROL stop. [Stop receipt](../results/freestep_1123_20261106/STOP1123.json), [controls](../results/freestep_1123_20261106/CONTROLS1123.json).\n\nThe remaining3supplied-key plants,4faults,4requiredR0replays and2powered-pairR1-at16replays were not reached. Development runs are separate and earn zero control/power credit: {devtext}. They were launched before failure. The R1-at16 development call requested180s but returned CAPPED/UNKNOWN after269.054s, including40.817s of model build. This budget overrun shows the internal CP timeout needs a hard outer watchdog before another frozen run. No helper remains running. Implementation repairs before controls are in BUILD_REPAIRS1123.json.\n\nStage2 was not started under the mandatory stop rule: no4recipe selection or pilot inputs/calls, no EXCLUDES/POWERED verdicts, and no null completions/rates. Stage3 was not authorized: FREEZE1123 was never created or pushed and the Eye packet was never imported. All15recipe Eye statuses are NOT_RUN_FAILED_CONTROL (CUBIC,SEPTIC,RECIPROCAL,POWER_LADDER,RECIPROCAL_SHIFT,BITREVERSE,TERNARY_REVERSE,FARO,QUADRATIC_SORT,GRAY,CUBIC_JUMP,POWER_LADDER_JUMP,BITREVERSE_JUMP,QUADRATIC_SORT_JUMP,CUBIC_SORT_JUMP). There are no Eye cores or claims holding for every codebook. Stage4 has zero owner gates and zero Eye decodes. This is the rule forbidding progression, not a missing-data or external dependency blocker and not FREESTEP_WALL. [Per-recipe disposition](../results/freestep_1123_20261106/RUNG_DISPOSITION1123.json).\n\nCloseout independently walks every{keys:,}reported full-key record ({chars:,}characters), recounts all streams, replays all13scientific packet draws, and verifies frozen reference/owner pins. SELECTOR1076/A27v3 tables were copied and hash-pinned; no complete pilot or Eye candidate was language-selected. The source/gate science never ran. All task writes stay in owned paths in this repository; other-clone inputs are read-only. No private fixture, historical answer, protected concurrent task, game/Steam/login, external post/contact, global install, other-process intervention, settings or power/event-log access occurred. Shared ledgers/map were untouched.\n\nNEXT: Repair the independent control receipts, explicit key-nogood exhaustion and outer watchdog, then rerun fresh symbolic census controls before any pilot or Eye access.\n'''
 (ROOT/'notes/FREESTEP_20261106.md').write_text(text)
 (ROOT/'notes/pending/step1123_IDEAS_ROWS.md').write_text('FREESTEP1123 built a symbolic codebook census and matched12reduced exhaustive key sets, but the first full-size independent SAT assertion failed. The mandatory FAILED_CONTROL rule stopped all pilot/Eye/gate work; no readable text or Eye access occurred.\n\n|Tier1 row|Hypothesis/test|Result|\n|---|---|---|\n|1123/symbolic hidden codebook|Joint CP-SAT q,sigma,D; R0–R4; exact reduced exhaustive comparison|UNCLEAR:12/12reduced sets equal;1full primary SAT/1key; independent SAT assertion failed with status not retained. FAILED_CONTROL stops progression; no EXCLUDES/POWERED/Eye verdict.|\n|1123/FREE source-label quotient|Sort distinct D and lift source permutations|PASS as finite control:4reduced R4cases exactly lift through3!or4! to every ordered codebook solution; no coordinate quotient.|\n|1123/1081 applicability|Repeated-edge parent rank contradiction|NOTHING as universal ciphertext certificate: it requires prescribed source ranks; no Eye read or core.|\n\nDetailed report: [FREESTEP](../FREESTEP_20261106.md). No new cipher SIGNAL or Tier2 promotion.\n')
 clock('stage5_verification_complete',keys=keys,characters=chars,Eye_reads=0)
 # Closed generated tree: no more generated writes after this manifest.
 files=[]
 for p in sorted(G.rglob('*')):
  if p.is_file():files.append(pin(p))
 write(R/'GENERATED_MANIFEST1123.json',dict(status='CLOSED',files=files,total_bytes=sum(p['bytes'] for p in files),dependencies=dict(python=sys.version,ortools='9.15.6755',numpy=np.__version__,z3='5.3.2'),regeneration='python scripts/fs1123_stage0.py; python scripts/fs1123_controls.py (stops at FAILED_CONTROL); python scripts/fs1123_close.py stop; python scripts/fs1123_close.py close. Development calls and original failure timings are historical and not deterministic runtime guarantees.',seed_replay='python scripts/fs1123_close.py close regenerates/checks all scientific controls without Eye access; requires preserved own generated control streams.',development='R0 precheck calls: same scripts/fs1123_solver.py development revisions retained in git; R1-at16 cap180 on named prior pilot. No Eye payload in generated tree.'))
 checkpoint('stage5 literal verification seed replay dispositions report and generated manifest')
if __name__=='__main__':globals()[sys.argv[1]]()
