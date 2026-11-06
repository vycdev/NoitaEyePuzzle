"""Publish compact receipts and lane-one ledger; no research searches."""
from lr1090_common import *
from lr1090_stage0 import fold
import importlib.metadata

def manifest():
    files=[pin(p)for p in sorted(G.rglob('*'))if p.is_file()]
    write(R/'GENERATED_MANIFEST1090.json',dict(status='PASS',files=files,total_bytes=sum(p['bytes']for p in files),seeds='1090000100boundchecks; frozen1086development/qualification and strict-null seeds recorded inSEED_REPLAY1090, no new recovery plants.',dependencies={p:importlib.metadata.version(p)for p in ['numpy','ortools']},python=sys.version,workers='One serial worker for qualification/nulls/recount; two one-thread plant workers, controller idle. No subagents.',source=pin(ROOT/'scripts/lr1090_solver.py'),recount=pin(ROOT/'scripts/lr1090_recount.py'),inputs=pin(R/'ENGINEERING_INPUT_SEAL1090.json'),reproduction=['python scripts/lr1090_controls.py <unique_qualification_tag> # algebraic qualification only; do not overwrite sealed labels','python scripts/lr1090_power.py prepare # only on a clean reproduction branch; refuses an existing freeze','python scripts/lr1090_power.py nulls','python scripts/lr1090_power.py worker A & python scripts/lr1090_power.py worker B; wait # exactly two numerical workers','python scripts/lr1090_power.py seal','python scripts/lr1090_power.py grade','python scripts/lr1090_recount.py replay','python scripts/lr1090_recount.py recount'],storage='All new bulk/cache/temp writes under generated/lr1090, ignored. Borrowed1086sources/inputs and1076selector are exact read-only paths.',preparation='Only final qual4 and frozen power-cohort calls are active. Earlier coding/qualification trials remain in preparation logs/call journal and surviving files; one pre-freeze qualification label set was reused once. No1086historical scientific artifacts or frozen1090cohort outputs were overwritten.'))

