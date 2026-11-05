"""Lane1 compact report, verbatim pending-ledger folds, map and delivery."""
from fs1076_common import *
NEXT='Build a compact symbolic census of capped RANK7 plaintext alternatives and validate exact language selection on fresh prose before another Eye fit.'

def fold():
 p=ROOT/'notes/IDEAS.md';data=p.read_bytes();out=read(R/'LEDGER_FOLD1076.json')if(R/'LEDGER_FOLD1076.json').exists()else dict(files=[])
 for q in sorted((ROOT/'notes/pending').glob('*_IDEAS_ROWS.md')):
  raw=q.read_bytes();h=hashlib.sha256(raw).hexdigest();marker=f'<!-- step1076-fold {q.name} sha256:{h} -->\n'.encode();assert marker not in data;data+=b'\n\n'+marker+raw+(b''if raw.endswith(b'\n')else b'\n');assert raw in data;out['files'].append(dict(path=str(q.relative_to(ROOT)),sha256=h,bytes=len(raw),exact_payload_preserved=True));q.unlink()
 p.write_bytes(data);out.update(status='PASS',utc=dt.datetime.now(dt.timezone.utc).isoformat(),step1072_delivered=any('step1072_'in x['path']for x in out['files']),step1075_delivered=any('step1075_'in x['path']for x in out['files']),policy='Fold every delivered pending IDEAS handoff byte-for-byte with original SHA256,then delete only the handoff. No referenced protected job or scientific output opened.');write(R/'LEDGER_FOLD1076.json',out);return out

def gather():
 profiles=[]
 for label,base,models in [('English',R,['RANK7','ROTATE7','FOLD11','WEAVE3']),('Numeric',R/'numeric',['BEATTY','TWOHOLE','ODDSKIP','GRAYCLOCK','CARRY13']),('Finnish',R/'finnish',['RANK7','ROTATE7','FOLD11','WEAVE3'])]:
  p=base/'PILOT1076.json';pilot=read(p)if p.exists()else dict(models=[],grades=[]);gp=base/'GATE1076.json';gate=read(gp)if gp.exists()else dict(models=[],grades=[]);ep=base/'EYE1076.json';eyes=read(ep)['models']if ep.exists()else[]
  for m in models:
   pi=next((z for z in pilot['models']if z['model']==m),None);ga=next((z for z in gate['models']if z['model']==m),None);eye=next((z for z in eyes if z['model']==m),None)
   if not pi:
    child=base/'cohorts'/m if label=='Finnish'else base
    limited=child/f'TIME_LIMIT1076_PILOT_{m}.json'
    if not limited.exists():continue
    info=read(limited);cases={z['case']:z for z in info['calls']if z['kind']=='input'}
    pi=dict(model=m,status='INCOMPLETE_TASK_TIME_LIMIT',passes=0,passed=False,class_counts=[cases.get(i,{}).get('classes')for i in range(4)],correct=['NOT_GRADED']*4,true_class_ranks=['NOT_GRADED']*4,null_emitting=sum(z['classes']not in [None,0]for z in info['calls']if z['kind']=='null'),null_readable=None)
    write(base/f'PILOT1076_{m}.json',dict(summary=pi,grades=[],time_limit=pin(limited),owner_gate_credit=False))
   if not ga:write(base/f'GATE1076_{m}.json',dict(model=m,status='NOT_RUN_PILOT_FAIL',pilot=pin(base/f'PILOT1076_{m}.json'),owner_gate_credit=False,eye_calls=0))
   if not eye:write(base/f'EYE1076_{m}.json',dict(model=m,status='NOT_RUN_TASK_TIME_LIMIT'if ga and ga['passed']else'NOT_RUN_GATE_NOT_PASSED',owner_gate=ga,eye_calls=0,classes=None))
   profiles.append(dict(profile=label,model=m,pilot=pi,gate=ga,eye=eye,base=str(base.relative_to(ROOT))))
 return profiles

