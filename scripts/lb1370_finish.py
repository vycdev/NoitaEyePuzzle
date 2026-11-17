"""Compact closeout for step1370; never launches a solver or opens fresh data."""
import runpy,sys,collections,json,hashlib,re
from pathlib import Path
N=runpy.run_path(str(Path(__file__).with_name('lb1370_run.py')))
globals().update({k:N[k] for k in ('ROOT','G','R','read','write','pin','checkpoint','clock','utc')})

def close():
    clock('stage3_or_close_before');s0=read(R/'STAGE0.json');s1=read(R/'STAGE1.json') if (R/'STAGE1.json').exists() else None
    if s0['status']!='GO':
        assert (R/'S_VARIANT.json').exists(),'Stage0 failure requires the one authorized score variant before close'
    if not (R/'STAGE2.json').exists():
        checkpoint('STAGE2',status='NOT_RUN',rule='Explicit Stage1 GO requires a returned>=1007/1027 from best-first and no such return from its paired DFS.',reason='Stage1 gate not met' if s1 else 'Stage0 gate not met',worker_seconds=0)
    s2=read(R/'STAGE2.json');success=s2['status']=='SUCCESS'
    if success:
        # Freeze the recovery procedure before a future job selects sources,
        # generates new plants and seals answers. Nothing fresh is run here.
        freeze=read(R/'PILOT_FREEZE.json')
        handoff=dict(created_utc=utc(),status='FROZEN_FUTURE_JOB_ONLY',binary=pin(G/'refill'),source=pin(ROOT/'scripts/lb1370_refill.cpp'),S=pin(R/'S_FREEZE.json'),driver=pin(ROOT/'scripts/lb1370_run.py'),decoder=s0['decoder'],margin=s0['margin'],beam_width=freeze['beam_width'],frontier_memory_bytes=freeze['frontier_memory_bytes'],priority=freeze['priority'],caps_seconds=dict(plant=1200,null=1200),model='29-card L1249; unknown names and rows; supplied readers;385/1027 known; exact all-nine physical certificate',cases=[dict(tag=f'lb1370_fresh{i}_{la}',language=la,text_seed=137010000+i,key_seed=137020000+i) for i,la in enumerate(('en','en','fi','fi'))]+[dict(tag='lb1370_fresh_null_en',matched_to='lb1370_fresh0_en',suffix_seed=137030000)],source_rule='Before generation, select2EN+2FI new public whole works; exclude provider IDs, normalized full-title aliases, provider numeric aliases, raw and normalized body hashes against current source lineages, this S training reservation and each other. Do not reuse1362 cases or any existing fresh packets. Freeze selected public source receipts and bank procedure before generating keys.',bank_rule='Identical1358 two-step banks: unchanged six prior pool restarts and frozen two-step/degenerate construction. No true rows or answer-derived row choices in the fresh bank. Record bank coverage only after all solver outputs and input-only decisions are sealed.',null_rule='Same per-message unknown-ciphertext-suffix shuffle as1370; supplied prefixes/lengths unchanged; matched EN bank; exactly1200s.',execution='At most2 single-thread timed, reaped children. Pass only input packets, S and row banks to best-first. Seal all five outputs and top-S/margin decisions before any answer reveal.',gate='>=3/4 newly planted texts returned with>=1007/1027; legal recovered and planted keys both re-encrypt all messages exactly, certifying every residual equivalence; null not returned and no readable null.',forbidden='No Eye read/hash/fit, no existing fresh packet/answer read, no1362 cases. This29-card handoff is not an actual-input authorization.',fresh_generated_or_run_here=False)
        prior=ROOT/'results/bank2_1358_20261117'
        handoff['bank_protocol']=pin(prior/'BANK_FREEZE.json')
        handoff['bank_execution_protocol']=pin(prior/'RUN_FREEZE.json')
        handoff['bank_generation_source_pins']=read(prior/'RUN_FREEZE.json')['source_pins']
        handoff['bank_pool_caps_seconds']=[1200,1200,1200,600,600,600]
        handoff['bank_pool_seeds']={f'lb1370_fresh{i}_{la}':[137040000+100*i+j for j in range(6)] for i,la in enumerate(('en','en','fi','fi'))}
        handoff['training_work_exclusions']=read(R/'S_FREEZE.json')['training']
        write(R/'FRESH_HANDOFF.json',handoff);checkpoint('STAGE3',status='FROZEN_HANDOFF',handoff=pin(R/'FRESH_HANDOFF.json'),fresh_runs=0)
    else:checkpoint('STAGE3',status='NOT_RUN',reason='Stage2 success at3/8 was not achieved; explicit gate forbids fresh handoff.',fresh_runs=0)
    # Post-seal selection diagnosis extends Stage0 to the larger pilot sets.
    # It cannot change the frozen decoder, the gate or any solver call.
    pilot_selection=[];discoveries=[]
    for row in s1.get('rows',[]) if s1 else []:
        top=read(R/('SCORE_'+row['tag']+'.json'))['topS']
        if top:
            rank=top[0]['rank']
            with (G/'outputs'/(row['tag']+'.json.texts.jsonl')).open() as f:
                for line in f:
                    if int(line.split(',',1)[0].split(':',1)[1])==rank:
                        found=json.loads(line)
                        discoveries.append(dict(tag=row['tag'],top_S_rank=rank,top_S_discovery_seconds=found['seconds'],run_end_seconds=row['native_seconds'],top_S_correct=row['top_S_correct']))
                        break
        true=N['truth'](row['plant'])['plaintext']
        h=hashlib.sha256(json.dumps(true,separators=(',',':')).encode()).hexdigest()
        score=next(v['scores']['5']['true_score'] for v in s0['selection_gap'] if v['plant']==row['plant'])
        oldscore=next(v['scores']['4']['true_score'] for v in s0['selection_gap'] if v['plant']==row['plant'])
        above=ties=oldabove=oldties=0;present=False;bestwrong=oldbestwrong=None
        with (G/'outputs'/(row['tag']+'_scores.jsonl')).open() as f:
            for line in f:
                x=json.loads(line)
                if x['text_sha256']==h:present=True;continue
                above+=x['S']>score+1e-10;ties+=abs(x['S']-score)<=1e-10
                oldabove+=x['score4']>oldscore+1e-10;oldties+=abs(x['score4']-oldscore)<=1e-10
                bestwrong=x['S'] if bestwrong is None else max(bestwrong,x['S'])
                oldbestwrong=x['score4'] if oldbestwrong is None else max(oldbestwrong,x['score4'])
        pilot_selection.append(dict(tag=row['tag'],true_rank=above+1,wrong_above=above,ties=ties,true_in_stream=present,true_S=score,margin=None if bestwrong is None else score-bestwrong,old_true_rank=oldabove+1,old_wrong_above=oldabove,old_ties=oldties,old_true_score=oldscore,old_margin=None if oldbestwrong is None else oldscore-oldbestwrong,status=read(R/('SEAL_'+row['tag']+'.json'))['status']))
    checkpoint('POST_PILOT_SELECTION',rows=pilot_selection,posthoc_diagnostic_only=True)
    checkpoint('DISCOVERY_TIMES',rows=discoveries,distinction='Discovery time is not decoder return time; margin decision uses the complete sealed run.')
    equivalents=[]
    for row in (s1.get('rows',[]) if s1 else [])+s2.get('rows',[]):
        if not row.get('plant') or not row['returned']:continue
        p=N['read'](N['packet'](row['plant'],row['tag']=='REAL_EN_a25'))
        planted=N['truth'](row['plant']);w=read(G/'outputs'/(row['tag']+'_selection.json'))['topS'][0]['witness']
        recovered=dict(q=w['q'],T=w['T'])
        for key,text in ((planted['key'],planted['plaintext']),(recovered,w['plaintext'])):
            assert N['legal'](key,p['n'],p['a']) and N['certificate'](p,key,text)
            assert N['physical'](text,key,p['n'])==p['ciphertext']
        correct=sum(x==y for a,b in zip(w['plaintext'],planted['plaintext']) for x,y in zip(a,b))
        assert correct==row['returned_correct']
        equivalents.append(dict(tag=row['tag'],correct=correct,differences=1027-correct,at_least98=correct>=1007,legal_planted_and_recovered_keys=True,exact_all_nine_reencrypt=True,every_residual_difference_cipher_equivalent=True))
    checkpoint('RETURN_EQUIVALENCE',status='PASS',rows=equivalents,method='Independent push-location replay and pull encryption/decryption of both complete legal witnesses; identical all-nine ciphertexts certify each residual difference.')
    # All historical allowed inputs and frozen model files must be unchanged.
    preserved=[]
    for rec in read(R/'PINS.json')['read_only']:
        assert pin(ROOT/rec['path'])==rec,rec['path'];preserved.append(rec['path'])
    for rec in read(R/'S_FREEZE.json')['tables']:assert pin(ROOT/rec['path'])==rec
    frozen=read(R/'PILOT_FREEZE.json')
    for field in ('binary','source','driver','S'):
        assert pin(ROOT/frozen[field]['path'])==frozen[field],field
    checkpoint('METHOD_PINS',status='PASS',binary_source_driver_and_S_freeze_preserved=True)
    oldfreeze=read(ROOT/'results/portfolio_1360_20261117/FREEZE.json')
    assert oldfreeze['threshold']==-2.46
    assert pin(ROOT/oldfreeze['accept_rule_source']['path'])==oldfreeze['accept_rule_source']
    matched=[]
    for rec in oldfreeze['pins']:
        name=Path(rec['path']).name
        if name in ('lm_en.bin','lm_en.npz','lm_fi.bin','lm_fi.npz'):
            actual=pin(ROOT/'generated/b2_1358'/name)
            assert (actual['sha256'],actual['bytes'])==(rec['sha256'],rec['bytes'])
            matched.append(actual)
    checkpoint('FROZEN1360_AUDIT',status='PASS',threshold=-2.46,tables=matched,rule_source_preserved=True)
    children=[json.loads(x) for x in (R/'CHILDREN.jsonl').read_text().splitlines()]
    launches={r['pid']:r for r in children if r['event']=='launch'};reaps={r['pid']:r for r in children if r['event']=='reap'}
    assert launches.keys()==reaps.keys() and all(r['returncode']==0 for r in reaps.values())
    live=peak=0
    for r in children:
        live+=1 if r['event']=='launch' else -1;peak=max(peak,live)
    assert live==0 and peak<=2
    native=sum(read(p)['elapsed_seconds'] for p in sorted(R.glob('SEAL_*.json')))
    manifest=[pin(p) for p in sorted(G.rglob('*')) if p.is_file() and not any(x in p.relative_to(G).parts for x in ('cache','tmp'))]
    write(R/'BULK_MANIFEST.json',dict(utc=utc(),files=manifest,regeneration='See scripts/lb1370_run.py modes init,train,rounds,fi,en_score,fi_score,selection,toy,pilot; conditional realbanks; build via scripts/lb1370_build.py and pinned clang command in PIN_AUDIT. Never rerun historical inputs in place. S public raw sources and exact hashes retained in generated/lb1370/books.',dependencies='Python3.12,numpy,Apple clang++; no additional installation',stage0_FI_seed=137000050,scope='Only task-owned generated/lb1370; all bulk ignored'))
    checkpoint('CLOSEOUT',status='COMPLETE',historical_inputs_preserved=len(preserved),S_tables_preserved=True,all_children_reaped=True,solver_children=len(launches),maximum_workers=peak,native_solver_seconds=native,stage0=s0['status'],stage1=s1['status'] if s1 else 'NOT_RUN',stage2=s2['status'],fresh_runs=0,Eye_access=False)
    report(s0,s1,s2,native)

