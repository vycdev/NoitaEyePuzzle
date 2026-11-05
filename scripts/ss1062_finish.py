"""Publish only this lane's compact handoff and final bookkeeping."""
from ss1062_common import *
import ast

def polish_report(text):
    # Add prose spacing without touching hashes,paths,status IDs or model names.
    text=re.sub(r"\ba ([0-9a-f]{63})\b",r"a\1",text)
    text=text.replace("an81-card","an 81-card")
    text=re.sub(r"\b(The|the|all|and|in|at|of|each|Both|both|after|before|by|to|no|or|on|for|with)(?=\d)",r"\1 ",text)
    nouns='awake|measured|minute|minutes|worker|workers|cell|cells|label|labels|times|sites|site|characters|character|letters|letter|count|counts|window|windows|marks|mark|space|SPACE|copied|copy|copies|joins|join|canonical|legal|ordinary|possible|glyphs|glyph|plants|plant|fresh|full|reduced|conditional|control|controls|truths|truth|fault|faults|wrong|identical|primary|independent|native|phase|pilot|output|outputs|source|sources|key|keys|word|words|whole|for|per|of|and|with|as|to|search|seconds|exact|supplied|positive|positive|root|readable|text|texts|reset|components|qualifying|one|first|separate'
    text=re.sub(r"\b(\d[\d,.]*)(?=(?:"+nouns+r")\b)",r"\1 ",text)
    for a,b in {'P1gate':'P1 gate','P1supports':'P1 supports','P1native':'P1 native','FOLD4starts':'FOLD4 starts','20,169keys':'20,169 keys','1062xxxxxxseeds':'1062xxxxxx seeds','cap. Sources':'cap. Sources','FAILED_CONTROLunchanged':'FAILED_CONTROL unchanged','PILOT_PASSunchanged':'PILOT_PASS unchanged'}.items():text=text.replace(a,b)
    return text

