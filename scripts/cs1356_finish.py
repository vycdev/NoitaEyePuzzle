"""Close the stopped CONFSEL1356 screen; preserve fresh answer seals."""
from cs1356_common import *
NEXT='Build exact coupled row-and-name confidence tests on the eight development states, starting with the strongly supported w move that single-row tests miss.'

def audit():
    clock('closeout_audit_before');f=read(R/'FREEZE.json');s1=read(R/'STAGE1.json');assert s1['status']=='STOP'
    for receipt in f['pins']+[f['confidence_binary']]:assert pin(ROOT/receipt['path'])==receipt
    for receipt in read(R/'FRESH_GENERATION_FREEZE.json')['pins']:assert pin(ROOT/receipt['path'])==receipt
    old=read(R/'STAGE0_AB.json')
    assert pin(G/'search')==old['binary'] and pin(G/'refill')==old['refill']
    for row in old['certificates']:
        assert pin(ROOT/row['receipt']['path'])==row['receipt'] and pin(ROOT/row['saved']['path'])==row['saved']
    seals=read(R/'STAGE1_SEALS.json');journals=[]
    paths=[R/'CHILDREN.jsonl',R/'WORKERS.jsonl']
    paths += [G/'workerroots'/s['tag']/'results/confsel_1356_20261117/CHILDREN.jsonl' for s in f['development_states']]
    for path in paths:
        lines=[json.loads(line) for line in path.read_text().splitlines()];launches=[v['pid'] for v in lines if v['event']=='launch'];reaps=[v['pid'] for v in lines if v['event']=='reap'];assert sorted(launches)==sorted(reaps)
        active=0;maximum=0
        for v in lines:
            active+=1 if v['event']=='launch' else -1;maximum=max(maximum,active);assert 0<=active<=2
        assert active==0;journals.append(dict(path=str(path.relative_to(ROOT)),launches=len(launches),all_reaped=True,maximum_active=maximum))
    support=[]
    for seal in seals['rows']:
        assert pin(ROOT/seal['selection']['path'])==seal['selection'];d=read(ROOT/seal['selection']['path']);assert d['exact_status']=='OPTIMAL' and int(round(d['best_bound']))==d['objective'];assert len(d['B'])==16 and len(d['N'])==13
        path=G/'workerroots'/seal['tag']/'generated/cs1356/outputs'/(seal['tag']+'_CONFIDENCE.json');conf=read(path);assert conf['status']=='EXHAUSTIVE';support.append(dict(tag=seal['tag'],prefix_hits=d['prefix_matches'],conflicts=d['prefix_conflicts'],counterfactual_legal_rows=sum(r['legal_candidates'] for r in conf['rows']),exact_support_optimum=True,seconds=seal['seconds']))
    # Own new answers are hash-checked only, never parsed after generation.
    fresh=read(R/'FRESH_INPUTS.json')
    for row in fresh['rows']:
        assert pin(ROOT/row['input']['path'])==row['input']
        if 'answer' in row:assert pin(ROOT/row['answer']['path'])==row['answer']
    null=read(G/'inputs/fresh_null_en.json');matched=read(G/'inputs/fresh1_en.json')
    for cr,ct,mc in zip(null['crib'],null['ciphertext'],matched['ciphertext']):
        k=next(i for i,x in enumerate(cr) if x is None);assert ct[:k]==mc[:k] and sorted(ct[k:])==sorted(mc[k:]) and all(x!=y for x,y in zip(ct,ct[1:]))
    # Independently recheck the final fresh-source exclusion sets, including all
    # title aliases exposed by the1351 source metadata. Never open its answers.
    works=read(R/'SOURCE_AUDIT.json')['works'];extra=read(G/'inputs/external_rowgate_1351_20261117_SOURCES.json')
    def walk(x):
        if isinstance(x,dict):
            yield x
            for v in x.values():yield from walk(v)
        elif isinstance(x,list):
            for v in x:yield from walk(v)
    import cs1356_fresh as sources
    frozen=list(works)+[d for d in walk(extra) if 'id' in d and 'title' in d]
    for b in read(R/'FRESH_SOURCES.json')['books']:
        assert all(b['id']!=v['id'] and sources.norm(b['title']) not in {sources.norm(t) for t in [v['title'],*v.get('title_aliases',[])]} for v in frozen)
        assert not {int(x) for x in b['PG_aliases']}&{int(x) for v in frozen for x in v.get('aliases',v.get('PG_aliases',[]))}
        assert all(b['normalized_body_sha256']!=v.get('normalized_body_sha256') for v in frozen)
    dump('AUDIT',dict(status='PASS',selector=support,children=journals,maximum_numerical_workers=2,numerical_threads_per_worker=1,all_children_reaped=True,source_works=len(works),fresh_answers_still_sealed=True,fresh_null_prefix_multiset_no_double_check=True,Stage2_not_run='Stage1STOP; no en0/en1/1350freshEN or null LNS/control call',Stage3_not_run='Stage1STOP; all four fresh plants plus matched null remain sealed',Eye_access=False,forbidden_paths_opened=False,other_clone_writes=False,remaining_1350_finnish_answer_unopened=True,preparation_incidents=['Public www Gutenberg503 and mirror missing metadata headers; provider RDF supplied title/language without changing prose body.','First tiny fixture had no feasible1row/3name cover; replaced before freeze by a guaranteed-feasible1row/2name perturbation. All three independent exhaustive checks then passed.','Initial two worker copies lacked execute mode; both exited before a native research launch. Task-local execute bits corrected; eight toy exports passed; frozen selector bytes unchanged.'],awake_seconds=clock('closeout_audit_after')))
    dump('STAGE2',dict(status='NOT_RUN_STAGE1_STOP',selector=dict(en0='0 attempted of3',en1='0 attempted of3',fresh_English_development='0 attempted of2'),control=dict(en0='0 attempted of3',en1='0 attempted of3',fresh_English_development='0 attempted of2'),null='NOT_RUN',certification_counts=None,no_zero_failure_claim=True,required_rule=f['stage1_go']))
    dump('FRESH_HANDOFF',dict(status='HELD_STAGE1_STOP',do_not_run_under_current_direction=True,reason='Selector contains all wrong rows/names in0/8 and loses to frozen1350v2mean recall; Stage2 and Stage3 GO rules failed before any new decode attempt.',protocol=pin(R/'FREEZE.json'),generation=pin(R/'FRESH_GENERATION_FREEZE.json'),sealed_inputs=pin(R/'FRESH_INPUTS.json'),pending_tags=[v['tag'] for v in fresh['rows']],conditional_worker_hours=5*2400/3600,conditional_two_worker_wall_seconds=3*2400,job_requested=False,lane3_job_line=None,tracked_row=False))


