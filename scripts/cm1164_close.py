"""Lane-1 scientific record, replay, manifest, map checks and delivery."""
from cm1164_common import *
NEXT='Freeze and validate failed-minus-closed commutation-square counts on a fresh passage-count-matched synthetic cohort before rebuilding COPYSTRUCT2.'
def document():
    v=read(R/'STAGE1_VERDICT1164.json');co=read(R/'COMMUTENULL1164.json');es=read(R/'EYE_STATS1164.json')['metrics'];lad=read(R/'LADDER1164.json');gate=read(R/'OWNER_GATE1164.json');eye=read(R/'EYE_VERDICTS1164.json');count=read(R/'COUNTGATE1164.json')['rows'][0];rep=read(R/'REPLAY1164.json');sc=read(R/'READABILITY1164.json')
    children=[json.loads(s) for s in (R/'CHILDREN1164.jsonl').read_text().splitlines()];assert all(x['reaped'] for x in children);elapsed=(dt.datetime.now(dt.timezone.utc)-START).total_seconds();readable=eye['readable_eye_text']
    margin_rows=[dict(family=r['family'],index=r['index'],passages=r['metrics']['passages'],failed_minus_closed=2*r['metrics']['S_sq']-r['metrics']['S_sq_defined']) for r in co['rows']]
    cv=[r['failed_minus_closed'] for r in margin_rows if r['family'].startswith('C')];nv=[r['failed_minus_closed'] for r in margin_rows if r['family'].startswith('N')]
    write(R/'SIGNED_MARGIN_DIAGNOSIS1164.json',dict(status='POSTHOC_SYNTHETIC_DIAGNOSTIC',formula='failed minus closed = 2*S_sq-S_sq_defined',rows=margin_rows,commuting_range=[min(cv),max(cv)],noncommuting_range=[min(nv),max(nv)],training_gap=min(nv)-max(cv),all_N_above_all_C=min(nv)>max(cv),known_Eye_reference_counts_already_exposed=True,new_Eye_source_reads=0,used_for_frozen_decision=False,scope='A retrospective diagnostic with synthetic scores reported. The Eye reference counts were already known, so this is not a held-out Eye prediction. No change to frozen Stage1 verdict, branch, decoder, gate or Eye run; no power/admission/exclusion credit. Fresh source/key qualification under a new freeze is required.'))
    title='Readable Eye candidate appeared.' if readable else 'No readable Eye text appeared.'
    distributions=[]
    for fam,d in co['distributions'].items():
        distributions.append('|'+fam+'|'+'|'.join(str(d[s]) for s in ('S_full','S_sq','S_core','S_sq_defined','S_core_defined','passages'))+'|')
    matched=[]
    for fam,rr in co['passage_matched'].items():matched.append('|'+fam+'|'+str(len(rr))+'|'+str([(r['metrics']['S_full'],r['metrics']['S_sq'],r['metrics']['S_core']) for r in rr])+'|')
    ladder=[]
    for r in lad['rows']:
        ladder.append('|'+r['rung']+'|'+r['status']+'|'+str([p['correct'] for p in r['plants']])+'|'+str([n['status'] for n in r['nulls']])+'|'+str(r['unrun_plants'])+'|')
    bands=[]
    for kind,s in eye['summaries'].items():bands.append('|'+kind+'|'+str(s['counts'])+'|'+str(s['SAT_rate_bounds'])+'|'+str(s['exact_first_deaths'])+'|'+str(s['max_proven_sat_horizon'])+'|')
    p=eye['Eye'];solver_peak=max((c['peak_rss_bytes'] for c in children if c['tag'].startswith(('ladder_','gate_','eye_parent','eye_random'))),default=0)
    report=f'''# COMMUTE — step 1164, lane 1

**{title} Stage 1 is {v['overall']}; branch {v['branch']} ran.** The Eye raw counts are **119 C5 failures, 128/182 full commutation squares, and 2/2 trimmed-core squares**. Commuting ranges are **8–273, 8–273 and 0–24**; noncommuting ranges are **15–1,063, 15–1,063 and 5–348**. The first two statistics are REOPENED. The trimmed statistic has fewer than ten defined Eye squares and is UNCLEAR. The frozen pilot fails, forcing the overall UNCLEAR verdict regardless of the final cohort.

Start **2026-11-07T03:22:20Z**; hard deadline **06:52:20Z**. Every elapsed second is charged as awake time on the owner-declared nonsleeping Mac. Closeout observation: **{elapsed/60:.3f} minutes**, including research, replay and delivery checks to this point. One numerical worker and one library thread throughout; all slow calls use the own-child libproc supervisor. All {len(children)} recorded children are reaped. Largest measured solver/legality child RSS is {solver_peak/1024**2:.2f} MiB against 6 GiB. The preflight separately allocates 200 MiB and exits, crosses a 1 GiB test limit and dies MEMORY, and sleeps past three seconds and dies TIME. No external process tools, rlimits or unrelated-process intervention are used. The monitor samples only its own child every 0.25 s and faults only after three consecutive failed reads; self-reporting fallback is available.

## Raw-count commuting-null experiment

[FREEZE_A1164](../results/commute_1164_20261107/FREEZE_A1164.json) was pushed in `2f60d8537` before any cohort packet or permitted detector-only Eye import. Eight fresh public books are reserved in SOURCES/RESERVATIONS1164. The unchanged 1065 generator imposes nine lengths, all 36 opening forks and eighteen joined-prose 34-character copy spans. It does not impose the Eye rejoin mask. Keys and sources are never redrawn on detector outcomes. C1 is the no-double additive Z83 deck with 27 letter-dependent translations and a common random reset. C2 is the 1163 COSET17 null with translation body charts after clock 49. N1 is 1071 A4/A27; N2 alternates frozen RAIL3 and SD_SWAP. No detector count conditions source acceptance.

Core751 and the independent 1065 detector agree on all packets. S_full uses the pinned C5 extra-map pair selection; S_sq uses the independently recounted 1057 total square definition. S_core applies that same square counter to the unchanged CERTRULE1071 output: trim four from both ends, require 24 positions, and select deterministic consistent overlap representatives. These are raw failure counts; denominators are diagnostics, never saturated scores. C5 and total failures happen to coincide in every synthetic packet. Their Eye pair selections differ, yielding 119/173 versus 128/182.

|Family|S_full failures|S_sq failures|S_core failures|Full defined squares|Core defined squares|Detected passages|
|---|---|---|---|---|---|---|
'''+ '\n'.join(distributions)+f'''

Every one of the sixteen commuting packets has false noncommutation on full detected windows, while its eighteen known true copy-core maps have zero failed commuting squares: **288 maps across sixteen separate packets**. This proves the detector-extension artefact exists for these designs and source draws. It does not prove a particular Eye window false or identify its cipher. Trimmed C packets can also retain false arrows. The final pooled commuting 75th percentile is 150.75 for both full statistics, above the Eye values. For trimmed failures it is 2, but the Eye denominator is only 2, so the frozen minimum-power rule controls.

The pilot is the first two packets of each family, not another selected cohort. No statistic has every N packet above every C packet. The low-count N2 packets are retained. The frozen pilot criterion therefore fails; neither a quantitative commuting-family exclusion nor a qualified COPYSTRUCT2 threshold is established. The comparison remains conditional on eight English books and the manufactured copy geometry. Branch B, COSET17 and DICKSON19 decoding are not selected. The earlier twelve relabelling refutations keep their conditional scopes.

The requested passage-count-matched subset has 14–24 detected passages:

|Family|Packets|Triples (S_full,S_sq,S_core)|
|---|---:|---|
'''+ '\n'.join(matched)+f'''

Only three commuting and three noncommuting packets qualify. The commuting full-count maximum is 95, below the Eye values, whereas the matched noncommuting minimum is 434. This is a small descriptive subset, not a replacement freeze, additional pilot pass, or sufficient evidence to regrade the overall verdict. All distributions, merged-window counts, closure counts and offsets are in [COMMUTENULL1164](../results/commute_1164_20261107/COMMUTENULL1164.json). The sole Stage 1 public import recomputes the historical 18 passages and 4 trim survivors, with no key, decoder, language score or fit.

A retrospective diagnostic suggests a better next score: failed minus closed squares, equivalently 2×failures−defined. Across these already exposed synthetic packets, its commuting range is **{min(cv)} to {max(cv)}**, while its noncommuting range is **{min(nv)} to {max(nv)}**, a training separation of **{min(nv)-max(cv)}** count units. It accounts for the many closing squares that accompany false boundary extensions without using a capped ratio. Only synthetic scores are reported here; no new Eye run or replacement verdict is made, and branch A remains unchanged. The Eye reference counts were already exposed when this candidate was noticed, so it is not a held-out Eye prediction. This separation is not fresh power or admission evidence; SIGNED_MARGIN_DIAGNOSIS1164 explicitly requires a new freeze and independent source/key cohort with enough packets near the Eye passage count.

## Exact additive decoder and count gate

One reopened design is selected, within the at-most-two allowance: **ADDITIVE_Z83**, the same causal commuting deck law as C1. The named reader bank is B[a]=3a for English letters a–z plus space. Each body starts with accumulated translation zero; it emits sigma[B[a]+s modulo 83], then adds d[a]. Each d[a] has exactly 56 legal choices whose translated bank excludes the just-read site. Thus every source is legal and no adjacent output repeats can occur. All source names and glyph names are paid. No copy premise, prose dictionary, language objective, Eye statistic or hidden source value enters the exact consumer.

The paid and all-text-distinct key count is **56^27 × 83!**, with **{count['mechanical_bits']:.6f} mechanical bits and {count['naming_bits']:.6f} naming bits**. A repeated nonzero translation visits every site of the prime ring. If two keys agree on every named source, that orbit makes their coordinate conjugacy a scalar; its fixed reader at 3 forces scalar one. Every reset name and every letter translation must then agree. There is no unused-entry or scalar gauge in this paid model.

There is nevertheless a **named-plaintext reflection symmetry** of ciphertext feasibility. Replace each source rank a by 26−a, replace sigma[x] by sigma[78−x modulo 83], and replace d[a] by −d[26−a] modulo 83. The accumulated translation changes sign, leaving every emitted glyph unchanged and preserving all 56-choice shift domains. REFLECTION_EQUIVALENCE1164 proves this by induction and physically checks it on the generated plants. This is not a key-function alias for a fixed named source, so it does not reduce the COUNTGATE count. A ciphertext-only first-witness selector needs source information to choose the readable orientation; the frozen report-only language score is not retrospectively turned into a selector or a gate regrade.

The unchanged COUNTGATE1141 inequalities pass: iid log10 expected paid keys at 49 is **{count['iid']['49']['log10_expected']:.6f}**, and log10 expected classes at 1,027 is **{count['iid']['1027']['log10_expected']:.6f}**. Under the separately specified sequential opening/mask/fork/no-double colouring law, the first-body 49-cell value is **{count['opening_conditioned']['log10_E49']:.6f}** and the conservative complete-packet upper bound is **{count['opening_conditioned']['log10_E1027_upper']:.6f}** over {count['opening_conditioned']['distinct_tree_cells']} distinct constrained nodes. No independence between key events is assumed. Empirical horizons use the requested Stage 3 eight-plus-eight comparison suite, not the 64-sample default of the older helper; that sampling limitation does not replace or strengthen the exact expectation bound.

The CP-SAT consumer eliminates accumulated states with exact modular carry equations, a shared all-different 83-glyph coordinate map, and the 27 legal shift domains. Six reduced n=5/A=2 puzzles compare complete key sets against an independent brute-force oracle. Two faults independently prove contradictory reset emissions and a glyph outside a supplied reader bank. A zero-translation mutant is impossible because its fixed image has at most 27 labels while its test packet has more. Two full supplied-key controls recover 1,027/1,027 each and physically re-encrypt. All controls pass; a cap would have received the required rerun instead of stopping the task.

[DECODER_FREEZE1164](../results/commute_1164_20261107/DECODER_FREEZE1164.json) precedes all ladder plants. The report-only scorer initially regenerated different training bytes through an NFKD/ebook adapter. Before any ladder output or accuracy grade, SCORER_DELTA1164 freezes the exact cache-URL/lowercase-only correction, reproducing both historical public training hashes. The initial record is preserved. No recovery equation, key, source draw, threshold, budget or output selection changes. Before the Eye freeze, the full A27 v3 table is authenticated: byte identity to the historical table is **{sc['table_equals_historical']}**.

The initial C24 and C12 runs exposed a verifier error: a successful truncated-prefix witness was checked against crib suffix rows that were not in that prefix, raising IndexError. Four calls exited CHILD_ERROR. The initial controller incorrectly labelled those exceptions CAPPED; LADDER_INITIAL1164 preserves those bytes and PREFIX_REPAIR_FREEZE1164 explicitly corrects them to implementation errors, with no search-cap or rejection credit. The repaired wrapper clips only the verifier's crib to observed prefix lengths; its model, legal key set, search seed, budget and selection are identical. The six complete reduced oracles, two proved faults, mechanism-off and full-key controls are repeated, and two additional supplied-key prefix-crib controls pass. Both affected rungs are rerun at their original caps as development replays, with outputs sealed again. K and R have no crib and retain their original valid results. Any owner gate uses only fresh reserved cases after the repair freeze; already-revealed gate cases are never recycled into another rung.

## Frozen ladder and owner gate

Plants use 1164100000–1 and parent-null seeds 1164150000–1. K supplies only the common naming, leaving all translations unknown. C24 supplies 151 opening characters across the nine bodies; C12 supplies 91. R supplies ciphertext only. Each rung has an independent first-plant WALL rule. Calls are 600 seconds, except R plant zero at 900; matched parent-null comparisons are capped at 300. Every output is sealed before its accuracy grade. Capped first plants stop only that rung's second plant; other rungs continue.

|Rung|Status|Correct counts of executed plants|Matched-null statuses|Unrun plants|
|---|---|---|---|---:|
'''+ '\n'.join(ladder)+f'''

**L* = {lad['Lstar'] if lad['Lstar'] is not None else 'not established'}**. Naming-oracle K is reported separately and cannot grant unknown-key recovery credit. The owner gate status is **{gate['status']}**; per-plant gate counts are **{gate.get('correct_counts',[])}**. An empty list means the four gate plants were not generated under the unpowered rule, not a measured zero-of-four recovery result. Any plaintext residual would require both planted and recovered legal keys to re-encrypt all nine messages exactly. The unchanged 98% threshold is 1,007 correct characters out of 1,027. REQUEST_DRAFT_1164_READY records the measured forecast disposition; no job is submitted and no unsupported within-10x completion promise is made.

## Single frozen Eye run and comparison horizons

[FREEZE1164](../results/commute_1164_20261107/FREEZE1164.json) is pushed before the single Stage 3 public import. This is separate from the explicitly permitted Stage 1 detector-only import. The decoder route is **{eye['route']}**, with zero named opening characters and no supplied glyph naming. Every Eye/random/null consumer uses the identical frozen additive model. The Eye gets 600 seconds; four parent-null and sixteen random comparisons get 300 seconds each. Parent nulls preserve complete original detected slices and borders, first 49 cells, opening forks, every body histogram and no doubles; at least 30 cells change and the child is not a common renaming. Each Eye-parent constructor is seed-replayed inside Stage 3. No source/key or language fit is introduced.

Eye verdict: **{p['status']}**, exact first death **{p.get('first_death')}**, bracket **{p.get('first_death_bracket')}**, largest physically certified SAT prefix **{p.get('proven_sat_horizon',0)}** cells. The roughly 255-cell free-naming horizon is exceeded by an actual prefix witness: **{p.get('passed_255_bound',False)}**. Merely submitting 1,027 cells to a capped solver does not pass that bound.

|Comparison|Statuses|Full-legality rate bounds|Exact first deaths|Largest certified SAT prefix|
|---|---|---|---|---:|
'''+ '\n'.join(bands)+f'''

All first-death intervals and individual horizons are retained in EYE_VERDICTS1164. A CAPPED full search is UNKNOWN, never a rejection. A full UNSAT result does not turn an unfinished bisection into an exact first death. The frozen consumer's bisection has a 20-second subquery cap inside the total budget; an unfinished subquery leaves an interval, not an invented exact endpoint. RANDOM_INVARIANT_REPLAY1164 separately rebuilds all sixteen synthetic comparison seeds and lists any adjacent-equality certificates: an equal adjacent glyph requires B[a]−B[c]=d[a], excluded by every legal shift domain. Such a certificate proves full impossibility independently of search, but does not by itself prove the earliest death; the frozen consumer statuses are retained unchanged. No public Eye input is reopened for that synthetic audit. Frozen A27 v3 scores are report-only and are applied only to complete, independently re-encrypting text. **{title}** No new cipher SIGNAL or Tier 2 promotion is claimed in the absence of readable text.

## Replay, provenance and delivery

REPLAY1164 regenerates all **32 cohort files byte-for-byte**, replays every generated ladder/gate key and null seed, and independently re-encrypts **{rep['physical_characters']:,} synthetic characters**, including control plants. Every emitted synthetic complete-key witness is independently checked. PINS1164 and its supplement preserve all {rep['original_pins_preserved']+rep['supplement_pins_preserved']} named upstream hashes. The supplement corrects the initial counter filename: tp1057_fold was listed instead of tp1057_commute. The actual counter and transitive dependencies match the preserved start commit byte-for-byte; no statistic or verdict changes. All Eye-parent seed replays remain inside the authorized Eye stage, and closeout does not reopen the public Eye source.

Fresh source reservations are checked against safe committed metadata. A supplement completes the read-only 1160 reservation check, with zero own-book overlap; its running handoff remains untouched. The explicit no-touch rule prevents checking af1162 reservations, and no assurance is claimed against protected or uncommitted metadata. Initial filename-only discovery was broader than the repository exact-path guidance; no protected fixture, historical answer or protected content was opened or hashed. All subsequent scientific reads use named allowlists. No scratch search, game/save/Steam/login, global installation, contact, external research post, other-process intervention, system/power setting or event-log access occurs. All task/cache/temp/bulk writes stay under owned repository paths. AGENTS.md does not grow.

The generated manifest authenticates owned ignored outputs and records exact sources, seeds and reproduction commands. Lane 1 folds delivered pending handoffs except the explicitly protected running 1160/1162 rows, updates IDEAS with Tier 1 rows and five plain-English daily sentences, updates README and the existing copy-structure map node, and runs the map build, Node tests, staged whitespace and artifact-budget checks. Stage checkpoints are committed and pushed with rebase-on-rejection delivery.

NEXT: {NEXT}
'''
    (ROOT/'notes/COMMUTE_20261107.md').write_text(report)
    folds();ledger=ROOT/'notes/IDEAS.md';text=ledger.read_text();marker='<!-- BEGIN_STEP1164 -->';assert marker not in text
    daily=f'''<!-- BEGIN_DAILY_STEP1164 -->
## Daily summary — November 7, 2026, step 1164

We tested whether accidental extra letters make simple puzzle rules look more complicated than they are.
Two Eye counts fell inside the simple-rule range, but the first trial and the very small shortened sample left the result unresolved.
We built and checked a precise search for one rule based on addition and tried it with decreasing amounts of supplied information.
The recovery attempts finished with {sum(r['status']=='FULL_POWERED' for r in lad['rows'])} successful levels, so the separate test on four fresh practice puzzles was {'run' if gate['status'] in ('GATE_PASS','GATE_FAIL') else 'not run'}.
The frozen Eye search {'ran out of time' if p['status']=='CAPPED' else 'returned '+p['status'].lower()} and {'a readable candidate appeared' if readable else 'no readable Eye text appeared'}, so the next task is a fresh comparison of failed and closing squares.
<!-- END_DAILY_STEP1164 -->

'''
    entries=f'''\n{marker}
## Step 1164 — Commuting-chart artefacts and reopened additive puzzle

|Tier|Hypothesis and test|Result and numerical scope|
|---|---|---|
|1|Raw noncommutation can be manufactured by maximal detector extensions; freeze C1/C2/N1/N2, eight packets each, two-packet pilot and one detector-only Eye read.|UNCLEAR overall, pilot fails; S_full/S_sq REOPENED. Eye119/128versus C8–273,N15–1063; trimmed2/2versus C0–24,N5–348has insufficient defined squares. True commuting copy-core failures0across16packets/288maps. Matched14–24passageshas only3C/3N; no regrading.|
|1|Unknown naming plus27letter-dependent Z83translations can be consumed exactly, with paid naming and no-double shifts.|Exact key count56^27×83!,156.7986mechanical+413.8993namingbits; iidlog10E49=147.8992,E1027=-329.0854; opening-conditionedupper=-262.7887. Six complete small key sets,two proved faults,one mutant,two full-key controls pass.|
|1|Frozen K/C24/C12/Rladder can power the owner gate and one Eye run; compare8iid,8openingrandom and4parentnulls.|{[(r['rung'],r['status']) for r in lad['rows']]};L*={lad['Lstar']};gate={gate['status']},counts={gate.get('correct_counts',[])};Eye={p['status']},certifiedprefix={p.get('proven_sat_horizon',0)};readable={readable}. CappedsearchesUNKNOWN;no false zero-of-four gate claim.|
|1|Posthoc failed-minus-closed square count may remove raw-count dependence on many defined comparisons.|UNCLEAR / training diagnostic only:C{min(cv)}..{max(cv)},N{min(nv)}..{max(nv)},gap{min(nv)-max(cv)}on32exposedpackets;Eye reference counts already known. No new Eye run or current verdict change; fresh frozen qualification required.|

[Report](COMMUTE_20261107.md) · [Raw cohort](../results/commute_1164_20261107/COMMUTENULL1164.json) · [Ladder](../results/commute_1164_20261107/LADDER1164.json) · [Eye comparison](../results/commute_1164_20261107/EYE_VERDICTS1164.json).

NEXT: {NEXT}
<!-- END_STEP1164 -->
'''
    ledger.write_text(daily+text+entries)
    (ROOT/'README.md').write_text(f'''# Noita Eye Messages

**{title} COMMUTE is {v['overall']}; the reopened additive Z83 model received one {eye['route'].lower().replace('_',' ')} run.**

The Eye counts 119 and 128 fall inside the commuting full-window range 8–273; trimmed cores have only 2 defined squares. The pilot fails, and the subset with similar passage counts has just 3 commuting and 3 noncommuting packets, so no quantitative family exclusion is earned. All 16 commuting packets have false noncommutation on maximal windows while the true core maps commute within each packet.

The exact additive consumer passes six complete small-puzzle key sets, two proved faults, a mechanism-off test and two full-key controls. Its paid count 56^27 × 83! clears COUNTGATE1141. Ladder: {', '.join(r['rung']+' '+r['status'] for r in lad['rows'])}; L*={lad['Lstar']}; owner gate={gate['status']}. Eye={p['status']}, certified legal prefix={p.get('proven_sat_horizon',0)} cells; capped searches stay unresolved. All 32 cohort files replay byte-for-byte.

[COMMUTE report](notes/COMMUTE_20261107.md) · [Eye comparisons](results/commute_1164_20261107/EYE_VERDICTS1164.json) · [MARATHON99](notes/MARATHON99_20261107.md) · [Ledger](notes/IDEAS.md) · [Research map](research-map.html)

NEXT: {NEXT}
''')
    mp=ROOT/'data/research-map.json';m=read(mp);msg=f'Step1164COMMUTE:UNCLEARpilot;Eye119/128/2versuscommuting8–273/8–273/0–24,trimmed2defined;branchAadditiveZ83,56^27×83!,sixcompleteoraclespass;ladder'+str([(r['rung'],r['status']) for r in lad['rows']])+f';L*={lad["Lstar"]};gate={gate["status"]};Eye={p["status"]};readable={readable}.'
    m['updated']='2026-11-07';m['history'].insert(0,dict(date='2026-11-07',summary=msg));node=next(n for n in m['nodes'] if n['id']=='copy-structure-admission-1163');node['observed']+=' '+msg;node['limits']+=' Step1164rawcountsremove saturation but the pilot remains unpowered. Conditional relabelling refutations are not universal Eye exclusions. All but three commuting packets fall outside the matched passage bracket; trimmedEyehas2squares. Exact count admission is not recovery power; capped consumers remainUNKNOWN. A posthoc synthetic failed-minus-closed count separates these32trainingpackets only; it earns no fresh qualification or Eye-score credit.';node['next']=NEXT;node['revisitWhen']='A newly frozen failed-minus-closed square score separates fresh commuting and noncommuting controls with adequate passage-count matching before COPYSTRUCT2 admission is rebuilt.';node['status']='inconclusive';node['evidence'] += [dict(label='COMMUTE raw counts and additive decoder',path='notes/COMMUTE_20261107.md'),dict(label='COMMUTE exact Eye legality and comparison horizons',path='results/commute_1164_20261107/EYE_VERDICTS1164.json')];write(mp,m)
    write(R/'ACCOUNTING1164.json',dict(awake_minutes_at_document=elapsed/60,children=len(children),all_reaped=True,solver_peak_rss_bytes=solver_peak,physical_replay_characters=rep['physical_characters'],Eye_source_imports=dict(stage1_detector=1,stage3_legality=1),gate_correct_counts=gate.get('correct_counts',[]),readable_eye=readable,limits=dict(seconds=12600,solver_child_bytes=6*1024**3,numerical_workers=1)))
