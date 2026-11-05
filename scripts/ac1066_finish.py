"""Compact receipts, lane 1 handoff fold and research-map documentation."""
from ac1066_common import *
NEXT='Build a crib-free A4 root test from repeated-block constraints and validate it on fresh synthetic plants and matched nulls.'
def fold():
 p=ROOT/'notes/IDEAS.md';text=p.read_text();rows=[]
 old=read(R/'LEDGER_FOLD1066.json')if(R/'LEDGER_FOLD1066.json').exists()else dict(files=[])
 def relinks(s):
  def fix(m):
   link=m.group(1)
   if not link.startswith('../'):return m.group(0)
   return ']('+os.path.relpath((ROOT/'notes/pending'/link).resolve(),ROOT/'notes')+')'
  return re.sub(r'\]\(([^)]+)\)',fix,s)
 for q in sorted((ROOT/'notes/pending').glob('*_IDEAS_ROWS.md')):
  raw=q.read_bytes();h=hashlib.sha256(raw).hexdigest();marker=f'<!-- FOLD1066 {h} -->'
  if marker not in text:text+='\n\n'+marker+'\n## Delivered final handoff — '+q.stem+'\n\n'+relinks(raw.decode('utf-8-sig')).strip()+'\n'
  rows.append(dict(path=str(q.relative_to(ROOT)),sha256=h,bytes=len(raw),action='Full delivered handoff folded intoIDEAS; historicalsnapshot retained; pendingcopy removed.'));q.unlink()
 p.write_text(text);old['files']+=rows;old.update(status='PASS',delivered_pending_remaining=sorted(str(q.relative_to(ROOT))for q in(ROOT/'notes/pending').glob('*_IDEAS_ROWS.md')),scope='Every delivered handoff at closeout;1064/1065onlyifdelivered. No other lane output tree is written.');write(R/'LEDGER_FOLD1066.json',old);return rows

