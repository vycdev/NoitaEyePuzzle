"""Owned replay, physical reencryption, manifest and lane-one handoff."""
from ra1156_common import *
from ra1156_admin import before,bounded
from ra1156_solver import CL,draw_key,independent,literal,cycle_check

def replays():
 from ra1156_sources import packet,provenance
 from ra1156_nulls import make
 rows=[]
 for prefix,seedbase,nullbase,offset,count in [('pilot',1156100000,1156150000,2,2),('gate',1156400000,1156450000,4,4)]:
  tag='' if prefix=='pilot' else 'gate_'
  for i in range(count):
   p=G/f'inputs/{tag}plant_{i}.json'
   if not p.exists():continue
   src=packet('A27',read(R/'SOURCES1156.json')['books'][offset+i]['book'],seedbase+i);key=draw_key(CL,seedbase+i);ct=independent(CL,key,src['plaintext']);ans=read(G/f'answers/{tag}plant_{i}.json');assert src==ans['source'] and key==ans['key'];assert ct==read(p)['ciphertext'];assert provenance(src)==1027
   nc,cert=make(ct,nullbase+i);assert nc==read(G/f'inputs/{tag}null_{i}.json')['ciphertext'];seal=read(G/f'inputs/{"gate_" if tag else ""}seal_{i}.json');assert cert==seal['null_certificate']
   rows.append(dict(prefix=prefix,case=i,source_key_ciphertext_null_replay=True,characters=1027))
 from ra1156_eye import random_packet
 ct=read(G/'inputs/Eye_0.json')['ciphertext'];er=[]
 for i in range(4):
  nc,cert=make(ct,1156300000+i);assert nc==read(G/f'inputs/Eye_parent_null_{i}.json')['ciphertext'];assert cert==read(R/'EYE_INPUT_SEAL1156.json')['nulls'][i]['certificate'];er.append(1156300000+i)
 for i in range(64):
  for cond in [False,True]:assert random_packet(1156260000+i,cond)==read(G/f'inputs/{"opening_conditioned" if cond else "iid"}_{i}.json')['ciphertext']
 write(R/'SEED_REPLAY1156.json',dict(status='PASS',plants=rows,Eye_parent_null_seeds=er,random_packets=128,additional_historical_Eye_imports=0,all_glyph_phase_outputs='Owned cache only; phase deterministic outputs are pinned.',unused_pilot_seeds=[1156100002,1156100003]))

def reencryption():
 rows=[]
 for p in sorted((G/'outputs').glob('fullkey_*.json')):
  q=read(p);o=q['output'];assert independent(CL,o['key'],o['plaintext'])==q['ciphertext'];rows.append(dict(kind='fullkey_control',output=pin(p),characters=sum(map(len,q['ciphertext']))))
  if 'named_output' in q:
   named=q['named_output'];assert independent(CL,named['key'],named['plaintext'])==q['ciphertext'];rows.append(dict(kind='A30_named_control',output=pin(p),characters=sum(map(len,q['ciphertext']))))
 for file in ['LADDER1156.json','OWNER_GATE1156.json','EYE_VERDICTS1156.json','RETURN_STRETCH1156.json']:
  x=read(R/file)
  for r in x.get('rows',[]):
   o=read(ROOT/r['output']['path'])
   if o['status']!='SAT':continue
   if file=='LADDER1156.json':inp=G/f'inputs/{r["kind"]}_{r["case"]}.json';cl=CL
   elif file=='OWNER_GATE1156.json':inp=G/f'inputs/gate_{r["kind"]}_{r["case"]}.json';cl=CL
   elif file=='RETURN_STRETCH1156.json':
    from ra1156_stretch import RETURN
    inp=G/f'inputs/return_{r["kind"]}_0.json';cl=RETURN
   else:inp=G/f'inputs/{r["kind"]}_{r["case"]}.json';cl=CL
   ct=read(inp)['ciphertext'];assert independent(cl,o['key'],o['plaintext'])==ct==literal(cl,o['key'],o['plaintext'])
   if cl['path']=='FORWARD':cycle_check(inverse(o['key']['rotors'][0]))
   rows.append(dict(kind=file,output=r['output'],characters=sum(map(len,ct))))
 write(R/'REENCRYPTION1156.json',dict(status='PASS',returned_fullsize_keys=len(rows),characters=sum(r['characters'] for r in rows),rows=rows,reduced_returns='All70668support checks and12unknown-key plus48exact image controls checked inline; faults and fixed-key controls additionally checked inline.'))

