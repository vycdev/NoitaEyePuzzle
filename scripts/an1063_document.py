"""Lane1 final prose and existing-map update from sealed receipts only."""
from an1063_common import *
def main():
    clock('documentation_before');pilot=read(R/'PILOT_GRADES1063.json');ladder=read(R/'LADDER1063.json');choice=read(R/'LADDER_SELECTION1063.json');recount=read(R/'FINAL_RECOUNT1063.json');anatomy=read(R/'ANATOMY1063.json');outcome=read(R/'OUTCOME1063.json')
    gate=read(R/'GATE1063.json') if (R/'GATE1063.json').exists() else None
    draft=read(R/'REQUEST_DRAFT_1063.json') if (R/'REQUEST_DRAFT_1063.json').exists() else None
    next_task=outcome['next_task'];gate_text=f"{gate['status']}: {gate['owner_passes']}/4 owner successes, {gate['null_emissions']}/4 null emissions" if gate else 'NOT_ADMITTED: neither development arm passes the frozen ladder'
    pilot_table='\n'.join(f"|{arm}|{z['true']}/4|{z['false_legal']}|{z['exact']}/4|{z['null_emissions']}/4|" for arm,z in pilot['arms'].items())
    ladder_table='\n'.join(f"|{z['arm']}|{z['budget']}|{z['owner_passes']}/4|{z['null_emissions']}/1|{z['status']}|" for z in ladder['table'])
    fresh=read(R/'NEW_ANATOMY1063.json')['rows'];fresh_table=[]
    for case in range(4):
        pair=[next(z for z in fresh if z['role']=='development' and z['case']==case and z['arm']==arm) for arm in ['A','B']]
        names=[z['selected_key_names_right'] if z['selected_key_names_right'] is not None else [v['names_right'] for v in z['best_states'] if v['at_true_root']][-1] for z in pair]
        fresh_table.append(f"|{case}|{pair[0]['true_root_rank']}|{pair[0]['true_root_native_seconds']:.3f} / {pair[1]['true_root_native_seconds']:.3f}|{names[0]} / {names[1]}|")
    naming=[]
    for c in range(4):
        a=next(z for z in anatomy['rows'] if z['case']==f'pilot_plant{c}' and z['arm']=='P1_48');b=next(z for z in anatomy['rows'] if z['case']==f'pilot_plant{c}' and z['arm']=='TIED_48')
        naming.append(f"|{c}|{a['true_root_rank']}|yes / yes|{a['stages'][0]['names_right']}/83|{b['stages'][0]['names_right']}/83|")
    prices='No REQUEST_DRAFT_1063 exists; no Eye price is admitted.'
    if draft:
        prices='REQUEST_DRAFT_1063 exists and is **unsubmitted**. '+ '; '.join(f"{p['workers']} worker(s): parent {p['parent_native_wall_hours']:.3f} h, all controls plus parent {p['total_native_wall_hours']:.3f} h native-cap wall ceiling ({p['total_conservative_C_plus30_wall_hours']:.3f} h with C+30 overhead)" for p in draft['prices'])+'. These are ceilings, not measured forecasts.'
    text=f'''# P1 annealing at 48 letters — step 1063

**1057 is complete: both candidates are TRUE, exact 1,027/1,027 recoveries and the same legal key.** The completed comparison is untied48 **1/4**, tied48 **1/4**, tied0 **0/4**, with **0/12** matched-null emissions. The new ladder is **{ladder['status']}**. Fresh owner gate: **{gate_text}**. No Eye message was decoded or fitted; readable text here is synthetic only.

## Clock and scope

Start **2026-11-05 09:22:40 UTC**, lane1, one numerical worker and one library thread. The restart direction arrived during this same administrative window; it did not reset the clock. Every elapsed wall second is conservatively charged as awake/machine time. The stricter overall ceiling is190minutes, with15reserved for closeout, so numerical research stops by175minutes. Stage1 sealed at28.668minutes and graded at29.226minutes; original and continuation budgets were unchanged.

Reservations were pushed as `ba6a94738` before any new plant. The initial audit parsed1,504 committed metadata observations and excluded2,179 IDs; sixteen candidates were reserved from the eighteen unreserved English-catalogue books. PG35414/49621/47634/75017 were excluded. Sources are fresh public Gutenberg books, with language/length and raw/normalized/collapsed hash checks before use. Rejected candidates remain reserved; no plant is discarded for visibility.

**Audit-scope error and correction:** the inherited filter mistakenly parsed six top-level metadata descriptors under the protected1015alias,24observations across clone heads. The parser extracted reservation IDs/hashes; no protected input/output stream, private fixture or answer file was opened. [PRECHECK1063](../results/anneal48_1063_20261105/PRECHECK1063.json) preserves the exact descriptor/hash exposure. Numeric1045/1050 and alltt1015/tolerant-windows aliases are now excluded before listing. The corrected audit completed at33.472minutes, before any new source plant, with1,487 observations and no reservation collision. Thus reservation publication met15minutes, but the corrected Stage0 audit missed that milestone; this is not claimed as an entirely scope-compliant precheck.

PROTOCOL1057 does not actually name a512-entry menu. Exact1051PINS metadata resolves the original A27menu and512-entry subset of shape `[24,24,0,0,0,0,0,0,0]`. Both files received hash-only verification; menu contents and Eye ciphertext remained unopened. Historical hashes and all261 files in1057's generated manifest remain unchanged.

## Completed 1057 pilot

Only the four portfolios named by CONTINUATION1057 ran: plant2/tied0 and all three arms on plant3. Each received the original60-second annealing/240-second LDS split, seeds, root order, ties and openings. All eight native stages capped with no emission. Existing twenty streams were skipped and preserved. The complete24-stream output seal was pushed as `e95f726cb` before answer comparison.

|Arm|TRUE|FALSE_LEGAL|Exact|Null emissions / trials|
|---|---:|---:|---:|---:|
{pilot_table}

Both candidates come from plant1: untied at54.3475native seconds, tied at56.743seconds. They recover every plaintext character and all83 card names. The sealed outputs show **one distinct emitted legal key** across those two emissions. No FALSE_LEGAL was observed, so AMBIGUOUS_48 was not triggered. This does not prove uniqueness of every legal plaintext/key. [Constructive equivalence receipts](../results/anneal48_1063_20261105/EQUIVALENCE1063.json) and independent physical replay verify the key domain, bijection, all nine resets and exact ciphertext reproduction; residual sets are empty.

|Plant|True-root rank /729|Visited, untied / tied48|Untied annealing best names right|Tied48 annealing best names right|
|---|---:|---|---:|---:|
{chr(10).join(naming)}

Each48-letter stage reaches the true root as its **first observed surviving root**. Later unvisited roots remain UNKNOWN; the trace does not prove there are no other legal roots. The initial local freeze's phrase "sole legal root" is corrected by ANATOMY_SCOPE1063 to "sole observed legal root among visited roots." The zero-letter arm never reaches it in any of the four plants. At48letters, the three failures are a naming/search wall on these cases, not starvation behind an earlier surviving root. All true raw ranks exceed30, so truncating to the top30 would discard every true root in this cohort. Original1057 root records have no timestamps: exact historical seconds per root are unrecoverable without forbidden reruns. Native stage totals and root visit/legal flags are retained, and the continuation adds parent-observed line intervals. [ANATOMY1063](../results/anneal48_1063_20261105/ANATOMY1063.json) records both annealing and LDS states without pretending the missing historical times were measured.

## Frozen development ladder

Controls pass: eight complete reduced answer sets, four full-size supplied-key replays, three deliberate faults and a sliced-incompleteness control. The last checks that one chain initializes once over multiple turns and that an unfinished sampled root remains UNKNOWN. These validate physical acceptance and scheduling, not stochastic completeness.

ArmA keeps P1's native policy. ArmB cycles all729 roots in each input's1048return order, with60-second turns and persistent current/best chain state, until the same360-second global cap. The60-second slice preserves the prior54–57-second successes; retaining all roots avoids the known rank failure. When only one root survives, repeated turns continue its chain rather than turning this into an unequal60-versus360-second comparison. Proposal law, language table, fitness, acceptance and RNG are unchanged. Every call's first emission is graded at60/180/360seconds only after all ten streams are sealed.

The unchanged margin-zero builder retains all18copies/36opening forks. Fresh detector visibility qualifies3/4 plants: all four expose18reference windows, but plant2 has315/328 true pairs (96.04%purity); the other three have100%purity. All four stay. These are conditioned book excerpts with disclosed overlay joins, not uninterrupted prose or an unconditional model for Eye text. One structural null is assigned to each arm.

|Arm|Budget, seconds|Owner successes|Null emissions|Verdict|
|---|---:|---:|---:|---|
{ladder_table}

All four new emissions are TRUE and exact 1,027/1,027 recoveries. Plant 0 emits at96.4815/97.1537seconds under A/B; plant 3 at25.0226/25.2812seconds. Plants 1 and 2 emit nothing under either arm. Null A caps without emission; null B rejects all729roots during propagation.

|Fresh plant|True-root rank /729|Native seconds at true root, A / B|Names right in final best or emitted state, A / B (of83)|
|---|---:|---:|---:|
{chr(10).join(fresh_table)}

B observes all729root propagations on plants0,1,2 and finds only the true root surviving; plant3 emits before that full scan, so its later roots remain UNKNOWN. On both failed plants, nearly all360seconds are spent at the correct root. The persistent sliced scheduler therefore does not remove this naming wall. [New anatomy](../results/anneal48_1063_20261105/NEW_ANATOMY1063.json) preserves per-root time totals, turns and name states; incomplete best permutations are not projected into recovered text.

The owner's literal selection rule is applied to each arm's first passing rung, then the lower median successful emission time. A pre-grading [rule reconciliation](../results/anneal48_1063_20261105/SELECTION_RULE1063.json) records that the initial local helper had prioritized budget before that median comparison; its original receipt/code are preserved. [LADDER_SELECTION1063](../results/anneal48_1063_20261105/LADDER_SELECTION1063.json) reports whether that implementation difference changed the selected arm. No solver, source, input, budget or success count is retuned. Development earns no owner-gate credit.

## Fresh gate and unsubmitted request

**{gate_text}.** {prices}

{('The separately frozen gate uses four new plants and four matched nulls; all eight outputs are sealed before grading. Its arm and cap come only from the development selection.' if gate else 'The frozen ladder stop rule forbids generating gate plants or drafting an Eye request. This is a declared calibration failure, not an external implementation blocker.')}

Any request is a specification only: four Eye-parent structural-null menus and four natural-opening decoys per entry precede the512-parent sweep, with exact pins and no retries of capped/completed calls. Its kill/resume plan finishes and seals the current call before stopping; unexpected hard interruptions remain UNKNOWN and are never retried. No job was submitted and no Eye ciphertext was decoded in this step.

## Independent accounting and closeout

Stage1 independently recounts69 native calls,26 witnesses and6,622 witness characters. Across1057 plus this whole step, the final independent recount has **{recount['combined_native_calls']} native calls, {recount['combined_witnesses']} witnesses and {recount['combined_witness_reencrypted_characters']:,} witness characters**. New source/seed/known-key plant replays cover{recount['plant_replay_characters']:,}characters separately; structural null recounts cover{recount['null_structural_characters']:,}. These categories are not silently added as new recovery successes. All new witnesses are independently checked against both the chart decoder and the physical card emitter.

Lane1 folds every delivered pending handoff available at closeout intoIDEAS, retaining the original bytes' hashes and historical snapshots. README and the existing naming-map node record the completed1057 result and this step; no new AGENTS section or Tier2/cipher SIGNAL is added. All task, bulk, temporary and cache writes stay inside this repository. No private fixture, historical Eye answer, game/Steam/login, installation, contact, external research post, unrelated-process intervention, system/power setting or event-log access occurs. The protected metadata exception above is disclosed rather than hidden by this statement.

Reproduction uses `/Users/vycdev/eyeloop/venv/bin/python` (the interactive shell has no `python` alias), the pinned C++17 toolchain, Git and Node. Exact commands, hashes, seeds, dependencies and ignored-file manifest are in REPRODUCE1063 and GENERATED_MANIFEST1063. Completed native calls must never be rerun as fresh evidence. Final map, test and staged-artifact checks are recorded in VALIDATION1063.

NEXT: {next_task}
'''
    (ROOT/'notes/ANNEAL48_20261105.md').write_text(text)
    a360=next(z for z in ladder['table'] if z['arm']=='A' and z['budget']==360)['owner_passes'];b360=next(z for z in ladder['table'] if z['arm']=='B' and z['budget']==360)['owner_passes']
    sentence4=(f"The fresh recovery test passed {gate['owner_passes']} of four cases and we wrote an unsubmitted request for the real puzzle." if draft else f"The fresh recovery test recovered {gate['owner_passes']} of four cases and did not permit a real-puzzle request." if gate else 'The new comparison did not meet the required threshold, so no fresh recovery test or real-puzzle request was allowed.')
    daily=f'''<!-- BEGIN_DAILY_STEP1063 -->
## Daily summary — November 5, 2026, step 1063

We finished the earlier experiment and confirmed that both reported candidates recovered the entire invented text.
The two methods using 48 supplied letters each recovered one of four messages, while the method with no supplied letters recovered none.
With up to six minutes of naming search, the original schedule recovered {a360} of four new messages and the rotating schedule recovered {b360} of four.
{sentence4}
No Eye message was decoded, and the next task is to {next_task[0].lower()+next_task[1:].rstrip('.')}.
<!-- END_DAILY_STEP1063 -->

<!-- BEGIN_STEP1063 -->
## Step1063 — Completed1057 and48-letter annealing ladder

|Date / tier / ID|Frozen test|Result and limits|
|---|---|---|
|2026-11-05 / Tier1 /1063-FINISH1057|Only four missing300s portfolios; preserve20prior streams and seal all24before answers.|TRUE2/2 emissions, same legal key, exact1027/1027and83/83names; untied48/tied48/tied0=1/1/0owner successes of4each, nulls0/12. True ranks249/123/183/92, reached as first observed surviving root in both48-letter arms; later unvisited roots remain UNKNOWN; zero-letter arm0/4visits. No FALSE_LEGAL or ambiguity claim.|
|2026-11-05 / Tier1 /1063-LADDER|Four fresh margin0plants, two structural nulls; untied nativeA versus persistent60s root-slicedB,360s caps,60/180/360grades.|{ladder['status']}; A{a360}/4,B{b360}/4at360s. All ten outputs sealed first; all four draws retained, visibility3/4. Root starvation unsupported on1057; caps remain UNKNOWN, no family exclusion.|
|2026-11-05 / Tier1 /1063-GATE-REQUEST|Only passing development arm/budget receives fresh4plant/4null owner gate; pass permits an unsubmitted512entry request.|{gate_text}. Request exists={bool(draft)}, submitted=false; Eye calls0. Protected1015metadata audit-scope error and corrected pre-plant audit disclosed in report.|

[Report](ANNEAL48_20261105.md); [completed1057grades](../results/anneal48_1063_20261105/PILOT_GRADES1063.json); [ladder](../results/anneal48_1063_20261105/LADDER1063.json); [independent recount](../results/anneal48_1063_20261105/FINAL_RECOUNT1063.json); [handoff hashes](../results/anneal48_1063_20261105/LEDGER_FOLD1063.json).

NEXT: {next_task}
<!-- END_STEP1063 -->

'''
    ideas=ROOT/'notes/IDEAS.md';old=ideas.read_text();assert '<!-- BEGIN_STEP1063 -->' not in old
    review='\n\nStep1063 completion: all24streams are now sealed and graded; untied48/tied48/tied0 finish1/1/0of4, both candidates TRUE/exact and the same key, nulls0/12. The earlier incomplete snapshot remains historical; see [the completion report](ANNEAL48_20261105.md).\n'
    old=old.replace('<!-- END_STEP1057 -->',review+'<!-- END_STEP1057 -->',1);ideas.write_text(daily+old)
    prior_note=ROOT/'notes/TIED_FAITHFUL_20261105.md';prior_note.write_text(prior_note.read_text()+ '\n\nLater completion — step1063: the four missing portfolios and all24sealed streams are graded in [ANNEAL48](ANNEAL48_20261105.md). Both candidates are TRUE, exact1027/1027and the same legal key; final owner successes1/1/0of4for untied48/tied48/tied0, nulls0/12. The partial historical receipts above remain unchanged.\n')
    (ROOT/'README.md').write_text(f'''# Noita Eye Messages

**P1 at 48 letters: 1057 is complete; new annealing ladder {ladder['status']}.**

Both old candidates exactly recover their invented message and are the same legal key. The completed pilot is untied 48: 1/4, tied 48: 1/4, tied zero: 0/4, with all twelve null trials silent. Both 48-letter arms reached the true starting setting in every plant; assigning the card names remained the bottleneck.

The fresh six-minute comparison gives native A {a360}/4 and rotating B {b360}/4 owner successes. Fresh gate: {gate_text}. {prices}

No Eye message was decoded or fitted in this step, and the puzzle remains unsolved. The report discloses a protected metadata audit-scope mistake and its corrected pre-plant check.

[Report](notes/ANNEAL48_20261105.md) · [Completed pilot](results/anneal48_1063_20261105/PILOT_GRADES1063.json) · [Ladder](results/anneal48_1063_20261105/LADDER1063.json) · [Ledger](notes/IDEAS.md) · [Research map](research-map.html)

NEXT: {next_task}
''')
    mp=ROOT/'data/research-map.json';data=read(mp);node=next(n for n in data['nodes'] if n['id']=='short-rule-free-naming-crib')
    node['observed']+=f" Step1063 completes1057: all24sealed streams, exactTRUE2/2emissions/samekey; P1_48/TIED_48/TIED_0owner1/1/0of4,null0/12. True ranks249/123/183/92are the first observed surviving roots in both48arms; later unvisited roots remainUNKNOWN. Fresh360s nativeA{a360}/4,persistent60s slicedB{b360}/4; {ladder['status']}. Gate {gate_text}; request exists{bool(draft)},unsubmitted,Eye calls0."
    node['limits']+=' Step1063 is conditioned fresh-book/copied-window calibration; visibility3/4, tiny sets and physical replay pass, caps exclude no family. Six protected1015metadata descriptors were parsed by the initial audit; corrected exclusions/audit precede every new plant, exposure disclosed. No readable Eye text or Tier2promotion.'
    node['next']=next_task
    for label,path in [('Step1063completedpilot/ladder','notes/ANNEAL48_20261105.md'),('Step1063independentrecount','results/anneal48_1063_20261105/FINAL_RECOUNT1063.json')]:
        if not any(z['path']==path for z in node['evidence']):node['evidence'].append(dict(label=label,path=path))
    write(mp,data);clock('documentation_checkpoint')
if __name__=='__main__':main()
