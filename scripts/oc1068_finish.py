"""Compact conditional stop receipts, shared ledger fold and reproducibility."""
from oc1068_common import *
NEXT='Develop a crib-free A4 consistency test from the repeated-block constraints, and calibrate it on fresh synthetic plants before any Eye use.'
def fold():
 p=ROOT/'notes/IDEAS.md';text=p.read_text();rp=R/'LEDGER_FOLD1068.json';receipt=read(rp) if rp.exists() else dict(files=[])
 for q in sorted((ROOT/'notes/pending').glob('*_IDEAS_ROWS.md')):
  raw=q.read_bytes();h=hashlib.sha256(raw).hexdigest();body=raw.decode('utf-8-sig').strip()
  def fix(m):
   target=m[1]
   return ']('+os.path.relpath((q.parent/target).resolve(),ROOT/'notes')+')' if target.startswith('../') else m[0]
  already=h in text
  if not already:text+='\n\n<!-- FOLD1068 '+h+' -->\n## Delivered lane handoff — '+q.stem+'\n\n'+re.sub(r'\]\(([^)]+)\)',fix,body)+'\n'
  dest=G/'handoffs'/f'{q.stem}_{h[:12]}.md';dest.parent.mkdir(exist_ok=True);dest.write_bytes(raw)
  receipt['files'].append(dict(path=str(q.relative_to(ROOT)),sha256=h,bytes=len(raw),copy=pin(dest),action='Already folded; duplicate pending copy removed' if already else 'Full text folded; pending copy removed'));q.unlink()
 p.write_text(text);receipt.update(status='PASS',pending_remaining=[q.name for q in (ROOT/'notes/pending').glob('*_IDEAS_ROWS.md')],step1064_delivered=any('step1064_' in v['path'] for v in receipt['files']),step1065_delivered=any('step1065_' in v['path'] for v in receipt['files']))
 write(rp,receipt);return receipt
def stop_receipts():
 cal=read(R/'CALIBRATION1068.json');assert cal['status']=='SHAPE20_WEAK'
 reason='The frozen new-shape synthetic calibration did not pass. Owner task Stage1 requires stopping all Eye work and going to Stage5; no tuning, replacement plants, menus or Eye/null census is authorized in this run.'
 for name in ['FREEZE1068','NULL_SEALS1068','EYE_CENSUS1068','SURVIVORS1068','REQUEST_DRAFT_1068_RECEIPT']:
  write(R/(name+'.json'),dict(status='NOT_ADMITTED_SHAPE20_WEAK',reason=reason,calibration=pin(R/'CALIBRATION1068.json'),shape=SHAPE,real_menu_entries=0,decoy_menu_entries=0,null_menu_entries=0,eye_calls=0,null_calls=0,surviving_eye_pairs=0,forced_eye_characters=0,readable_eye_text=None,submitted=False,eye_verdict=None))
 write(R/'ADMIN1068.json',dict(python='Generic python command absent; existing owner venv Python3.12 used explicitly.',early_guard='One generation invocation occurred while the reservation audit was still running; PUBLISHED1068 guard raised before any plant or census. Rerun only after reservation push.',stage2='Skipped by mandatory failed-shape branch; no menu or scientific FREEZE1068 published.',stage3='Skipped; historical nulls pinned but not rebuilt or tested, no Eye census.',stage4='Skipped; no Eye survivors exist. Synthetic wrong-crib anatomy is separately recorded.',no_historical_pins_changed=True,no_private_or_game_access=True,no_install=True))