def generate():
    clock('stage5_closeout_before');power=read(R/'POWER1090.json');stop=read(R/'STOP1090.json');assert power['status']in ['FAILED_CONTROL','LR_WALL']
    q=read(R/'CONTROLS1090.json');rec=read(R/'RECOUNT1090.json');replay=read(R/'SEED_REPLAY1090.json');assert rec['status']==replay['status']=='PASS'
    folded=fold()
    res=read(R/'RESERVATIONS1090.json')
    reused=sorted({r['book']for r in read(R/'ENGINEERING_INPUT_SEAL1090.json')['rows']})
    res['used_ids']=reused;res['reused_exposed_1086_ids']=reused
    res['new_reserved_ids_used']=sorted(set(reused)&set(res['reserved_ids']));assert not res['new_reserved_ids_used']
    res['books'] += [dict(book=b,role='reused_exposed1086development_not_fresh')for b in reused]
    write(R/'RESERVATIONS1090.json',res)
    manifest();arms=power['arms'];latest=clock('stage5_artifacts_ready')
    armrows=[]
    for a in arms:
        armrows.append('| LR-'+a['arm']+' | '+str(a['engineering_passes'])+'/4 | '+str(a['power_passes'])+'/4 | '+', '.join(p['status']+':'+str(p['classes'])for p in a['plants'])+' | '+', '.join(str(p['correct_by_rank'][0])if p['correct_by_rank']else'UNAVAILABLE'for p in a['plants'])+' | '+str(sum(n['silent']for n in a['nulls']))+'/2 EMPTY |')
    anatomy=[]
    for a in arms:
        for p in a['plants']:
            an=p['anatomy'];f=an['true_prefix_on_saved_frontier'];lost=an['first_true_beam_elimination']
            anatomy.append('| LR-'+a['arm']+' / '+str(p['case'])+' | '+str(an['search_depth'])+'/'+str(an['search_variables'])+' | '+str(an['longest_expanded_true_prefix'])+' | '+('depth '+str(lost['depth'])+', rank '+str(lost['rank'])if lost else'not observed')+' | '+(', '.join('depth '+str(z['depth'])+', rank '+str(z['rank'])for z in f)if f else'none saved')+' | '+(f"{an['planted_minus_best_emitted_legal']:.6f}"if an['planted_minus_best_emitted_legal']is not None else'UNAVAILABLE')+' |')
    reserved=read(R/'RESERVATIONS1090.json');foldrows=read(R/'LEDGER_FOLD1090.json')['rows']
    next_task='Derive a tighter language bound that shares glyph-naming constraints across bodies, then validate it against reduced exhaustive oracles before another BANK1 power check.'
    note=f'''# Language-ranked parity-port deck — step 1090, lane 1

No readable Eye text appeared. No Eye input was read, hashed or fitted. **{power['status']}** is the required stop: no fresh pilot, owner gate, Eye-parent null or Eye call is authorized.

UTC start: **{START.isoformat()}**. This nonsleeping Mac charges all UTC elapsed time. Research and verification snapshot: **{latest:.3f} seconds / {latest/60:.3f} minutes**, within the 210-minute cap. Initial qualification, strict nulls and replay use one numerical worker; the two plant arms use two single-thread numerical children in total. No subagents are used. Final delivery remains charged to CLOCK1090.

## Frozen model, inputs and selector

The physical deck emits D(bank[a]), then composes the public parity-selected action; every body resets to the same arbitrary initial naming. The 1086 swap-circuit construction is executed verbatim, extracted from the pinned source at commit545672a27. Only source-letter or action-prefix equalities are appended outside it. LR-A orders ready trie nodes by depth and original node number across all nine bodies. CP presolve returns necessary source/position domains; exact bipartite Hall feasibility supplements the circuit's all-different constraint. UNKNOWN retains every unproved possibility. Full witnesses come from the exact circuit and re-encrypt literally.

LR-A uses a global best-first frontier and the 1080 initial independent-ngram-factor bound on unchanged SELECTOR1076. The 4096-combination fallback, upward-rounded additions and sequential-sum error allowance are retained. The optional tighter body-DP bound is disabled. A top-five certificate requires frontier exhaustion or a strict bound below the fifth score; an unfinished frontier is CAPPED. Every complete full plaintext is a class; unused naming completions do not create classes.

LR-B keeps32 action-history prefixes, ranked by that frozen optimistic language bound. Forced action variables are collapsed. Each completed history is handed to the exact supplied-action circuit to complete naming and enumerate its text classes. It makes no global top-five certificate after beam truncation. Both arms have the same15-second exact root feasibility probe, included in the600-second whole-call cap: root infeasibility proves EMPTY, and a root witness only seeds the candidate lower bound. Each node presolve has a.4-second maximum; only proved infeasibility or exact Hall failure rejects a prefix. No crib, opening-template menu, hard copied-passage relation, or detected-passage hint is used.

[ARM_FREEZE1090](../results/langdeck_1090_20261106/ARM_FREEZE1090.json) and the ciphertext-only [input seal](../results/langdeck_1090_20261106/ENGINEERING_INPUT_SEAL1090.json) were pushed before calls. The four exposed BANK1 parents are the original1086 joined-prose plants from PG61264/61265/61267/61268. They contain artificial joined windows,18 copied passages and conditioned opening forks/bridges; they are not four continuous natural messages. Random-rank packets are used only for finite reduced algebraic checks, never as full-size language-recovery engineering plants. All four plant books and the two parent-derived null books are disjoint from the six selector-training books. A27v3 remains report-only; no Eye class exists here to score.

The two strict null inputs are reused byte-for-byte from1086. The1084 law locks every detected span and border, first49 E1/W1 cells, and fork boundaries; it preserves lengths/histograms/no doubles, changes at least30cells and the global equality pattern, and excludes the complete planted text under arbitrary initial naming. All four arm/null calls use the same search settings as plants. Conservative admission requires exact EMPTY. There is no mixing, exchangeability, or population false-positive claim.

## Qualification and exposed power

The final algebraic qualification passes **{len(q['reduced'])} reduced top-five comparisons** against every7!/8! naming, **{len(q['full'])} full-size supplied-key checks** on joined-prose development plants, **{len(q['sensitive_faults'])} sensitive faults**, and **{len(q['boundchecks'])} bound checks**. The reduced comparisons include multiple classes and check order under the same frozen score, not merely planted membership. Both arms are tested on both label sizes. Faults concern the supplied key/text, not arbitrary-key model exclusion.

One preparation LR-B supplied-key call capped at60seconds because it failed to collapse actions already forced by the supplied key. This implementation defect was corrected before the frozen engineering cohort; final qualification passes. Earlier pre-freeze qualification labels were reused once; only final qual4 receipts are active. Historical1086 files, the owner rule and the frozen1090cohort are preserved.

All12 exposed outputs were sealed and pushed before the separate cohort evaluation. The same fixed calls provide the requested engineering and power checks without rerunning any packet. This cohort is already exposed, supplies **zero fresh recovery-gate credit**, and makes no blindness claim. Engineering requires the actual planted class in the returned five on each parent; power separately requires at least2/4 selected outputs at98% plus constructive equivalence, and both nulls empty. Grading only begins after the entire cohort is sealed, so no result adapts later calls.

| Arm | Planted class in top5 | At least98% selected | Plant statuses: retained classes | Selected correct /1027 | Strict nulls |
|---|---:|---:|---|---|---|
'''+ '\n'.join(armrows)+'''

Unemitted text has unavailable accuracy, not measured zero character accuracy. CAPPED results do not certify the best five or class totals. Every emitted candidate is still an exact legal witness; retained class counts are lower bounds. Any residual certificate contains both complete legal keys and the literal differing coordinates.

## Wall anatomy

| Arm / case | Maximum search depth | Longest expanded true prefix | First true beam loss | True prefix in saved frontier | True score minus best emitted legal score |
|---|---:|---:|---|---|---:|
'''+ '\n'.join(anatomy)+f'''

[POWER1090](../results/langdeck_1090_20261106/POWER1090.json) retains the full visited circuit-surviving prefix counts by depth, frontier ranks, true/best scores and bound gaps. Those counts are visited necessary-prefix survivors, not exhaustive numbers of globally extendable legal prefixes. A true branch remaining on the frontier is censored by the cap, not lost by the bound. A missing best legal candidate has no numeric selector gap. Anatomy is post-answer diagnosis and never changes selection, the solver or a grade.

LR-A leaves the true prefixes queued at depths2/1/2/2 and ranks12/15/263/51; its best-frontier upper bounds exceed planted scores by1957.896–2351.816log units. LR-B drops the true history at depth7 with ranks37/37/41 in the first three cases, and depth9 with rank46 in the fourth. These are concrete bound/order failures under the frozen width32, rather than an argument for simply enlarging a cap or beam. No best emitted legal score exists in these eight calls.

## Recipes, owner gate and Eye access

| Recipe, in frozen order | Fresh pilot | Fresh owner gate | Eye run / legal classes / Eye-parent nulls |
|---|---|---|---|
'''+ '\n'.join('| '+r['recipe']+' | NOT RUN | NOT RUN | NOT AUTHORIZED / unavailable / NOT RUN |'for r in stop['recipes'])+f'''

The explicit task rule “FAILED_CONTROL stops the step” and the failed exposed power check block Stage2. No recipe is promoted and no better arm is frozen for fresh recovery. Stage3 is therefore not authorized; Stage4 has no readable Eye candidate. These are rule-based stops, not missing input or implementation blockers. The owner gate remains at least3/4 fresh cases with98% characters, constructive equivalence for every residual, exact all-body re-encryption, and silent matched nulls; a unique plaintext needs exact recovery. No planted, null or capped synthetic result excludes this cipher family on the eyes.

## Input audit, recount and delivery

The corrected1066 committed-metadata audit covered **{reserved['audit']['observations']} observations / {reserved['audit']['unique_blobs']} unique blobs**, including explicit used_ids and books fields, and reserved **{len(reserved['reserved_ids'])} IDs** before any prospective fresh plant. None of the400new reservations is used because the fresh stage is blocked; used_ids explicitly records the four reused1086books. Direct missing scopes are {reserved['audit']['missing_steps']}; protected aliases are filtered before reads. The1087/1088 references are safe committed result metadata for the requested source audit; their engine scripts and generated scientific bulk are not opened. No cd1089 source, generated input or output is opened, and no other clone is written. The packet92163ee3 is pinned as metadata only.

LEDGER_FOLD1090 records **{len(foldrows)} delivered handoffs**, byte-for-byte payload hashes and deletion only after verified inclusion in IDEAS. The mandatory step1087 handoff is included. Final qualification and all12 frozen calls are the active result set; preparation logs do not acquire gate credit.

[RECOUNT1090](../results/langdeck_1090_20261106/RECOUNT1090.json) passes with **{rec['counts']['active_calls']} active calls, {rec['counts']['witnesses']} witnesses and {rec['counts']['characters']} literally re-encrypted characters**, plus exact scalar selector scores and independent reduced naming oracles. The separate decoder imports neither the circuit/search nor a production encoder/inverse. It reconstructs the public transposition/rotation and bank from recipe fields, decodes the ciphertext and re-encrypts every body. Frozen1090 and historical1086 pins, including AGENTS, are preserved.

[SEED_REPLAY1090](../results/langdeck_1090_20261106/SEED_REPLAY1090.json) rebuilds **{len(replay['plants'])} exposed plants and {len(replay['nulls'])} strict null inputs** exactly, including prose normalization, generator windows, bridges, key shuffle, detected locks and the recorded block-shuffle RNG. No scientific search or Eye call is rerun. GENERATED_MANIFEST1090 inventories ignored bulk, sources, dependencies, seeds and reproduction commands. All temporary/cache/bulk writes stay inside generated/lr1090; every numerical child has returned before closeout.

IDEAS has the Tier1 rows and five plain-English daily sentences. README and the existing deck-shuffles map node are updated. The research-map build/tests, Python parsing, whitespace and staged artifact-budget checks are run before delivery. AGENTS gets no new section. No private fixture or scratch search, historical Eye answer, game/save/Steam/login, package installation, external contact/research post, unrelated-process intervention, system/power setting or event-log access is used. Only authorized Git delivery uses the network.

NEXT: {next_task}
'''
    (ROOT/'notes/LANGDECK_20261106.md').write_text(note)
    daily='''<!-- BEGIN_DAILY_STEP1090 -->
## Daily summary — November 6, 2026, step1090

We built two searches that use English patterns to solve invented deck puzzles.
Checks on small puzzles and known answers confirmed that both programs followed the deck rule.
The programs did not pass the required recovery test on four earlier invented messages.
Both programs rejected two matched scrambled controls, which still does not demonstrate a working decoder.
No Eye Messages were opened, and the next task is to make the English ranking more informative.
<!-- END_DAILY_STEP1090 -->

'''
    ledger='<!-- BEGIN_STEP1090 -->\n## Step1090 — language-ranked parity deck\n\n| Date / Tier1 / ID | Hypothesis, expected observation and test | Verdict and numeric limit |\n|---|---|---|\n'
    for a in arms:
        ledger+='|2026-11-06 / Tier1 /1090-LR-'+a['arm']+'|'+('Admissible language-ranked source-letter best-first on the unchanged1086swap circuit.'if a['arm']=='A'else'Width32 language-ranked action-history beam with exact supplied-action naming completion.')+' Expect planted text in the top5 and >=98% selected; four exposed joined-prose BANK1 parents and two strict1084nulls,600seconds/call.|UNCLEAR / '+power['status']+'; exact planted class '+str(a['engineering_passes'])+'/4,98%selected '+str(a['power_passes'])+'/4, '+str(sum(n['silent']for n in a['nulls']))+'/2nulls exact EMPTY; no fresh gate or Eye access, caps UNKNOWN. [Report](LANGDECK_20261106.md).|\n'
    ledger+='\nRecipe order BANK1, PORT7, TOPDECK, PORT10, BANK2, H27: every fresh pilot/gate NOT RUN and every Eye run NOT AUTHORIZED after the mandatory control/power stop. Zero fresh plants and zero Eye reads/hashes/fits. Four reduced top5 checks, eight full-key joined-prose checks, four faults and16bound checks pass; exposed recovery is not fresh gate credit.\n\nNEXT: '+next_task+'\n<!-- END_STEP1090 -->\n\n'
    p=ROOT/'notes/IDEAS.md';raw=p.read_bytes();assert b'<!-- BEGIN_STEP1090 -->'not in raw;p.write_bytes(daily.encode()+ledger.encode()+raw)
    for row in read(R/'LEDGER_FOLD1090.json')['rows']:
        payload=G/'ledger_fold_payloads'/Path(row['path']).name
        assert sha(payload)==row['sha256']and payload.read_bytes()in p.read_bytes()
    (ROOT/'README.md').write_text('# Noita Eye Messages\n\n**Step1090: no readable Eye text appeared.**\n\nTwo language-guided parity-deck searches passed reduced and supplied-key checks, but failed the exposed BANK1 recovery test. '+', '.join('LR-'+a['arm']+' recovered '+str(a['power_passes'])+'/4 at98%'for a in arms)+'. Both rejected two strict nulls. Fresh pilots, owner gates and Eye runs were not authorized. Caps leave the cipher family open.\n\n[Report](notes/LANGDECK_20261106.md) · [Power](results/langdeck_1090_20261106/POWER1090.json) · [Recount](results/langdeck_1090_20261106/RECOUNT1090.json) · [Ledger](notes/IDEAS.md) · [Research map](research-map.html)\n\nNEXT: '+next_task+'\n')
    p=ROOT/'data/research-map.json';data=read(p);node=next(n for n in data['nodes']if n['id']=='deck-shuffles')
    node['observed']='Step1090 language parity-deck search: '+', '.join('LR-'+a['arm']+' exact planted top5 '+str(a['engineering_passes'])+'/4 and98%selected '+str(a['power_passes'])+'/4,2/2strictnullsEMPTY'for a in arms)+'. FAILED_CONTROL/LR_WALL; no fresh pilot/gate or Eye read/hash/fit. Four reduced top5, eight full-key prose checks, four faults and16bounds pass. '+node['observed']
    node['limits']+=' Step1090cappedlanguagefrontiersdonotcertifytop5,classcounts,unidentifiabilityorfamilyexclusion; exposedcontrolsarezeroowner-gatecredit. Completelegalwitnessesareindependentlyreencrypted; strictnullsamplinghasnomixingorpopulationfalse-positivityclaim.'
    node['next']=next_task
    node['evidence'] += [dict(label='Step1090languageparitydeckreport',path='notes/LANGDECK_20261106.md'),dict(label='Step1090frozenpowerandanatomy',path='results/langdeck_1090_20261106/POWER1090.json'),dict(label='Step1090independentliteralrecount',path='results/langdeck_1090_20261106/RECOUNT1090.json')]
    data['updated']='2026-11-06';write(p,data)
    subprocess.run([PY,'scripts/build_research_map.py'],check=True);subprocess.run(['node','tests/test_research_map.cjs'],check=True)
    for p in (ROOT/'scripts').glob('lr1090_*.py'):ast.parse(p.read_text())
    clock('stage5_complete',status=power['status'],active_calls=rec['counts']['active_calls'],witnesses=rec['counts']['witnesses'])
    checkpoint('publish wall anatomy independent replay ledger and deck map',extra=['notes/LANGDECK_20261106.md','notes/IDEAS.md','README.md','data/research-map.json','research-map.html',*[r['path']for r in folded]])

if __name__=='__main__':generate()
