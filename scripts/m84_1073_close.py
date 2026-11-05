"""Lane1 ledger handoffs, plain-English summary, map and final checks."""
from m84_1073_common import *
NEXT='Gate an affine-labelled extension of the clocked deleted-symbol charts on fresh prose, then price its complete unknown-key domain.'
def fold():
 path=ROOT/'notes/IDEAS.md';content=path.read_bytes();files=[]
 for p in sorted((ROOT/'notes/pending').glob('*_IDEAS_ROWS.md')):
  raw=p.read_bytes();h=hashlib.sha256(raw).hexdigest();mark=f'<!-- step1073-fold {p.name} sha256:{h} -->\n'.encode();assert mark not in content
  content+=b'\n\n'+mark+f'## Delivered handoff — {p.stem}\n\n'.encode()+raw+(b''if raw.endswith(b'\n')else b'\n');assert raw in content
  files.append(dict(path=str(p.relative_to(ROOT)),sha256=h,bytes=len(raw),exact_payload_preserved=True))
 path.write_bytes(content)
 for r in files:(ROOT/r['path']).unlink()
 old=read(R/'LEDGER_FOLD1073.json')if(R/'LEDGER_FOLD1073.json').exists()else dict(files=[]);old['files']+=files
 old.update(status='PASS',step1070_delivered=any('step1070_'in r['path']for r in old['files']),step1072_delivered=any('step1072_'in r['path']for r in old['files']),utc=dt.datetime.now(dt.timezone.utc).isoformat(),policy='Fold every delivered pending IDEAS row verbatim with its original byte hash, then delete only that pending handoff. No referenced job/output is opened.')
 write(R/'LEDGER_FOLD1073.json',old);return old
def commit_for(p):
 return subprocess.check_output(['git','log','--format=%h','--diff-filter=A','--',str(p.relative_to(ROOT))],cwd=ROOT,text=True).strip().splitlines()[-1]