def document():
 clock('stage5_document_before');cal=read(R/'CALIBRATION1068.json');assert cal['status']=='SHAPE20_WEAK';stop_receipts();folded=fold();rec=read(R/'RECOUNT1068.json');pub=read(R/'PUBLISHED1068.json');res=read(R/'RESERVATIONS1068.json');fork=read(R/'FORKTREE1068.json');an=read(R/'ANATOMY1068.json');price=cal['price']
 table='\n'.join(f'|{p["case"]}|{p["genre"]}|{cal["truths"][p["case"]]["root"]}|{cal["truths"][p["case"]]["bound_names"]}|{p["dead"]}/16|{p["min_dead_at_any_root"]}/16|{p["surviving_pairs"]}|' for p in cal['per_plant'])
 cursor_table='\n'.join(f'|{p["body"]}|{p["crib_length"]}|{p["cursor_min"]}–{p["cursor_max"]}|{p["outside_min"]}–{p["outside_max"]}|' for p in an['by_body'])
 genre='; '.join(f'{p["genre"]}: {p["dead"]}/{p["entries"]} ({100*p["death_rate"]:.3f}%), per-root minimum {p["min_dead_at_any_root"]}/{p["entries"]}' for p in cal['by_genre'])
 note=f'''# Second-header A4 shape census — step 1068

**SHAPE20_WEAK. No readable Eye text appeared; no Eye or Eye-null census ran.** The required synthetic calibration retained {cal['truths_kept']}/8 true roots and caught {cal['faults_caught']}/3 faults, but rejected only {cal['wrong_dead']}/128 wrong headers ({100*cal['death_rate']:.3f}%) on every root. The owner task explicitly requires stopping Eye work on this outcome. Stages 2–4 are not admitted; their zero-count receipts do not claim EYE_ALL_DIE or a null comparison.

## Clock, pins and scope

Start **2026-11-05 11:51:43 UTC**, lane 1, one serial numerical worker and one library thread. Every UTC second is charged as awake time, with a stricter 200-minute total and 15 minutes reserved for closeout. Stage 1 deadline is 65 minutes; conditional menus 90, Eye census 170, survivors 185 and closeout 200. CLOCK1068 records stage boundaries. Reservations were pushed in `{pub['reservations'][:9]}` before any plant; calibration was pushed in `{pub['calibration'][:9]}`. No completed call was repeated.

[PINS1068](../results/opening20_1068_20261105/PINS1068.json) authenticates the unchanged 1019 propagation engine, 1033 wrapper, exact 1066 executable/action table, FREEZE1066/1067, original null builder, seeds 1066300000–3 and historical null seals, public Eye packet and the 1013/1051/1066/1067 menu files. Old menus are duplicate-filter-only inputs and were not used to select a result. The public packet was read only for the explicitly requested opening fork tree and label check in Stage 0; no Eye-conditioned census or forced-text output was generated. Stages 1–2 use synthetic sources only; Stage 2 was not reached.

The corrected 1066 freshness audit applies numeric 1045/1050, every tt1015/tolerant alias and protected long-job exclusions before listing. It covers 1004 and 1006–1068, explicitly discovers used_ids and books fields, and records **{res['audit']['observations']} observations**. Missing safe numeric descriptors: **{res['audit']['missing_steps']}**. Protected contents are not audited; this run's own reservation necessarily follows the audit. All calibration text is fresh locally authored narrative/list template content, reserved before plants. No public book is reused in calibration and no public text is downloaded.

## Fork tree, shape and new1566

Zero-based bodies: all 0–8 share 2 letters; 3–8 share 5; 4/6/7/8 share 9; 6/7/8 share 20; 0/1/2 share 24. The exact 36 pairwise prefix lengths are in [FORKTREE1068](../results/opening20_1068_20261105/FORKTREE1068.json). The primary supplied header is 20 letters in bodies 6–8 (E4/W4/E5). Reset and the observed equal prefixes force only the first 2 letters in bodies 0–2, first 5 in bodies 3/5 and first 9 in body 4. Effective shape: **`{SHAPE}`**, 85 supplied positions but only one independent 20-letter string. No 24-letter opening is guessed in this run.

**new1566 disposition:** {fork['new1566']['argument']} No search is run for this argument.

## Frozen synthetic calibration

Eight fresh A27 plants use the 1063 margin-zero, 18-copy overlay, replacing only its source callback with fresh locally authored prose or structured-list records. Four fresh narrative draws supply prose; four fresh structured-list draws have a list header in the second triple. Continuations and copied windows come from the same genre. Fixed-width joins at 2/5/9/20/24 condition the exact fork tree and are explicitly disclosed. These are conditional synthetic texts, not uninterrupted natural documents or a fit of the entire Eye mask. All eight draws are retained, all 36 plaintext/ciphertext opening relationships pass, and independent physical emission and legal replay agree for all 1,027 characters per plant.

Every true header and 16 disjoint, same-genre wrong headers per plant run over all 729 roots in numeric x-then-k order. The reservation freezes the rule: 8/8 true roots; at least 122/128 wrong headers dead on every root (95%); no plant below 12/16; 3/3 physical faults caught. No plant or crib is retried or replaced from an outcome. Surviving propagation proves partial consistency only, not a complete legal key. Counts of bound names below are deterministic truth-root readouts, not fitted names.

|Plant|Genre|True root|Names bound|Wrong dead on all roots|Minimum dead at any one root|Wrong surviving pairs|
|---|---|---:|---:|---:|---:|---:|
{table}

Overall: **{cal['wrong_dead']}/128 ({100*cal['death_rate']:.3f}%)** wrong headers die on all roots; the per-root rejection minimum is **{cal['min_dead_at_any_root']}/128**. {genre}. Faults are missing body reset, crib offset by one and wrong reader, each checked at supplied true root/key with this new shape; **{cal['faults_caught']}/3 caught**. Every synthetic true-root forced character agrees with its planted text.

Price from every completed synthetic wrong call: **{price['mean_wrong_seconds']:.6f} s/entry mean**, **{price['max_wrong_seconds']:.6f} s maximum**, {price['native_wrong_seconds']:.6f} native seconds total. Truth mean: {price['mean_true_seconds']:.6f} s. Per-plant mean/max prices are in CALIBRATION1068. No Eye pricing or menu-size extrapolation is performed after the failed gate.

## Anatomy of surviving wrong headers

There are **{an['surviving_entries']} surviving wrong headers / {an['surviving_pairs']} root pairs**. Every pair receives the unchanged 1066 deterministic forced-text readout. Positions below are zero-based cursors: a cursor of 20 has read positions 0–19 and stops before position 20. Full per-entry/root bound-name counts, exact body cursors and unbound-glyph stop positions are authenticated in ANATOMY1068 and its generated receipt.

|Body|Crib length|Cursor range|Forced characters outside crib range|
|---|---:|---:|---:|
{cursor_table}

Complete wrong-pair decodes: {an['complete_pairs']}. No naming branch or completion proof is attempted. Weak fixed points show why the failed header-shape calibration cannot support an Eye survival comparison; they do not exclude A4 or a source genre.

## Conditional stages and independent recount

Menus (natural later-section, BLAZON/JUGGLE/CRYSTAL second headers, new list headers): **0 built / 0 real / 0 decoy entries**. All are NOT_ADMITTED_SHAPE20_WEAK. Null rebuild/census: 0; real Eye census: 0; decoy Eye census: 0; surviving Eye pairs and forced Eye characters: 0. The four historical null parents remain pinned, but their fork/hash rebuild check is not reached. FREEZE1068 is a non-admission receipt, not an executable scientific freeze. REQUEST_DRAFT_1068_RECEIPT records no excess, no request draft and no external submission. No Eye verdict or p-value is assigned to an unrun menu.

[RECOUNT1068](../results/opening20_1068_20261105/RECOUNT1068.json) independently parses every saved input/output and verifies hashes, exact root domains, distinct root IDs and arithmetic: **{rec['native_calls']} calls; {rec['roots_tested']:,} roots tested; {rec['roots_rejected']:,} rejected; {rec['surviving_pairs']} surviving pairs**, all synthetic. Every output is accounted for. Language evaluations, naming branches, key outputs, Eye calls and recomputed calls are zero. The owner's 98% plus proven-equivalence recovery gate is unchanged, with no credit from these legality controls.

## Closeout

Lane 1 folds every delivered pending IDEAS handoff, preserving byte hashes and full text. At this snapshot, step1064 delivered={folded['step1064_delivered']}, step1065 delivered={folded['step1065_delivered']}; the final fold receipt is authoritative. Historical notes/receipts, AGENTS.md, protected 1064/1065 result paths and the long-job tree remain untouched. README, new1580/new1566 ledger rows, five-sentence daily summary and the existing research-map node are updated. VALIDATION1068 records map tests, staged artifact budget and preservation checks.

The generic shell python command is absent, so the existing owner venv Python 3.12 is used explicitly. One early generation invocation hit its reservation-publication guard while the audit was running and created no plant or census; generation resumed only after the pushed reservation. No installation is needed. All writes, temporary files, caches and bulk receipts are repository-local under the ignored oc1068 prefix. Other clones are read only for explicit pinned public inputs and safe committed metadata. No private fixture, historical puzzle answer, game, Steam/login, people/contact, external research post, unrelated process, settings, power or event logs are accessed.

NEXT: {NEXT}
'''
 (ROOT/'notes/OPENING20_20261105.md').write_text(note)
 daily=f'''<!-- BEGIN_DAILY_STEP1068 -->
## Daily summary — November 5, 2026, step 1068

We checked whether a second shared twenty-letter header gives a useful test of proposed puzzle text.
All eight invented messages kept their correct starting setting, and all three deliberately broken examples were caught.
The test rejected {cal['wrong_dead']} of 128 wrong headers, below the required 95 percent threshold.
The failed calibration stopped all proposed real-puzzle and shuffled-puzzle tests before any menu was built.
No readable puzzle text appeared, and the next useful experiment should use repeated blocks without guessing an opening sentence.
<!-- END_DAILY_STEP1068 -->
'''
 section=f'''<!-- BEGIN_STEP1068 -->
## Step 1068 — Second-header shape calibration

|Date / tier / ID|Hypothesis and fixed test|Result and scope|
|---|---|---|
|2026-11-05 / Tier 1 / new1580|A second 20-letter header with reset-forced prefixes can reject wrong source guesses; eight fresh prose/list plants, 16 wrong headers each, all 729 A4 roots.|UNCLEAR / SHAPE20_WEAK: truths {cal['truths_kept']}/8; faults {cal['faults_caught']}/3; wrong {cal['wrong_dead']}/128 dead ({100*cal['death_rate']:.3f}%); {an['surviving_entries']} wrong entries / {an['surviving_pairs']} pairs survive. Mean {price['mean_wrong_seconds']:.6f}s/entry. 0 menus, Eye/null calls or readable Eye text. Mandatory stop; no family exclusion or gate credit.|
|2026-11-05 / Tier 1 / new1566|Can E4/E5 share an uninterrupted header past ciphertext fork20 because label28 agrees at26? Deterministic common-reset A4 argument, no search.|NOTHING / CLOSED_BY_A4_RESET_ARGUMENT: equal plaintext through20 would force equal ciphertext there; later common label is state-dependent. Later plaintext agreement remains possible and supplies no crib.|

[Report](OPENING20_20261105.md) · [Calibration](../results/opening20_1068_20261105/CALIBRATION1068.json) · [Anatomy](../results/opening20_1068_20261105/ANATOMY1068.json) · [Recount](../results/opening20_1068_20261105/RECOUNT1068.json).

NEXT: {NEXT}
<!-- END_STEP1068 -->
'''
 lp=ROOT/'notes/IDEAS.md';text=lp.read_text()
 for marker in ['DAILY_STEP1068','STEP1068']:text=re.sub(r'<!-- BEGIN_'+marker+r' -->.*?<!-- END_'+marker+r' -->\n?','',text,flags=re.S)
 lp.write_text(daily+'\n'+section+'\n'+text.lstrip())
 (ROOT/'README.md').write_text(f'''# Noita Eye Messages

**The second-header test stopped at synthetic calibration; no readable Eye text appeared.**

Eight fresh prose/list examples kept their true A4 starting settings and all three faults were caught. Only {cal['wrong_dead']}/128 wrong twenty-letter headers were rejected on every root ({100*cal['death_rate']:.3f}%), below the required 95%. All Eye and null work therefore stopped before menus were built.

[Report](notes/OPENING20_20261105.md) · [Calibration](results/opening20_1068_20261105/CALIBRATION1068.json) · [Wrong-header anatomy](results/opening20_1068_20261105/ANATOMY1068.json) · [Ledger](notes/IDEAS.md) · [Research map](research-map.html)

NEXT: {NEXT}
''')
 mp=ROOT/'data/research-map.json';data=read(mp);n=next(n for n in data['nodes'] if n['id']=='short-rule-free-naming-crib')
 addition=f' Step 1068 second header: shape {SHAPE}; fresh prose/list truths 8/8, faults 3/3, wrong {cal["wrong_dead"]}/128 dead ({100*cal["death_rate"]:.3f}%), SHAPE20_WEAK. Mandatory stop, no menus or Eye/null census, no readable Eye text; new1566 uninterrupted-header extension contradicts A4 reset rules.'
 n['observed']=re.sub(r' Step 1068 second header:.*$','',n['observed'])+addition
 n['next']=NEXT+' Fitted naming remains subject to the owner recovery gate.'
 for label,path in [('1068 second-header calibration','results/opening20_1068_20261105/CALIBRATION1068.json'),('1068 shape report','notes/OPENING20_20261105.md'),('1068 wrong-header anatomy','results/opening20_1068_20261105/ANATOMY1068.json'),('1068 independent recount','results/opening20_1068_20261105/RECOUNT1068.json')]:
  if not any(v['path']==path for v in n['evidence']):n['evidence'].append(dict(label=label,path=path))
 write(mp,data)
 write(R/'REPRODUCE1068.json',dict(interpreter=sys.executable,dependencies='Python3.12 standard library and unchanged prebuilt1066 census; no install',commands=['oc1068_stage0.py (includes reservation push)','oc1068_sources.py (guarded by pushed reservation)','oc1068_calibrate.py (includes calibration push)','oc1068_recount.py','oc1068_finish.py document','build_research_map.py','node tests/test_research_map.cjs','oc1068_finish.py manifest','check_artifact_budget.py'],seeds=dict(source='1068100000+case',key='1068110000+case',crib_pool='1068120000+case',corpus='1068130000+case',overlay='source+10000 inherited1063'),no_calls_overwritten=True,input_allowlist='Exact pinned script/receipt/public packet paths; own generated tree; safe top-level committed source metadata with pre-listing exclusions; pending ledger handoffs'))
 clock('stage5_document_complete')
def manifest():
 clock('stage5_manifest_before');dest=G/'manifest';dest.mkdir(exist_ok=True);files=[p for p in sorted(G.rglob('*')) if p.is_file() and dest not in p.parents];shards=[];rows=[];total=0
 for i,p in enumerate(files):
  rows.append(dict(path=str(p.relative_to(ROOT)),sha256=sha(p),bytes=p.stat().st_size));total+=p.stat().st_size
  if len(rows)==500 or i==len(files)-1:
   q=dest/f'shard{len(shards):04}.json';write(q,rows);shards.append(pin(q));rows=[]
 write(R/'GENERATED_MANIFEST1068.json',dict(status='PASS',files=len(files),bytes=total,shards=shards,scope='All task-owned generated files except authenticated manifest shards themselves',bulk_root=str(G),regeneration=pin(R/'REPRODUCE1068.json')))
 clock('stage5_manifest_complete',files=len(files),bytes=total)
if __name__=='__main__':globals()[sys.argv[1]]()