def report():
    clock('report_before');s=read(R/'STAGE1.json');f=read(R/'FREEZE.json');m=s['metrics'];lines=[]
    for r in s['rows']:
        x=r['selected'];b=len(r['wrong_rows'])-len(r['missed_rows']);n=len(r['wrong_names'])-len(r['missed_names']);miss=[]
        for d in r['row_diagnosis']:
            if not d['selected']:miss.append(('SPACE' if d['letter_name']==' ' else d['letter_name'])+f" {d['known_uses']}/{d['matched_constraint_count']}")
        lines.append(f"|{r['tag'].replace('_r716','')}|{b}/{len(r['wrong_rows'])}|{n}/{len(r['wrong_names'])}|{'; '.join(miss) or 'none'}|")
    sec=clock('report_checkpoint');au=read(R/'AUDIT.json');candidates=sum(r['counterfactual_legal_rows'] for r in au['selector'])
    text=f'''# CONFSEL — step 1356, November 17, 2026

**No: this exact support selector fails the required power check. Its block contains every wrong move and name in 0/8 states, against 2/8 for the frozen 1350 rule.** Only the two saved-certificate replays produced readable synthetic English. Stage 2 LNS and Stage 3 fresh validation **did not run under the explicit STOP rule**; these are unattempted stages, not capped or failed decoding runs. The Eye puzzle input was untouched.

Correctness **PASS**: byte-identical 1298 `a90c4657…4540fba` and 1350 refill `11babad3…697a`; saved oracle 1022/1027 and blind v2 1026/1027 certificates reproduce key/text/score and all-nine physical replay, including rebuilt-refill fixed-key replay. Six saved EN states reproduce 539,540,540,839,662,833 correct; the two graded 1350 fresh EN development outputs reproduce 552,772. Three seven-card checks exhaust 131 legal rows per letter and all 70 candidate blank blocks: score maxima, joint optimum and tie-breaking match independent enumeration. Public mirror metadata/header issues and executable-copy preparation were corrected before any successful development selection; receipts preserve the incidents.

The family stays L1249 (identity/3-cycle/two disjoint swaps), 29 cards, 27 letters including space, readers floor(29x/27), reset per message; emit then pull from (T_x[r]+1) mod 29. All nine supplied prefixes total 449/1027. The selector exhausts each legal single-row counterfactual with other rows/names fixed, measures exact prefix naming-assignment regret, then jointly maximizes weak-support scores while covering every violated backward prefix path. All eight optimizations prove their objective bound. This cover is an exact **necessary** correction condition, not proof that a prefix-consistent completion exists. It uses no planted answers, suffix language score or other run. Freeze committed `72e66ead9`; all eight blocks sealed at `5e4b4d366` before grading.

The cut is **16 rows/13 names**, the largest demonstrated total blank block from 1350. Its separate 19-row/9-name demonstration does not establish 19/13. Control: literal 1350 v2's first ranked 12-row block, with its original 27–29-name closure; this control has a larger name allowance and is not size-matched. Random: 1,024 independent blocks per state of exactly 16/13. Mean recall (moves/names; equal-weight combined): **selector {m['selected']['row_recall']:.2%}/{m['selected']['name_recall']:.2%}; {m['selected']['combined_recall']:.2%}**, v2 **{m['v2']['row_recall']:.2%}/{m['v2']['name_recall']:.2%}; {m['v2']['combined_recall']:.2%}**, random **{m['random_same_size']['row_recall']:.2%}/{m['random_same_size']['name_recall']:.2%}; {m['random_same_size']['combined_recall']:.2%}**. Required: ≥3/8 complete blocks including an en0/prior-fresh state, and beat both controls. Observed: **0/8**, including **0/5** harder states.

Missed-move notation is **letter known-prefix uses / matched prefix constraints whose backward path uses it**. Full name misses, conflict counts, gains and support are in STAGE1.json.

|Development state|Wrong moves selected|Wrong names selected|Missed moves: uses/support|
|---|---:|---:|---|
{chr(10).join(lines)}

Why it fails: unused prefix letters q/v/x/z cannot be distinguished by prefix evidence; their rows have 756 legal counterfactuals. Conversely, the en1 **w** move appears 13 times and lies on 388–424 matched constraints. Even its best different row loses 34–35 matches, so the selector wrongly protects it. Missed en1 names 3/12 have 15–17 direct matches and zero assignment regret. Thus wrong moves and names can mutually support the current prefix fit; independent counterfactual confidence does not expose their joint error. Prior fresh0 has 19 wrong rows/15 wrong names, so neither demonstrated blank envelope can contain its entire planted error set. This is a limitation of this selector and cut, not a family exclusion or plaintext-uniqueness result.

LNS versus control: **en0 not run (3 starts/arm), en1 not run (3), prior fresh EN not run (2)**. The 1350 null was not run under this method; no new null readability claim. Four new unused-work plants (2 EN/2 FI) and one shuffled-suffix null were prepared before selection, checked by ID/title/provider alias/normalized-body hash across all named lineages and lane2 1348/1351 freezes, and sealed. Four independent known-key round trips pass. All fresh answers stay sealed; FRESH_HANDOFF.json is **HELD_STAGE1_STOP**, not a job request, with conditional 3.333 worker-hours / 7,200 two-worker wall seconds for 1200+1200 seconds per case.

|Date|Step|Solver|Family version|Known letters needed|Budget / tracked result|
|---|---|---|---|---|---|
|2026-11-17|1356|Exact counterfactual/support cover + planned 1350 refill|L1249 p29,A27; supplied readers; unknown names/moves|449/1027; no new qualifying row|240s confidence cap/state + exact optimizer; actual4.4–5.7s/state; 0/8 complete blocks; later900s/arm not run|
|2026-11-17|1350|Exact refill + unchanged1298 full-budget v2|Same practice proxy|449/1027; no qualifying fresh row|900s/arm; saved EN2/6 vs0/6; fresh1/3 partial|

Start **2026-11-17T05:10:43Z**; report **{sec:.1f}/14400 measured awake seconds**. {candidates:,} legal row counterfactuals exhaust across the eight states. At most two single-thread numerical workers; every child timed and reaped; all launches above6GiB free. New bulk/cache/temp stays in generated/cs1356/; no other clone writes, protected run/private data, remaining 1350 Finnish answer, Eye fit, owner-gate change or new recovery credit. Compact checks, bounds, source audit, seals, regeneration and bulk hashes: results/confsel_1356_20261117/.

NEXT: {NEXT}
'''
    (ROOT/'notes/CONFSEL_20261117.md').write_text(text)
    dump('REPORT',dict(answer='STOP: exact support selector0/8completeerrorblocks; no new decode attempt',metrics=m,containment=dict(selector=0,v2=2,random=sum(r['random_same_size']['all_wrong_contained'] for r in s['rows'])),stages=dict(stage0='PASS',stage1='STOP',stage2='NOT_RUN_STAGE1_STOP',stage3='NOT_RUN_STAGE1_STOP'),readable='Only authorized saved synthetic certificate replays',tracked_row=False,next_task=NEXT,awake_seconds=sec))