def preservation():
 pins=read(R/'PINS1156.json')['pins'];assert all(sha(ROOT/p['path'])==p['sha256'] for p in pins)
 for entry in read(R/'FREEZE1156.json').get('dependency_pins',[])+[read(R/'LADDER_PROTOCOL1156.json')['solver'],read(R/'FREEZE1156.json')['solver'],read(R/'NAMING_MODEL1156.json')['table'],read(R/'READABILITY1156.json')['table'],read(R/'FREEZE1156.json')['eye_worker'],read(R/'PHASE_FREEZE1156.json')['implementation']]:assert sha(ROOT/entry['path'])==entry['sha256']
 write(R/'PRESERVATION1156.json',dict(status='PASS',historical_pins=len(pins),frozen_solver_source_scorer_preserved=True,protected_files_unmodified_by_task=True,scope='Exact task-owned paths only are staged. Shared ledger,README,AGENTS,map and other pending files are not edited. Protected task1151/1154metadata only was read, no scientific output or ignored bulk there. No private fixture, game, login, settings, other-process action or external research posting.'))

def manifest():
 import platform,numpy,ortools
 prefix='PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python scripts/'
 commands=[prefix+'ra1156_sources.py fetch '+str(b['book']) for b in read(R/'SOURCES1156.json')['books']]
 commands += [prefix+x for x in ['ra1156_nulls.py','ra1156_language.py','ra1156_readability.py','ra1156_controls.py algebra','ra1156_controls.py faults','ra1156_controls.py decoder','ra1156_controls.py fullkey','ra1156_pilot.py make 0','ra1156_pilot.py make 1','ra1156_rebuild_inputs.py cribs']]
 for r in read(R/'LADDER1156.json')['rows']:commands.append(prefix+'ra1156_ladder.py worker '+str(r['case'])+' '+r['rung']+' '+r['kind']+' '+str(r['cap'])+' pilot')
 commands += [prefix+x for x in ['ra1156_stretch.py controls','ra1156_stretch.py worker plant','ra1156_stretch.py worker null','ra1156_legality_controls.py oracle','ra1156_rebuild_inputs.py Eye_controls','ra1156_eye.py phase_all']]
 for r in read(R/'EYE_VERDICTS1156.json')['rows']:commands.append(prefix+'ra1156_eye.py worker '+r['stage']+' '+r['kind']+' '+str(r['case'])+' '+str(300 if r['kind']=='Eye' else 15 if r['kind']=='Eye_parent_null' else 1))
 versions=dict(python=platform.python_version(),numpy=numpy.__version__,ortools=ortools.__version__,clang=subprocess.check_output(['clang++','--version'],text=True,timeout=10).splitlines()[0])
 files=[pin(p) for p in sorted(G.rglob('*')) if p.is_file() and not any(k in p.relative_to(G).parts for k in ['cache','tmp'])]
 write(R/'GENERATED_MANIFEST1156.json',dict(status='COMPLETE',files=files,total_bytes=sum(p['bytes'] for p in files),root='generated/ra1156',dependencies=versions,worker_limit='One numerical worker/thread; no packages installed.',bulk_regeneration=commands,regeneration_prerequisites='Separate reproduction checkout; retain committed SOURCES1156.json and the owned Eye_0.json packet with the frozen SHA. Commands avoid the dated stage clock and Git checkpoints. Public book bytes must match manifest hashes; solver runtime and cap outcomes depend on machine load.',original_run_commands=['PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python scripts/'+x for x in ['ra1156_admin.py stage0','ra1156_sources.py sources','ra1156_controls.py run','ra1156_pilot.py run','ra1156_ladder.py run','ra1156_stretch.py run','ra1156_ladder.py gate','ra1156_legality_controls.py run','ra1156_eye.py run','ra1156_finish.py run']],qualification='Use a clean owned output directory for regeneration. Eye import is deliberately single-use per frozen run. Cache andtemporary compiler files excluded; retained bulk artifacts pinned. Caps are elapsed-time bounded and scientific statuses may depend on machine load. Seeds and frozen source/model hashes specify inputs.'))