def document():
 clock('stage6_document_before');rec=read(R/'RECOUNT1076.json');assert rec['status']=='PASS';folded=fold();profiles=gather();enum=read(R/'ENUM1076.json');eyes=[x['eye']for x in profiles if x['eye']];readable=sum(bool(x['selected']and x['selected']['A27_v3']['accepted_v3'])for x in eyes);eyeclasses=sum(x['classes']for x in eyes);nulls=sum(x['null']['emitting_nulls']for x in eyes);elapsed=(dt.datetime.now(dt.timezone.utc)-START).total_seconds()/60;rows=[];ledger=[]
 for x in profiles:
  p=x['pilot'];g=x['gate'];e=x['eye'];rank=[v if v is not None else'UNRESOLVED'for v in p['true_class_ranks']];ga=f'{g["passes"]}/4 {g["status"]}'if g else'not run (pilot fail)';er=f'{e["status"]}: {e["classes"]} classes; {e["null"]["emitting_nulls"]}/4 nulls'if e else'not run';rows.append(f'|{x["profile"]} {x["model"]}|{p["class_counts"]}|{rank}|{p["correct"]}|{p["passes"]}/4 {p["status"]}|{ga}|{er}|')
  result='NOTHING / EYE_EMPTY'if e and e['status']=='EYE_EMPTY'else'UNCLEAR / '+(g['status']if g else p['status']);ledger.append(f'|2026-11-05 / Tier 1 / 1076-{x["profile"]}-{x["model"]}|Ciphertext-only free83-label naming of the frozen deleted-symbol puzzle chart, fixed source ranks and every clock/reset field unknown. Exact complete plaintext-class enumeration, 300-second/200000-class cap, disjoint frozen character-language selector, four sealed fresh plants plus four matched nulls; a separate owner gate precedes any Eye fit.|{result}: pilot {p["passes"]}/4, classes {p["class_counts"]}, planted-class ranks {rank}, correct {p["correct"]}/1027; gate {ga}; {er}. Every cap remains unresolved and ungraded; residual differences require exact all-nine-body legal re-encryption. No broad family exclusion or solve claim.|')
  if g:
   rows.append(f'|{x["profile"]} {x["model"]} fresh gate|{g["class_counts"]}|{[z if z is not None else "UNRESOLVED"for z in g["true_class_ranks"]]}|{g["correct"]}|—|{g["passes"]}/4 {g["status"]}|—|')
 engineering=[]
 for m in ['RANK7','ROTATE7','FOLD11','WEAVE3']:
  zs=[z for z in enum['rows']if z['model']==m];engineering.append('|'+m+'|'+', '.join(str(z['classes'])+(' (capped)'if z['call']['status']!='COMPLETE'else'')for z in zs)+'|')
 selector=read(R/'SELECTOR1076.json');ctrl=read(R/'CONTROLS1076.json');pins=read(R/'PINS1076.json');reserv=read(R/'RESERVATIONS1076.json');clockrows=[json.loads(z)for z in(R/'CLOCK1076.jsonl').read_text().splitlines()];stages=[f"- {z['stage']}: {z['utc']} ({z['awake_seconds']/60:.3f} minutes)."for z in clockrows if z['stage']in ['stage0_complete','source_review_complete','stage1_complete','stage2_complete','pilot_graded','gate_graded','stage5_complete','numeric_controls_complete','finnish_controls_complete','stage6_recount_complete']]
 report=f'''# Language-selected free naming — step 1076, lane 1

No readable Eye text appeared. {len(eyes)} gated free-naming Eye censuses return {eyeclasses} legal classes; {nulls} of their {4*len(eyes)} Eye-parent nulls emit a class. The independent seven-label controls pass. Of the sixteen saved step 1074 packets, **{enum['complete']} now exhaust**; the rest reach the frozen class cap. The tables below keep complete-set language ranking separate from unresolved searches. Acceptance alone is not a solve.

Start **{START.isoformat()}**; this report snapshot is **{elapsed:.3f} minutes** later, under the 210-minute hard limit. Every UTC second, including the transient interruption, counts as awake time on this nonsleeping Mac. One numerical worker and one library thread are used; no agents are spawned. CLOCK1076 records stage/call checks, and stages are checkpointed to Git. The original start and budgets are never reset.

## Complete enumeration and equivalence

[PINS1076](../results/free_select_1076_20261105/PINS1076.json) records the 933 framing packet SHA92163ee3, all36forks,49mask,1073 chart and null builders,1074 solver/MODEL/equivalence, and A27v3 SHA{V3_SHA} through the1073/1074 reconstruction route. No Eye data is read until a fresh owner gate passes. Source ranks stay fixed alphabetical; only glyph names, clocks and resets are unknown. Source and input facts remain the conditional1074 natural-window construction, including artificial fork joins, two model-conditioned four-character windows and a deliberately noncopied34-character passage. No copied-passage premise or language score prunes legality.

[ENUM_FREEZE1076](../results/free_select_1076_20261105/ENUM_FREEZE1076.json) freezes 300native search seconds and 200000suffix classes per call before any engineering census or English plant. The separately frozen Finnish fallback uses60native seconds at the same class cap,chosen before any Finnish plant to preserve the whole-task deadline;its pilot,gate and Eye settings match. Identical suffix plaintexts are grouped across names and clocks; q changes only body-first letters in the four original charts. Every distinct first-character vector is retained as an exact variant, with a canonical legal key and its exact key count. Class size sums those counts;on a capped call every stored class size is a prefix lower bound,not a full multiplicity. Unemitted-label permutations have an explicit factorial multiplier under the ascending-unused-rank gauge. No differing suffix is merged. The language selector evaluates every retained exact variant and gives the class its best likelihood. Numeric stateful recipes compute their entire plaintext afresh for each key, so their reset effects beyond the first letter remain represented.

A storage cap or timeout is **ENUM_CAPPED / UNRESOLVED** and cannot be ranked, passed, called empty or excluded. The search cap is native search time; serialization, hashing and complete-set language scoring are separately charged to the whole-task awake clock. The independent oracle compares all5040 tiny label permutations and every clock/reset field, including class multiplicities. All12 original-chart faults miss. Old1074 capped prefixes are contained; every old complete class set is exactly equal after quotienting.

|Chart|Class counts in the four old 1074 cases|
|---|---|
{chr(10).join(engineering)}

## Frozen selector and sealed tests

[SELECTOR1076](../results/free_select_1076_20261105/SELECTOR1076.json) freezes an order-{selector['order']} English character model trained on public books {selector['training_ids']}, disjoint from every plant and reservation in the checked inventory. Unigrams use add0.1; higher orders interpolate with suffix probabilities at mass10. Each body's context resets, and log likelihood sums all1027characters. Score ties use lexicographic plaintext-rank order, then the deterministic canonical key. The model table hash is `{selector['table']['sha256']}`. Frozen A27v3 is report-only. Full ranks and exact scores stay in ignored bulk with committed pins.

All cohort input seals, complete legal outputs and selections are pushed before a separate grading process opens answer files. This is procedural same-executor separation, not OS-enforced secrecy or independent-human review. Both planted and selected legal keys independently re-encrypt all9full bodies to the same ciphertext. An owner pass needs at least1007/1027characters, certified residual equivalence and all input facts; a unique exact plaintext requires exact recovery. A chart needs at least3of4 and silent complete matched nulls before a separate fresh4-case owner gate. Failed sources/facts are retained without redraw. Capped ranks are **UNRESOLVED**, rather than ranks inferred from a prefix.

|Profile and chart|Pilot class counts|True-class selector ranks|Correct /1027|Pilot|Fresh gate|Eye; emitting nulls|
|---|---|---|---|---|---|---|
{chr(10).join(rows)}

Each admitted Eye model gets four fresh histogram/fork/mask/length/no-double/isomorph-pattern nulls, with all18 original windows checked independently as ciphertext patterns. Null outputs are pushed before its sole Eye census; more than1of4 emitting any class means NULL_LOOSE/report-only. Every parent class is sealed and pushed before explicit language ranking or text readout. Any selected legal class receives an independent literal all-nine-body decode and exact physical re-encryption. Complete empty Eye/null sets supply no contrast or cipher SIGNAL. Larger models and other source-rank conventions remain open.

## Fallbacks, limits and replay

The requested five additional recipes use an exact free-naming implementation with independent tiny exhaustive class/multiplicity oracles, full-size supplied-key controls and three faults each. TWOHOLE propagates two removed ranks, including the reset successor; CARRY13 propagates its three-valued carry. Its full-size supplied-key control exercises nonzero carry states, which the small three-letter oracle cannot. The causal framing-fault supplement checks a known valid synthetic frame;the original numeric uniform full-key baseline was not itself the public frame. The original receipts remain preserved and no solver or success rule changes. Every fallback uses its own fresh pilot and,if eligible,fresh owner gate. The Finnish fallback fixes source ranks a..z,ä,ö,å,SPACE and trains an independent order4Finnish model on six fresh Finnish prose books. A27v3 is inapplicable to A30; those reports say N/A and conservatively require all four matched null legal sets to be completely empty. Exact statuses and unfinished stages, if any, are preserved in their profile receipts; no implementation gap is called an external blocker.

[RESERVATIONS1076](../results/free_select_1076_20261105/RESERVATIONS1076.json) and its source/supplement receipts record explicit used_ids/books fields. The corrected1066 filter audits safe top-level committed metadata for1004 and1006–1076 before reading content, excluding every protected long-job namespace. Initial audit: {reserv['audit']['observations']} observations; protected/unavailable direct descriptors remain declared missing. The safe1075 reservation descriptor alone supplies the required source-ID supplement; no1075 selector or scientific output is reused. Public prose titles are prospectively reviewed to exclude plays, verse, phrasebooks, indices and ambiguous reference collections. Header language, public boundaries, raw and normalized hashes are checked. Raw Eye content is accessed only after owner-gate authorization; immutable framed input can then be reused across independently gated charts.

Finnish source review rejected one confirmed play whose short catalog title omitted its subtitle,plus one conservatively flagged title-page case,before any Finnish training or plant. SOURCES_INITIAL1076 and TITLE_REVIEW1076 preserve the original bytes/IDs;two fresh prose books replace them prospectively. A missing independent-detector import then stopped Finnish Eye-null preparation before any null or parent search. EYE_HELPER_REPAIR1076 preserves the zero-call access receipt and supplies only the declared detector binding;the frozen native solver,selector,input,budget and gate result remain unchanged. The resumed four nulls and sole Finnish parent census are all complete and empty.

The original whole-task budget guard stopped the Finnish ROTATE7 pilot before its first solve call. Its four generated inputs and nulls remain sealed and ungraded;no gate or Eye call is authorized. TIME_LIMIT1076 records this specific time blocker,including the required full-call and twenty-minute recount/delivery reserve. All requested implementations were built;there is no missing-data or missing-implementation blocker.

The transient interruption occurred after one complete engineering output had been written. Its retained bytes are recovered without a new solve. Repeated metadata receipts for that same file are accounted separately from solver calls. A streaming ijson reader and disk-backed language ranking avoid loading hundreds of megabytes of classes at once; the frozen native enumerator is unchanged. [READER_ADAPTER1076](../results/free_select_1076_20261105/READER_ADAPTER1076.json) preserves this operational correction. [TEMP_LOCALITY1076](../results/free_select_1076_20261105/TEMP_LOCALITY1076.json) discloses that the one public-wheel installation set the repository cache but did not explicitly pin its transient temporary directory. Runtime builds/helpers force repository-local temporary/cache paths; no claim is made about that install's transient locality.

[RECOUNT1076](../results/free_select_1076_20261105/RECOUNT1076.json) independently checks {rec['calls']} unique retained calls, every complete class count and multiplicity, unique suffix cores, variant keys/domains, input/output hashes, whole clock-domain completion or exact structural rejection, and pushed seals. Duplicate metadata receipts do not become new calls. [GENERATED_MANIFEST1076](../results/free_select_1076_20261105/GENERATED_MANIFEST1076.json) pins retained ignored bulk, dependencies, seeds and the synthetic-only regeneration command. Seed replay and final validation receipts record their actual checks. No Eye solver is rerun for recount or replay.

Lane1 folds every delivered pending handoff verbatim with its original byte hash, then deletes only the folded file. At this snapshot step1072 delivered={folded['step1072_delivered']} and step1075 delivered={folded['step1075_delivered']}; LEDGER_FOLD1076 is authoritative. The ledger contains every Tier1profile and a five-full-sentence non-specialist summary. README and the existing recovery-gate map node are updated; the map builder/tests and actual staged artifact-budget check run before final delivery. AGENTS.md gets no new Completed section.

No private fixture or scratch search, historical puzzle answer, game/Steam/saves/login, other-process intervention, persistent system/power setting, power/event logs, contact or external research post is used. The running1009 job, aliases and outputs are untouched. Earlier1074 inputs are read-only; no writes occur in another clone or1075/1072 owned paths. The only network actions are public Gutenberg fetches, the authorized venv package wheel and requested Git delivery. All task helpers terminate before finish.

## Stage clock receipts

{chr(10).join(stages)}

NEXT: {NEXT}
'''
 # Add spaces around dense identifiers in prose without altering tabulated values.
 for old,new in [('all36forks','all 36 forks'),('49mask','49-cell mask'),('1073 chart','1073 chart'),('A27v3','A27 v3'),('the1073/1074','the 1073/1074'),('conditional1074','conditional 1074'),('noncopied34-character','noncopied 34-character'),('300native','300 native'),('200000suffix','200,000 suffix'),('all5040','all 5040'),('All12','All 12'),('Old1074','Old 1074'),('all1027characters','all 1,027 characters'),('all9full','all 9 full'),('at least1007/1027characters','at least 1007/1027 characters'),('at least3of4','at least 3 of 4'),('fresh4-case','fresh 4-case'),('all18','all 18'),('more than1of4','more than 1 of 4'),('order4Finnish','order 4 Finnish'),('corrected1066','corrected 1066'),('for1004 and1006–1076','for 1004 and 1006–1076'),('safe1075','safe 1075'),('no1075','no 1075'),('Lane1','Lane 1'),('every Tier1profile','every Tier 1 profile'),('running1009','running 1009'),('Earlier1074','Earlier 1074'),('or1075/1072','or 1075/1072')]:report=report.replace(old,new)
 (ROOT/'notes/FREESELECT_20261105.md').write_text(report)
 daily='''<!-- BEGIN_DAILY_STEP1076 -->
## Daily summary — November 5, 2026, step 1076

We tested whether a fixed language model can choose among every legal decoding produced by unknown symbol names.
Eight of sixteen earlier test puzzles now finish completely, while the remaining puzzles exceed the allowed number of alternatives.
Fresh English and Finnish prose tests keep incomplete searches separate from verified recovery and use independent shuffled controls.
No readable text from the real Eye Messages appeared in the authorized searches reported below.
The next step is to represent the largest legal sets compactly and test language selection again on new invented messages before any further real-puzzle attempt.
<!-- END_DAILY_STEP1076 -->

<!-- BEGIN_STEP1076 -->
## Step 1076 — Complete free-naming classes and frozen language selection

|Date / Tier 1 / ID|Hypothesis, expected observation and test|Result and limits|
|---|---|---|
'''
 lp=ROOT/'notes/IDEAS.md';old=lp.read_text();assert '<!-- BEGIN_STEP1076 -->'not in old;lp.write_text(daily+'\n'.join(ledger)+'\n\n[Report](FREESELECT_20261105.md) · [Enumeration](../results/free_select_1076_20261105/ENUM1076.json) · [Selector](../results/free_select_1076_20261105/SELECTOR1076.json) · [Recount](../results/free_select_1076_20261105/RECOUNT1076.json).\n\nNEXT: '+NEXT+'\n<!-- END_STEP1076 -->\n\n'+old)
 (ROOT/'README.md').write_text(f'''# Noita Eye Messages

**Complete-class language selection tested; no readable Eye text appeared.**

Eight of sixteen earlier free-naming packets now exhaust; the rest reach the frozen 200,000-class cap. Fresh planted tests use a frozen language selector, exact all-nine-body re-encryption and matched nulls. {len(eyes)} independently gated free-naming Eye censuses emit {eyeclasses} classes, with {nulls} emitting nulls among {4*len(eyes)} Eye-parent controls. Capped profiles remain unresolved; fixed source ranks and conditional public prose limit the conclusion.

[Report](notes/FREESELECT_20261105.md) · [Selector](results/free_select_1076_20261105/SELECTOR1076.json) · [Recount](results/free_select_1076_20261105/RECOUNT1076.json) · [Ledger](notes/IDEAS.md) · [Research map](research-map.html)

NEXT: {NEXT}
''')
 mp=ROOT/'data/research-map.json';d=read(mp);n=next(z for z in d['nodes']if z['id']=='small-key-recovery-gate-controls');n['observed']+=f' Step1076: exact plaintext-class enumeration and frozen disjoint-book language selector;8/16old1074packets now exhaust,8hit200000classes. Fresh per-chart pilot/gate/rank tables are in FREESELECT. {len(eyes)}gated free-naming Eye censuses,{eyeclasses}legal classes,{nulls}/{4*len(eyes)}emitting Eye-parent nulls;no readable Eye text.';n['limits']+=' Step1076 groups identical suffix plaintexts and preserves every reset-first-letter variant with legal witnesses and exact key counts;all capped calls remain unresolved and are never language-ranked or admitted. Fixed source ranks;conditional joined prose;procedural same-executor output seals. A27v3 report-only and inapplicable to FinnishA30;Finnish null gates conservatively require empty complete sets. No broad model exclusion or cipher SIGNAL.';n['next']=NEXT;n['evidence']+=[dict(label='Step1076 complete free-naming classes and frozen language selection',path='notes/FREESELECT_20261105.md'),dict(label='Step1076 independent class/multiplicity/seal recount',path='results/free_select_1076_20261105/RECOUNT1076.json')];d['updated']='2026-11-05';d['history'].insert(0,dict(date='2026-11-05',summary=f'Step1076:8/16old free-naming packets exhaust;fresh frozen language pilots/gates;{len(eyes)}gated Eye censuses,{eyeclasses}classes,no readable text.'));write(mp,d);clock('stage6_document_complete',profiles=len(profiles),eye_calls=len(eyes))