def ledger():
    clock('ledger_before');p=ROOT/'notes/IDEAS.md';text=p.read_text();folded=[]
    for file in sorted((ROOT/'notes/pending').glob('*_IDEAS_ROWS.md')):
        receipt=pin(file);body=file.read_text();text+='\n\n'+body.strip()+'\n';file.unlink();folded.append(receipt)
    dump('LEDGER_FOLD',dict(utc=utc(),folded=folded,pending_rows_deleted_after_fold=True))
    summary='''<!-- BEGIN_DAILY_STEP1356 -->
## Daily summary — November 17, 2026, step 1356

We tested whether the supplied parts of practice messages reveal which moves and card names need replacing.
The new method covered every wrong move and name in none of eight saved English searches, so the planned repair runs stopped at the required checkpoint.
It covered about eighty-one percent of wrong moves and sixty-three percent of wrong names, beating random choices but falling below the earlier rule overall.
Only the saved certificate replays produced readable synthetic English, and the real puzzle stayed untouched.
Four new practice messages and a shuffled control remain sealed, and the next task is to test moves and names together when their current mistakes support each other.
<!-- END_DAILY_STEP1356 -->

<!-- BEGIN_CONFSEL1356 -->
## Step 1356 — CONFSEL

|Date / Tier1 / ID|Hypothesis and expected observation / test|Result and numerical scope|
|---|---|---|
|2026-11-17 /1356-CORRECT|Rebuild pinned practice solvers, reproduce saved certificates/counts and verify exact selector arithmetic.|PASS: byte-identical1298/refill; oracle1022 and v21026 legal replay; all8 development counts;3tiny exhaustive catalogue/70block checks;4sealed fresh round trips. [Report](CONFSEL_20261117.md).|
|2026-11-17 /1356-SELECT|Exact weak-prefix-support selection jointly erases all wrong move/name assumptions.|NOTHING / STOP:16rows+13names contains all errors0/8, vs frozenv22/8; move/name mean81.17%/63.09% vs79.95%/93.75%, random61.59%/44.53%; combined72.13% vs86.85%/53.06%. No family exclusion; support cover necessary only.|
|2026-11-17 /1356-LNS-FRESH|Passing selector recall enables paired refills and bilingual fresh validation.|NOT_RUN_STAGE1_STOP: en0/en1/prior-freshEN LNS and controls unattempted, null unattempted;4new plants+null sealed. No qualifying tracked row, Eye run, gate change or recovery credit; conditional fresh protocol held,3.333worker-hours, no job requested.|

NEXT: Build exact coupled row-and-name confidence tests on the eight development states, starting with the strongly supported w move that single-row tests miss.
<!-- END_CONFSEL1356 -->

'''
    assert '<!-- BEGIN_DAILY_STEP1356 -->' not in text and '<!-- BEGIN_CONFSEL1356 -->' not in text
    p.write_text(summary+text)
    r=subprocess.run([PY,'scripts/build_research_map.py'],capture_output=True,text=True,timeout=120);assert r.returncode==0,r.stdout+r.stderr
    t=subprocess.run(['node','tests/test_research_map.cjs'],capture_output=True,text=True,timeout=120);assert t.returncode==0,t.stdout+t.stderr
    dump('MAP_CHECK',dict(status='PASS',build_output=r.stdout,tests=t.stdout,awake_seconds=clock('ledger_after')))


