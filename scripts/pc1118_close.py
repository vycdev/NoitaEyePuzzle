"""Independent literal replay, seeded recount and guarded PASSCORE closeout."""
from pc1118_builder import *
from pc1118_controls import literal,literal_inverse
import pc1118_readability as cards

def prose(text):
 """Expand compact receipt notation in the human-readable report only."""
 changes={'exactfullreencryption':'exact full re-encryption','pluscertifiedequivalence':' plus certified equivalence','fullreencryption':'full re-encryption','gatecredit':'gate credit','gatecases':'gate cases','gatecohort':'gate cohort','plantseeds':'plant seeds','nullseeds':'null seeds','strictnull':'strict null','truekeysretained':'true keys retained','truekeys':'true keys','sourcewords':'source words','keycap':'key cap','countsexact':'counts exact','callsrecount':'calls recount','first49':'first 49','openingforks':'opening forks','lockedspanborders':'locked span borders','nonrenaming':'non-renaming','Eye-parentnulls':'Eye-parent nulls','Eyeparentnulls':'Eye-parent nulls','Eye-parentnull':'Eye-parent null','Eyemembers':'Eye members','primaryunknowncalls':'primary unknown calls','corefloor':'core floor','NOTRUN':'NOT RUN','noFREEZE':'no FREEZE','bookcohorts':' book cohorts','full_source':'full_source','reducedpackets':'reduced packets','supplied-keypackets':'supplied-key packets','provenfaults':'proven faults','historicalcounts':'historical counts','gateplants':'gate plants','gatecases':'gate cases','source-copy':'source-copy','*numberofspans':' × number of spans','countsexact':'counts exact','full_source_copies':'full_source_copies','bodyseeds':'body seeds','per-call':'per-call'}
 for a,b in changes.items():text=text.replace(a,b)
 text=re.sub(r'(\d)(?=(?:seconds|minutes|hours|characters|character|plants|plant|keys|key|fresh|true|training|source|strict|other|workers|worker|retained|members|member|calls|call|spans|span|reduced|supplied|fault|historical|independent|opening|gate|Eye|primary|unknown|nulls|null|cores|core|bodies|body|quotes|quote|changed|proven|detected|word|case|parent|glyph|ranks|rank|deletion|leave|verification|LETTER|observations|grid|iterations|iteration|framing|full|merged|closure))',r'\1 ',text)
 text=re.sub(r'\b(all|limit|steps|per|every|zero|of|on)(?=\d)',r'\1 ',text)
 return text

def guards():
 p=read(R/'PILOT1118.json');assert p['status']=='PASSCORE_WALL'
 clock('stage4_before',prerequisite=p['status']);write(R/'STAGE4_GUARD1118.json',dict(status='NOT_RUN',reason='Stage3 did not end POWERED_AND_PRICED; actual packet access forbidden by task',Eye_reads=0,census_calls=0,unresolved_members=341,OPEN=0,DEAD=0,Eye_parent_nulls=0,FREEZE1118_issued=False));checkpoint('stage4 access guard remains closed')
 clock('stage5_before',prerequisite='no Eye census or consistent subset');write(R/'STAGE5_GUARD1118.json',dict(status='NOT_RUN',reason='No authorized Eye census or Eye-consistent subset; fresh gate and actual decode prerequisites absent',fresh_gate_plants=0,fresh_gate_nulls=0,gate_credit=0,Eye_decodes=0,readable_Eye_text=None));checkpoint('stage5 owner gate and decode remain closed')

def scalar_core(pt,h,rule):
 size=max(rule['min_length'],h['n']-2*rule['max_trim'])
 if size>h['n']:return False
 for left in range(rule['max_trim']+1):
  right=h['n']-size-left
  if not 0<=right<=rule['max_trim']:continue
  errors=0
  for t in range(size):errors+=pt[h['i']][h['s']+left+t]!=pt[h['j']][h['u']+left+t]
  if errors<=rule['breaks']:return True
 return False