def report(s0,s1,s2,native):
    rows1=s1['rows'] if s1 else [];rows2=s2.get('rows',[])
    search_good=[r for r in rows1 if r['tag'].endswith('BEAM') and r.get('returned_correct',0) is not None and r.get('returned_correct',0)>=1007]
    if s1 and s1['status']=='GO':answer='Best-first clears the oracle power gate; full-bank results are reported below.'
    else:answer='Best-first returns both planted texts exactly; DFS returns EN1=1,027 and FI_a=1,010 correct. Both controls pass98%, so the differential gate fails and full-bank recovery is NOT TESTED.'
    selection_post=read(R/'POST_PILOT_SELECTION.json')['rows']
    over=[r for r in selection_post if r['wrong_above']]
    selection_answer='**Selection: no across the enlarged pilot sets; newly certified alternatives outscore truth.** Both Stage0 samples rank truth first under both scores.' if over else '**Selection: truth ranks first in both Stage0 samples under both scores; S increases the gaps.**'
    lines=['# LMBEST — step1370, lane2','',f'{selection_answer} **Search: {answer}** No fresh-gate, Eye or cipher SIGNAL credit.','', '|Plant / scored wrong texts|Old4 rank / margin|New5 S rank / margin|Wrong texts above truth, old / S|','|---|---:|---:|---:|']
    for r in s0['selection_gap']:
        a,b=r['scores']['4'],r['scores']['5'];lines.append(f'|{r["plant"]} / {r["certified_wrong_texts"]:,}|{a["rank"]} / +{a["margin"]:.9f}|{b["rank"]} / +{b["margin"]:.9f}|{a["wrong_better"]} / {b["wrong_better"]}|')
    lines+=['','Margins are nats per unknown character (642 positions). Truth was added after sealing, and was absent from both streams. EN1 reuses1369; FI_a runs unchanged1369 for300s with true-plus50 rows, seed137000050. Every candidate independently re-encrypts all nine messages under a legal bank key. These finite ranks do not establish a bank-wide optimum.','', '**Score and checks.** S uses five-character conditional probabilities, recursive interpolation concentration10 and unigram alpha0.1. PG74880/74888/74896 and Finnish PG11940/36190 supply training, with IDs/numeric/title aliases checked against1351/1358 source reservations. Hashes precede grading;1360 tables/cutoff−2.46 remain unchanged. Four supplied-key controls pass36 messages/4,108 characters. Uncapped seven-card DFS/best-first/brute-force sets agree over102,966 candidates:1 text originally and15 in the less-anchored companion; top-S and native/Python scores agree.','',f'**Frozen search.** The global frontier retains exact propagated states, capped at20,000 states or256MiB of domains. Priority: mean S at decided unknown positions +0.35×decided fraction; empty mean−3.5. Branching and exact text collapse retain1369 semantics. This beam heuristic supplies no optimum/completeness guarantee. Return top-S certified text; abstain at top-two gap≤{s0["margin"]:.11f}, the largest Stage0 wrong-only gap +10⁻¹⁰. All four900s outputs were sealed before grading.','', '|Oracle plant / arm|Certified texts|Best accuracy seen|Top-S correct|Returned correct|','|---|---:|---:|---:|---:|']
    def val(x):return 'abstain' if x is None else (f'{x:,}' if isinstance(x,int) else str(x))
    for r in rows1:lines.append(f'|{r["plant"]} / {"best-first" if r["tag"].endswith("BEAM") else "DFS"} ({r["native_seconds"]:.2f}s)|{r["distinct_texts"]:,}|{val(r["best_correct"])}|{val(r["top_S_correct"])}|{val(r["returned_correct"])}|')
    discoveries={r['tag']:r for r in read(R/'DISCOVERY_TIMES.json')['rows']}
    if rows1 and rows1[0]['top_S_correct']==1027:
        lines+=['',f'EN1 truth is best-first certificate{discoveries["EN1_BEAM"]["top_S_rank"]} at{discoveries["EN1_BEAM"]["top_S_discovery_seconds"]:.3f}s versus DFS certificate{discoveries["EN1_DFS"]["top_S_rank"]} at{discoveries["EN1_DFS"]["top_S_discovery_seconds"]:.3f}s. Decoder returns use the entire sealed run.']
    if discoveries.get('FI_a_BEAM',{}).get('top_S_correct')==1027:
        lines+=[f'FI_a truth is best-first certificate{discoveries["FI_a_BEAM"]["top_S_rank"]} at{discoveries["FI_a_BEAM"]["top_S_discovery_seconds"]:.3f}s; DFS never reaches it within900s.']
    oldbad=sum(r['old_false_accepts'] for r in s0['selection_gap']);newbad=sum(r.get('S_false_accept',False) for r in rows1)
    lines+=['',f'Counts are out of1,027;98% requires1,007. Stage0 raw1360 cutoff accepts10 EN1 alternatives (all below98%) and165,800 FI_a alternatives (16,526 below98%; others1,007–1,013 correct). These are cutoff false accepts, not unique1360 decoder returns. Stage1 S-decoder false accepts: **{newbad}**. Readable synthetic passages appear in supplied-key controls and high-accuracy alternatives.','']
    if over:lines+=['Pilot S truth ranks: '+', '.join(f'{r["tag"]}={r["true_rank"]}' for r in selection_post)+'. Stage0 separation does not transfer to the enlarged sets.','']
    ended=[r for r in selection_post if r['status']=='ALL']
    if ended:lines+=['DFS exhausts the full oracle text set for '+', '.join(r['tag'] for r in ended)+'; beam exhaustion after pruning supplies no completeness claim.','']
    if selection_post and all(r['wrong_above']==0 and r['old_wrong_above']==0 for r in selection_post):
        en=[r for r in selection_post if r['tag'].startswith('EN1')];fi=[r for r in selection_post if r['tag'].startswith('FI_a')]
        lines+=['Both scores still rank truth first on every enlarged pilot set. The EN1 margins narrow to old4 '+f'{min(r["old_margin"] for r in en):.9f}'+', S '+f'{min(r["margin"] for r in en):.9f}'+'. Across the two Finnish pilot streams, margins are old4 '+f'{min(r["old_margin"] for r in fi):.9f}'+', S '+f'{min(r["margin"] for r in fi):.9f}'+'.','']
    if any(r['old_wrong_above'] for r in selection_post):
        lines+=['Pilot truth ranks under old4/S: '+', '.join(f'{r["tag"]}={r["old_true_rank"]}/{r["true_rank"]}' for r in selection_post)+'. Full margins are in POST_PILOT_SELECTION.json.','']
    if s1 and s1['status']=='STOP':
        lines+=['The Finnish DFS return differs at17 positions; both complete legal keys independently re-encrypt all nine messages exactly. It is a valid98%-plus-equivalence recovery, not a new-decoder false accept.','']
    if rows2:
        lines+=['|Full-bank run|Certified texts|Top-S correct|Returned correct|','|---|---:|---:|---:|']
        for r in rows2:lines.append(f'|{r["tag"]}|{r["distinct_texts"]:,}|{val(r.get("top_S_correct")) if r["plant"] else "null"}|{val(r["returned_correct"]) if r["plant"] else ("RETURNED" if r["returned"] else "abstain")}|')
        lines+=['',f'**Stage2: {s2["status"]}.** Stage3 is '+('a frozen future-only handoff; no fresh plant was generated or run.' if s2['status']=='SUCCESS' else 'not triggered; no fresh handoff or run.')]
    else:lines+=['**Stage2: NOT RUN.** The explicit Stage1 gate forbids the full1358 EN1/FI_a banks, shuffled-suffix null and optional25% EN_a call. Stage3 is not triggered; no fresh handoff was written. This is a gate result, not a missing implementation or missing-data blocker.']
    recovered=sum(r.get('returned_correct',0) is not None and r.get('returned_correct',0)>=1007 for r in rows2 if r.get('plant'))
    lines+=['','|Cards|Law|Names / readers|Known fraction|Plants decoded|Budget|','|---|---|---|---|---|---|',f'|29|L1249|unknown / supplied|385/1,027 (3/8)|oracle {len(search_good)}/2; real {recovered if rows2 else "not run"}|300s new Stage0 +4×900s pilot; {native:.3f}s native total|','',f'Start2026-11-17T12:12:12Z; close {read(R/"CLOSEOUT.json")["awake_seconds"]:.1f}/12,600 awake seconds. Peak2 workers; all reaped. Historical/model pins preserved. Bulk/temp/cache: generated/lb1370; receipts: results/lmbest_1370_20261117. No shared-ledger edit, Eye/forbidden/fresh input access, other-clone write, install, post, game or system change.']
    if any(r.get('top_S_correct',0) is not None and r.get('top_S_correct',0)>=1007 and not r['returned'] for r in rows1 if r['tag'].endswith('BEAM')):
        nxt='Test a confidence rule for clusters of certified texts that agree on at least98%, calibrated against wrong-neighbourhood and shuffled-suffix controls.'
    else:nxt='Diagnose where the planted row path leaves the fixed global beam, using synthetic oracle traces and input-only partial-score bounds.'
    if s1 and s1['status']=='STOP' and len(search_good)==2:
        nxt='Test the frozen best-first method on the full1358 banks at3/8 with the matched null under new orchestrator direction.'
    if s2['status']=='SUCCESS':nxt='Run the frozen1370 fresh handoff on2 new English and2 new Finnish plants plus its matched null, sealing all outputs before grading.'
    lines+=['','NEXT: '+nxt]
    def spaced(value):
        value=value.replace('All four900s outputs','All four outputs (900s caps)')
        value=re.sub(r'([a-z])(?=\d)',r'\1 ',value)
        value=re.sub(r'(?<=\d)(?=s\b|MiB\b)',' ',value)
        return value.replace('/lb 1370','/lb1370')
    (ROOT/'notes/LMBEST_20261117.md').write_text(spaced('\n'.join(lines))+'\n')
    summary='The true text ranks first under both scores on both Stage 0 sets, and best-first returns both oracle texts exactly. Both DFS controls also pass the 98% rule, so the differential gate fails and full-bank recovery remains untested; no Eye input or fresh plant was accessed.'
    pending=['# step1370 — lane2 pending rows','',summary,'', '|Tier|Hypothesis|Expected observation|Test / numerical result|Result|','|---|---|---|---|---|','|1|A stronger input-only language score separates the planted text from certified wrong alternatives at3/8.|True text ranks first with positive margin.|EN1 152,767 and FI_a165,800 alternatives; old/S margins0.335773/0.433869 and0.127512/0.159251; zero wrong texts above either truth.|UNCLEAR: finite synthetic selection support; no cipher SIGNAL|',f'|1|Global best-first exact refill escapes DFS wrong neighbourhoods.|At least one returned≥1,007/1,027 where paired DFS does not.|Best-first EN1/FI_a=1,027/1,027; DFS=1,027/1,010; Stage1 {s1["status"] if s1 else "not run"}; Stage2 {s2["status"]}. See notes/LMBEST_20261117.md and compact receipts.|'+('UNCLEAR: oracle improvement; full-bank/fresh limits apply|' if s1 and s1['status']=='GO' else 'NOTHING: frozen98% differential gate not met; exact recovery improves, no exclusion|'),'', 'NEXT: '+nxt]
    (ROOT/'notes/pending/step1370_IDEAS_ROWS.md').write_text(spaced('\n'.join(pending))+'\n')

if __name__=='__main__':close()