def manifest():
    clock('manifest_before');rows=[]
    for path in sorted(G.rglob('*')):
        if path.is_file():rows.append(pin(path))
    dump('BULK_MANIFEST',dict(files=rows,total_bytes=sum(r['bytes'] for r in rows),scope='Only generated/cs1356; own sealed answers hashed without parsing; no other clone or protected namespace traversal.'))
    dump('REGENERATION',dict(commands=["PY=/Users/vycdev/eyeloop/venv/bin/python; $PY -B scripts/cs1356_common.py stage0ab","$PY -B scripts/cs1356_fresh.py reserve; $PY -B scripts/cs1356_fresh.py generate","$PY -B -c \"import sys;sys.path.insert(0,'scripts');from cs1356_common import *;timed(['clang++','-O3','-std=c++17',ROOT/'scripts/cs1356_confidence.cpp','-o',G/'confidence'],'build_confidence',120)\"","$PY -B scripts/cs1356_stage1.py tiny_check; $PY -B scripts/cs1356_stage1.py freeze","$PY -B scripts/cs1356_export_check.py; $PY -B scripts/cs1356_stage1.py select_all; $PY -B scripts/cs1356_stage1.py grade_all","$PY -B scripts/cs1356_finish.py"],before_commands='Create generated/cs1356/{tmp,cache,inputs,outputs,answers,books,workerroots} and fresh task-local START.json; historical receipts never overwrite. Replays use explicitly named authorized development data and public source pins. Do not rerun stopped later stages or unseal1350fresh3_fi.',dependencies=['Apple clang++ C++17 -O3','Python3.12','numpy','scipy','ortools'],seeds='FRESH_GENERATION_FREEZE.json; FREEZE.json; SELECTOR_CHECK.json',clock='monotonic, never sleeping Mac; four-hour task cap',owned_paths=['generated/cs1356','results/confsel_1356_20261117','scripts/cs1356_*','notes/CONFSEL_20261117.md','notes/IDEAS.md; fold notes/pending/*_IDEAS_ROWS.md; rebuild research-map.html'],max_workers=2,numerical_threads=1))

if __name__=='__main__':
    audit();report();ledger();manifest();dump('CLOSE',dict(status='STOP_STAGE1',awake_seconds=clock('close_before_commit'),hard_cap_seconds=14400,all_children_reaped=True,fresh_answers_sealed=True,no_fresh_job_requested=True,next_task=NEXT));checkpoint('close stopped selector study, ledger and checks',extra=['scripts/cs1356_finish.py','notes/CONFSEL_20261117.md','notes/IDEAS.md','notes/pending','research-map.html'])