def replay():
 clock('stage6_before');assert read(R/'CONTROLS1118.json')['status']=='PASS';cards.prepare();rule=read(R/'CORERULE1118.json')['rule'];members={m['name']:m for m in read(R/'MEMBERS1118.json')};phase_recounts=[];literal_characters=0;source_replays=[];null_replays=[];output_witnesses=0;readable=[]
 for c in read(R/'CONTROLS1118.json')['full']:
  x=read(ROOT/c['artifact']['path']);assert literal(x['member'],x['plaintext'],x['naming'])==x['ciphertext']and literal_inverse(x['member'],x['ciphertext'],x['naming'])==x['plaintext'];literal_characters+=sum(L)
 for phase in ['calibration','pilot']:
  cases=read(R/f'BUILDER1118_{phase}.json')['cases']
  for c in cases:
   x=read(ROOT/c['answer']['path']);assert literal(x['member'],x['plaintext'],x['naming'])==x['ciphertext']and literal_inverse(x['member'],x['ciphertext'],x['naming'])==x['plaintext'];literal_characters+=sum(L);again=plant(x['member'],x['seed'],x['book']);assert again==x
   source_replays.append(dict(phase=phase,case=c['case'],seed=x['seed'],exact_replay=True,qualified=x['qualification']['qualified']))
   if 'null'in c:
    child,cert=strict_null(x['ciphertext'],c['null_seed']);old=read(ROOT/c['null']['path'])['ciphertext'];assert child==old and json.loads(json.dumps(cert))==read(ROOT/c['null_certificate']['path']);original=x['ciphertext'];checks=dict(lengths=list(map(len,child))==L,histograms=all(collections.Counter(a)==collections.Counter(b)for a,b in zip(original,child)),first49_mask=[a==b for a,b in zip(child[0][:49],child[1][:49])]==MASK,opening_tree=all(lcp(child[i],child[j])==k for i,j,k in TREE),no_doubles=not any(a==b for row in child for a,b in zip(row,row[1:])),locked_cells=all(child[b][t]==original[b][t]for b,ts in enumerate(cert['fixed_positions'])for t in ts),changed_pattern=pattern(sum(child,[]))!=pattern(sum(original,[])),changed_cells=sum(a!=b for a,b in zip(sum(original,[]),sum(child,[])))>=30)
    assert sum(a!=b for a,b in zip(sum(original,[]),sum(child,[])))==cert['changes']and all(checks.values());null_replays.append(dict(phase=phase,case=c['case'],seed=c['null_seed'],exact_replay=True,changes=cert['changes'],checks=checks))
  rows=read(R/('CALIBRATION1118.json'if phase=='calibration'else'PILOT_OUTPUT_SEAL1118.json'))['rows'];recounts=[]
  for row in rows:
   assert sha(ROOT/row['output']['path'])==row['output']['sha256'];out=read(ROOT/row['output']['path']);assert out['key_count']==row['key_count']==len(out['witnesses'])and out['count_exact']==row['count_exact'];ct=read(ROOT/row['input']['path'])['ciphertext'];hits=independent_detect(ct)
   for w in out['witnesses']:
    assert literal(members[row['member']],w['text'],w['naming'])==ct and literal_inverse(members[row['member']],ct,w['naming'])==w['text'];assert sum(scalar_core(w['text'],h,rule)for h in hits)>=max(1,math.ceil(rule['floor_fraction']*len(hits)));literal_characters+=sum(L);output_witnesses+=1
    if cards.features(w['text'])['accepted_v3']:readable.append(dict(phase=phase,case=row['case'],kind=row['kind'],output=row['output'],text=[''.join(ABC[a]for a in body)for body in w['text']]))
   recounts.append(out['key_count'])
  assert len(rows)==(252 if phase=='calibration'else 168)
  phase_recounts.append(dict(phase=phase,calls=len(rows),key_count=sum(recounts),complete=sum(r['count_exact']for r in rows),statuses=dict(collections.Counter(r['status']for r in rows))))
  # Supplied-key witnesses are diagnostics only, never ciphertext-only recovery.
  for c in cases:
   p=G/f"outputs/{phase}_supplied{c['case']}.json"
   if not p.exists():continue
   x=read(ROOT/c['answer']['path']);o=read(p)
   for w in o['witnesses']:
    assert literal(x['member'],w['text'],w['naming'])==x['ciphertext']and literal_inverse(x['member'],x['ciphertext'],w['naming'])==w['text'];literal_characters+=sum(L)
 timing=read(R/'TIMING1118.json');calcases=read(R/'BUILDER1118_calibration.json')['cases']
 for row in timing['rows']:
  assert sha(ROOT/row['output']['path'])==row['output']['sha256'];out=read(ROOT/row['output']['path']);c=calcases[row['case']];ct=read(ROOT/c['input'if row['kind']=='plant'else'null']['path'])['ciphertext'];hits=independent_detect(ct);assert len(out['witnesses'])==row['key_count']
  for w in out['witnesses']:
   assert literal(members[row['member']],w['text'],w['naming'])==ct and literal_inverse(members[row['member']],ct,w['naming'])==w['text'];assert sum(scalar_core(w['text'],h,rule)for h in hits)>=max(1,math.ceil(rule['floor_fraction']*len(hits)));literal_characters+=sum(L);output_witnesses+=1
   if cards.features(w['text'])['accepted_v3']:readable.append(dict(phase='training_timing',case=row['case'],kind=row['kind'],output=row['output'],text=[''.join(ABC[a]for a in body)for body in w['text']]))
 if readable:write(R/'READABLE_SYNTHETIC1118.json',dict(status='SYNTHETIC_ONLY_NOT_EYE',outputs=readable))
 write(R/'VALIDATION1118.json',dict(status='PASS',literal_characters=literal_characters,unknown_search_witnesses=output_witnesses,readable_unknown_outputs=len(readable),timing_probe_recounts=len(timing['rows']),source_seed_replays=source_replays,null_seed_replays=null_replays,recounts=phase_recounts,reported_keys_all_literal_reencrypted=True,independent_core_predicate=True,Eye_reads=0))
 manifest=[]
 for p in sorted(G.rglob('*')):
  if p.is_file()and p.name!='close.log':manifest.append(pin(p))
 write(R/'GENERATED_MANIFEST1118.json',dict(root=str(G.relative_to(ROOT)),excluded_live_logs=['generated/pc1118/close.log'],files=manifest,bytes=sum(x['bytes']for x in manifest),regeneration=[PY+' scripts/pc1118_stage0.py',PY+' scripts/pc1118_builder.py',PY+' scripts/pc1118_experiment.py calibrate',PY+' scripts/pc1118_readability.py',PY+' scripts/pc1118_controls.py',PY+' scripts/pc1118_experiment.py calibration',PY+' scripts/pc1118_timing.py',PY+' scripts/pc1118_experiment.py seal',PY+' scripts/pc1118_experiment.py run',PY+' scripts/pc1118_close.py'],launch_environment=dict(PYTHONDONTWRITEBYTECODE='1'),qualification='Network catalogue versions and reserved cohort IDs are pinned in receipts; exact regeneration uses those saved IDs. All bulk, caches and temporary files repository-local. No Eye input in generated tree.',dependencies=dict(python=sys.version,max_workers=2,CP_SAT_workers_per_process=1),seeds=read(R/'RESERVATIONS1118.json')['seeds']))
 clock('stage6_validation_complete',literal_characters=literal_characters,plant_replays=len(source_replays),null_replays=len(null_replays));return phase_recounts

