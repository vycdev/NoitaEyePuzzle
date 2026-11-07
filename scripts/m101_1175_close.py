"""Lane1 ledger integration and compact evidence; no Eye payload reopening."""
from m101_1175_common import *
NEXT='Gate COSTAS19 on four fresh naming-hidden plants and matched nulls, then test its frozen Eye prediction if it passes.'

def tidy(text):
 """Space generated prose while preserving names, hashes, units and links."""
 token=r'(`[^`]*`|\[[^\]]*\]\([^)]*\)|\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z|[A-Za-z0-9_/-]+\.(?:jsonl|json|md|py|cpp|npy|npz)|\d{1,3}(?:,\d{3})+|GiB|MiB|A27v3|SHA256)'
 parts=re.split(token,text)
 fixes={
 'schedulefamily':'schedule family','newscopedaxes':'new scoped axes','newscoped':'new scoped','copydeaths':'copy deaths','literalall':'literal all','characterpublic-windowgrammar':'character public-window grammar','flatrequirements':'flat requirements','secondgraded-scorepilot':'second graded-score pilot','positive-masscount':'positive-mass count','uniform-LMmargin':'uniform-LM margin','exactdecoders':'exact decoders','publicphase':'public phase','eachbody':'each body','detected-copyspans':'detected copy spans','framedpacketimport':'framed packet import','secondcap':'second cap','first-deathcertificate':'first-death certificate','randomtext':'random text','parentnullseeds':'parent-null seeds','allrandomseeds':'all random seeds','packetseed':'packet seed','windowrecipes':'window recipes','admissionphysicalwitnesses':'admission physical witnesses','CAPPEDcalls':'CAPPED calls','Productionpeak':'Production peak','secondsleeper':'second sleeper','Allavailablependingpayloads':'All available pending payloads','Eyerows':'Eye rows','research-mapnode':'research-map node','Artifactbudget':'Artifact budget','mapchecks':'map checks','finaldelivery':'final delivery','Completedsection':'Completed section','logredirectbeforeowned-directorycreation':'log redirect before owned-directory creation','missinglru_cacheimport':'missing lru_cache import','explicitvenvpython':'explicit venv Python','owned-directorycreation':'owned directory creation','allmaps':'all maps','solvercap':'solver cap','rankedcandidates':'ranked candidates','allrequired':'all required','privatefixture':'private fixture','scratchsearch':'scratch search','historicalEyeanswer':'historical Eye answer','externalsource':'external source','protected-lane solveroutput':'protected-lane solver output','externalresearchpost':'external research post','package/globalinstall':'package/global install','other-processintervention':'other-process intervention','system/powersetting':'system/power setting','power/eventlog':'power/event-log','Onlypublic':'Only public','Gutenbergdownloads':'Gutenberg downloads','mandatedGitdelivery':'mandated Git delivery','sourcewindow':'source window','sourcefree':'source free','samephase':'same phase','phasepermutations':'phase permutations','bodymaps':'body maps','bodymap':'body map','fullsize':'full size','plaintextletters':'plaintext letters','plaintextcharacters':'plaintext characters','sourceletter':'source letter','glyphnames':'glyph names','firstdeath':'first death','sourcegrammar':'source grammar','sourcebuilder':'source builder','publicwindow':'public window','publicbook':'public book','namingpermutation':'naming permutation','naminghidden':'naming hidden','outputseals':'output seals','ciphertextonly':'ciphertext only','no-doubleand':'no adjacent doubles and','no-double':'no adjacent doubles','copyalignment':'copy alignment','publicbodycharts':'public body charts','sourceorder':'source order','normalchild':'normal child','samehorizons':'same horizons','frozenrules':'frozen rules','returnedkeys':'returned keys','publicmessages':'public messages','plantedpacket':'planted packet','reportonly':'report only','Eye-bearingfiles':'Eye-bearing files','taskadds':'task adds','task,temp,cacheandbulkwrites':'task, temporary, cache and bulk writes','source/evaluationcontroller':'source/evaluation controller','scopedaxes':'scoped axes','supportdeaths':'support deaths','exacttext':'exact text','freshcases':'fresh cases','matchednulls':'matched nulls','codewordsof':'codewords of','sourceencoder':'source encoder','newperspectives':'new perspectives','andfullillegal':'and full illegal','andfull':'and full','nullgroup':'null group','schedulemodel':'schedule model','preflight':'preflight','Ksupplies':'K supplies','Nsupplies':'N supplies','Rhas':'R has','Rfor':'R for','Rgate':'R gate','R900':'R 900','Bper':'B per','Bnormal':'B normal','Bpreflight':'B preflight'}
 for i in range(0,len(parts),2):
  t=parts[i]
  for x,y in sorted(fixes.items(),key=lambda x:-len(x[0])):t=t.replace(x,y)
  t=re.sub(r'(?<=[0-9])(?=[A-Za-z])',' ',t)
  t=re.sub(r'(?<=[a-z])(?=[0-9])',' ',t)
  t=re.sub(r'([A-Z]{2,})([a-z]{2,})',r'\1 \2',t)
  t=re.sub(r'(?<=[a-z])(?=[A-Z])',' ',t)
  t=re.sub(r'([,;])(?=[A-Za-z0-9])',r'\1 ',t)
  parts[i]=t
 return ''.join(parts)