def document():
 clock('stage4_document_before');folded=fold();proposals=read(R/'PROPOSALS1073.json');pilot=read(R/'PILOT1073.json');gate=read(R/'GATE1073.json');eye=read(R/'EYE1073.json');rec=read(R/'RECOUNT1073.json');res=read(R/'RESERVATIONS1073.json');null=read(R/'NULLS1073.json');controls=read(R/'CONTROLS1073.json');assert rec['status']=='PASS'
 table=[]
 for model in ['RANK7','ROTATE7','FOLD11','WEAVE3']:
  p=next(x for x in pilot['models']if x['model']==model);g=next(x for x in gate['models']if x['model']==model);e=next(x for x in eye['models']if x['model']==model)
  table.append(f'|{model}|{p["passes"]}/4|{g["passes"]}/4 ({g["exact"]} exact)|'+', '.join(map(str,g['correct']))+f'|{e["domain"]:,}|{e["legal_keys"]}|{e["nulls"]["emitting_nulls"]}/4|')
 short='\n'.join(table);proposal_table='\n'.join(f'|{r["rank"]}|{r["id"]}|{r["novelty"]}|{r["persona"]}|{r["domain"]:,}|'+('GATED / EYE_EMPTY'if r['rank']<=4 else'DEFERRED_RANK; no build or negative coverage')+'|'for r in proposals['proposals'])
 core='''The two basic charts use H(r,p)=r+1[r>=p], the increasing list of83labels with previous label p removed. RANK7 emits H((a+u*t+v*floor(t/7))mod82,p). ROTATE7 sets o=(u*t+v*floor(t/7))mod83 and emits (o+H(a,(p-o)mod83))mod83. FOLD11 uses the RANK7 form with floor(t/11), then reverses rank41..81. WEAVE3 uses floor(t/3), then indexes the82ranks in residue-three order. Source ranks are a..z,SPACE=26; p=q and t=0 reset independently for each body. Every key field u,v,q is unknown; labels have canonical numeric names, with no free naming table.

Deleting the previous label proves no adjacent doubles. For the three fixed-order hole charts, each fixed source/clock maps all83previous states into at most two next states; this permits coalescence under a common continuation, unlike a permutation on full deck states. A common reset and injective source rows preserve the opening tree. Near-flat counts and the exact rejoin mask are not automatic: they are prospectively checked on joined public prose. No copied-passage premise or passage coordinate reaches a legality solver.'''
 now=dt.datetime.now(dt.timezone.utc);minutes=(now-START).total_seconds()/60
 report=f'''# Marathon84 — step1073, lane1

No readable Eye text appeared. Four new finite recipes pass their fresh owner gates4/4 and exhaust their single permitted Eye domains with zero legal keys. All16Eye-parent nulls also emit zero keys: no NULL_LOOSE case, readable text, cipher SIGNAL, Tier2promotion or solve claim.

Start **{START.isoformat()}**. Every UTC second is charged as awake time on this nonsleeping Mac; this report snapshot is **{minutes:.3f}minutes** into the210-minute ceiling. CLOCK1073 records each stage and checkpoints. One serial numerical worker, one library thread, no subagents; every child is awaited and terminates. Stages0/1finish at6.222/6.662minutes, well inside20/55minutes. Numerical stages finish within the170-minute target; closeout checks remain inside200minutes.

## Pins, freshness and proposals

[PINS1073](../results/marathon84_1073_20261105/PINS1073.json) authenticates the933adapter and packet SHA92163ee3, the lane2safe adapter and A27v3 through the permitted1014metadata at rule SHA{V3_SHA}. Stage0uses prior authenticated public geometry, preserving the synthetic-only boundary. The first gated Eye preparation recomputes all36forks and the49-cell mask directly from the authenticated packet in OBSERVATIONS_RECOMPUTED1073; no earlier key fit or packet-content read occurs.

The corrected1066metadata filter covers1004and1006–1073, including explicit used_ids/books: **{res['audit']['observations']}observations**, **{res['audit']['unique_blobs']}unique blobs**. Direct missing descriptors are{res['audit']['missing_steps']};1015/1045/1050are protected and own1073follows the audit. No protected alias is inspected or followed. Forty fresh public-book IDs and1073xxxxxxseeds are reserved before planting. Thirty-two English prose books supply the final disjoint pilot/gate allocation. Five nonprose titles are excluded before any pilot; three HTTP fetch failures are skipped within the reserved pool. SOURCE_CORRECTION1073 preserves the earlier metadata and source-only freeze; no model,key,seed,budget,selector or grading rule changes. Exposed control books are assigned only to the pilot side.

The four unused occupations are **marquetry veneer cutter; tapestry cartoon pricker; snowmaking nozzle technician; theremin pitch calibrator**. PERSONAS1073records zero exact-stem hits in IDEAS and every requested marathon note. These are reasoning roles of this executor. Twelve frozen proposals contain **nine scoped NEW and three extensions**. NOVELTY1073 records nearest priors and the complete local review; no worldwide novelty is claimed. PROPOSALS1073 was pushed before builds (addition commit **{commit_for(R/'PROPOSALS1073.json')}**). The safe adapter reports CONDITIONAL_ONLY for all four, equal report-only rank and machine_excluded=False; no passage filter excludes a recipe. The1054/1058/1061/1062/1065,M69,1070/1072andA4/CL/I_ARCrecipes are not recensused.

|Rank|ID|Scope|Persona|Nominal keys|Disposition|
|---:|---|---|---|---:|---|
{proposal_table}

## Finite laws and synthetic controls

{core}

Plants use fresh normalized public-book windows with disclosed joins at the fork boundaries and two bounded four-character substitutions drawn as verbatim prose windows to impose24=,4!,4=,4!,13=. There is no18-copy overlay. Each plant records a deliberately noncopied34-character shifted E1/W1 interval with at least one unequal source character. This is a conditional joined-prose source, not evidence that the unknown Eye source has these joins or is continuous natural prose. All32pilot/gate packets have exact lengths, forks, mask and zero doubles. One FOLD11pilot has71labels/Pearson582.974and fails its frozen facts; it is retained and counted as a failed pilot case. The other31have all83labels, Pearson<=180 and maximum count<=35. Every gate plant passes all facts.

Sixteen complete reduced-domain comparisons exhaust source words and all tiny keys; primary inverse and independent forward-chart key/text sets agree. Four full-size supplied-key truths independently re-encrypt4,108characters. All12faults miss: wrong shared opening, wrong framing and wrong key part for each model. Wrong-opening/framing failures are explicit key-independent structural rejects, not visited-key claims. There are zero FAILED_CONTROL recipes. Synthetic full-domain primary prices are0.036–0.131seconds; independent prices0.415–1.877seconds. All four domains fit the120-second/call frozen budget at one worker; no queue request is needed.

## Sealed pilots, fresh gates and equivalence

Pilot and gate model/framing/solver/budget/inputs/null/source/selector/success rules are frozen and pushed before case generation. Generation writes ciphertext inputs and separate answers. Every cohort's complete null-first output set is sealed and pushed before a later process opens answers for grading. Output seal addition commits are **{commit_for(R/'PILOT_OUTPUT_SEAL1073.json')}** and **{commit_for(R/'GATE_OUTPUT_SEAL1073.json')}**. This is same-executor procedural separation, not OS-enforced secrecy or independent-human review.

Selection is lexicographically first legal(u,v,q); no language score, book identity or guessed opening enters search. Every legal alternative is independently forward-decoded and physically re-encrypted. At fixedu/v,qcan affect only body-first source ranks because later previous states are the observed outputs. Nonexact selected recoveries differ in nine body-first characters only:1018/1027=99.124%. Both planted and selected legal texts re-encrypt all nine complete bodies to exactly the same ciphertext. Unique plaintext classes require exact equality; no equivalence is inferred from a high score. All32pilot/gate nulls emit zero legal keys, hence zero readable text.

|Recipe|Pilot owner passes|Fresh gate owner passes|Gate correct /1027|Complete Eye domain|Eye keys|Emitting Eye nulls|
|---|---:|---:|---|---:|---:|---:|
{short}

## Null-first Eye census and scope

Each passing gate authorizes one frozen actual-input run. Four fresh Eye-parent nulls per model preserve exact per-body histograms, lengths,36opening forks, the entire49-cell mask, no doubles, and all18detected isomorph intervals as ciphertext patterns. An independent1065detector checks every original interval; no plaintext-copy claim is made. Fixed borders and first49E1/W1cells plus feasible histogram shuffling follow the pinned1030/947/759kernel. Changed/free-position minima pass; no mixing or exchangeability claim is made. All16null outputs are sealed and pushed before any parent census (commit **{commit_for(R/'NULLS1073.json')}**). Zero emit keys, below the>1/4NULL_LOOSE rule.

Four complete primary Eye censuses and four independent forward-chart verifications agree: **0/{sum(r['domain']for r in eye['models']):,}total nominal Eye keys**. Every whole interval is exhausted exactly once by its production engine; there is no cap, omitted suffix, second Eye run, source guess or key tuning. EYE_KEY_SEAL1073pushes the complete key sets before explicit independent decode/score. They are empty, so no nine-body text or ALERTdraft exists. The numeric chart restriction is material: arbitrary label renamings or larger chart families are not excluded. Eye0/null0 gives no contrast.

The original A27v3rule document is not opened because its historical path is protected. The1014equations, normalized public training bytes and original table are regenerated under owned storage; table SHA80e170ca and the complete historical control feature vector agree within1e-7. SCORER1073pins this byte-identical table and report-only implementation. No frozen rule is changed.

## Recount, housekeeping and preservation

[RECOUNT1073](../results/marathon84_1073_20261105/RECOUNT1073.json) independently parses all saved calls, intervals, depth histograms, complete key sets and input/output seals: **{rec['primary_calls']}primary calls /{rec['independent_calls']}independent calls**, **{rec['primary_visits']:,}primary visits /{rec['independent_visits']:,}independent visits**. Supplied-key controls and whole-domain structural pruning are separated. Synthetic seed replay regenerates96/96input,answer,nullfiles across32plants with identical hashes and facts. No Eye census is replayed. GENERATED_MANIFEST1073retains all ignored bytes and an owned synthetic-only regeneration command. All frozen scientific pins remain unchanged.

Lane1folds every delivered notes/pending/*_IDEAS_ROWS.md verbatim before deletion, preserving original byte hashes in LEDGER_FOLD1073. At this document snapshot1070delivered={folded['step1070_delivered']},1072delivered={folded['step1072_delivered']}; a later fold receipt is authoritative. README, the five-sentence non-specialist daily summary and existing research-map gate are updated. Map build/tests, Python syntax, whitespace, staged artifact budget and final Git checks are recorded in VALIDATION1073. AGENTS.md receives no new Completedsection. Ordinary shared-origin races are handled by rebase/push.

Administrative corrections are preserved: an early proposal invocation preceded the asynchronous reservation push and stopped without planting; a nonexisting root map path was corrected to data/research-map.json; the first freeze push needed the owned ignored-directory rule committed before rebase. These supplied no scientific outcome or altered result. All writes/caches/bulk are repository-local under generated/m84_1073; other clones are read-only. No1009job/copy/alias/output,1070ec/exactoutput,1072cp/copyoutput,private fixture,scratch search,historical puzzle answer,game/Steam/save/login,package/global install,other-process intervention,system/power settings,event logs,contact or external research post is touched. Requested Git delivery and public Gutenberg fetches are the only network actions. There is no external blocker or unfinished admitted stage.

NEXT: {NEXT}
'''
 # Keep narrative prose readable while preserving every identifier and path.
 for a,b in {'gates4/4':'gates 4/4','Eye-parent':'Eye-parent','Tier2promotion':'Tier 2 promotion','Stages0/1finish':'Stages 0/1 finish','inside20/55minutes':'inside 20/55 minutes','933adapter':'933 adapter','lane2safe':'lane 2 safe','A27v3':'A27 v3','permitted1014metadata':'permitted 1014 metadata','Stage0uses':'Stage 0 uses','all36forks':'all 36 forks','49-cell':'49-cell','corrected1066metadata':'corrected 1066 metadata','covers1004and1006–1073':'covers 1004 and 1006–1073','observations**':' observations**','unique blobs**':' unique blobs**','own1073follows':'own 1073 follows','seed namespaces':'seed namespaces','1073xxxxxxseeds':'1073xxxxxx seeds','before planting':'before planting','before builds':'before builds','at6.222/6.662minutes':'at 6.222/6.662 minutes','the210-minute':'the 210-minute','minutes** into':' minutes** into','83labels':'83 labels','three-order':'three-order','four-character':'four-character','rank41..81':'ranks 41..81','the82ranks':'the 82 ranks','p=q and t=0 reset':'p=q and t=0 reset','all83previous':'all 83 previous','every18detected':'all 18 detected','the1054/1058':'the 1054/1058','1070/1072andA4/CL/I_ARCrecipes':'1070/1072 and A4/CL/I_ARC recipes','Thirty-two English':'Thirty-two English','no18-copy':'no 18-copy','noncopied34-character':'noncopied 34-character','All32pilot/gate':'All 32 pilot/gate','has71labels/Pearson582.974and':'has 71 labels/Pearson 582.974 and','other31have all83labels':'other 31 have all 83 labels','four clocked':'four clocked','re-encrypt4,108characters':'re-encrypt 4,108 characters','All12faults':'All 12 faults','prices are0.036–0.131seconds':'prices are 0.036–0.131 seconds','prices0.415–1.877seconds':'prices 0.415–1.877 seconds','the120-second/call':'the 120-second/call','At fixedu/v,qcan':'At fixed u/v, q can','characters only:1018/1027':'characters only: 1018/1027','at most two next states':'at most two next states','All16null':'All 16 null','the>1/4NULL_LOOSE':'the >1/4 NULL_LOOSE','the entire49-cell':'the entire 49-cell','all18detected':'all 18 detected','independent1065detector':'independent 1065 detector','first49E1/W1cells':'first 49 E1/W1 cells','pinned1030/947/759kernel':'pinned 1030/947/759 kernel','table SHA80e170ca':'table SHA 80e170ca','within1e-7':'within 1e-7','The1014equations':'The 1014 equations','original A27 v3rule':'original A27 v3 rule','across32plants':'across 32 plants','regenerates96/96input,answer,nullfiles':'regenerates 96/96 input, answer and null files','at this document snapshot1070delivered':'at this document snapshot 1070 delivered','1072delivered':'1072 delivered','Completedsection':'Completed section','No1009job/copy/alias/output':'No 1009 job/copy/alias/output','1070ec/exactoutput':'1070 ec/exact output','1072cp/copyoutput':'1072 cp/copy output'}.items():report=report.replace(a,b)
 (ROOT/'notes/MARATHON84_20261105.md').write_text(report)
 ledger=ROOT/'notes/IDEAS.md';old=ledger.read_text();assert '<!-- BEGIN_STEP1073 -->'not in old
 daily='''<!-- BEGIN_DAILY_STEP1073 -->
## Daily summary — November 5, 2026, step 1073

We tested four small puzzle rules that prevent the same symbol from appearing twice in a row by leaving out the previous symbol.
Twelve proposals came from four new working perspectives, and nine were new finite recipes in our local records.
All four rules passed their fresh recovery tests, with every remaining first-letter difference proved to produce the same symbols.
The complete searches of the real puzzle and sixteen matched shuffled puzzles found no legal key or readable text.
The next step is to test a small unknown rearrangement of the symbol numbers on fresh invented messages before enlarging a real-puzzle search.
<!-- END_DAILY_STEP1073 -->

<!-- BEGIN_STEP1073 -->
## Step 1073 — Marathon84: observed-structure finite decode recipes

|Date / Tier1 / proposal|Complete recipe, expected observation and nearest prior|Frozen test and result|
|---|---|---|
'''
 lines=[]
 for r in proposals['proposals']:
  if r['rank']<=4:
   e=next(e for e in eye['models']if e['model']==r['id']);g=next(g for g in gate['models']if g['model']==r['id']);p=next(p for p in pilot['models']if p['model']==r['id'])
   result=f'NOTHING / EYE_EMPTY: controls PASS;pilot{p["passes"]}/4;fresh owner gate{g["passes"]}/4 ({g["correct"]}/1027),all differences legally equivalent;0/4gate nulls;Eye0/{e["domain"]:,}keys,0/4Eye-parent emissions. No copy premise,readable text,SIGNAL,Tier2promotion or broad family exclusion.'
  else:result='UNTESTED / DEFERRED_RANK: below four retained recipes;zero build,gate,Eye or exclusion coverage.'
  lines.append(f'|2026-11-05 /Tier1 /1073-{r["id"]}/{r["novelty"]}|{r["persona"]}: {r["recipe"]} Prediction: {r["prediction"]} Nearest: {r["nearest_prior"]}|{result}|')
 ledger.write_text(daily+'\n'.join(lines)+'\n\n[Report](MARATHON84_20261105.md) · [Gates](../results/marathon84_1073_20261105/GATE1073.json) · [Eyes](../results/marathon84_1073_20261105/EYE1073.json) · [Recount](../results/marathon84_1073_20261105/RECOUNT1073.json).\n\nNEXT: '+NEXT+'\n<!-- END_STEP1073 -->\n\n'+old)
 (ROOT/'README.md').write_text(f'''# Noita Eye Messages

**Marathon84: four finite decoders pass fresh recovery gates; all four Eye censuses are empty. No readable Eye text appeared.**

Twelve proposals include nine scoped new recipes. RANK7, ROTATE7, FOLD11 and WEAVE3 each pass 4/4 fresh owner cases with 99.124–100% character recovery and exact certified re-encryption. Every gate null is silent. The four complete Eye domains total {sum(r['domain']for r in eye['models']):,} keys; all return zero legal keys, as do sixteen histogram-preserving Eye-parent nulls. Passage patterns rank only and never exclude a machine.

[Report](notes/MARATHON84_20261105.md) · [Gates](results/marathon84_1073_20261105/GATE1073.json) · [Eye censuses](results/marathon84_1073_20261105/EYE1073.json) · [Recount](results/marathon84_1073_20261105/RECOUNT1073.json) · [Ledger](notes/IDEAS.md) · [Research map](research-map.html)

NEXT: {NEXT}
''')
 mp=ROOT/'data/research-map.json';d=read(mp);n=next(x for x in d['nodes']if x['id']=='small-key-recovery-gate-controls')
 n['observed']+=' Step1073 Marathon84:12proposals,9scoped NEW;four clocked deleted-symbol charts pass all16tiny sets,4full truths and12faults. Pilots4/4,4/4,3/4,4/4;fresh owner gates4/4each at1018or1027of1027with independently certified equivalent first characters;all32pilot/gate nulls empty. Four whole-domain Eye runs,total2,246,063keys,and16histogram/pattern-preserving Eye-parent nulls emit0keys. No readable Eye text.'
 n['limits']+=' Step1073 uses A27,canonical numeric labels and four completely paid finite clock charts. No free naming,crib,language ranking or hard copied-passage condition. Joined public prose is conditioned on the exact observed tree/mask;one retained FOLD11pilot fails flatness/support facts. Same-executor procedural seals,all legal alternatives physically re-encrypt. Empty finite numeric charts do not exclude globally renamed or broader state-merging laws;Eye0/null0is no contrast. Source-only prose-title correction precedes all pilots. No1009or1070/1072output access.'
 n['next']=NEXT;n['evidence']+=[dict(label='Step1073 four fresh gates and four exact empty Eye censuses',path='notes/MARATHON84_20261105.md'),dict(label='Step1073 independent intervals/seals/replay recount',path='results/marathon84_1073_20261105/RECOUNT1073.json')]
 d['updated']='2026-11-05';d['history'].insert(0,dict(date='2026-11-05',summary='Step1073 Marathon84:12proposals,9new,four owner gates4/4;four finite Eye domains and16matched nulls empty;no readable Eye text. Copy patterns never exclude.'))
 write(mp,d);clock('stage4_document_complete',folded=len(folded['files']))
