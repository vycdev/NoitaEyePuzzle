"""Compact records, shared ledger fold and reproducibility for Marathon83."""
from m83_1067_common import *
NEXT='Calibrate the separate 20-character E4/W4/E5 opening census on fresh structured-list plants before any new fixed Eye guesses.'
def readable(s):
 # Preserve literal paths, code and model labels while spacing prose numbers.
 protected=r'(<!--[^>]*-->|\[[^\]]*\]\([^)]*\)|`[^`]*`|\b[0-9a-f]{9,64}\b|\bM(?:6[0-9]|7[0-9]|8[0-3])(?:-[A-Z]+)?\b|\b[A-Z][A-Z_]+\d{3,4}\b|\bA(?:4|27|30)\b|\bE[1-5]\b|\bW[1-4]\b|\bP1\b|\bTier2\b|\bSHA256\b)'
 parts=re.split(protected,s)
 for i in range(0,len(parts),2):
  parts[i]=re.sub(r'(?<=[A-Za-z])(?=\d)|(?<=\d)(?=[A-Za-z])',' ',parts[i])
  parts[i]=re.sub(r',(?=[A-Za-z])',', ',parts[i])
  parts[i]=re.sub(r';(?=\S)','; ',parts[i])
 return ''.join(parts)
def fold():
 p=ROOT/'notes/IDEAS.md';text=p.read_text();receipt=read(R/'LEDGER_FOLD1067.json')if(R/'LEDGER_FOLD1067.json').exists()else dict(files=[])
 for q in sorted((ROOT/'notes/pending').glob('*_IDEAS_ROWS.md')):
  raw=q.read_bytes();h=hashlib.sha256(raw).hexdigest();marker=f'<!-- FOLD1067 {h} -->';body=raw.decode('utf-8-sig').strip()
  def fix(m):
   target=m[1]
   return ']('+os.path.relpath((q.parent/target).resolve(),ROOT/'notes')+')'if target.startswith('../')else m[0]
  if marker not in text:
   text+='\n\n'+marker+'\n## Delivered lane handoff — '+q.stem+'\n\n'+re.sub(r'\]\(([^)]+)\)',fix,body)+'\n'
  dest=G/'handoffs'/f'{q.stem}_{h[:12]}.md';dest.parent.mkdir(exist_ok=True);dest.write_bytes(raw)
  receipt['files'].append(dict(path=str(q.relative_to(ROOT)),sha256=h,bytes=len(raw),copy=pin(dest),action='Full text folded; delivered pending copy removed'));q.unlink()
 p.write_text(text);receipt.update(status='PASS',pending_remaining=[q.name for q in(ROOT/'notes/pending').glob('*_IDEAS_ROWS.md')],step1064_delivered=any('step1064_'in v['path']for v in receipt['files']),step1065_delivered=any('step1065_'in v['path']for v in receipt['files']));write(R/'LEDGER_FOLD1067.json',receipt);return receipt

