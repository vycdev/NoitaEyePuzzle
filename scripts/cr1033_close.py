"""Lane1 ledger fold, bounded report, map node and short current brief."""
from cr1033_common import *
NEXT='Build and validate a two-state CASESTENCIL legality counter, then census the frozen opening menu against matched nulls.'
def fold_pending(ledger):
 folds=[]
 for p in sorted((ROOT/'notes/pending').glob('*_IDEAS_ROWS.md')):
  raw=p.read_bytes();rel=str(p.relative_to(ROOT));blob=subprocess.run(['git','rev-parse','HEAD:'+rel],capture_output=True,text=True).stdout.strip()
  def link(m):
   label,target=m.groups()
   if '://'in target or target.startswith(('/', '#')):return m.group(0)
   path,sep,anchor=target.partition('#');dest=os.path.relpath((p.parent/path).resolve(),ROOT/'notes')
   return '['+label+']('+dest+('#'+anchor if sep else'')+')'
  adjusted=re.sub(r'\[([^\]]+)\]\(([^)]+)\)',link,raw.decode())
  ledger+='\n\n## Folded completion handoff — '+p.stem+'\n\n'+adjusted.rstrip()+'\n'
  folds.append(dict(path=rel,bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest(),git_blob=blob or None,source_head=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),link_policy='Relative Markdown links rebased from notes/pending to notes. Received status and limitations otherwise preserved.'))
  p.unlink()
 return ledger,folds