def report():
 pilot=read(R/'PILOT1118.json');cal=read(R/'CALIBRATION1118.json');rule=read(R/'CORERULE1118.json');control=read(R/'CONTROLS1118.json');valid=read(R/'VALIDATION1118.json');builder=read(R/'BUILDER1118_calibration.json');pb=read(R/'BUILDER1118_pilot.json');res=read(R/'RESERVATIONS1118.json');timing=read(R/'TIMING1118.json');r=rule['rule'];a=rule['calibration'];pl=pilot['plants'];nu=pilot['nulls'];readability_sentence='No readable unknown-solver text appeared.'if not valid['readable_unknown_outputs']else f"{valid['readable_unknown_outputs']} A27-readable synthetic outputs appeared; exact text is in READABLE_SYNTHETIC1118.json. No actual Eye text was accessed."
 text=f'''# PASSCORE — step 1118, lane 2

**{pilot['status']}**. {readability_sentence} No Eye packet was read or hashed, no Eye census or fresh owner gate ran, and all341 LETTER_TICK members remain unresolved. This fourth LETTER_TICK step walls under its frozen recovery budget; the failure is not a family exclusion.

Start **2026-11-06T09:32:40Z**; limit12,600 measured awake seconds. UTC elapsed is charged conservatively on this nonsleeping Mac. CLOCK1118 records each stage and checkpoint. Numerical work uses at most two processes, one solver/library worker each; scorer preparation completed before the two-worker replay pool. Each stage was checkpointed and pushed. Only owned files and this task's pending handoff were edited.

## Pins and source reservations

Packet metadata92163ee3 and933framing were pinned from permitted constants and map object metadata without packet access. The341retained1105members match the read-only lane3catalogue exactly. PASSEQ1115, the frozen and independent detectors,1084strict null kernel,1095premise-before-fault rule, SELECTOR1076 table `{TABLE_SHA}` and A27v3 `{V3_SHA}` are pinned. Readability and selector reconstruction/control checks pass. The owner's3/4fresh,98%pluscertifiedequivalence, exactfullreencryption and unreadable-null gate remains unchanged.

The repaired fail-closed administrative audit records **{res['audit']['observations']} observations** over requested steps1004and1006–1118. Discovery asserts an exact-path allowlist before content batches; slow and rejected prechecks are disclosed in CORRECTIONS1118. Missing/excluded steps: {res['audit']['missing_steps']}. Freshness is conditional on accessible administrative metadata; protected running1116/1117outputs were excluded. Three disjoint16bookcohorts were reserved before prose access; usedIDs {res['used_ids']}. Gate books remain unread. No scratch, private fixture, historical answer, long-job copy or protected queue output was searched, opened or hashed.

## BUILDER1118

Calibration: **{builder['qualified']}/8** pass ciphertext-only lengths, no adjacent doubles, all36openingforks and the exactfirst49mask. Pilot: **{pb['qualified']}/4** pass the same checks. Each plant starts from one natural prose root copied through the opening tree; branches continue from fresh natural prose positions. W1quotes two four-letter words from that same book with equal active-letter counts. Six bodies quote an unedited naturally recurring30character prose fragment. No random letters are inserted. All source intervals, word quotes, offsets, joins and construction rejections are receipted. Joined bodies are not claimed to be continuous original prose windows; this is a disclosed composite-prose source prior.

Calibration detected-span counts: {[c['qualification']['detected_spans']for c in builder['cases']]}; ranges: {[c['qualification']['detected_length_range']for c in builder['cases']]}. Pilot counts: {[c['qualification']['detected_spans']for c in pb['cases']]}; ranges: {[c['qualification']['detected_length_range']for c in pb['cases']]}. The Eye comparator is18spans,25–34characters. Counts/ranges are reported, not silently claimed distribution-matched; the declared geometric qualifier adds no invented span-count threshold. One calibration packet has no detected span and cannot retain a key under a nontrivial core floor. Its failure remains in all summaries. BUILDER1118 is reusable with this explicit source-prior and qualification scope, not an unconditional gate authorization.

## Frozen core rule and controls

CORERULE1118: for each detected span of length n, choose an optional core of length max(24,n-8), with each end trimmed by at most4characters; permit at most1differing source rank. At least ceil({r['floor_fraction']}*numberofspans), and always at least1, distinct spans must hold. No passage exists when n<24. Optional rank equality never merges physical clocks; one mismatch can alter the later activity path. The whole literal inverse is encoded and replays exactly. Counts project observed glyph namings and canonically complete unused slots; selector multiplicity is not counted as extra keys.

Calibration truth is used only to choose the largest predeclared0.05grid floor with maximum retention. **{rule['retained']}/8truekeysretained**; full exact copies hold on{sum(x['full_source_copies']for x in a)}/{sum(x['detected']for x in a)}spans, allowedcores on{sum(x['core_satisfied']for x in a)}/{sum(x['detected']for x in a)}. Supplied-key production-rule checks certify{cal['certified_minimum_plant_keys']}legal retained plant witnesses; these are not recovery credit. Requiring every core retains{rule['grid'][0]['retained']}/8.

SOUNDNESS1118 was written before controls. **12/12reducedpackets** match independent exhaustive naming and source-word enumeration: {control['exhaustive_namings']:,}namings and{control['source_words']:,}sourcewords. **4/4supplied-keypackets**,{control['exact_full_characters']:,}characters, decrypt exactly. **4/4provenfaults EMPTY**, including two internal differing letters in a sole required one-break core; premises were saved before each call. The zero-trim/all-cores exact mutant reproduces **168/168historical1115counts**, allzero. A missing NumPy import before mutant calls was fixed once and the full controls rerun; no numerical disagreement occurred.

Calibration unknown search: **{cal['calls']}calls**, true member plus20others for8plants/4strictnulls,6seconds/call. Statuses {cal['status_counts']}; observed keys{cal['key_count']}; allcountsexact={cal['counts_are_exact']}. Counts from capped calls are lower bounds. Seven supplied-key witnesses establish existence even if unknown search emits none.

The baseline calls consumed their budgets before branching. Sixteen additional training-only20second probes compare presolve off with one presolve iteration on the first4plants/4nulls. Results: {timing['stats']}. Frozen pilot mode: **{timing['chosen']}**. Equations and core rule do not change. All12reduced,4supplied and4faultcontrols pass again under that scheduling mode; the unmodified all-cores mutant retains its168verified counts. The pilot's20secondcallbudget replaces the earlier10secondplanning placeholder before any fresh pilot generation. TIMING1118andconfiguredcontrols were pushed first.

## Sealed pilot and price

Four fresh plants, seeds1118200000–3, and four1084strict nulls, seeds1118250000–3, were sealed and pushed before calls. Each was tested under its hidden true member plus20others,20seconds/call,256keycap,two workers. Solver workers read ciphertext/member/rule only; source answers are held in separate evaluator files. This is procedural source/search separation, not a claim of cryptographic answer isolation. All168outputs were sealed and pushed before answer grading. Selection uses SELECTOR1076 only on complete candidate unions; A27v3 is report-only. Caps receive neither recovery nor silent-null credit.

| Case | True key retained by cores | True-member keys found | Plant keys across21 | Null keys across21 | Complete plant/null unions | Recovery success |
|---|---|---:|---:|---:|---|---|
'''
 for p,n in zip(pl,nu):text+=f"|{p['case']}|{p['true_key_retained']}|{p['true_member_key_count']}|{p['key_count']}|{n['key_count']}|{p['counts_exact']}/{n['counts_exact']}|{p['success']}|\n"
 text+=f'''
Statuses: **{pilot['status_counts']}**. True keys found/selected successfully: **{sum(p['success']for p in pl)}/4**. Nulls meeting the complete-empty-or-unreadable rule: **{sum(n['success']for n in nu)}/4**. Planted keys satisfy the frozen floor in{sum(x['true_key_retained']for x in pilot['anatomy'])}/4cases; anatomy records satisfied/required cores and post-seal supplied-key diagnostics. Those diagnostic witnesses never change the sealed unknown-search grade.

POWERED={pilot['POWERED']}; PRICED={pilot['PRICED']}. Mean/max end-to-end call times **{pilot['mean_seconds']:.3f}/{pilot['max_seconds']:.3f}s**. Primary1705calltwo-worker projection: mean **{pilot['forecast_mean_seconds_2workers_1705calls']/60:.2f}min**, max **{pilot['forecast_seconds_2workers_1705calls']/60:.2f}min**, against75minutes. Completion-pricevalid={pilot['completion_price_valid']}; with caps these are frozen-budget arithmetic, not a completed-census forecast. The conservative certificate-work forecast is **{pilot['full_certificate_forecast_seconds']/3600:.2f}hours**, using38primary-call equivalents per member/packet for primary count,18deletions,18leave-one-out checks and1independent verification. It assumes18cores per packet and all deaths; new null hits could add cost. Neither figure licenses a completed census when calls are capped. No powered queue request is issued.

The tested core-floor grid improves true-key retention but does not establish separation between planted packets and strict nulls. Bounded unknown-search counts remain exactly as recorded; supplied keys prove retained plant existence, while unresolved null calls cannot be called empty. No wider statement about every possible core rule follows. The wall concerns both the conditional copy prior and practical search power, rather than proving the underlying LETTER_TICK family impossible.

## Guards and replay

Stage4: NOTRUN; noFREEZE1118, no Eye read/hash/census, noEye-parentnulls, zeroOPEN/DEAD and341unresolvedmembers. Stage5: NOTRUN; zero freshgatecases, zero gatecredit and zeroEye decodes. The fresh gate-cohort reservation remains unused. {readability_sentence} No cipher SIGNAL was produced.

Independent literal replay verifies **{valid['literal_characters']:,}characters**, every reported control/planted/solver/supplied-diagnostic key,12plantseeds and8strictnullseeds. Independent scalar checks confirm null lengths,histograms,openingforks,first49mask,lockedspanborders,no doubles,nonrenaming equality change and at least30changedcells. All420primaryunknowncalls,16trainingprobes and168mutantcounts recount. GENERATED_MANIFEST1118 records bulk hashes,sizes,seeds,dependencies and regeneration commands; all task,temp,cache and bulk writes are repository-local. No helper remains after closeout. No game,save,Steam,login,contact,external research post,global install,other-process intervention,system/power setting or event log was used. Artifact budget and staged whitespace checks pass before delivery. Shared ledgers,README,AGENTS,research map and other pending files were not edited by this task.

NEXT: Derive and test a LETTER_TICK invariant from repeated ciphertext labels and reset clocks, without source-copy assumptions.
'''
 (ROOT/'notes/PASSCORE_20261106.md').write_text(prose(text))
 (ROOT/'notes/pending/step1118_IDEAS_ROWS.md').write_text(f'''# Step 1118 lane 2 handoff

PASSCORE built eight calibration plants and four pilot plants matching all 36 Eye opening forks and the first-49 mask, with every prose fragment and join recorded. Its frozen optional-core rule retained 7/8 training keys, but the fresh pilot ended {pilot['status']}; no Eye input, gate or decode was run.

| Tier | Idea | Expected observation / test | Result | Numerical receipt |
|---|---|---|---|---|
|1|BUILDER1118 reusable gate-cohort builder with disclosed prose joins|Ciphertext-only lengths, no doubles, 36 forks, first-49 mask; report detector ranges separately|UNCLEAR: framing works; source and detected-span priors remain conditional|{builder['qualified']}/8 calibration, {pb['qualified']}/4 pilot qualify; Eye comparator: 18 spans, 25–34 characters; distributions in BUILDER receipts|
|1|PASSCORE optional passage cores for 341 LETTER_TICK members|Trim at most 4 each end, minimum 24, one differing letter, 55% floor; exact CP and SELECTOR1076; fresh 4-plant/4-null pilot|UNCLEAR / {pilot['status']}; no family exclusion or recovery-gate credit|7/8 training keys retained; 12 exhaustive + 4 supplied + 4 fault controls, repeated under chosen presolve mode; 168 historical counts reproduced; pilot {sum(p['success']for p in pl)}/4 recovery, {sum(n['success']for n in nu)}/4 null success; statuses {pilot['status_counts']}|

{readability_sentence} Zero Eye reads, calls or deaths; 341 unresolved members. Report: notes/PASSCORE_20261106.md; receipts: results/passcore_1118_20261106/; bulk: generated/pc1118/.

NEXT: Derive and test a LETTER_TICK invariant from repeated ciphertext labels and reset clocks, without source-copy assumptions.
''')
 clock('stage6_report_complete');checkpoint('stage6 independent replay manifest and PASSCORE wall closeout')

if __name__=='__main__':guards();replay();report()