def document():
 clock('stage4_documentation_before');c=read(R/'CALIBRATION1066.json');p=read(R/'PRICE1066.json');eye=read(R/'EYE_CENSUS1066.json');fi=read(R/'EYE_CENSUS_A30_1066.json')if(R/'EYE_CENSUS_A30_1066.json').exists()else None;s=read(R/'SURVIVORS1066.json');recount=read(R/'RECOUNT1066.json');pub=read(R/'PUBLISHED1066.json');folded=fold();audit=read(R/'RESERVATIONS1066.json')['audit']
 calrows='\n'.join(f'|{i}|{z["name"]}|{z["true_root"]}|{len(z["survivor_ids"])}|{c["per_plant"][i]["dead"]}/16|'for i,z in enumerate(c['truths']))
 groups=[eye['real'],eye['decoy'],*eye['null']['groups']]+([fi['real'],*fi['null']['groups']]if fi else[])
 gtable='\n'.join(f'|A{z["A"]}|{z["kind"]}|{z["entries"]}|{z["roots_tested"]:,}|{z["roots_rejected"]:,}|{z["surviving_entries"]}|{z["surviving_pairs"]}|{z["native_seconds"]:.6f}|{z["wall_seconds"]:.3f}|'for z in groups)
 stage2calls=sum(z['entries']for z in groups);stage2roots=sum(z['roots_tested']for z in groups)
 text=f'''# A4 48-letter legality census — step 1066

**{eye['verdict']}: no readable Eye text and no surviving A27 entry or root.** The conditional Finnish stage {'ran and ended '+fi['verdict'] if fi else 'did not run'}. All tests use fixed proposed openings and deterministic forced propagation; no fitted decoder, annealing, LDS, language ranking or naming search is run on the Eye Messages.

## Clock, pins and freshness

Start **2026-11-05 10:51:30 UTC**, lane 1, one numerical worker and one library thread. Every elapsed UTC second is charged as awake/machine time. The stricter total ceiling is 190 minutes, with 15 reserved for closeout; numerical work stops at 175 minutes and the Eye census at 150 minutes. CLOCK1066 records each stage boundary. Stage 0 completed at 5.904 minutes, reservations were pushed at 6.617 minutes, the calibration and freeze finished by 11.892 minutes, and A27 finished at 14.333 minutes. Work finishes early rather than using the available cap for another task.

[PINS1066](../results/a4_census48_1066_20261105/PINS1066.json) authenticates the original 1019 engine/binary, unchanged 1033 propagation-only wrapper, A27/A30 action tables, the 1051 pinned 512-entry A27 subset, the 1063 plants and ladder streams, the public Eye packet and the 1019 null builder. The wrapper includes the original 1019 `propagate` function and never enters a naming branch. It receives no language table. A root surviving propagation means only that these constraints have not contradicted it; it does not certify a complete legal key. The 1039 common-initial-offset equivalence justifies the 729-root A27 domain.

The corrected 1035/1063 source audit covers 1004 and 1006–1066, using top-level committed metadata from accessible clone heads, including explicit `used_ids` and `books` discovery. It parsed **{audit['observations']} observations**, excluded **2,211 IDs**, and reserved 46 new candidates before any new plant in commit `{pub['reservations_commit'][:9]}`. Numeric 1045/1050, every tt1015/tolerant alias and protected long-job namespaces are excluded by Git pathspec before listing. No protected alias was parsed. The safe numeric-named descriptor inventory has no 1006/1011/1016 files; 1015/1045/1050 are protected, and 1066's own reservation necessarily follows the audit. Missing metadata is disclosed, with no claim to audit protected contents.

The English browse catalogue returned zero IDs; three public English search pages supplied fresh candidates. The original completed audit is retained without a rerun. The first 4 plant and 16 decoy books passing language, length and raw/normalized/collapsed-hash checks were selected before plants. All 20 sources are ID/hash-disjoint from the audited descriptors; the 16 decoy books are also disjoint from the plant books. Four fresh margin-zero plants use exactly the 1063 builder, with new 1066 seeds. No plant is discarded or replaced from a census outcome. These are conditioned natural-book excerpts with the disclosed 18 copied-passage overlays and opening forks, not an unconditional natural-text model.

## Synthetic calibration and price

Soundness: **12/12 true roots retained**, comprising eight exposed 1057/1063 plants and four fresh plants. Each true crib has exactly one survivor after all 729 roots. **3/3 deliberately incorrect physical packets are caught** at supplied true key: missing reset, off-by-one crib position, and wrong reader. These faults validate rejection behavior without a naming guess.

Power: **186/192 wrong entries die on every root, 96.875%**, passing the predeclared aggregate 95% threshold. Each plant receives 16 wrong cribs, one from each disjoint fresh decoy book. Six decoys retain eight root pairs: five entries on exposed plant 4 and one on fresh plant 11. The worst per-plant rate is 11/16, so the aggregate pass does not establish uniformly high power on every plant.

|Plant|Cohort/name|True root ID|Surviving roots|Decoy entries dead|
|---|---|---:|---:|---:|
{calrows}

The crib shape is `[24,24,0,0,0,0,0,0,0]`. The two 24-letter strings are equal under the opening fork; 48 supplied positions therefore do not mean 48 independent letters. The untouched root IDs are `27*x+k` in numeric order. Exact input/output pins and the full decoy survival list are in [CALIBRATION1066](../results/a4_census48_1066_20261105/CALIBRATION1066.json).

Only after that synthetic pass does a separate 1019 builder process read the Eye parent to construct two synthetic pricing nulls. It computes preservation masks and certificates and makes no parent census, fit or language call. The census process then receives only those nulls and 16 decoy cribs each. Null pricing averages **{p['null_mean_wall_seconds']:.6f}s/entry**, maximum **{p['null_max_wall_seconds']:.6f}s**; calibration decoy pricing averages **{p['decoy_mean_wall_seconds']:.6f}s/entry**. A conservative 1.5 times observed maximum plus 120 seconds projects the complete four-null/real/decoy sweep at **{p['projected_four_nulls_plus_real_and_decoy_seconds']:.3f}s**. All four nulls therefore fit.

[FREEZE1066](../results/a4_census48_1066_20261105/FREEZE1066.json) was pushed in `{pub['freeze_commit'][:9]}` before Stage 2. It fixes engine/binary/table hashes, exact 512-entry subset, 512 decoy source positions, fresh null seeds 1066300000–1066300003, numeric root order, no-naming rule and the 150-minute stop. The order is all four complete null menus, pushed seal, all real entries, then all decoy entries. No completed call is repeated as fresh evidence.

## Nulls first, then fixed Eye openings

All four A27 null menus were sealed and pushed in `{pub['null_seals_A27_commit'][:9]}` before the real parent census. The 1019 null law preserves per-body histograms, opening forks, detected block relations, protected borders, and no adjacent doubles; every null has an independent certificate. These are feasibility-conditioned nulls, with no mixing claim.

|Alphabet|Menu|Entries|Roots tested|Roots rejected|Surviving entries|Surviving pairs|Native seconds|Wrapper wall seconds|
|---|---|---:|---:|---:|---:|---:|---:|---:|
{gtable}

A27: **real 0/512, decoy 0/512, null 0/2,048 surviving entries**, all 0 root pairs. Verdict **EYE_ALL_DIE**. The exact-test branch is not selected because the real survival count is zero. No statistical excess, recovered key, readable passage, cipher SIGNAL or Tier 2 promotion is claimed. The result rejects these 512 fixed proposed openings under the pinned A4 model; its quantifiers do not cover arbitrary opening texts or other cipher laws.

## Conditional A30 stage

{'Stage 2b ran with more than 25 minutes remaining before the 150-minute cutoff. Two fresh Finnish A30 plants keep their true roots in the 900-root census; each has only its true root surviving. The unchanged 1040 natural-fork builder supplies the Finnish texts, and source/key seeds are 1066400000/1066410000 plus case index. A separate A30 freeze pins the 512 same-shape entries from the original 1013 menu. Two new Eye-parent null menus, seeds 1066420000/1066420001, complete and are pushed before the real A30 menu. All 512 real and 1,024 null entries reject all 900 roots. Verdict A30_ALL_DIE. This conditional stage has no A30 decoy comparison or naming-gate credit.' if fi else 'Not run; the specific clock or engine prerequisite is recorded in the stage receipt.'}

## Forced text and independent recount

**{s['surviving_pairs']} surviving Eye/decoy/null pairs**, so no forced-text readout or long naming job exists. [SURVIVORS1066](../results/a4_census48_1066_20261105/SURVIVORS1066.json) records zero forced characters for each real/decoy/null category and all nine bodies. The standalone deterministic readout is checked on all 12 synthetic true roots: every bound character outside the crib agrees with its supplied synthetic text. It never projects an unknown suffix. No readable Eye text appeared. [REQUEST_DRAFT_1066](../results/a4_census48_1066_20261105/REQUEST_DRAFT_1066.json) is an unsubmitted no-survivor receipt; no naming job is requested. Any later survivor-only naming would first need a passed P1 naming gate at this crib shape, which 1063 did not obtain.

The independent parser recounts **{recount['native_calls']:,} native calls**, **{recount['roots_tested']:,} roots tested**, **{recount['roots_rejected']:,} rejected**, and **{recount['surviving_pairs']} surviving pairs** across calibration, faults, price and census. The surviving pairs here are synthetic calibration controls/decoys, not Eye outputs. The actual A27/A30 census comprises **{stage2calls:,} calls / {stage2roots:,} root rejections**, with zero surviving pairs. All output files are accounted for, hashes match, root IDs are distinct and in-domain, and every census call covers its full 729/900 domain. All language-evaluation, naming-branch and key-output counters are zero. Recounting reads saved packets/outputs and never reruns a census.

## Closeout and preservation

The prepared Eye/readout Python driver initially had unspaced numeric ternary branches. Python rejected the first invocation at parse time, before any import or census call; the syntax was fixed before running the menus. Engine, frozen scientific settings and completed outputs were unchanged. ADMIN1066 preserves this correction and the catalogue fallback.

Lane 1 folds every delivered `notes/pending/*_IDEAS_ROWS.md` at closeout, preserving handoff byte hashes and full text. The fold receipt records whether 1064/1065 were delivered; their result trees and the protected long-job tree are untouched. README, IDEAS and the existing research-map node are updated. AGENTS.md does not grow. Map generation, map tests and the staged artifact budget are required before the final push.

All temporary, cache, downloaded source and bulk output files are repository-local under the ignored `generated/ac1066/` prefix. STORAGE1066 records relative aliases preserving every frozen access path and byte hash after the task-local storage layout was normalized. GENERATED_MANIFEST1066 and its compact shards authenticate every generated file; REPRODUCE1066 records dependencies, seeds and stage commands. Historical pinned files remain unchanged. No private Finnish fixture, historical Eye answer, game/Steam/login, contact, external research post, other process, system/power setting or event log is used. No package installation occurs. The owner's 98% plus proven-equivalence recovery gate remains unchanged, with no gate credit from this legality census.

NEXT: {NEXT}
'''
 (ROOT/'notes/A4_CENSUS48_20261105.md').write_text(text)
 daily=f'''<!-- BEGIN_DAILY_STEP1066 -->
## Daily summary — November 5, 2026, step 1066

We checked proposed puzzle openings by applying fixed card rules without guessing the remaining text.
The checks kept all twelve correct invented examples and rejected all three deliberately broken examples.
They rejected 186 of 192 wrong invented openings, although one invented message let several wrong openings through.
All 512 English-alphabet puzzle proposals failed, as did 512 decoys and 2,048 shuffled comparisons; the optional Finnish-alphabet check also rejected all 512 proposals and 1,024 comparisons.
No readable puzzle text appeared, and the next useful task is to test a method that uses repeated blocks without assuming an opening sentence.
<!-- END_DAILY_STEP1066 -->

<!-- BEGIN_STEP1066 -->
## Step 1066 — Fixed 48-letter A4 legality census

|Date / tier / ID|Frozen test|Result and limits|
|---|---|---|
|2026-11-05 / Tier 1 / 1066-CALIBRATION|Unchanged 1019 propagation over all 729 roots; eight exposed and four fresh margin-zero plants; 16 disjoint-book decoys per plant; three physical faults.|PASS: truths 12/12, sole root each; faults 3/3; decoys 186/192 dead (96.875%), with six entries/eight root pairs surviving. Worst plant: 11/16 dead. Aggregate 95% rule; no naming or recovery-gate credit.|
|2026-11-05 / Tier 1 / 1066-A27-CENSUS|Pushed freeze; four fresh null menus sealed and pushed first; 512 real and 512 frozen decoy entries, each over all 729 roots.|NOTHING / EYE_ALL_DIE: real 0/512, decoy 0/512, null 0/2048 surviving entries or root pairs; 2,239,488 root rejections. Zero naming, language or key outputs; no readable Eye text. Finite fixed-crib menu under A4.|
|2026-11-05 / Tier 1 / 1066-A30-CENSUS|Pinned A30 engine; two fresh Finnish truth controls; two fresh null menus sealed and pushed before 512 real entries; all 900 roots.|NOTHING / A30_ALL_DIE: truths 2/2, sole root each; real 0/512 and null 0/1024 surviving entries or root pairs; 1,382,400 root rejections. No A30 decoy comparison or naming-gate credit.|
|2026-11-05 / Tier 1 / 1066-READOUT-RECOUNT|Forced text only for every target survivor; independent packet/output recount; lane 1 fold.|No target survivors, forced text or naming request. Twelve synthetic readout controls pass. {recount['native_calls']:,} calls and {recount['roots_tested']:,} roots independently counted; every saved output accounted for.|

[Report](A4_CENSUS48_20261105.md) · [Calibration](../results/a4_census48_1066_20261105/CALIBRATION1066.json) · [A27 census](../results/a4_census48_1066_20261105/EYE_CENSUS1066.json) · [A30 census](../results/a4_census48_1066_20261105/EYE_CENSUS_A30_1066.json) · [Independent recount](../results/a4_census48_1066_20261105/RECOUNT1066.json).

NEXT: {NEXT}
<!-- END_STEP1066 -->

'''
 ledger=ROOT/'notes/IDEAS.md';old=ledger.read_text();old=re.sub(r'<!-- BEGIN_DAILY_STEP1066 -->.*?<!-- END_STEP1066 -->\s*','',old,flags=re.S);ledger.write_text(daily+old)
 (ROOT/'README.md').write_text(f'''# Noita Eye Messages

**The fixed 48-letter A4 opening census found no legal surviving opening.**

Synthetic calibration kept 12/12 correct starting settings, caught 3/3 faults and rejected 186/192 wrong openings (96.875%). Rejection power varied across invented messages.

For the real puzzle, all 512 A27 proposals fail every one of 729 starting settings; 512 decoys and 2,048 null entries also fail. The optional A30 check keeps 2/2 Finnish controls and rejects all 512 real plus 1,024 null entries across 900 settings each.

No readable Eye text appeared. This was deterministic legality checking with fixed cribs; no naming search was run, and the puzzle remains unsolved.

[Report](notes/A4_CENSUS48_20261105.md) · [Calibration](results/a4_census48_1066_20261105/CALIBRATION1066.json) · [Census](results/a4_census48_1066_20261105/EYE_CENSUS1066.json) · [Ledger](notes/IDEAS.md) · [Research map](research-map.html)

NEXT: {NEXT}
''')
 mp=ROOT/'data/research-map.json';data=read(mp);node=next(n for n in data['nodes']if n['id']=='short-rule-free-naming-crib')
 # Replace only this step's current summary; preserve historical nodes and evidence.
 node['observed']=re.sub(r' Step(?:1066 fixed48letter| 1066 fixed 48-letter) census:.*$', '', node['observed'])
 node['observed']+=' Step 1066 fixed 48-letter census: unchanged 1019 propagation keeps 12/12 true roots, each sole, and catches three faults. Of 192 decoys, 186 reject every root (96.875%; worst plant 11/16). A27 has zero survivors among 512 real, 512 decoy and 2,048 null entries across all 729 roots. Conditional A30 keeps both fresh Finnish true roots and has zero survivors among 512 real and 1,024 null entries across all 900 roots. All 3,621,888 target census roots reject; no naming, language, key output or forced Eye text.'
 node['limits']=re.sub(r' Step1066 concerns finite fixedopening menus.*$', '', node['limits'])
 node['limits']=re.sub(r' Step 1066 concerns finite fixed-opening menus.*$', '', node['limits'])
 node['limits']+=' Step 1066 concerns finite fixed-opening menus under A4. Aggregate decoy power varies by plant; A30 has no decoy comparison. No recovery-gate credit, readable Eye text or cipher SIGNAL.'
 node['next']=NEXT
 for label,path in [('Step1066fixed48letterA4census','notes/A4_CENSUS48_20261105.md'),('Step1066independentrecount','results/a4_census48_1066_20261105/RECOUNT1066.json')]:
  if not any(z['path']==path for z in node['evidence']):node['evidence'].append(dict(label=label,path=path))
 write(mp,data);clock('stage4_documentation_complete',handoffs=len(folded))