def manifest():
    state=G/'STATE1164.json'
    if state.exists():
        x=read(state);x.update(current='Research and replay complete; final delivery checks',active_exec_session=None,all_solver_children_reaped=True);write(state,x)
    reused={p['path']:p for p in read(R/'EYE_STAGE_ARTIFACTS1164.json')['files']};files=[]
    for p in sorted(G.rglob('*')):
        if p.is_file():files.append(reused.get(str(p.relative_to(ROOT))) or pin(p))
    write(R/'GENERATED_MANIFEST1164.json',dict(files=files,file_count=len(files),bytes=sum(p['bytes'] for p in files),ignored_root='generated/cm1164',sources=pin(R/'SOURCES1164.json'),seeds=read(R/'RESERVATIONS1164.json')['seeds'],random_seeds=read(R/'FREEZE1164.json')['random_iid_seeds']+read(R/'FREEZE1164.json')['random_conditioned_seeds'],replay_command=PY+' scripts/cm1164_replay.py',fresh_destination_command=PY+' scripts/cm1164_limit.py --cap 120 --memory 6442450944 --mode libproc --receipt generated/cm1164/reproduction.monitor.json -- scripts/cm1164_reproduce.py --output generated/cm1164/reproduction',dependencies='Python3.12,numpy,ortools,Appleclang++C++17,Git,Node;alllibrarythreads1;noinstallation',versions=pin(R/'VERSIONS1164.json'),Eye_hashes_reused_from_authorized_stage=True,scope='Hashes authenticate the observed run. Synthetic input packets replay byte-for-byte; hardware timing, resource receipts, compiler binaries and runtime logs are not asserted to be byte-identical on another run.'))