def main():
 clock('stage6_before');census=read(R/'CENSUS1033.json');recount=read(R/'RECOUNT1033.json');controls=read(R/'CONTROLS1033.json');pricing=read(R/'PRICING1033.json');res=read(R/'RESERVATIONS1033.json')
 assert census['status']=='COMPLETE'and recount['status']=='PASS'and read(R/'EYE_RUN1033.json')['status']=='UNRUN'
 assert not any(s['eye_surviving_entries']for s in census['rules'])
 ledgerpath=ROOT/'notes/IDEAS.md';ledger=ledgerpath.read_text();assert '<!-- BEGIN_STEP1033 -->'not in ledger
 ledger,folds=fold_pending(ledger);write(R/'LEDGER_FOLD1033.json',dict(count=len(folds),folded=folds))
 daily='''<!-- BEGIN_DAILY_STEP1033 -->
## Daily summary — November 5, 2026 (local date), step 1033

We checked five small changes to the way the puzzle's cards move.
We first checked the programs on small examples where every possible answer could be counted.
All 1,534 guessed beginnings failed under every change, and all the matched shuffled tests failed too.
That result rejects those guesses under those rules but leaves other guesses and rules open.
No readable puzzle text appeared, and no further decoding test was allowed.
<!-- END_DAILY_STEP1033 -->
'''
 section='''\n<!-- BEGIN_STEP1033 -->
## Step 1033 — changed card rules: complete frozen-opening legality census

|Date/tier/ID|Assumption and decode test|Result and limits|
|---|---|---|
'''
 for s in census['rules']:
  section+=f'|2026-11-05/Tier1/1033-{s["model"]}|Exact1032 changed rule, reset-per-body83cards/A27, x,k,0,0; all1534frozen openings/151letters; counts only; matched nulls first.|NOTHING / LEGALITY_EMPTY for this menu: Eye{s["eye_surviving_entries"]}/1534 and null{s["null_surviving_entries"]}/1534 surviving entries,0root pairs,0caps; one-sided paired exact p={s["one_sided_exact_p"]:.1f},no SIGNAL.12complete tiny sets,3sensitive faults,4full truths pass; independent50dead Eye+50dead null checks. No naming/gate; no rule-wide exclusion.|\n'
 section+=f'''|2026-11-05/Tier1/1033-controls|Independent physical coordinates, complete tiny brute force, exposed1032 cross-rule roots and saved-call/null recount.|PASS:60normal complete sets,15answer-changing faults,20fresh supplied-key full truths;8exposed1032 parents each keep1own-rule root and0A4roots. All1534nulls independently recertified;20synthetic keys/20540characters re-encrypt. No unknown-key recovery or owner-gate credit.|

[Report](CHANGED_RULES_EYE_20261105.md); [frozen protocol](../results/changed_rules_1033_20261105/CENSUS_PROTOCOL1033.json); [census](../results/changed_rules_1033_20261105/CENSUS1033.json); [independent recount](../results/changed_rules_1033_20261105/RECOUNT1033.json).

NEXT: {NEXT}
<!-- END_STEP1033 -->
'''
 ledgerpath.write_text(daily+section+'\n'+ledger)
 elapsed=(dt.datetime.now(dt.timezone.utc)-START).total_seconds()/60
 tab='\n'.join(f'|{s["model"]}|{s["eye_surviving_entries"]}/1534|{s["null_surviving_entries"]}/1534|{s["eye_surviving_roots"]}/{s["null_surviving_roots"]}|{s["one_sided_exact_p"]:.1f}|{s["unresolved"]}|'for s in census['rules'])
 report=f'''# Changed card rules on the eyes — step 1033, lane 1

No readable Eye or null text appeared. The complete frozen opening menu is **LEGALITY_EMPTY under all five rules**: PRETURN, RESERVEWEAVE, READLACE, HINGESELECT and SPACECAST. No naming search, pilot or recovery gate was admitted. This settles these particular 1,534 openings at 151 letters under these exact rules and keyword domain, not the rules themselves or other possible openings.

## Clock, pins and pricing

Start **{START.isoformat()}** (November 5 locally). Every elapsed UTC second is charged conservatively on the owner-declared never-sleep Mac; native caps use steady clocks. Report snapshot **{elapsed:.3f} minutes**, below the 210 machine-minute budget and 240 awake-minute limit, with 20 minutes reserved for closeout. Final charged time is in DELIVERY1033.json. One numerical worker/thread, serial calls, no subagents and no helper service. All task writes stay inside this clone; temporary storage, caches and bulk outputs use its ignored generated directory. Other clones were read only for assets and committed metadata.

PINS1033 authenticates the unchanged 1019 P1 binary, 1032 action builders and independent physical root checker, 1030 census protocol/null law, frozen1013/1019 A27 menu,959 framing,1011 certificate and1023 grader. P1 accepts arbitrary complete per-letter permutation tables, so all five proposals are represented exactly without modifying its naming solver. The census wrapper uses only its unchanged forced propagation, with no naming branch, language model, key output or heuristic scoring. Each entry tests **729 roots**, x,k,0,0 with x,k in0..26, versus the four-parameter CL domain in1030.

READLACE uses the specified multiplier2 atA27 and rebuilds the reader chart independently of action indexing. HINGESELECT replaces the reader-bank rotation by the specified prefix reversal of length2+(b+x)mod(A-1), retaining the A4 reserve rotation and turn; its b=0 branch stays unchanged. SPACECAST suppresses the letter-specific shuffle for SPACE but keeps the common turn. PRETURN and RESERVEWEAVE tables match1032 byte for byte. The seven-card/three-letter reduced controls retain distinct readers and the same rule definitions, including multiplier2.

Stage0 completes at6.334minutes. Twenty synthetic-null entries per rule, built from one exposed1032 parent, give a combined **{pricing['projected_machine_minutes']:.3f}machine-minute projection including a fourfold margin**. All five are admitted in the requested frozen order; none is dropped or left uncensused. No Eye payload is read or hashed during pins, pricing or controls.

The freshness audit reads committed finite source/reservation metadata from all15 lane heads plus origin/main: **{res['files']}file/ref records, {res['unique_metadata']}unique metadata blobs, {res['explicit_id_fields']}explicit ID fields**. Steps1004 and1006–1032 are covered except1009, which has no manifest; the absence is recorded. Explicit used_ids fields and inherited mentions retain their provenance. PG56602/56603/56605/56608 are reserved from1025/1029/1032 for a possible English gate, pending a fresh final actual-use audit; none is planted or consumed here. No source constructor is rerun.

## Soundness before Eye access

Each rule passes **12complete reduced root-answer sets against complete-key brute force**, **three faults selected by brute force to change the root answer set**, and **four fresh supplied-key full-size truths**. Total:60normal tiny sets,15sensitive faults and20full truths. The fault oracles enumerate all12fixtures per fault before choosing a sensitive case; their additional180tiny complete-set calculations are not extra independent power cases. Wrong inverse pull, missing zero-letter turn and shifted action-letter indexing are all caught. No rule is FAILED_CONTROL.

Every row of all five full-size action tables matches separately written physical-position geometry,98,415rows in total. The unchanged1032 Python root checker independently reproduces the eight exposed parents: each has exactly1root under its own rule and0under A4, across English/Finnish A27/A30. The independent compiled physical checker agrees with the census. Those exposed cases and the fresh supplied-key controls carry no unknown-key recovery or owner-gate credit. Legacy1011/1023 graders are pinned for a possible naming gate; no A4 certificate is silently transferred to a changed rule.

Stage1 completes at9.149minutes. The census protocol is committed and pushed as **4a2dba157e959d28ac0cb2d3926fb9f63c96a45d** before the first Eye payload access. Its exact input hash,1,534-entry menu,151-letter framing,rule order,729-root domain,caps,null seed law and comparison are frozen.

## Frozen null-first census

The only census SIGNAL criterion is the frozen **one-sided exact paired discordance test at p<0.01**, in the direction of more Eye survivors. With E Eye-only and N null-only surviving entries, p=P(Binomial(E+N,0.5)>=E), or1when no pair is discordant. Overlapping menu entries and feasibility-conditioned nulls are not independent population samples; this is a frozen menu-level diagnostic, not general cipher evidence.

Exactly1,534Eye-parent nulls are built once with seeds1033900000+4*j+i,i=0. The pinned1030/959/947/759 law preserves lengths,all83labels,per-body histograms,no doubles,all36opening forks,detected isomorph blocks and borders,fixed opening/first-divergence positions,and minimum total/free changes. Every certificate is checked during construction and independently recertified at close. This is the1030law, without a claimed mixing guarantee or an unrun1032full-mask source reconstruction. Null packets are shared across rules so each frozen entry uses the same matched child.

For each rule, all null entries finish and their counts are sealed before its Eye entries begin. The entire census has **15,340entry/rule evaluations and11,182,860keyword-root checks**, all complete, with0caps,0language evaluations,0naming branches and0key outputs.

|Rule|Eye surviving entries|Null surviving entries|Eye/null root pairs|One-sided exact p|Unresolved|
|---|---:|---:|---:|---:|---:|
{tab}

Every surviving(entry,keyword root)pair is recorded in SURVIVING_PAIRS1033; the list is empty. The physical checker independently rechecks **50dead Eye entries and50dead null entries per rule**,500entry checks in total, comparing every one of the729roots. All agree. Any survivor would mean only forced-propagation compatibility, not a complete legal key; here root contradictions prove the frozen cribs impossible within the stated model. No rule-wide or plaintext exclusion is claimed.

## Conditional stages and closeout

Stage3 is **UNRUN: no Eye survivor**. Stage4 is **NOT_ADMITTED** because no pilot can pass. Stage5 is **UNRUN**:0Eye naming calls and0Eye-parent-null naming calls. The owner98percent plus proven-equivalence rule remains unchanged. There is no gated survivor job and no uncensused rule, so REQUEST_DRAFT_1033 is not needed or submitted.

Independent recount authenticates **{recount['native_process_calls']} native process calls / {recount['native_packets']} packets / {recount['keyword_roots_checked']} root checks**, re-encrypts 20 supplied-key synthetic witnesses/**{recount['witness_characters']} characters**, independently recertifies all 1,534 nulls and recomputes every census count and exact p-value. Counts include soundness, pricing and independent checks; supplied truths are never counted as recovered puzzle text. RECOUNT1033 is PASS. A separate same-seed replay reproduces every one of the 104 solver-input files, all 20 supplied-key answers and all 29 action tables exactly. Its 1,554 null constructions repeat existing cases and add no power; total primary plus replay null constructions are 3,108. It runs no puzzle solver. No planted recovery output exists to grade or reveal. Bulk binaries, tables, packets, certificates and metadata inventory are ignored and covered by GENERATED_MANIFEST1033 with exact commands and seeds.

Lane1 folds every pending IDEAS handoff present at close, **{len(folds)}in this snapshot**, preserving received statuses,links,hashes and Git blobs in LEDGER_FOLD1033. The ledger has one Tier1row per rule and five full non-specialist summary sentences. The existing research-map node and short README brief are updated. No Completed section is added to AGENTS.md.

Administrative scope: initial filename-only discovery included paths beyond the later exact allowlist; no private fixture or historical Eye-answer content was opened, hashed or searched. An initial partial pins checkpoint was made while the metadata audit was still finishing; stage0-complete separately commits and pushes the finished pricing, books and build receipts before controls begin. This affects no frozen scientific result. The shell's default PATH lacked python; all task commands use the supplied venv's absolute Python path. A compile warning comes from renaming the unused pinned P1 main function; the census entry point is separate and all controls pass. The first recount stopped on an older pricing-record schema after the witness checks; optional metadata fields now have explicit defaults, and the authenticated witness outputs were reused without a numerical rerun. These observations are retained in SETUP1033.

No private fixture,historical Eye answer,game,save,Steam/login,login-dependent download,contact,external research post,global install,other-process intervention,persistent setting or power/event-log action occurs. The only Eye access is the specifically authorized frozen counts-only census and its recount. Running lane2/lane3/long-job paths are untouched.

NEXT: {NEXT}
'''
 (ROOT/'notes/CHANGED_RULES_EYE_20261105.md').write_text(report)
 mp=ROOT/'data/research-map.json';data=read(mp);node=next(n for n in data['nodes']if n['id']=='short-rule-free-naming-crib')
 addition=' Step1033: all five1032changed rules PRETURN/RESERVEWEAVE/READLACE/HINGESELECT/SPACECAST pass60complete tiny sets/15faults/20truths. Frozen1534A27opening census each0Eye/0matched-null survivors over729roots;15,340evaluations,11,182,860roots,0caps,paired one-sided exactp1each. Independent500dead-entry checks agree; no SIGNAL/pilot/gate/naming/readable text.'
 node['observed']+=addition;node['limits']+=' Step1033 LEGALITY_EMPTY settles only this frozen151-letter menu under the exact changed rules; neither broader rules nor other openings are excluded. Root survivors would not prove full-key extension. Conditioned nulls and overlapping entries limit population interpretation.';node['next']=NEXT
 for label,path in[('Step1033 changed-rule census','notes/CHANGED_RULES_EYE_20261105.md'),('Step1033 frozen protocol','results/changed_rules_1033_20261105/CENSUS_PROTOCOL1033.json'),('Step1033 recount','results/changed_rules_1033_20261105/RECOUNT1033.json')]:node.setdefault('evidence',[]).append(dict(label=label,path=path))
 data['history'].insert(0,dict(date='2026-11-05',summary=addition.strip()));data['updated']='2026-11-05';write(mp,data)
 (ROOT/'README.md').write_text('''# Noita Eye Messages

**Step 1033: all 1,534 frozen openings fail legality under five changed card rules. No readable Eye text appeared.**

PRETURN, RESERVEWEAVE, READLACE, HINGESELECT and SPACECAST each leave zero Eye survivors and zero matched-null survivors. All 11,182,860 keyword-root checks finish, and independent checks agree. This settles this opening menu under these exact rules; it does not exclude different openings or the rules themselves. No pilot, recovery gate or naming search is admitted.

Details: [report](notes/CHANGED_RULES_EYE_20261105.md), [census](results/changed_rules_1033_20261105/CENSUS1033.json), [independent recount](results/changed_rules_1033_20261105/RECOUNT1033.json), [ledger](notes/IDEAS.md), [research map](research-map.html). Other lanes' handoffs retain their received limits in the ledger.

NEXT: '''+NEXT+'\n')
 write(R/'SETUP1033.json',dict(default_python_on_PATH=False,python=PY,initial_checkpoint='Partial pins only while audit finishing; stage0-complete published all completed stage0 receipts before controls.',discovery='Initial filename-only rg inventory included results paths beyond exact allowlist. No private fixture/historical Eye answer contents read/hash/search. All later content access finite allowlisted paths.',compile_warning='Pinned P1main renamed but unused; no return on all code paths warning. Separate census main and all complete soundness controls pass.',recount_schema_fix='First attempt stopped on absent returned_packets in five earlier pricing records. Explicit defaults authenticate those original records; ten completed witness-verification call outputs reused byte-for-byte, no numerical rerun.',Eye_protocol_published_commit='4a2dba157e959d28ac0cb2d3926fb9f63c96a45d',subagents=0,workers=1,thread_limit=1,source_constructor_calls=0))
 files=[pin(p)for p in sorted(G.rglob('*'))if p.is_file()];write(R/'GENERATED_MANIFEST1033.json',dict(files=files,total_files=len(files),total_bytes=sum(p['bytes']for p in files),primary_commands=[PY+' scripts/cr1033_stage0.py',PY+' scripts/cr1033_controls.py',PY+' scripts/cr1033_census.py freeze','Commit and push protocol before next command',PY+' scripts/cr1033_census.py run',PY+' scripts/cr1033_decisions.py 3',PY+' scripts/cr1033_decisions.py 4',PY+' scripts/cr1033_decisions.py 5',PY+' scripts/cr1033_recount.py'],regeneration_command=PY+' scripts/cr1033_regenerate.py --output results/changed_rules_1033_20261105/generated/reproduce_fresh',regeneration='Reconstruct every saved solver input, all20supplied-key answers and every action table using the same frozen seeds in a new task-owned ignored directory. No solver rerun or new power case. Historical generated sources are located by exact pinned paths; no global search.',regeneration_receipt=pin(R/'REGENERATION1033.json'),dependencies=['Python3.12 standard library','scipy.stats binomtest','Apple clang++ C++17','pinned1019 P1 binary and1013 model asset (not loaded for census)','pinned1032 exposed synthetic packets/answers','pinned1013 A27 menu','pinned959 Eye input only after protocol publication'],seeds='1033xxxxxx;pricing1033000000+j;controls1033100000+100*rule+i;truth1033110000+100*rule+i;Eye-null1033900000+4*j;independent1033920000+rule_index',gate_books_used=[]))
 clock('stage6_report_ledger_map_written',folded=len(folds),generated_files=len(files))
if __name__=='__main__':main()