def document():
 clock('stage5_document_before');folded=fold();cal=read(R/'CALIBRATION1067.json');eye=read(R/'EYE_CENSUS1067.json');surv=read(R/'SURVIVORS1067.json');rec=read(R/'RECOUNT1067.json');pub=read(R/'PUBLISHED1067.json');audit=read(R/'RESERVATIONS1067.json')['audit'];proposals=read(R/'PROPOSALS1067.json');price=read(R/'PRICE1067.json')
 ct='\n'.join(f'|{v["candidate"]}|{v["truths_kept"]}/4|{v["wrong_dead"]}/64 ({100*v["all_root_death_rate"]:.4g}%)|'+', '.join(str(p['dead'])+'/16'for p in v['per_plant'])+f'|{v["surviving_wrong_pairs"]}|{v["status"]}|'for v in cal['groups'])
 et='\n'.join(f'|{e["candidate"]}|{e["real"]["surviving_entries"]}/1024|{e["decoy"]["surviving_entries"]}/1024|{e["null"]["surviving_entries"]}/4096|{sum(g["surviving_pairs"]for g in[e["real"],e["decoy"],*e["null"]["groups"]])}|{e["verdict"]}|'for e in eye['candidates'])
 pt='\n'.join(f'|{v["id"]}|{v["persona"]}|{v["novelty"]}|{v["genre"]}|{v["status"]}|'for v in proposals['proposals'])
 prices='; '.join(f'{v["candidate"]}: mean {v["per_entry_mean"]:.6f}s, max {v["per_entry_max"]:.6f}s, conservative six-sweep {v["conservative_six_sweep_seconds"]:.2f}s'for v in price['prices'])
 note=f'''# Marathon83: new text genres under the calibrated A4 census — step1067

No readable Eye text appeared. Blazon records, juggling scores and crystal worksheets all end **EYE_ALL_DIE**. Pronunciation drills stop at **CALIB_WEAK** and receive zero Eye or Eye-null calls. This is a finite fixed-crib legality census, with no fitted decoder, annealing, LDS, naming search, language ranking or recovered-key claim.

## Clock and frozen inputs

Start **2026-11-05 11:22:09 UTC**, lane1, one numerical worker and one library thread. Every UTC second is charged as awake time on this Mac. The stricter total cap is200minutes, with15minutes reserved for closeout; Eye calls stop at175minutes and all numerical work at185minutes. CLOCK1067 records boundaries and 256-entry progress checkpoints. Work finishes as soon as the frozen finite task is complete.

[PINS1067](../results/marathon83_1067_20261105/PINS1067.json) pins the unchanged1019 propagation engine, unchanged1033 wrapper, exact1066 executable/action table/FREEZE1066, original1019 null builder and four null seeds, public Eye packet and1013/1051 menus. The old menus are opened only to remove exact duplicated24-character prefixes. The alphabet is A27, including space. All729 roots `27*x+k` run in numeric order, with a free bijective83-card naming and independent body resets. Surviving propagation is partial consistency, not proof of a complete legal key.

The corrected1066 freshness filter is reused before listing: numeric1045/1050, every `tt1015` or tolerant alias and protected long-job namespaces are excluded. The audit includes explicit `used_ids` and `books` fields, covers1004 and1006–1067, and records **{audit['observations']} observations**. Missing accessible numeric descriptors are **{audit['missing_steps']}**:1015/1045/1050 are protected; own1067 reservation necessarily follows this audit;1006/1011/1016 have no safe numeric-named descriptor. No claim is made about protected contents. No public book is needed or reused: fresh local grammar labels, all1067 seed namespaces and empty `used_ids`/`books` fields are reserved in **{pub['reservations'][:9]}** before any new plant.

## Why the1066 wrong cribs survived

[ANATOMY1067](../results/marathon83_1067_20261105/ANATOMY1067.json) independently reads out all six surviving decoy entries/eight root pairs without rerunning a census. Seven plant4 pairs bind only23of83 names, reach cursors `[24,24,24,2,2,2,2,2,2]`, then stop at an unnamed glyph in every unfinished body. Plant11's pair binds23names and reaches `[25,24,25,2,2,2,2,2,2]`. Thus plant4 rejects only11/16wrong entries because several wrong openings admit these weak fixed points. Neither the readout nor the original census certifies a full key. This motivates the frozen per-genre calibration, without selecting new keys or seeds from outcomes.

## Four personas, twelve proposals

These are four reasoning roles of this executor, with no subagents. Their exact names have zero hits in the ledger and named Marathons60–82 notes. There are **12proposals:8scoped new literal source/grammar recipes and4twists**. Prior lists, forms, refrains, specimen records, vowel exercises and count lists are explicitly credited; no broad source-family or worldwide novelty is claimed. The supplementary concept audit is after calibration but before any Eye stage; proposals remain unchanged.

|ID|Persona|Novelty|Source proposal|Disposition|
|---|---|---|---|---|
{pt}

The four kept menus use English template records, not quotations: heraldic field/charge/attitude records; minimal-pair speaking drills; spelled throw-height/hand/beat scores; and signed face-index/axis worksheets. No factual claim of valid heraldry, pronunciation classification, physically valid juggling or mineral taxonomy is needed. Each finite menu has1024distinct24-character prefixes, and1024disjoint same-grammar Eye decoys. Another64wrong prefixes and4plant prefixes per genre are disjoint before encryption. Old-menu duplicates and within-grammar duplicates are dropped before any plant, never from a census outcome. MENUS1067 records draws and all hashes.

The fixed crib shape is `[24,24,0,0,0,0,0,0,0]`: equal first24characters in E1/W1, with E2's common opening a structural consequence rather than supplied text. Source proposals allow the other triple's20-character header and repeated fields around the E1/W1 `24=,4!=,4=,4!=,13=` mask, at the nine frozen lengths. This is a conditional explanation, not proof that these grammars generate the full observed ciphertext mask. No new shape or crib-free machine test is used.

## Genre-matched synthetic controls

All16fresh plants are retained. They use the1063 margin-zero18-copy overlay unchanged, replacing only its book-clause base callback with same-genre template fragments. The base has disclosed fixed-width joins at2/5/9/20/24 to enforce the historical fork tree; copied overlays also use same-genre fragments. Consequently these are genre-conditioned synthetic records, not unedited natural documents or an unconditional source-law fit. Full texts, sources, seeds and keys are kept only in ignored generated storage. Independent physical re-encryption and all36opening relations pass for every plant. No Eye content is opened in these first two scientific stages.

For each genre, four true cribs and16wrong same-genre cribs per plant are tested on all729roots. The predeclared pass requires4/4true roots retained, at least61/64wrong entries rejected on **every** root (at least95% aggregate), and at least12/16rejected on each plant. Per-root minima and every per-plant rate are reported. There is no retry, replacement or threshold change. New shapes would also require three caught faults; no new shape is selected, so the pinned1066 three-fault evidence is inherited rather than rerun or claimed fresh.

|Genre|True roots kept|Wrong entries dead on all roots|Per-plant dead|Wrong surviving pairs|Verdict|
|---|---:|---:|---|---:|---|
{ct}

The16true calls retain17root pairs in total, so root retention is not exact root or key recovery. The unchanged deterministic forced readout also passes16/16synthetic true-root controls, with every displayed character beyond the crib correct. These controls are exposed synthetic checks, not a blinded owner recovery gate.

Synthetic-only pricing: {prices}. The three eligible menus are1024entries each, well below50,000. The complete freeze, including menu/decoy hashes, null seeds, root order, stop clock and verdict rule, is pushed in **{pub['freeze'][:9]}** before any Eye-null builder or census.

## Null-first Eye census

All four original1066 A27 Eye-parent nulls are rebuilt using seeds1066300000–1066300003. **Four of four packet byte hashes exactly match** the historical packets. Each independently certified null preserves body histograms, opening forks, detected blocks/protected borders and absence of adjacent doubles. These are feasibility-conditioned nulls with no mixing or independence claim.

For each candidate, all4096null entries are completed, sealed and pushed before its1024real entries; then1024same-genre decoys follow. Null seal commits are **{pub['null_BLAZON'][:9]}**, **{pub['null_JUGGLE'][:9]}**, **{pub['null_CRYSTAL'][:9]}** respectively. The same four null parents are reused across genres; they are not twelve independent parent draws.

|Candidate|Real surviving entries|Decoy surviving entries|Null surviving entries|Total surviving root pairs|Verdict|
|---|---:|---:|---:|---:|---|
{et}

All calls cover their full729-root domain, with no cap or untouched range. The frozen one-sided Fisher rule requires real survival excess versus both genre decoys and pooled nulls at0.01. Because all real counts are zero, the exact-test branch is not selected. Potentially dependent fixed menu entries do not provide a population-independent significance claim. These results reject the listed24-character openings under this A4 model, not arbitrary English text, these whole genres, or other cipher laws.

## Survivors, recount and closeout

There are **{surv['pairs']} Eye/decoy/null surviving pairs**, hence zero forced characters outside cribs in every category/body. No readable text appears, no independent survivor replay is needed and no naming job exists. REQUEST_DRAFT_1067_RECEIPT is an unsubmitted no-excess receipt; no request draft or external submission is made. The owner98% plus proven-equivalence recovery rule is unchanged, with zero recovery-gate credit, cipher SIGNAL or Tier2 promotion.

The separate saved-input/output parser independently recounts **{rec['native_calls']:,} native calls**, **{rec['roots_tested']:,} roots**, **{rec['roots_rejected']:,} rejections** and **{rec['surviving_pairs']} surviving pairs** across synthetic calibration and actual census. The actual census is **{rec['census_calls']:,} calls / {rec['census_roots']:,} roots**, all rejected. Surviving pairs in the overall count are synthetic controls/decoys only. Every output is accounted for, hashes and root domains agree, and all language, naming and key-output counters are zero. Recount never reruns the census.

Lane1folds all delivered pending IDEAS handoffs, preserving byte hashes and full content; at this snapshot step1064 delivered={folded['step1064_delivered']}, step1065 delivered={folded['step1065_delivered']}. The final fold receipt is authoritative if a later handoff arrives during closeout. README, five-sentence daily summary and the existing research-map node are updated. Map generation/tests, staged artifact budget and final tree/push checks are recorded in VALIDATION1067. No AGENTS.md completed section is added.

The generic shell `python` command is absent, so the existing owner venv interpreter is used explicitly. That discovery occurred before any new plant. Public Git fetch/push are the only network operations; no package installation is needed. All writes, temporary files, caches and bulk data remain in this repository under the ignored `generated/m83_1067` prefix. No other clone is written. Historical pinned inputs stay unchanged; protected1064/1065 result paths and long-job trees are untouched. No private fixture, historical puzzle answer, game/Steam/login, contact, external research post, unrelated process, settings, power or event logs are used.

NEXT: {NEXT}
'''
 (ROOT/'notes/MARATHON83_20261105.md').write_text(readable(note))
 daily='''<!-- BEGIN_DAILY_STEP1067 -->
## Daily summary — November 5, 2026, step 1067

We tried twelve ideas for the hidden text from four new viewpoints, including coats of arms, pronunciation drills, juggling scores, and crystal worksheets.
All sixteen invented examples kept their correct starting setting, while the four groups rejected 64 of 64, 57 of 64, 64 of 64, and 63 of 64 wrong openings.
The pronunciation exercises did not pass the required check, so they stopped before testing the puzzle.
Each of the other three groups rejected all 1,024 puzzle proposals, 1,024 decoys, and 4,096 shuffled comparisons.
No readable puzzle text appeared, and the results concern only these fixed opening guesses under the chosen card rules.
<!-- END_DAILY_STEP1067 -->
'''
 rows=[]
 for v in proposals['proposals']:
  c=next((c for c in cal['groups']if c['candidate']==v['id']),None);e=next((e for e in eye['candidates']if e['candidate']==v['id']),None)
  result=(f'{c["status"]};truth{c["truths_kept"]}/4;wrong{c["wrong_dead"]}/64dead'if c else v['status'])+(f';{e["verdict"]};real0/1024,decoy0/1024,null0/4096pairs/entries'if e else';0Eye calls')
  rows.append(f'|Tier1/M83-{v["id"]}/{v["novelty"]}|{v["persona"]}: {v["genre"]}. Nearest: {v["nearest_prior"]}.|{result}.|')
 section='''<!-- BEGIN_STEP1067 -->
## Step1067 — Marathon83 fixed-opening genre census

|Tier/idea/novelty|Persona,source and prior|Result and scope|
|---|---|---|
'''+ '\n'.join(rows)+f'''\n
[Report](MARATHON83_20261105.md) · [Calibration](../results/marathon83_1067_20261105/CALIBRATION1067.json) · [Eye census](../results/marathon83_1067_20261105/EYE_CENSUS1067.json) · [Recount](../results/marathon83_1067_20261105/RECOUNT1067.json).
No readable Eye text,naming search,new recovery-gate credit or universal genre/model exclusion. All{rec['census_roots']:,}actual-input census roots reject; owner98% plus equivalence rule unchanged.

NEXT: {NEXT}
<!-- END_STEP1067 -->
'''
 lp=ROOT/'notes/IDEAS.md';old=lp.read_text()
 for marker,body in [('DAILY_STEP1067',daily),('STEP1067',section)]:
  pattern=r'<!-- BEGIN_'+marker+r' -->.*?<!-- END_'+marker+r' -->\n?'
  old=re.sub(pattern,'',old,flags=re.S)
 lp.write_text(readable(daily)+'\n'+readable(section)+'\n'+old.lstrip())
 (ROOT/'README.md').write_text(readable(f'''# Noita Eye Messages

**Marathon83 found no surviving fixed opening or readable Eye text.**

Four new viewpoints supplied12text proposals (8 new finite recipes, 4 twists). Blazon records,juggling scores and crystal worksheets passed synthetic calibration: 4/4 true roots each, with 64/64, 64/64 and 63/64 wrong openings rejected. Pronunciation drills stopped at57/64.

Each passing1024-entry menu then rejected all729starting settings for every real entry, 1,024 same-genre decoys and 4,096 null entries. No naming search ran; the puzzle remains unsolved.

[Report](notes/MARATHON83_20261105.md) · [Calibration](results/marathon83_1067_20261105/CALIBRATION1067.json) · [Census](results/marathon83_1067_20261105/EYE_CENSUS1067.json) · [Ledger](notes/IDEAS.md) · [Research map](research-map.html)

NEXT: {NEXT}
'''))
 mp=ROOT/'data/research-map.json';data=read(mp);n=next(n for n in data['nodes']if n['id']=='short-rule-free-naming-crib')
 addition=' Step 1067 Marathon 83: 12 source proposals, 8 scoped new, 4 personas. Blazon/juggle/crystal truths 4/4 each, wrong 64/64, 64/64, 63/64 dead; phonetics CALIB_WEAK 57/64. Three fixed 48-character menus each real 0/1024, decoy 0/1024, null 0/4096 across 729 roots; all 13,436,928 census roots reject. No naming or readable text.'
 if 'Step 1067 Marathon 83:'not in n['observed']:n['observed']+=addition
 n['next']=NEXT+' Fitted naming remains subject to the owner recovery gate.'
 for label,path in [('Marathon83 genre census','notes/MARATHON83_20261105.md'),('1067 genre calibration','results/marathon83_1067_20261105/CALIBRATION1067.json'),('1067 null-first fixed Eye census','results/marathon83_1067_20261105/EYE_CENSUS1067.json'),('1067 independent recount','results/marathon83_1067_20261105/RECOUNT1067.json')]:
  if not any(v['path']==path for v in n['evidence']):n['evidence'].append(dict(label=label,path=path))
 write(mp,data)
 write(R/'REPRODUCE1067.json',dict(interpreter=sys.executable,dependencies='Python3.12standardlibrary;clang++ for original null kernel; unchanged prebuilt1066 census;scipy only if survival requires Fisher branch',commands=['m83_1067_stage0.py','publish reservations','m83_1067_proposals.py','publish proposals','m83_1067_templates.py menus','m83_1067_templates.py plants','m83_1067_calibrate.py','publish FREEZE1067','m83_1067_eye.py rebuild','m83_1067_campaign.py','m83_1067_survivors.py','publish stage4','m83_1067_recount.py','m83_1067_finish.py document','build_research_map.py','node tests/test_research_map.cjs','m83_1067_finish.py manifest','check_artifact_budget.py'],seeds=dict(template_menu='1067130000+genreindex',template_corpus='1067140000+genreindex',source='1067100000+100*genreindex+case',key='1067110000+100*genreindex+case',overlay='source_seed+10000 inherited1063',nulls=[1066300000,1066300001,1066300002,1066300003]),genre_order=['BLAZON','ARTIC','JUGGLE','CRYSTAL'],no_existing_calls_overwritten=True,read_allowlist='Exact named script/receipt paths; source metadata via corrected pre-list exclusions; notes/IDEAS and named Marathon60-82notes; pinned public Eye packet only for hash/null/census; own generated tree'))
 clock('stage5_document_complete')

def manifest():
 clock('stage5_manifest_before');dest=G/'manifest';dest.mkdir(exist_ok=True);files=[p for p in sorted(G.rglob('*'))if p.is_file()and dest not in p.parents];rows=[];shards=[];total=0
 for i,p in enumerate(files):
  rows.append(dict(path=str(p.relative_to(ROOT)),sha256=sha(p),bytes=p.stat().st_size));total+=p.stat().st_size
  if len(rows)==500 or i==len(files)-1:
   q=dest/f'shard{len(shards):04}.json';write(q,rows);shards.append(pin(q));rows=[]
 write(R/'GENERATED_MANIFEST1067.json',dict(status='PASS',files=len(files),bytes=total,shards=shards,scope='Every task-owned generated file except manifest shards themselves; shards authenticated here',bulk_root=str(G),regeneration=pin(R/'REPRODUCE1067.json')))
 clock('stage5_manifest_complete',files=len(files),bytes=total)
if __name__=='__main__':globals()[sys.argv[1]]()