def resources():
 rows=[json.loads(s) for s in (R/'CHILDREN1175.jsonl').read_text().splitlines()];assert all(r['reaped'] for r in rows);science=[r for r in rows if not r['tag'].startswith('preflight')];assert all(r['reason']=='EXIT' for r in science)
 write(R/'MONITOR_AUDIT1175.json',dict(status='PASS',children=len(rows),all_reaped=True,reasons=dict(collections.Counter(r['reason'] for r in rows)),scientific_capped_calls=sum(r['reason'] in ('TIME','MEMORY') for r in science),monitor_faults=sum(r['reason']=='MONITOR_FAULT' for r in rows),production_peak_RSS_bytes=max(r['peak_rss_bytes'] for r in science),preflight_peak_RSS_bytes=max(r['peak_rss_bytes'] for r in rows if r['tag'].startswith('preflight')),per_call_peak_receipts='CHILDREN1175.jsonl',single_numerical_worker=True,library_threads=1,memory_cap_bytes=6*1024**3,external_process_tools_used=False,helper_processes_remaining=0))

def fold_verify():
 raw=(ROOT/'notes/IDEAS.md').read_bytes();files=[]
 for row in read(R/'LEDGER_FOLD1175.json')['files']:
  marker=f'<!-- FOLDED1175 {Path(row["path"]).name} {row["sha256"]} -->\n'.encode();at=raw.index(marker)+len(marker);assert hashlib.sha256(raw[at:at+row['bytes']]).hexdigest()==row['sha256'];files.append(row['path'])
 write(R/'LEDGER_FOLD_POSTEDIT1175.json',dict(status='PASS',files=files,byte_verified_after_ledger_edit=True,requested_1172_1174=dict(folded=[Path(p).name for p in files],absent=[n for n in ('step1172_IDEAS_ROWS.md','step1174_IDEAS_ROWS.md') if n not in [Path(p).name for p in files]])))