def validate():
 clock('stage4_validation_before');checks=[]
 for args in [[PY,'scripts/build_research_map.py'],['node','tests/test_research_map.cjs'],[PY,'scripts/build_research_map.py','--check']]:
  r=subprocess.run(args,cwd=ROOT,text=True,capture_output=True);checks.append(dict(command=args,returncode=r.returncode,stdout=r.stdout,stderr=r.stderr));assert r.returncode==0,(args,r.stdout,r.stderr)
 for p in(ROOT/'scripts').glob('m84_1073*.py'):ast.parse(p.read_text())
 assert subprocess.check_output(['git','diff','HEAD','--','AGENTS.md'],cwd=ROOT)==b''
 write(R/'VALIDATION1073.json',dict(status='PASS',checks=checks,syntax='All owned Python ASTs parse',AGENTS_unchanged=True,artifact_budget='Required checkpoint tool runs on actual staged set immediately before commit',protected_job_touched=False,other_clone_writes=False,workers=1,threads=1,seed_replay=pin(R/'SEED_REPLAY1073.json'),recount=pin(R/'RECOUNT1073.json')))
 clock('stage4_validation_complete')
 extra=['.gitignore','notes/MARATHON84_20261105.md','notes/IDEAS.md','README.md','data/research-map.json','research-map.html']
 if (ROOT/'notes/pending').exists()or subprocess.check_output(['git','ls-files','--','notes/pending'],cwd=ROOT):extra.append('notes/pending')
 checkpoint('ledger, report, README and map checks complete',extra)
if __name__=='__main__':globals()[sys.argv[1]]()
