"""Write the bounded TRAJPROP closeout after a failed names-supplied gate."""
import sys
sys.dont_write_bytecode=True
import tp1335_run as t
import shutil
import time

def main():
    t.clock('report_before')
    s1=t.read(t.R/'STAGE1.json');assert s1['solved']<3,'Continue the gated task before writing this failure closeout.'
    hybrid=t.read(t.R/'HYBRID.json');assert hybrid['solved']<3,'Continue gated stages after a hybrid pass.'
    lad=t.read(t.R/'LADDER_FINAL.json');checks=t.read(t.R/'CHECKS.json');audit=t.read(t.R/'AUDIT.json');budget=t.read(t.R/'BUDGET_AUDIT.json')
    order=[p['tag'] for p in t.plants()];labels=['W8 EN','W8 FI','free EN','free FI']
    def record(k,tag,engine):return next(r for r in lad['records'] if r['k']==k and r['engine']==engine and r['tag'].endswith(tag))
    def cell(r):return f"{'S' if r['status']=='SAT' else 'C' if r['status']=='CAPPED' else r['status']}; {r['launch_to_reap_seconds']:.2f}; {r['root_fixed']}; {r['nodes']:,}"
    table=['|Hidden rows k|Case|TRAJPROP v2: result; seconds; root; nodes|Frozen SAT: result; seconds; root; decisions|','|---:|---|---|---|']
    for k in (1,3,8,14,26):
        for tag,label in zip(order,labels):table.append(f"|{k}|{label}|{cell(record(k,tag,'traj'))}|{cell(record(k,tag,'sat'))}|")
    largest=[]
    for tag,label in zip(order,labels):
        values=[max([r['k'] for r in lad['records'] if r['engine']==engine and r['tag'].endswith(tag) and r['status']=='SAT'] or [0]) for engine in ('traj','sat')]
        largest.append(f'{label} {values[0]}/{values[1]}')
    names=['|Whole text, names supplied, all moves hidden|Result / seconds|Root fixed /783|DFS nodes|Most fixed during search*|','|---|---|---:|---:|---:|']
    for tag,label in zip(order,labels):
        r=next(r for r in s1['records'] if r['tag'].endswith(tag));names.append(f"|{label}|{r['status']} / {r['launch_to_reap_seconds']:.2f}|{r['root_fixed']}|{r['nodes']:,}|{r['best_search_fixed']}|")
    htable=['|Optional trajectory-root + frozen SAT|Result / seconds|Root fixed /783|Boolean decisions|','|---|---|---:|---:|']
    for tag,label in zip(order,labels):
        r=next(r for r in hybrid['records'] if r['tag'].endswith(tag));htable.append(f"|{label}|{r['status']} / {r['launch_to_reap_seconds']:.2f}|{r['root_fixed']}|{r['nodes']:,}|")
    elapsed=time.monotonic()-t.read(t.R/'START.json')['start_monotonic'];free=shutil.disk_usage(t.ROOT).free
    peak=audit['peak_observed_single_worker_rss_bytes']/1024**3
    maxover=budget['max_over_nominal_seconds']
    uniques=s1['uniqueness']+hybrid['uniqueness']
    unique='No key was found to block; no full-size uniqueness claim is made.' if not uniques else 'Read-path uniqueness results: '+', '.join(r['tag']+' '+r['status'] for r in uniques)+'.'
    text=f'''# TRAJPROP — step 1335, lane 2

**Dedicated trajectory propagation makes the supplied-component ladder much easier, but does not establish wide/free recovery: {s1['solved']}/4 names-supplied whole-text plants solved; the optional root-to-SAT arm solves {hybrid['solved']}/4, each at 1,200 seconds/case.** Readable text is supplied synthetic prose in verified controls; no unknown plaintext was recovered. Names-unknown plants/nulls, fresh plants and 75%-known recovery are **SKIPPED_RULE** because neither arm reaches the required 3/4 Stage 1 gate. No Eye input was read, hashed or fitted; no owner-gate credit or family exclusion.

Stage 0 **PASS**: the same four five-card tests as 1330 have exactly identical full key sets under trajectory search, brute force and frozen SAT over **297,176 legal candidates**. Two additional four-card tests compare all and read-path-blocked solution sets with brute force over **300 candidates**, including multiple solutions. All four 29-card true keys satisfy the propagator; independent pull-encryption/push-decryption round trips pass **36 messages /4,108 characters**. Every recorded pilot root key domain retains the true key ({audit['root_entries_checked']:,} audited entries).

The family is unchanged from 1330: 29 cards, A27, readers `floor(29*x/27)`, emit then pull through `F_x=(T_x+1)%29`, T0 identity, W8 support≤8/free permutations, no-double edges, shared resets and merged prefixes. C++ uses forward/inverse permutation domains, composition filters, matching/SCC all-different pruning and the hard support bound. MRV covers key/state entries in both directions, with geometric restarts and no learned nogoods or language model. The preserved v1 pilot branches only on forward keys; v2 repeats correctness/native ladder checks with full MRV. [Model](../results/trajprop_1335_20261116/MODEL.md), [freeze](../results/trajprop_1335_20261116/V2_PROTOCOL.json).

Hidden rows are letter IDs 1..k; all other true moves and starting names are supplied. **S**=legal exact encryption/decryption, **C**=capped. Times include launch/build/reaping; root counts include supplied rows and the 29 identity entries. C++ nodes and Boolean decisions are different units.

{chr(10).join(table)}

Largest solved k (trajectory/SAT): {', '.join(largest)}. The k26 rows give the requested no-moves-supplied root comparison. Historical 1330 search-time permanent counts were 32–42; these new SAT columns are propagation-only root counts.

{chr(10).join(names)}

The optional arm adds root-domain exclusions and singleton move edges to frozen 1330 SAT. All six tiny key sets remain unchanged; the four planted keys pass 3,248 root-domain checks. [Freeze](../results/trajprop_1335_20261116/HYBRID_PROTOCOL.json).

{chr(10).join(htable)}

*Search counts include guesses and earn no recovery credit. {unique} Unused letter rows 4/7/4/8 admit at least 16/128/16/256 legal keys for identical text and ciphertext ([witnesses](../results/trajprop_1335_20261116/UNUSED_EQUIVALENCE.json)). Uniqueness blocks omit unread entries; the tiny tests validate this quotient.

The chain domains reveal facts hidden by binary multiplexers when sufficient true actions anchor the paths. With every nonidentity action hidden, the remaining coupled permutations still defeat this search; capped results are UNKNOWN for family exclusion. Unused letter moves are still included in the branching candidates; their independent completion is the next test.

|Date|Step|Solver / family version|Known letters needed|Budget / tracked result|
|---|---|---|---|---|
|2026-11-16|1335|TRAJPROP v2 + root/SAT arm;W8/free,29 cards,A27,T0 identity,no-double,readers supplied|Unestablished;1027/1027 supplied in development|1200s/case/arm,2 workers;native {s1['solved']}/4,root/SAT {hybrid['solved']}/4;names unknown/fresh/75% unrun;no new qualifying recovery number|

Start **2026-11-16T18:11:16Z**; close checkpoint **{t.utc()}**, **{elapsed:.1f}/10800 awake seconds**. Initial disk 115.59GiB; minimum {audit['min_recorded_free_bytes']/1024**3:.2f}GiB; no launch below 6GiB. Planned builds≤2.85GiB SAT/0.15GiB native/1GiB compiler; observed worker peak **{peak:.2f}GiB**, below 12GiB. Two workers maximum; all{audit['launches']} children reaped. One baseline SAT kill occurred 0.011s beyond 300s; reaping finished {maxover:.3f}s over, with no key. Later watchdogs reserve 1.5s. The optional nice denial occurred before SAT construction ([correction](../results/trajprop_1335_20261116/BOOTSTRAP_CORRECTION.json)). Historical pins and shared files are preserved.

Receipts: [checks](../results/trajprop_1335_20261116/CHECKS.json), [final ladder](../results/trajprop_1335_20261116/LADDER_FINAL.json), [Stage1](../results/trajprop_1335_20261116/STAGE1.json), [root/SAT](../results/trajprop_1335_20261116/HYBRID.json), [audit](../results/trajprop_1335_20261116/AUDIT.json), [budgets](../results/trajprop_1335_20261116/BUDGET_AUDIT.json), [bulk/regeneration](../results/trajprop_1335_20261116/BULK_MANIFEST.json).

NEXT: Factor unused letter moves out of TRAJPROP, complete them legally, and rerun the four whole-text plants.
'''
    (t.ROOT/'notes/TRAJPROP_20261116.md').write_text(text)
    pending=f'''# Step 1335 pending Tier 1 rows

Dedicated card-trajectory propagation passes exact tiny checks and substantially improves the fixed-component ladder, but solves {s1['solved']}/4 whole-text 29-card W8/free plants with names supplied; its root-to-SAT arm solves {hybrid['solved']}/4 at 1200 seconds/case/arm. Readable prose is supplied in synthetic controls; names-unknown/null/fresh/75% stages are gated off, and no new readable plaintext or qualifying recovery number appears.

|Date|Step / Tier|Hypothesis / expected observation / test|Result|Tracked known-letter number / budget|Evidence|
|---|---|---|---|---|---|
|2026-11-16|1335 / Tier1|TRAJPROP v2 explicit forward/inverse card paths could expose chain facts hidden by 1330 SAT; exact permutation propagation should recover W8/free actions; test tiny full sets, fixed-row ladder and four whole-text plants|UNCLEAR: strong ladder/root propagation; native {s1['solved']}/4 and root/SAT {hybrid['solved']}/4, all unknown-key caps UNKNOWN for exclusion|29cards/A27,W8/free,T0 identity,no-double,readers supplied;1027/1027 known in development, required number unestablished;300s ladder/1200s main,2 workers|notes/TRAJPROP_20261116.md;results/trajprop_1335_20261116/|
|2026-11-16|1335 / Tier1|Trajectory root-domain deductions could make frozen 1330SAT recover unknown wide/free moves; test six complete tiny key sets and four names-supplied plants with every root exclusion added as a unit|UNCLEAR: root/SAT {hybrid['solved']}/4 legal complete recoveries; caps remain UNKNOWN for exclusion|All1027/1027 supplied;1200s/case,2 workers; no qualifying names-unknown/fresh row|results/trajprop_1335_20261116/HYBRID.json;results/trajprop_1335_20261116/HYBRID_TINY.json|

No cipher SIGNAL, Tier2 promotion, Eye fit or owner-gate credit. The 98%+proven-equivalence gate and historical pins remain unchanged.

NEXT: Factor unused letter moves out of TRAJPROP, complete them legally, and rerun the four whole-text plants.
'''
    (t.ROOT/'notes/pending/step1335_IDEAS_ROWS.md').write_text(pending)
    t.write(t.R/'STAGE0.json',dict(pass_all=True,checks=checks,ladder='LADDER_FINAL.json',continued=True,reason='Trajectory solves cases at k>=8; fixed-component ladder clearly improves over frozenSAT.'))
    t.write(t.R/'LATER_STAGES.json',dict(names_unknown='SKIPPED_RULE',nulls='SKIPPED_RULE',fresh='SKIPPED_RULE',known75='SKIPPED_RULE',reason=f'Stage1 requires>=3/4; native {s1["solved"]}/4,rootSAT{hybrid["solved"]}/4',unique=uniques))
    t.write(t.R/'CLOSE.json',dict(utc=t.utc(),elapsed_awake_seconds=time.monotonic()-t.read(t.R/'START.json')['start_monotonic'],free_bytes=free,all_children_reaped=True,stage1_solved=s1['solved'],hybrid_solved=hybrid['solved'],stopped_on_gate=True,shared_ledger_edited=False,readable_unknown_plaintext=False))
    print(f'Report words: {len(text.split())}; elapsed {elapsed:.1f}s; main solved {s1["solved"]}/4')
if __name__=='__main__':main()