def report():
 lad=read(R/'LADDER1156.json');phase=read(R/'PHASE_PILOT1156.json');ep=read(R/'EYE_PHASE1156.json');eye=read(R/'EYE_VERDICTS1156.json');gate=read(R/'OWNER_GATE1156.json');alg=read(R/'ALGEBRA1156.json');ct=read(R/'COUNTING1156.json');rp=read(R/'REENCRYPTION1156.json');stretch=read(R/'RETURN_STRETCH1156.json')
 diagnostics=[]
 for r in lad['rows']:
  if r['kind']!='plant':continue
  o=read(ROOT/r['output']['path']);ds=list(o.get('dial_domain_sizes',{}).values());diagnostics.append(dict(rung=r['rung'],case=r['case'],status=o['status'],custom=o.get('custom'),min_pair_dial_domain=min(ds) if ds else None,max_pair_dial_domain=max(ds) if ds else None))
 write(R/'PROPAGATION_DIAGNOSTICS1156.json',dict(rows=diagnostics,support_pruning='Exact CP-SAT at complete glyph permutations and fallback; not yet a custom partial-search global constraint.'))
 calls=[json.loads(x) for x in (R/'CALLS1156.jsonl').read_text().splitlines()];caps=sum(r['status']=='UNKNOWN' for r in lad['rows'])+sum(r['status']=='UNKNOWN' for r in eye['rows'])+sum(r['status']=='UNKNOWN' for r in stretch.get('rows',[]));outer=sum(r['status']=='CAPPED' for r in calls);elapsed=clock('research_replay_complete')
 write(R/'SUMMARY1156.json',dict(awake_seconds=elapsed,solver_capped_calls=caps,outer_capped_calls=outer,child_errors=sum(r['status']=='ERROR' for r in calls),readable_Eye=[r for r in eye['readable'] if r['kind']=='Eye'],L_star=lad['L_star'],gate=gate['status']))
 lines=['# ROTALG — step1156, lane3','',f'Start **{START.isoformat()}**; research/replay finish at **{elapsed:.3f} conservative awake seconds**, under the10,800second cap. One numerical worker/thread; read-only libproc own-process receipts precede stages and each foreground timed child. Helpers are killed and reaped on timeout. No helper is detached.','', '## Bank-eliminated algebra and exact solver','', 'For s=d+t mod83, Z=O^-1 and H=W^-1, u=Z(c)+s=W(B(p)+s). With A=W tau W^-1, equal plaintext is equivalent to u_j=A^(s_j-s_i)u_i. The converse uses bijective W and injective B. Equivalently v=H(Z(c)+s)-s; a legal bank exists exactly when the complete v sequence has support at most27 (or30). Choose names for the support and complete unused bank entries. Thus both necessary and sufficient tests remove bank variables. These identities hold for any contact count; the requested prime controls are finite checks, not the proof.','',f'Exhaustive reduced tests cover **{sum(r["packets"] for r in alg["rows"]):,} three-cell packets**, **{sum(r["equality_iff_checks"] for r in alg["rows"]):,} equality equivalences** and **{sum(r["support_iff_checks"] for r in alg["rows"]):,} support equivalences**, over every ciphertext and relative body phase for two arbitrary keys at each of5,7,11contacts. This is not an enumeration of11!wirings. Twelve unknown-key reduced positive controls, two full-size supplied-key controls, and48positive/negative exact finite-image checks pass. An additional full-size30-contact supplied-key control and residual naming replay pass before the Eye freeze. The omitted exit shift and a non-bijective inverse wiring are proved faults. A same-supplied-key disabled-stepping mutant accepts a packet production rejects; without a supplied key such a mutant-only witness cannot exist because identity wiring embeds every simple substitution in production.','', 'The custom exact search enumerates legal relative dial domains, branches on glyph coordinates using most-constrained candidate domains, and joins modular inverse-wiring difference components. It propagates H and known-letter injectivity; H permutations induce exactly one83-cycle, excluding any independent multicycle action. Exact CP-SAT completes unresolved components or serves as a one-worker fallback. Every SAT is independently re-encrypted with the unchanged1155physical encrypter. Frozen calibration-only fourgrams name residual contact substitutions; A27v3 is unchanged and report-only. The custom search does not yet propagate the global support cardinality: exact support is enforced in CP-SAT completion and fallback, which remains the practical gap for short cribs and ciphertext-only calls.','', 'The reduced coordinate key count is (83!)^2*83^6, paying **866.048838bits** after the two free boundary translations and first-body origin. No bank-letter naming is paid in this reduced count. The original named A27COUNTGATE1153price1031.295613bits and1141rules remain unchanged. Random survivor expectations use exact occupancy sums: sum_(k<=A)(83)_k S(H,k)/83^H. COPYequalities have rankH-C; combine occupancy over Ccomponents with83^-(H-C). Linearity needs no independence between keys.','', '| Constraint | Cells | log10 expected reduced survivors |','|---|---:|---:|']
 for r in ct['rows']:lines.append(f'|{r["constraint"]}|{r["cells"]}|{r["expected_reduced_survivors_log10"]:.6f}|')
 lines+=['','At49cells COPYhas no cross-passage equality inside the observed E1prefix, so rank0. At1027cells the pinned18passage relations have rank340 and687components. Extended set keys pay choose(83,A), adding72.109934bits for27or74.881310bits for30; they overcount supports smaller thanA. Full nine-body dial cost is retained at49cells.','', '## Frozen phase and copied-block pilot','',f'The threshold6statistic and graph-inference rule were pushed before pilot generation. Both planted dial vectors recover exactly (pairwise maxima correct34/36and35/36), but null maxima **6.994296and9.652826** exceed6. Therefore **PHASE_WEAK**, no inferred dials used in any solve. Threshold was not retuned. Plant maxima15.086407and30.402796are finite diagnostics.','', 'On the two copied-prose plants,18/18and17/18windows have different rotor phases. They yield0/18and1/18relabelled isomorphs, and only1/112and5/112within-window repeats transport. The one isomorph has equal phase. Different-phase totals are0/35isomorphs and2/220transported repeats. Thus this source/key prior does not make ordinary rotor copies look like the Eye map relabellings; it does not prove a universal prohibition.','', '## Synthetic recovery ladder','', 'First-plant WALL applies separately to each rung; plant1/null1are skipped when plant0caps or misses the owner rule, and the next declared rung still runs. Call caps are300seconds,600for R2plant0, with10seconds reserved for outer cleanup/naming. No solver worker opens the planted key or answer file. Pilot phase grading reveals answers for its stated diagnostic; pilot outputs do not earn owner-gate credit.','', '| Rung | Powered plants / attempted | Correct /1027 | Plant seconds | Null verdicts / seconds |','|---|---:|---|---|---|']
 for r in lad['rungs']:
  ps=r['plants'];ns=r['nulls'];lines.append('|'+r['rung']+'|'+f'{r["solved"]}/{r["attempted"]}'+'|'+','.join(str(p.get('correct','CAPPED')) for p in ps)+'|'+','.join(f'{p["seconds"]:.3f}' for p in ps)+'|'+','.join(f'{p["status"]}/{p["seconds"]:.3f}' for p in ns)+'|')
 lines += ['',f'**L*={lad["L_star"] if lad["L_star"] is not None else "unestablished"}; R2FULL_POWERED={lad["R2_FULL_POWERED"]}. Gate: {gate["status"]}.** K2correct counts are supplied-plaintext feasibility, not blind recovery. All returned alternatives must independently re-encrypt every cell, certifying any residual under the stated owner equivalence rule. REQUEST_DRAFT_1156_READY='+str(gate['REQUEST_DRAFT_1156_READY'])+'. No gate cases are generated unless R2isFULL_POWERED.','', 'RETURNstretch uses v=R_s^-1 Q^-1 R_s Z(c), with R_s=tau^-s W tau^s; its noninvolutive end is retained. Four supplied-key controls at5,7,11,83contacts pass; this is a generic bank-free inverse-composite experiment, not a claimed extension of the simple83cycle relation.']
 for r in stretch.get('rows',[]):lines.append(f'RETURNfull-plaintext {r["kind"]}: {r["status"]}, {r["seconds"]:.3f}s, correct={r.get("correct")}.')
 lines += ['', '## One frozen Eye import','', 'FREEZE1156was committed and pushed before the sole read of the933/959framed cache, SHA25692163ee334b3dc0d2becc9c2cf2c6b6261235b475ce31744ffa7c3132d64d94f. All subsequent access uses the owned copy. Known all-nine opening/map facts are disclosed in the freeze; this is not held-out validation. Phase is report-only. Exact SUPPORT27andSUPPORT30test all1027cells with arbitrary names and no opening/copy premise. COPYadds the eighteen pinned literal-equal-plaintext passage premises with SUPPORT27; a relabelled ciphertext isomorph is not proof of this plaintext premise.','',f'Eye phase max **{ep["Eye"]["max_z"]:.6f}**, above-threshold edges{ep["Eye"]["above_threshold"]}, connected consistent inference={ep["Eye"]["dial_inference_accepted"]}.']
 for r in ep['rates']:lines.append(f'Phase {r["kind"]}: above threshold{r["above_frozen_threshold"]}/{r["trials"]}; connected consistent{r["connected_consistent"]}/{r["trials"]}; max>=Eye{r["at_least_Eye_max_z"]}/{r["trials"]}.')
 lines += ['', '| Test | Eye verdict / seconds | Parent null verdicts | iid SAT/UNSAT/CAPPED/unrun | Opening-conditioned SAT/UNSAT/CAPPED/unrun |','|---|---|---|---|---|']
 for rate in eye['random_rates']:
  st=rate['stage'];er=[r for r in eye['rows'] if r['stage']==st and r['kind']=='Eye'];nr=[r for r in eye['rows'] if r['stage']==st and r['kind']=='Eye_parent_null'];vals=['/'.join(str(rate[k][v]) for v in ['SAT','UNSAT','CAPPED','UNRUN']) for k in ['iid','opening_conditioned']];lines.append('|'+st+'|'+','.join(f'{r["status"]}/{r["seconds"]:.3f}' for r in er)+'|'+','.join(r['status'] for r in nr)+'|'+'|'.join(vals)+'|')
 lines += ['',f'Readable complete Eye witnesses={sum(r["kind"]=="Eye" for r in eye["readable"])}. **{caps}solver CAPPED calls**, **{outer}outer watchdog caps**; every cap isUNKNOWN, never a rejection. Random unrun is never0/64. A settled UNSAT shared by random text excludes only that frozen key set and supplies no mechanism evidence. COPYexclusion remains conditional on its source premise.','', '## Replay, preservation and delivery','',f'Fresh pilot source/key/ciphertext/null packets, all four Eye-parent nulls and all128random packets replay. Every retained full-size SAT key re-encrypts: **{rp["returned_fullsize_keys"]}keys / {rp["characters"]:,}characters**, with reduced controls checked inline. GENERATED_MANIFEST1156pins retained bulk, dependencies, seed namespaces and regeneration commands. Frozen historical model/encrypter/null/scorer pins and owner recovery gate remain unchanged. No other-clone writes, protected data, game/login access, external research posting, process intervention or system/power setting change. Public Gutenberg fetching and authorized Git delivery only.','', 'One administrative closeout write failed after a Git rebase removed the empty pending directory. The writer now creates that directory; all already-passed scientific replays and outputs are retained without rerunning experiments. Only new ra1156scripts, this report, task results and notes/pending/step1156_IDEAS_ROWS.md are staged. Lane1owns sharedIDEAS/README/AGENTS/maps; no map build runs here. Every stage is checkpointed and pushed after the staged artifact-budget check. No new cipher SIGNAL or Tier2promotion.','', 'NEXT: Derive stronger propagation for latent contact support on a fresh supplied-dial one-rotor plant, using the powered full-plaintext reduction as a control.']
 books=read(R/'SOURCES1156.json')['books'];lines[4:4]=['Fresh public books: calibration '+', '.join(str(b['book']) for b in books[:2])+'; pilot '+', '.join(str(b['book']) for b in books[2:4])+'; gate reserves '+', '.join(str(b['book']) for b in books[4:])+'. All eight IDs are disjoint from the accessible1151/1153/1154/1155reservation census, including unused1155reserves. Gate books are never used for a plant unless the gate is authorized. Titles, primary download URLs and source hashes are in SOURCES1156.json.','']
 replacements={
 '# ROTALG — step1156, lane3':'# ROTALG — step 1156, lane 3',
 'the10,800second cap':'the 10,800 second cap',
 'accessible1151/1153/1154/1155reservation':'accessible 1151/1153/1154/1155 reservation',
 'unused1155reserves':'unused 1155 reserves',
 'mod83':'mod 83','at most27 (or30)':'at most 27 (or 30)',
 'each of5,7,11contacts':'each of 5, 7 and 11 contacts','of11!wirings':'of all 11! wirings',
 'and48positive/negative':'and 48 positive/negative','full-size30-contact':'full-size 30-contact',
 'one83-cycle':'one cycle of length 83','unchanged1155physical':'unchanged 1155 physical',
 '866.048838bits':'866.048838 bits','A27COUNTGATE1153price1031.295613bits and1141rules':'A27 COUNTGATE1153 price of 1031.295613 bits and COUNTGATE1141 rules',
 'COPYequalities have rankH-C; combine occupancy over Ccomponents with83^-(H-C)':'COPY equalities have rank H-C; combine occupancy over C components with 83^-(H-C)',
 'At49cells COPYhas':'At 49 cells COPY has','E1prefix, so rank0':'E1 prefix, so rank 0',
 'At1027cells the pinned18passage relations have rank340 and687components':'At 1027 cells the pinned 18 passage relations have rank 340 and 687 components',
 'adding72.109934bits for27or74.881310bits for30':'adding 72.109934 bits for 27 or 74.881310 bits for 30',
 'smaller thanA':'smaller than A','at49cells':'at 49 cells',
 'threshold6statistic':'threshold 6 statistic','correct34/36and35/36':'correct 34/36 and 35/36',
 '6.994296and9.652826':'6.994296 and 9.652826','exceed6':'exceed 6',
 'maxima15.086407and30.402796are':'maxima 15.086407 and 30.402796 are',
 'plants,18/18and17/18windows':'plants, 18/18 and 17/18 windows',
 'yield0/18and1/18relabelled':'yield 0/18 and 1/18 relabelled',
 'only1/112and5/112within-window':'only 1/112 and 5/112 within-window',
 'are0/35isomorphs and2/220transported':'are 0/35 isomorphs and 2/220 transported',
 'plant1/null1are skipped when plant0caps':'plant 1/null 1 are skipped when plant 0 caps',
 'caps are300seconds,600for R2plant0, with10seconds':'caps are 300 seconds, 600 for R2 plant 0, with 10 seconds',
 'K2correct':'K2 correct','R2isFULL_POWERED':'R2 is FULL_POWERED',
 'RETURNstretch':'The RETURN stretch','at5,7,11,83contacts':'at 5, 7, 11 and 83 contacts',
 'simple83cycle relation':'simple 83-cycle relation','RETURNfull-plaintext':'RETURN full-plaintext',
 'correct=None':'correct count unavailable','FREEZE1156was':'FREEZE1156 was',
 'the933/959framed':'the 933/959 framed','SHA25692163ee334b3dc0d2becc9c2cf2c6b6261235b475ce31744ffa7c3132d64d94f':'SHA-256 `92163ee334b3dc0d2becc9c2cf2c6b6261235b475ce31744ffa7c3132d64d94f`',
 'SUPPORT27andSUPPORT30test all1027cells':'SUPPORT27 and SUPPORT30 test all 1027 cells',
 'COPYadds':'COPY adds','edges9':'edges 9','isUNKNOWN':'is UNKNOWN',
 'never0/64':'never reported as 0/64','COPYexclusion':'COPY exclusion',
 'all128random':'all 128 random','GENERATED_MANIFEST1156pins':'GENERATED_MANIFEST1156 pins',
 'process intervention':'unrelated process intervention','ra1156scripts':'ra1156 scripts',
 'Lane1owns sharedIDEAS':'Lane 1 owns shared IDEAS','Tier2promotion':'Tier 2 promotion',
 }
 text='\n'.join(lines)+'\n'
 for a,b in replacements.items():text=text.replace(a,b)
 text=re.sub(r'(\d+)(solver|outer|keys|characters)\b',r'\1 \2',text)
 text=re.sub(r'(above threshold|connected consistent|max>=Eye)(\d+/\d+)',r'\1 \2',text)
 text=text.replace('R2FULL_POWERED=False','R2 FULL_POWERED=False')
 text=text.replace('## Synthetic recovery ladder','## Synthetic recovery ladder\n\nThe standing owner rule requires at least 3 of 4 fresh cases with at least 98% correct characters, legal-key certification for every residual difference, exact re-encryption of every message, and unreadable matched nulls. No gate cases were generated because the ciphertext-only pilot was not powered.')
 receipts='Receipts: [algebra](../results/rotalg_1156_20261107/ALGEBRA1156.json), [ladder](../results/rotalg_1156_20261107/LADDER1156.json), [freeze](../results/rotalg_1156_20261107/FREEZE1156.json), [Eye verdicts](../results/rotalg_1156_20261107/EYE_VERDICTS1156.json), [replay](../results/rotalg_1156_20261107/SEED_REPLAY1156.json), [key verification](../results/rotalg_1156_20261107/REENCRYPTION1156.json), [manifest](../results/rotalg_1156_20261107/GENERATED_MANIFEST1156.json).'
 text=text.replace('NEXT:',receipts+'\n\nNEXT:')
 (ROOT/'notes/ROTALG_20261107.md').write_text(text)
 pending=['# Step1156 Tier1 handoff','', 'The bank-eliminated forward-rotor solver recovers both supplied-plaintext plants exactly, while the frozen phase pilot fails its matched-null threshold. The crib/ciphertext-only ladder, one frozen Eye test, exact verdicts and explicitly capped or unrun calibration counts are recorded below; no readable Eye text appeared.','', '| Tier / ID | Hypothesis and test | Result | Numerical receipt |','|---|---|---|---|']
 for r in lad['rungs']:pending.append(f'|Tier1 /1156-{r["rung"]}|Bank-eliminated one-forward-rotor odometer; fresh prose/copy plants and matched nulls.|{r["status"]}; {r["solved"]}/{r["attempted"]}powered plants.|'+','.join(str(p.get('correct','CAPPED')) for p in r['plants'])+' correct/1027; [report](../ROTALG_20261107.md).|')
 pending += [f'|Tier1 /1156-PHASE|Frozen equal-phase coincidence threshold6;2plants/2nulls, then Eye+4parent+128random.|PHASE_WEAK; no inferred dial use.|2/2true vectors,2/2null threshold crossings; Eye max{ep["Eye"]["max_z"]:.6f}; [phase](../../results/rotalg_1156_20261107/EYE_PHASE1156.json).|',f'|Tier1 /1156-EYE|Exact whole-packet SUPPORT27/30and conditional literalCOPY, after pushedFREEZE.|UNCLEAR unless exact verdict stated; no readable Eye output.|{caps}solver caps; [verdicts](../../results/rotalg_1156_20261107/EYE_VERDICTS1156.json).|']
 for rr in eye['random_rates']:
  er=next((r for r in eye['rows'] if r['stage']==rr['stage'] and r['kind']=='Eye'),None)
  verdict=er['status'] if er else 'UNRUN';classification='NOTHING / exact key-set exclusion' if verdict=='UNSAT' else 'UNCLEAR / '+verdict
  rates='; '.join(k+':'+','.join(v+'='+str(rr[k][v]) for v in ['SAT','UNSAT','CAPPED','UNRUN']) for k in ['iid','opening_conditioned'])
  pending.append('|Tier1 /1156-'+rr['stage']+'|Expected exact full-packet class membership or exclusion; pinned COPYrelations are an explicit plaintext-source premise.|'+classification+'; readableEye=0.|'+rates+'; [receipts](../../results/rotalg_1156_20261107/EYE_VERDICTS1156.json).|')
 (ROOT/'notes/pending').mkdir(parents=True,exist_ok=True)
 (ROOT/'notes/pending/step1156_IDEAS_ROWS.md').write_text('\n'.join(pending)+'\n')

def run():
 before('stage5_before')
 for name in ['replays','reencryption','preservation','manifest']:
  c=bounded('ra1156_finish.py',[name],seconds=120);assert c['status']=='DONE',c
 report();before('stage5_complete');checkpoint('stage5 seed replay physical verification manifest report and lane1 handoff')
def finalize():
 before('stage5_finalize');report();before('stage5_complete');checkpoint('stage5 seed replay physical verification manifest report and lane1 handoff')
if __name__=='__main__':globals()[sys.argv[1]](*sys.argv[2:])