def main():
    clock('closeout_documentation_before')
    audit=read(R/'RECOUNT1062.json');facts=read(R/'FACTS1062.json');pilot=read(R/'P1_PILOT1062.json');foldpilot=read(R/'FOLD_PILOT1062.json');gate=read(R/'FOLD_GATE1062.json');eye=read(R/'FOLD_EYE1062.json');controls=read(R/'FOLD_CONTROLS1062.json')
    assert audit['status']=='PASS' and foldpilot['status']=='PILOT_PASS' and gate['status']=='GATE_PASS' and eye['status']=='EYE_EMPTY'
    # Late equality/preservation checks cannot select,change or regrade a solver.
    pins=[]
    f=read(R/'P1_PILOT_FREEZE1062.json')
    for item in f['code']+[f['binary'],f['model'],f['table']]:
        assert sha(ROOT/item['path'])==item['sha256'];pins.append(item)
    old=read(ROOT/'results/language_naming_1013_20261104/MODELS1013.json');expected=next(m for m in old['models'] if m['A']==27)['sha256'];assert f['model']['sha256']==expected
    source_checks=[]
    for b in read(R/'SOURCE_PREFLIGHT1062.json')['books']:
        raw=G/f'books/pg{b["book"]}.txt';norm=G/f'books/A27_{b["book"]}.txt'
        assert sha(raw)==b['raw_sha256'] and sha(norm)==b['normalized_sha256']
        assert hashlib.sha256(norm.read_text().replace(' ','').encode()).hexdigest()==b['collapsed_sha256'];source_checks.append(b['book'])
    python_files=list((ROOT/'scripts').glob('ss1062_*.py'))
    for p in python_files:ast.parse(p.read_text())
    write(R/'FINAL_VALIDATION1062.json',dict(status='PASS',python_ast_files=len(python_files),unchanged_p1_frozen_pins=pins,
       exact_historical_order5_sha256=expected,source_hash_checks=source_checks,historical_preservation=audit['preserved_historical_pins'],
       independent_probability_recount=pin(R/'PROBABILITY_RECOUNT1062.json'),all_witness_replay=pin(R/'RECOUNT1062.json'),
       check_timing='Order5byteidentity compared after pilot generation,before final grading/delivery;the regenerated model itself and unchanged1013equations were frozen/pushed before all pilot plants. No setting changes or retrospective control promotion.'))
    note=ROOT/'notes/SPECIAL_SYMBOL_20261105.md';s=note.read_text()
    s=s.replace('Research is in progress. Start', '**No readable Eye text appeared. P1 gains no recovery from the mark cribs; fresh FOLD4 passes its pilot/gate exactly, then has no legal Eye key.** Start')
    s=s.replace('Pilot, gate, Eye and FOLD4 results will be appended after their frozen stages finish.', '''All24outputs are sealed before evaluator reveal. The pilot finishes at **10:23:29.567724Z /67.926awake minutes**.

|P1 arm|Owner passes|Exact texts|Null legal emissions|
|---|---:|---:|---:|
|24letters in E1/W1, no mark information|0/4|0/4|0/4|
|Same48letters plus14space-after cribs|0/4|0/4|0/4|
|0letters plus14space-after cribs|0/4|0/4|0/4|

**MARKS_NO_GAIN.** Every positive LDS call caps as UNKNOWN without a complete key/text; none is a family exclusion. No P1 gate or Eye plant/run is started, and no request draft is needed: the task's pilot prerequisite fails. Stage3/4 not-authorization receipts name that rule precisely. Four post-reveal provenance audits independently confirm all56marks correspond to exact public punctuation boundary offsets.

The order5model regenerates to the exact historical1013/1019 hash **a859a9ba10d5408cb17aa4693ccf0d4d45f4da69af7fefee1d948f890bc0f1be**. This preservation equality is checked after generation; the actual model and scientific equations were already frozen before plants. No model choice, source choice, budget or success rule changes after generation.

## Stage5: fresh FOLD4 qualification and single Eye census

FOLD4 starts at **10:23:54.965526Z**, after the marks pilot stops, well before the2:40start limit. The scientific decoder is the unchanged1061 FOLD4 recipe: emitD[3a], pullT_a composed withC whereC(i)=i+1mod83, T_0identity and T_a(a>0)the two unit-stride swaps; all bodies resetD[i]=i+q. Numeric labels, letter naming and reset translation are fixed/paid as before. Complete action-table enumeration reconfirms **20,169canonical keys**, including the(u,v)~(u+3v,-v)quotient. This is fresh qualification, never retrospective restoration of1061's FAILED_CONTROL receipt.

**12fresh reduced complete key-and-text sets** agree with an independent exhaustive forward source-word/key enumerator and a second literal whole-deck native census. Three fault classes are detected: wrong move/turn order9/12, missing reset9/12, ignored final observed label12/12. Critically, **all9wrong-order differences have identical key sets but different text-witness sets**; key-only comparisons would miss every one. Ignored-tail faults also have4key-only misses. **4full-size supplied-key truths /4,108characters** independently re-encrypt exactly. A full-domain price including the independent check forecasts5.780seconds for parent+4nulls plus the declared setup allowance; this is a measured forecast, not an upper bound.

Fresh pilot books are **PG61016/61017**, and fresh gate books are separate **PG61000/61021/61025/61029**. All six IDs and raw/normalized/collapsed hashes are disjoint from the permitted pre-task union and reserved before any plant. Sources are the frozen1061 unedited public-window law with36opening forks and18shifted34-character copies, explicit seams and no Eye49mask conditioning. Full-size planted packets each have83labels, zero doubles, all36forks and18copies. No source/key redraw occurs.

|FOLD4 stage|Exact owner recoveries|Null legal emissions|Result|
|---|---:|---:|---|
|Sealed pilot|4/4|0/4|PILOT_PASS|
|Fresh owner gate|4/4|0/4|GATE_PASS|
|Single exhaustive Eye census|0/20,169legal keys|0/4|EYE_EMPTY|

Each planted packet has exactly one legal key and one plaintext class, so exact text is required and obtained: **8,216/8,216plant characters** re-encrypt independently. All8primary and8independent results per phase are sealed before evaluator reveal. The gate is pushed in765e70aa2; the single-use Eye freeze in173e413d2. All4actual-parent null outputs are searched and pushed in40fab141e before the parent call. Every full copy span, histogram, fork, first49cells, no-double and nonidentity certificate passes. Neither a language score nor a crib reaches FOLD4; the report-only A27v3 card never selects or prunes keys.

The one parent primary census plus its independent verification both exhaust20,169keys and return **0legal texts**. The four matched actual-parent nulls also have0legal keys. No readability threshold is needed to establish the absence of a candidate. This is a finite frozen FOLD4 recipe result, not an exclusion ofA83/S83, pass-through marks, all A4ciphers or other deck machines. Empty parent and nulls supply no contrast or new cipher SIGNAL. The single Eye authorization is consumed; do not replay it.

## Stage6: independent recount, preservation and delivery

An independent direct occupancy/binomial dynamic program agrees exactly with the frozen probability polynomial; three tiny exhaustive site-subset tests also agree. It confirms **P=0.21455865030285406**. The one-sided plus-one decoy ranks are **11/201=.0547263682** for total passage length and **201/201=1** for joins. The actual18passages retain the original515summed letters; no new joined window appears.

RECOUNT1062 authenticates **72P1native phase calls** (24controls+48pilot phases), **23control witnesses /8,321re-encrypted characters**, and **6,780.096aggregate native worker seconds**. Aggregate worker time is distinct from elapsed awake time and includes controls. All24pilot selections are empty. FOLD4 authenticates **74primary calls /451,882canonical starts** and **34independent calls /445,758whole-key visits**. Every **203ordinary witness /14,301characters** and **685mutant witness /3,425characters** is independently replayed; mutant witnesses are checked under their deliberately altered rules and earn no lawful-model recovery credit. Eye witness/re-encryption counts are0/0. Closeout inherits authenticated empty-Eye input hashes without refitting or reopening those inputs for decoder work.

Scientific stages finish **10:24:51.147945Z /69.286awake minutes**. All own numerical children have returned. FINAL_VALIDATION1062 records Python syntax, exact historical model equality, all public source hashes and unchanged scientific source/receipt pins. Shared IDEAS/README/AGENTS/research-map files and other pending files are not locally edited; no research-map build runs. The lane's Tier1rows and exactly two plain-English summary sentences are in notes/pending/step1062_IDEAS_ROWS.md.

GENERATED_MANIFEST1062 binds all ignored corpora, source/evaluator/input/output packets, binaries, model assets and logs. Exact source URLs/hashes and1062xxxxxxseeds are in the freezes/receipts. Original command sequence is: `ss1062_stage0.py`; `ss1062_facts.py freeze` then `run`; `ss1062_sources.py`; `ss1062_pcontrols.py`; `ss1062_pcampaign.py freeze` then `pilot`; `ss1062_tail.py`; `ss1062_recount.py`; `ss1062_account.py`; `ss1062_finish.py`, using `/Users/vycdev/eyeloop/venv/bin/python`. Synthetic reproduction needs a new owned output directory/start clock with the pinned scientific settings; these commands are not authorization to replay consumed Eye runs.

No private fixture/scratch search, historical Eye answer, protected job content/alias/process, other-clone write, game/Steam/save/login, package/global installation, contact/external research post, unrelated-process intervention, system/power setting or event-log access occurs. Public text downloads and the requested Git pushes are the only network actions. Initial `python` was absent from the tool shell PATH; all research commands use the explicit existing venv interpreter. Every task/temp/cache/bulk write stays repository-local. Artifact-budget and whitespace checks are enforced on staged owned files before final commit/push.

NEXT: Screen an81-card encoder with28/35as fixed pass-through marks against the18copy maps, starting with its exact group constraints. New owner/orchestrator direction is required; do not start it here.''')
    note.write_text(polish_report(s))
    pending=ROOT/'notes/pending/step1062_IDEAS_ROWS.md';pending.parent.mkdir(exist_ok=True)
    pending.write_text(polish_report('''Removing the two rare symbols did not create repeated neighbors or join the copied passages, and the supplied boundary information did not help the existing decoder recover fresh test texts. A separate decoder passed its fresh recovery tests but found no legal Eye message or matched-control text, so no readable Eye text appeared.

|Tier|Step / proposal|Hypothesis and test|Result / status|Receipts|
|---|---|---|---|---|
|1|1062 / marks rarity|At least two count>=7labels omit all copied sites more often than chance; exact fixed-count/site-reassignment probability.|NOTHING:77qualifying labels,363covered/1027sites,absent28/35with7each;exactP=.21455865030285406;independent occupancyDP+3tiny exhaustive checks agree. Name-only relabeling is invariant,P=1.|notes/SPECIAL_SYMBOL_20261105.md;FACTS1062,PROBABILITY_RECOUNT1062|
|1|1062 / REMOVE|Pass-through marks do not advance a no-double encoder; delete all14and test neighbors.|UNCLEAR / NOT_REFUTED:0new adjacent doubles;REMOVE_FEASIBLE. E4/E5raw26=framed25,label28is report-only.|results/special_symbol_1062_20261105/FACTS1062.json|
|1|1062 / joins|Removing real marks improves total passage length AND window joins beyond200count/body-matched decoys'95th percentiles.|NOTHING / JOIN_NONE:515letters/0joins versus514/7;plus-one ranks11/201and201/201. All decoys use exact count-seven labels and per-body quotas. Length alone exceeds its percentile;prospective conjunction fails.|FACTS_FREEZE1062;FACTS1062|
|1|1062 / P1 controls|1019P1supports sparse post-markSPACEcribs without changing its action/search law.|PASS:12conditional reduced full-witness sets,8full truths/8216chars,4wrong sparse-crib faults;order5model byte-identical to historical. No recovery gate credit from supplied components.|P1_CONTROLS1062;P1_MODEL1062;FINAL_VALIDATION1062|
|1|1062 / P1 marks pilot|Four fresh A27plants+4nulls;paired baseline48letters,marks+48letters,marks+0letters;ANNEAL60+LDS240percall;all24outputs sealed.|NOTHING / MARKS_NO_GAIN:0/4owner recoveries in all3arms,0/12null emissions;all12positive LDS calls UNKNOWN. No P1gate/Eye/request draft. Synthetic85possibleglyphs versus Eye83support mismatch prospectively disclosed;not an81-card test or model exclusion.|P1_PILOT_FREEZE1062;P1_PILOT1062;P1_STAGE3_STATUS1062;P1_STAGE4_STATUS1062|
|1|1062 / FOLD4 fresh qualification|Complete key-and-text comparisons catch1061's missed wrong-order class before any fresh pilot.|PASS:12fresh exhaustive sets,3fault classes caught9/9/12of12;wrong-order9identical-key/different-text cases;4full supplied truths. Historical1061FAILED_CONTROLunchanged.|FOLD_CONTROLS1062|
|1|1062 / FOLD4 pilot+gate|Exhaust20,169canonical keys per packet;4fresh pilot+4nulls,then4new gate+4nulls;seal outputs before reveal.|PASS:pilot4/4exact and gate4/4exact;all8nulls0legal keys;each plant one plaintext class,8216/8216chars independently re-encrypt. Fresh reserved/hash-disjoint public books.|FOLD_PILOT1062;FOLD_GATE1062;FOLD_PILOT_FREEZE1062;FOLD_GATE_FREEZE1062|
|1|1062 / FOLD4 single Eye run|After fresh gate,search4certified actual-parent nulls first,then one full frozen20,169-key Eye census plus independent verification.|NOTHING / EYE_EMPTY:0/20,169legal keys/texts;nulls0/4;0readable Eye texts. Finite recipe only,no group-family exclusion or contrast;one authorization consumed.|FOLD_EYE_FREEZE1062;FOLD_EYE_NULL_SEAL1062;FOLD_EYE1062;RECOUNT1062|

NEXT: Screen an81-card encoder with28/35as fixed pass-through marks against the18copy maps, starting with its exact group constraints. Requires new direction; do not start here.
'''))
    now=clock('closeout_final_before_delivery')
    write(R/'CLOSEOUT1062.json',dict(status='COMPLETE',start_utc=START.isoformat(),end_utc=now['utc'],awake_seconds=now['awake_seconds'],hard_cap_seconds=12600,
       scientific_stages_finish_utc='2026-11-05T10:24:51.147945+00:00',scientific_awake_seconds=4157.147945,workers_numerical_max=2,library_threads_per_worker=1,
       all_own_search_children_returned=True,stage1=[facts['remove_verdict'],facts['join_verdict']],marks_pilot=pilot['arms'],p1_gate_and_eye='NOT_AUTHORIZED_PILOT_NO_GAIN',
       fold_pilot_exact=foldpilot['exact'],fold_gate_exact=gate['exact'],fold_eye_legal_keys=eye['legal_keys'],readable_eye_texts=0,
       generated_manifest=pin(R/'GENERATED_MANIFEST1062.json'),validation=pin(R/'FINAL_VALIDATION1062.json'),report=pin(note),pending=pin(pending),
       delivery='checkpoint stages only owned paths;artifact budget and whitespace checks must pass before commit;push origin/main with rebase on concurrent rejection;shared ledger files untouched.'))
    checkpoint('finish mark hypothesis and FOLD4 receipts, recount and lane handoff')
if __name__=='__main__':main()