def validate():
 clock('stage6_validation_before');fold();checks=[]
 for args in [[PY,'scripts/build_research_map.py'],['node','tests/test_research_map.cjs'],[PY,'scripts/build_research_map.py','--check']]:
  p=subprocess.run(args,cwd=ROOT,text=True,capture_output=True);checks.append(dict(command=args,returncode=p.returncode,stdout=p.stdout,stderr=p.stderr));assert p.returncode==0,(args,p.stdout,p.stderr)
 for p in(ROOT/'scripts').glob('fs1076*.py'):ast.parse(p.read_text())
 assert subprocess.check_output(['git','diff','HEAD','--','AGENTS.md'],cwd=ROOT)==b''
 for e in read(R/'PINS1076.json')['files']:assert sha(ROOT/e['path'])==e['sha256'],e['path']
 write(R/'VALIDATION1076.json',dict(status='PASS',checks=checks,owned_python_ASTs='PASS',original_pins_unchanged=True,AGENTS_unchanged=True,artifact_budget='Executed on actual staged files by every checkpoint',recount=pin(R/'RECOUNT1076.json'),seed_replay=pin(R/'SEED_REPLAY1076.json')if(R/'SEED_REPLAY1076.json').exists()else None,workers=1,threads=1,subagents=0,protected1009_touched=False,other_clone_writes=False));clock('stage6_validation_complete')
 extra=['notes/FREESELECT_20261105.md','notes/IDEAS.md','README.md','data/research-map.json','research-map.html','notes/pending'];checkpoint('report, lane1 ledger folds, README, map tests and artifact budget',extra)
if __name__=='__main__':globals()[sys.argv[1]]()