def main():
    clock('stage4_before');o=child('scripts/cm1164_replay.py',[],120,'final_replay');assert o['reason']=='EXIT',o
    # An independent destination authenticates exact detector/packet bytes too.
    o=child('scripts/cm1164_reproduce.py',['--output','generated/cm1164/reproduction'],120,'fresh_destination_reproduction');assert o['reason']=='EXIT'
    document();mapchecks();manifest()
    folds=read(R/'LEDGER_FOLD1164.json')['files']
    for row in folds:subprocess.run(['git','add','-u','--',row['path']],check=True)
    alert=ROOT/'notes/ALERT_COMMUTE_1164.md'
    if alert.exists():subprocess.run(['git','add','--',str(alert.relative_to(ROOT))],check=True)
    write(R/'VALIDATION1164.json',dict(map_build='PASS',research_map_node_tests='PASS',replay='PASS',fresh_destination_reproduction='PASS',historical_pins='PASS',all_children_reaped=True,syntax='Imported all numerical and controller modules;reduced/fullcontrolsPASS',artifact_budget='Required staged check run by checkpoint before commit',reproduction_command=PY+' scripts/cm1164_replay.py'))
    clock('stage4_complete');checkpoint('stage4 replay manifest ledger map verification and final closeout')
if __name__=='__main__':main()