def report():
 proposals=read(R/'PROPOSALS1175.json');kill=read(R/'KILL_TABLE1175.json');probes=read(R/'DECODE_PROBES1175.json');lad=read(R/'LADDER1175.json');gate=read(R/'OWNER_GATE1175.json');eye=read(R/'EYE_VERDICTS1175.json')['rows'][0];replay=read(R/'REPLAY1175.json');res=read(R/'MONITOR_AUDIT1175.json');folds=read(R/'LEDGER_FOLD1175.json')['files'];global_=read(R/'GLOBAL_CONTROLS1175.json');imp=read(R/'EYE_IMPORT1175.json')
 def counts(kind,h):return dict(collections.Counter(a['status'] for v in eye[kind] for a in v['verdicts'] if a['horizon']==h))
 ar=[]
 for p in proposals['proposals']:
  r=next(r for r in kill['rows'] if r['id']==p['id']);ar.append(f"|{p['id']}|{p['novelty']}|{p['support_upper']}|{r['status']}|{r.get('first_death') or 'none'}|")
 pr=[]
 for r in probes['rows']:
  pr.append('|'+r['id']+'|'+'|'.join(f"{r[k]['grade']['correct']}/1027; horizon {r[k]['solved_horizon']}" for k in ('K','N','NH24'))+'|')
 lr=[]
 for r in lad['rows']:lr.append(f"|{r['id']}|{r['rung']}|{','.join(str(x['grade']['correct']) for x in r['plants'])}|{','.join(x['status'] for x in r['nulls'])}|{r['status']}|")
 er=[]
 for h in (98,255,1027):
  e=next(x for x in eye['eye'] if x['horizon']==h);er.append(f"|{h}|{e['status']}|{counts('iid',h)}|{counts('opening_conditioned',h)}|{counts('parent_null',h)}|")
 ct='\n'.join(f"|{name}|{next(r['COPYCORE1169']['score'] for r in kill['rows'] if r['id']==name)}|" for name in kill['admitted'])
 daily='''<!-- BEGIN_DAILY_STEP1175 -->
## Daily summary — November 7, 2026, step 1175

We compared fourteen puzzle designs from five new working perspectives.
Ten could not produce enough different symbols, while four passed the structure and source tests.
All four decoded new practice messages with the symbol names hidden, and the selected design recovered every letter in four fresh tests.
The selected design could not explain the real Eye messages under its frozen rules, and its random comparisons showed that this failure was not a new puzzle signal.
No readable Eye text appeared, and the next task is to test the next surviving design with fresh practice messages before another authorized run.
<!-- END_DAILY_STEP1175 -->'''
 note=f'''# MARATHON101 — step1175, lane1

**No readable Eye text appeared.** BEATTY17passed the fresh ciphertext-only owner gate **4/4**, each **1027/1027** exact; the one released Eye run is **UNSAT**, first-death cell **167**. Prefix98isSAT,255andfull1027areUNSAT. All three comparison groups show the same horizon verdicts, so this is no new cipher SIGNAL or Tier2promotion. It excludes only this frozen16schedulefamily with arbitraryS83naming and the declared framing.

Start **2026-11-07T13:28:56Z**; hard deadline **2026-11-07T16:58:56Z**. All elapsed time charged as awake on the owner-declared nonsleeping Mac. Scientific work, including all Eye comparisons, completed at **2026-11-07T13:51:49Z**,1373.248awake seconds; closeout remains within the same cap. One numerical worker, one library thread,6GiBper solver child. Every stage was checkpointed and pushed. Freeze commit for the single Eye import: `{imp['freeze_commit']}`.

## Model and admission scope

Five unused fields supplied perspectives: dental microwear surface analysis, vertebrate ichnology, cryptotephra tephrochronology, tintinnid lorica taxonomy and saddle stitch bookbinding. Exact titles and occupation stems were checked against every committed PERSONAS revision. Ledger,map,committedPROPOSALS/KILL_TABLErecords were checked for proposal overlap; protected running-lane solver outputs were never opened. Only the expressly requested pushed reservation metadata was consulted. Eight fresh public books are reserved: {', '.join(str(x['book']) for x in read(R/'SOURCES1175.json')['books'])}; the pre-ladder refresh checks164administrative reservation records and finds no book overlap.

Each of four live designs has **16mechanical schedules (4bits)** and one arbitrary common glyph permutation, **log2(83!)=413.899301bits**, for **417.899301paid bits** total. Source orderA27and B[a]=(a+1)^5mod83are fixed parts of the model. Phase periods17/19/17/13, shifted-copyalignment and post49publicbodycharts are inherited explicitly. The new axes are finite rank maps from rational circle rotations(BEATTY17), truncated Welch displacement orders(COSTAS19), coprime rational-tree orders(STERN17), and binary digit-sum partitions(PROUHET13). These are scoped map-construction axes, not claims of new broad cipher architectures or worldwide mathematical novelty. The ten raw source-code variants reuse the existing fixed-alphabet support theorem and earn no new general exclusion credit.

|Proposal|Axis classification|Printed support upper bound|Result|First exact death|
|---|---|---:|---|---|
{chr(10).join(ar)}

Totals: **14proposals,8newscopedaxes;10supportdeaths,0unary,0count,0source,0copydeaths;4admitted**. The ordered chain is support83/no-doubleunderopeningtree, UNARY_SCREEN1100, opening-conditionedCOUNTGATE1141, SOURCESAT1151, COPYCORE1169. Every live proposal has a literalall83/no-double/tree/maskwitness. All16mechanical schedules pass the exact unary occupied-site screen. The full paid count is16*83!, with no gauge discount; all-text class count is bounded above by this paid count. The opening-conditioned source-free log10expected-class upper bound is-308.785661for all4. This upper bound suffices; it is not an exact alias census or actual-input multiplicity statement. Sixty-four paired iid horizons per design are retained as diagnostics.

SOURCESATuses the unchanged1151finite4characterpublic-windowgrammar(final4..7), exact source unions and held key. It returns WITNESSfor all4, with no failure promoted toUNSAT. Its source builder conditions on opening/no-double/all83/flatrequirements, never decoder grade or copy score. COPYCORE1169is frozen unchanged: raw jointly defined noncommuting certified-core squares S_core>0; its retained8/8qualification is not retuned.

|Design|First source-witness S_core|
|---|---:|
{ct}

## Exact naming-hidden decoder and controls

ENUM_HALL83enumerates the16mechanical schedules. For one held schedule, every glyph has a domain equal to the intersection of occupied coordinate sets at all its occurrences; authorized crib observations intersect with a singleton. The only remaining coupling is one injective83glyph naming, exactly a perfect matching. Necessity follows by inverse-naming every observation. Conversely, each perfect matching selects a unique legal source letter at every observation because each phase/bodymap is injective. Therefore schedule enumeration plus matching is a complete legality decoder for the stated model. No corpus windows, imposed copy equalities or language constraints enter the decoder. Returned keys are independently physically replayed.

The finite diagnostic(domain log-size plus matching deficiency)is never used as an optimization objective. There is **no score-guided search**, so the60secondgraded-scorepilot,positive-masscount and uniform-LMmargin are **not applicable**. All4exactdecoders enter Stage3; the conditional Stage4beam fallback is not triggered. A27v3is rebuilt byte-identically and report-only, never a key selector.

Twelve reduced puzzles enumerate complete mechanical-plus-naming key sets and match the production domain reduction, sizes {[x['key_set_size'] for x in global_['reduced']]}. For each design, two independently proved same-phase contradictions returnUNSAT; the mutant omitting injective naming incorrectly returnsSATand is caught. Four supplied full-key controls each recover1027/1027and re-encrypt exactly. Independent mathematical implementations agree on all1056publicphasepermutations/87,648coordinates. All27codewords of each stopped source encoder round-trip under a literal naming permutation.

Exposed development-only probes use separate seeds1175200000–3. Ksupplies complete key, Nsupplies glyph naming only, NH24supplies the first24plaintextcharacters of eachbody(216cells)with all glyph names hidden. All caps300seconds; actual exact calls finish quickly.

|Design|K|N|NH24|
|---|---|---|---|
{chr(10).join(pr)}

## Fresh ladder and owner gate

DECODER_FREEZE1175was pushed before fresh1175100000–1plants and1175150000–1nulls. Every rung attempts both plants and both nulls for every survivor; there is no first-plant stop. C24/C12supply the first24/12letters of eachbody; M24supplies only t<24where all9ciphertexts agree; Rhas no supplied naming or plaintext. Crib rungs cap600seconds, R900. The strict parent-null law preserves histograms, opening/mask, no-doubleand all detected-copyspans/borders; it changes at least30cells and is seed-replayed, with no decoder-outcome conditioning.

|Design|Rung|Plant correct /1027|Null verdicts|Result|
|---|---|---|---|---|
{chr(10).join(lr)}

**L*=Rfor all4designs.** The preregistered paid-bits/plausibility order selectsBEATTY17for one owner gate; the other designs do not receive extra gate or Eye trials here. GATE_FREEZE1175is pushed before seeds1175400000–3and1175450000–3. The four plant correct counts are **1027,1027,1027,1027**; all4nullsUNSAT. All8outputs are sealed before grading. Solver inputs contain only ciphertext and authorized crib; answer, input and output files are separate. This is single-executor procedural separation, not independent-evaluator or OS-enforced blindness. The source/evaluation controller has answer-file access; no planted key or unprovided plaintext is sent to the solver.

The owner threshold remains>=3/4at>=1007/1027, every residual certified by complete legal keys emitting exactly the same ciphertext, and every message re-encrypted exactly; unique plaintext models require exact text. Here all four recoveries are exact and have no residual differences. The gate passes without relying on a nontrivial plaintext equivalence class.

## Single frozen Eye run and matched comparisons

FREEZE1175was pushed before the one public933/959framedpacketimport, SHA256`92163ee334b3dc0d2becc9c2cf2c6b6261235b475ce31744ffa7c3132d64d94f`. The cached packet was regenerated from the allowlisted publicmessagesJSONin this clone and its canonical bytes verified. The original source was read once. Known all-nine lengths/tree/mask/support/no-doubleand copied-core information is prior knowledge, not a ninth-message prediction.

The passedRgate releases exactly one fullBEATTY17Eye decoder call. Deterministic exact first-death bisection stays inside that call and its900secondcap;98/255verdicts are logical implications of the exact167first-deathcertificate, not separate Eye recovery trials. SATprefixes are literal legal witnesses, not readable or recovered true plaintext. All other probe designs are **UNRUN_GATED_ROUTE**, not0/N failures. No crib menu is created.

|Horizon|Eye|4iid|4opening-conditioned|4Eye-parentnulls|
|---:|---|---|---|---|
{chr(10).join(er)}

All12comparison packets are SATat98andUNSATat255/full. Thus UNSATis shared by randomtext; no discriminating statistical or language claim is made. The full Eye call isUNSATand returns no text. No full comparison returnsSAT, so A27v3has no full Stage5text to score. FourEye-parentnullseeds1175300000–3and allrandomseeds1175600000–3/1175600100–3replay insideStage5. AllEye-bearingfiles are pinned before closingStage5; closeout does not reopen or hash them.

## Replay, resources, ledger and limits

Replay passes **48returned syntheticSATkeys/49,296characters**,16plantedpacketseed/sourcewindowrecipes and8admissionphysicalwitnesses. Historical/frozen pins and all8gateoutputseals are preserved. Every returned key was independently re-encrypted; Stage5verifies its own prefix keys and parent-null replay before closing the payloads. Per-call peakRSS, exit reason, cap and reaping receipts are in CHILDREN1175.jsonl. ScientificCAPPEDcalls={res['scientific_capped_calls']}; all{res['children']}children are reaped at this checkpoint. ProductionpeakRSS={res['production_peak_RSS_bytes']/1024**2:.3f}MiB. The200MiBnormalchild exits; the>1GiBpreflight is deliberately killedMEMORY, and the3secondsleeper deliberately killedTIME. Those two expected preflight kills are not scientific caps or model rejection. No monitor fault occurs.

Pending payloads folded: **{len(folds)}**. The requested1172/1174handoffs were absent from pushedoriginatStage0andStage6; they cannot be folded before publication. The already-completed1173Tier1rows are retained without duplication. Allavailablependingpayloads are folded byte-for-byte and deleted; post-edit receipt verifies them. This taskadds14proposalTier1rows plus decoder/gate/Eyerows, updates the five-sentence daily summary, READMEand the existing research-mapnode. Artifactbudget, whitespace and mapchecks run before finaldelivery. No newCompletedsection is added toAGENTS.

Development receipts retain an unavailable`python`alias, an initial logredirectbeforeowned-directorycreation, and a missinglru_cacheimport before any scientificStage1call; explicitvenvpython, owned-directorycreation and the import fix resolve them before freeze. Independent physical replay was strengthened before probes and verified against allmaps; no model, seed, frozen threshold or grade changes. There was no wrong-verdict control and no source/solvercap. All4rankedcandidates and allrequiredStage5comparisons completed; no early stop branch leaves the next-ranked probes unattempted.

No privatefixture,scratchsearch,historicalEyeanswer, game/Steam/save/login, protected-lane solveroutput, contact, externalresearchpost, package/globalinstall, other-processintervention, system/powersetting or power/eventlog access occurred. OnlypublicGutenbergdownloads and mandatedGitdelivery use the network. Alltask,temp,cacheandbulkwrites stay repository-local. The result leaves the broad mathematical families and unrelated puzzle designs open; this tiny16scheduleBEATTY17model is the only actual-input family rejected here.

NEXT: {NEXT}
'''
 absent=[n for n in ('step1172_IDEAS_ROWS.md','step1174_IDEAS_ROWS.md') if n not in [Path(x['path']).name for x in folds]]
 note=note.replace('The requested1172/1174handoffs were absent from pushedoriginatStage0andStage6; they cannot be folded before publication.', 'Requested handoffs still absent from pushed origin at Stage6: '+(', '.join(absent) or 'none')+'. Initial Stage0check found both absent.')
 (ROOT/'notes/MARATHON101_20261107.md').write_text(tidy(note))
 ledger=ROOT/'notes/IDEAS.md';body=ledger.read_text();body=re.sub(r'<!-- BEGIN_DAILY_STEP1175 -->.*?<!-- END_DAILY_STEP1175 -->',daily,body,count=1,flags=re.S)
 marker='<!-- MARATHON101_1175_ROWS -->'
 if marker not in body:
  body+='\n\n'+marker+'\n\n|Date|Tier|Hypothesis / expected observation|Test|Result|Numerical receipt|\n|---|---|---|---|---|---|\n'
  for p in proposals['proposals']:
   r=next(r for r in kill['rows'] if r['id']==p['id'])
   if r['status']=='ADMITTED':result='UNCLEAR for the eyes; synthetic admission and exact naming-hidden power';number='K/N/NH24each1027/1027,allhorizons1027;L*=R;S_core='+str(r['COPYCORE1169']['score'])
   else:result='NOTHING for this literal encoder';number=f"printed support<={p['support_upper']}<83;exact firstdeathPRINTED_SUPPORT83;later stages not reached"
   body+=f"|2026-11-07|1|{p['id']}: {p['axis']} Expected full-size naming-hidden decoding after structural admission.|Exact ordered support/unary/count/source/core screens and model-specific decoder when admitted.|{result}.|{number}. [Report](MARATHON101_20261107.md)|\n"
  body+='|2026-11-07|1|A small mechanical schedule with arbitrary glyph naming can be decoded exactly at full size.|Complete schedule enumeration and Hall matching;12tinykeysets,8faults,4injectivitymutants,4full-keycontrols.|UNCLEAR as a puzzle model; exact synthetic method succeeds.|48returnedkeyreplays/49,296characters;noLMobjective,beampilotanduniformmarginN/A. [Controls](../results/marathon101_1175_20261107/GLOBAL_CONTROLS1175.json)|\n'
  body+='|2026-11-07|1|The best naming-hidden design can pass the owner recovery gate without opening cribs.|Pushed decoder/gate freezes,all4ladderrungs on2plants/2nullseach,then4newplants/4nulls.|UNCLEAR for puzzletruth; BEATTY17RgatePASS.|All4designsL*=R;selectedgate1027/1027each4/4,all4nullsUNSAT;all8outputssealedbeforegrade. [Gate](../results/marathon101_1175_20261107/OWNER_GATE1175.json)|\n'
  body+='|2026-11-07|1|A gated BEATTY17unknown-key Eye decode should have a complete legal naming and plaintext.|OnepushedFREEZE1175thenonefullEyecall;4iid/4conditioned/4parentnulls at98/255/1027.|NOTHING for frozen16scheduleBEATTY17; no readabletext or newSIGNAL.|EyeSAT98,UNSAT255/full,firstdeath167;eachcomparisongroup4SAT98and4UNSAT255/full;0sciencecaps. [Verdicts](../results/marathon101_1175_20261107/EYE_VERDICTS1175.json)|\n'
 endmarker='<!-- END_MARATHON101_1175_ROWS -->'
 if endmarker not in body:body+='\n'+endmarker+'\n'
 before,sep,after=body.partition(marker);own,end,tail=after.partition(endmarker)
 ledger.write_text(before+sep+tidy(own)+end+tail.rstrip()+'\n')
 (ROOT/'README.md').write_text(tidy(f'''# Noita Eye Messages

**No readable Eye text appeared.** MARATHON101 compared14proposals from5newperspectives;10stopped at the fixed-alphabet support bound, and4passed the structural/source screens. All4decoded naming-hidden practice messages exactly and powered the ciphertext-only rung.

The selected BEATTY17gate recovered1027/1027letters in4/4fresh cases; all4matchednulls were impossible. After the pushed freeze, its single Eye run was impossible from cell167: prefix98legal,255andfullillegal. Each4-packet random/nullgroup had the same horizon verdicts, so this supplies no new puzzle SIGNAL. The scoped16schedulemodel is rejected; broader families remain open.

[Report](notes/MARATHON101_20261107.md) · [Gate](results/marathon101_1175_20261107/OWNER_GATE1175.json) · [Ledger](notes/IDEAS.md) · [Research map](research-map.html)

Folded pending payloads: {len(folds)}. Requested handoffs still absent at closeout: {', '.join(absent) or 'none'};1173is already recorded. Completed records remain preserved.

NEXT: {NEXT}
'''))
 mp=ROOT/'data/research-map.json';data=read(mp);node=next(x for x in data['nodes'] if x['id']=='copy-structure-admission-1163')
 for path,label in [('notes/MARATHON101_20261107.md','MARATHON101 naming-hidden exact decoder and finite Eye rejection'),('results/marathon101_1175_20261107/KILL_TABLE1175.json','MARATHON101 ordered first-death admission'),('results/marathon101_1175_20261107/OWNER_GATE1175.json','MARATHON101 fresh ciphertext-only4/4gate'),('results/marathon101_1175_20261107/EYE_VERDICTS1175.json','MARATHON101 frozen Eye and matched horizon verdicts')]:
  if not any(e['path']==path for e in node['evidence']):node['evidence'].append(dict(path=path,label=label))
 for f in folds:
  raw=(ROOT/'notes/IDEAS.md').read_bytes();marker0=f'<!-- FOLDED1175 {Path(f["path"]).name} {f["sha256"]} -->\n'.encode();at=raw.index(marker0)+len(marker0);payload=raw[at:at+f['bytes']].decode()
  for filename in set(re.findall(r'(?:\.\./)*([A-Z][A-Z0-9_]+\.md)',payload)):
   path='notes/'+filename
   if (ROOT/path).is_file() and not any(e['path']==path for e in node['evidence']):node['evidence'].append(dict(path=path,label='Byte-verified folded handoff '+Path(f['path']).name))
 text=' Step1175MARATHON101:5newpersonas,14proposals/8scopednewaxes;10fixed-supportdeaths,4fullyadmitted. All4exactK/N/NH24probes1027/1027andall4freshladderrungsFULL_POWERED;L*=RforBEATTY17/COSTAS19/STERN17/PROUHET13. SelectedBEATTY17Rgate4/4exact,4/4nullsUNSAT. SingleEyecallUNSATfrom167;98SAT,255/fullUNSAT,sharedbyallthree4packetcomparison groups;no readabletext,newSIGNALorsciencecaps.'
 if 'Step1175MARATHON101' not in node['observed']:node['observed']+=tidy(text)
 node['limits']+=' Step1175rejectsonlythefrozen16scheduleBEATTY17modelwithpaidS83naminganddeclaredframing;source-conditionedfiniteplantsandproceduralsealingarenotbroadfamilyorindependentblindingclaims. Other3designsEyeUNRUN_GATED_ROUTE;beamfallbacknottriggered.';node['next']=NEXT;node['revisitWhen']='A distinct surviving finite model passes a new frozen four-case naming-hidden gate before its authorized actual-input run.';write(mp,data)
 write(R/'FINAL1175.json',dict(personas=5,proposals=14,new_axes=8,deaths=kill['deaths'],probed=4,probes={r['id']:{k:r[k]['grade']['correct'] for k in ('K','N','NH24')} for r in probes['rows']},Lstar=lad['Lstar'],gate=gate['status'],gate_correct=gate['correct'],Eye=[dict(horizon=e['horizon'],status=e['status']) for e in eye['eye']],first_death=167,comparison_counts={kind:{str(h):counts(kind,h) for h in (98,255,1027)} for kind in ('iid','opening_conditioned','parent_null')},readable_Eye=False,beam='N/A_EXACT_DECODER',science_caps=0,folded_pending=len(folds),new_Tier1_rows=17,report=pin(ROOT/'notes/MARATHON101_20261107.md'),next=NEXT))