def manifest():
 files=[]
 for p in sorted(G.rglob('*')):
  if p.is_file() and not p.is_symlink():files.append(dict(path=str(p.relative_to(R)),sha256=sha(p),bytes=p.stat().st_size))
 shards=[]
 for i in range(0,len(files),1800):
  dest=R/f'GENERATED_MANIFEST1066_PART{i//1800:02}.json';dest.write_text(canon(dict(files=files[i:i+1800]))+'\n');shards.append(pin(dest));assert dest.stat().st_size<1024**2
 write(R/'GENERATED_MANIFEST1066.json',dict(status='COMPLETE',generated_files=len(files),generated_bytes=sum(v['bytes']for v in files),root=str(R),shards=shards,canonical_manifest_sha256=digest(files),scope='Every task generated file, including source downloads, census packets/outputs, binaries, tables andjournals. Metadata shards contain SHA256andbytes; bulk remains ignored.'))
 write(R/'REPRODUCE1066.json',dict(python=sys.version,python_executable=sys.executable,toolchain=subprocess.check_output(['clang++','--version'],text=True).splitlines()[0],workers=1,library_threads=1,start_utc=START.isoformat(),dependencies='Python standard library, clang++ C++17, Git, Node; no package install or language model table.',seeds=dict(source=1066100000,key=1066110000,decoy=1066120000,price_null=[1066200000,1066200001],a27_null=[1066300000+i for i in range(4)],finnish_source=1066400000,finnish_key=1066410000,a30_null=[1066420000,1066420001]),commands=['python scripts/ac1066_stage0.py','push reservations checkpoint beforeplants','python scripts/ac1066_sources.py','python scripts/ac1066_calibrate.py','python scripts/ac1066_nulls.py price 27','python scripts/ac1066_price_freeze.py','push FREEZE1066 beforeStage 2','python scripts/ac1066_nulls.py census 27','python scripts/ac1066_eye.py nulls 27','pushNULL_SEALSbeforeparent','python scripts/ac1066_eye.py parent 27','python scripts/ac1066_a30.py prepare','pushA30 freeze','python scripts/ac1066_nulls.py census 30','python scripts/ac1066_eye.py nulls 30','pushA30nullseal','python scripts/ac1066_a30.py parent','python scripts/ac1066_readout.py','python scripts/ac1066_recount.py','python scripts/ac1066_finish.py document','python scripts/build_research_map.py','node tests/test_research_map.cjs','python scripts/ac1066_finish.py manifest','python scripts/check_artifact_budget.py'],replay_rule='Completednativecalls are immutable andnever rerun asfresh evidence; use savedstream recount/readout. Independent fresh reproduction requires newoutput directory and newsource reservations, not overwriting thisrun.'))
if __name__=='__main__':globals()[sys.argv[1]]()