def manifest():
 eye=read(R/'EYE_PAYLOAD_PINS1175.json');saved={x['path']:x for x in eye['files']};rows=[]
 for p in sorted(G.rglob('*')):
  if not p.is_file():continue
  rel=str(p.relative_to(ROOT));rows.append(saved[rel] if rel in saved else pin(p))
 # Every frozenEye-bearingpathmuststillbe represented withoutopeningit.
 assert set(saved)<=set(r['path'] for r in rows)
 write(R/'GENERATED_MANIFEST1175.json',dict(files=rows,total_bytes=sum(x['bytes'] for x in rows),Eye_payload_hashes_reused_from_Stage5=True,dependencies=['Python3.12stdlib','numpy','clang++C++17forfrozendetectors','nodeforresearch-mapchecks'],seeds=read(R/'RESERVATIONS1175.json'),regeneration=['Freshruninitialstages: scripts/m101_1175_stage0.py,stage1.py,stage2.py,stage3.py,stage4.py,eye.py,close.py using /Users/vycdev/eyeloop/venv/bin/python; freeze commits and original reservation metadata are retained.','PublicsourceexactrebuildfromcommittedURLs/hashes: /Users/vycdev/eyeloop/venv/bin/python scripts/m101_1175_replay.py --sources','Semanticverificationwithretainedownedbulk: /Users/vycdev/eyeloop/venv/bin/python scripts/m101_1175_replay.py. Timing/RSSfieldsarediagnosticandnotexpectedtobebyte-identical;keys/plaintext/ciphertext/sourcewindowsare deterministic.'],no_private_or_other_lane_inputs=True))

def main():
 if len(sys.argv)>1 and sys.argv[1]=='maps':mapchecks();return
 clock('stage6_start');assert read(R/'REPLAY1175.json')['status']=='PASS';checkpoint('stage6 replay checkpoint before shared ledger integration');subprocess.run(['git','fetch','origin','main'],check=True);subprocess.run(['git','-c','pack.threads=1','pull','--rebase','origin','main'],check=True)
 fold();resources();report();fold_verify();m=child('scripts/m101_1175_close.py',['maps'],120,'final_map_checks');assert m['reason']=='EXIT';resources();clock('stage6_complete');manifest();checkpoint('stage6 report shared ledger map replay and generated manifest')
if __name__=='__main__':main()
