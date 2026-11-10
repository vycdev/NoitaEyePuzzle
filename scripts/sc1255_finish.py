"""Summarize the completed frozen ladder and perform task-owned closeout."""
from sc1255_common import *


def main():
    clock('closeout_start')
    assert not (R/'STAGE4_ELIGIBLE1255.json').exists(),'Conditional extension must be completed first'
    grades=[read(R/f'GRADE_k{k}.json') for k in (4,8,16,26)]
    assert not grades[-1]['passed'],'Eligible cohort must be completed first'
    for helper in ('sc1255_anatomy.py','sc1255_restore.py','sc1255_audit.py'):
        subprocess.run([PY,'-B','scripts/'+helper],check=True)
    rows=[];counts={};stats=[];lost=[]
    for rung in grades:
        k=rung['k'];cells=[]
        for solver in ('SWAPCEGAR','SWAPFIND1253'):
            gs=[next(g for g in rung['grades'] if g['solver']==solver and g['language']==lang) for lang in ('EN','FI')]
            count=sum(g['certified'] for g in gs);counts[(k,solver)]=count
            times=', '.join(f'{g["inclusive_seconds"]:.2f}' for g in gs)
            cells.append(f'{count}/2; {times}')
            if solver=='SWAPCEGAR':
                values=[]
                for g in gs:
                    a=g['anatomy']
                    if 'rounds' in a:values.append(f'{a["rounds"]} / {a["nogoods"]} / {a["mean_nogood_length"]:.2f}')
                    else:values.append('terminal counters lost');lost.append(g['tag'])
                stats.append(f'|{k}|'+ '|'.join(values)+'|')
        rows.append(f'|{k}|'+ '|'.join(cells)+'|')
    kstars={solver:max([g['k'] for g in grades if counts[(g['k'],solver)]==2],default=None) for solver in ('SWAPCEGAR','SWAPFIND1253')}
    count_text={solver:', '.join(f'{counts[(k,solver)]}/2 at k={k}' for k in (4,8,16,26)) for solver in ('SWAPCEGAR','SWAPFIND1253')}
    caps=[g for r in grades for g in r['grades'] if g['status']=='FOREGROUND_CAP']
    cap_text='; '.join(f'{g["language"]} {g["solver"]} k={g["k"]}: {g["inclusive_seconds"]:.2f}s including termination/reap' for g in caps)
    elapsed=clock('research_and_replay_complete');now=utc()
    row='|2026-11-10|1255|SWAPCEGAR v1|B supplied, s=2, k=4/8/16/26; 83 cards/A27; space swap supplied|Not established; all 98–136 letters/body (1,027 total) supplied; no qualifying four-plant cohort|300s/call; conditional 600s cohort ineligible|'
    next_task='Prove and add conditional forced-partner clauses to SWAPCEGAR on reduced exhaustive decks, then test fresh k=8 plants with B supplied.'
    report=f'''# SWAPCEGAR — step 1255, lane 2

**No increase over frozen 1253: both have k*=4 on this two-plant ladder.**
SWAPCEGAR certifies {count_text['SWAPCEGAR']}; 1253 certifies
{count_text['SWAPFIND1253']}. No newly readable text appeared; the entire plaintext was supplied.
The full family's known-letter minimum remains **not established**. The cohort,
matched nulls, s=4 and unknown-B stages are ineligible and not run. Capped searches
remain UNKNOWN for family exclusion; no Eye run, SIGNAL or recovery-gate credit.

|Unknown swaps k|SWAPCEGAR: certified; inclusive seconds EN, FI|Frozen 1253: certified; inclusive seconds EN, FI|
|---:|---|---|
{chr(10).join(rows)}

Failures are capped. Foreground cutoffs: {cap_text}; small inclusive overshoots
are termination overhead and no key is credited. Other failed calls return
their own CAPPED result before 300s.

The law is the unchanged 1250/1253 encoder: U_a(x)=B[T_a(x)], emit before update,
83 cards, A27 readers 3a, nine reset bodies/1,027 characters. Plants have exact
support 2; legal solutions allow identity or one swap; no no-double filter.
The fixed order is a through z; space is supplied at every k. Whole text, card
names q, B and all other swaps are supplied. **B supplied gives more than the
family allows.** Success is any legal key re-encrypting every body exactly,
checked by the inherited independent physical, pull and decode certifier.

NOVELTY1255: Unlike 1250's global residual CP-SAT and 1253's explicit first-hit
branching, incremental Glucose4 chooses support cells and retains exact simulation
nogoods across proposals. Each letter has zero or two true cells, using python-sat
sequential at-most-two plus no-singleton clauses. A missed endpoint fixes every
visited false cell and, whenever a swap is hit, both true support cells. Those two
cells force the whole swap by cardinality. Induction preserves the entire backward
path under these restrictions, so their negation is sound. Every mismatch is
batched; repeated occurrences share one swap. No optional strengthening is used.
This is repository-relative novelty. Freeze **2f0445e1a** was pushed before the
ladder plants; baseline engine bytes match **216b1e024** and remain unchanged.

Correctness passes ten full-size known-key plants/**10,270 characters**, 18 reduced
6–10-card sets/**22,152 complete keys**, exact enumerated solution-set agreement,
**1,817,655** antecedent/endpoint checks and **8,424** solution/clause checks.
Both injected reset/interior faults are rejected. Reuse audit proves all 14
encoder/generator/certifier functions identical to 1250/1253 apart from receipt names.

|k|SWAPCEGAR EN: rounds / distinct nogoods / mean length|FI: same metrics|
|---:|---|---|
{chr(10).join(stats)}

English k=8/16/26 each simulates only the initial identity proposal, then spends
about 296s in CDCL seeking a second proposal; simulation takes .028/.044/.063s.
The support-cover clauses, rather than simulation speed, are the observed bottleneck.
Finnish k=8 uses only four of its eight unknown letters (a,d,e,h); English uses
all eight. The k*=4 result is conditional on this order and these two plants.
Foreground-killed terminal counters remain unavailable; `ANATOMY1255.json`
separately reproduces the deterministic first proposal without an endpoint-constrained
SAT call, never substituting it for missing totals.

Reserved before plants: PG75562 (*The Assassination Bureau, Ltd.*), PG75565
(*The man with a grouch*), Wikisource *Jumalien hämäryydessä* and *Kykenemätön*.
The 1253 provider-ID/title/linked Gutenberg–Runeberg alias audit includes 1254's
pushed reservation. It is not an exhaustive anthology census. Two English genre
preflight mistakes (PG75563/75564) were replaced before every plant; superseded
receipts are retained. Pinned A27-folded prose uses the inherited S3 projection:
patched prose, not untouched natural windows. The same EN/FI plants serve both
solvers at every k. Each rung's outputs are hash-sealed before answer files open;
this is procedural separation, not OS blinding.

Start **2026-11-10T12:41:25Z**; deadline **16:11:25Z**. Research/replay checkpoint
**{now}**, **{elapsed:.1f} charged awake seconds** (UTC elapsed on the nonsleeping
Mac). Stage/call clocks and the ≥6 GiB launch floor pass. One single-thread solver
child at a time, at most two compute workers; every child is reaped.
Only public sources were fetched; no package install, Eye/private/
historical-answer input, forbidden generated directory, game/account, external
research post, other-process intervention, settings or power/event-log access.
Shared ledgers/maps are untouched by this step. Compact receipts:
`results/swapcegar_1255_20261110/`; ignored bulk: `generated/sc1255/`.
`sc1255_restore.py --fetch-sources` reproduces input/answer hashes without reading
retained answers; the bulk manifest gives commands, dependencies and seeds.

|Date|Step|Solver|Family version|Known letters needed|Budget|
|---|---|---|---|---|---|
{row}

NEXT: {next_task}
'''
    (ROOT/'notes/SWAPCEGAR_20261110.md').write_text(report)
    pending=f'''# Step 1255 — lane 2 pending rows

The lazy-nogood solver passed exact correctness checks but did not improve the largest two-plant rung over frozen 1253: both reach k=4.
No new readable text appeared, the conditional cohort was ineligible, and the full-family known-letter minimum remains unestablished.

|Tier 1 hypothesis|Test and expected observation|Result|Numerical evidence|
|---|---|---|---|
|SWAPCEGAR1255: incremental support-cell CDCL with exact simulation nogoods improves the B-supplied one-swap scale boundary.|Pushed solver freeze, same two fresh EN/FI plants for new/frozen1253 at k=4/8/16/26; require complete legal nine-body replay in300s.|UNCLEAR for family; no scale improvement in this pilot; no exclusion, SIGNAL or gate credit.|New: {count_text['SWAPCEGAR']}. Baseline: {count_text['SWAPFIND1253']}. Both k*=4. English new solver stalls after its first proposal at k8/16/26. Lost terminal counters are reported separately from initial-proposal replay.|
|SWAPCEGAR1255 semantic qualification.|Known-key simulator replay, exhaustive reduced solution sets and direct clause checks, two faults.|PASS; semantics only.|10,270 characters;18 sets/22,152 complete keys;1,817,655 antecedent checks;8,424 solution/clause checks;2/2 faults rejected.|

|Date|Step|Solver|Family version|Known letters needed|Budget|
|---|---|---|---|---|---|
{row}

B supplied gives more than the family allows; q, all plaintext and all other swaps are also supplied. Nominal k counts absent letters; FI k8 uses only four unknown letters. No shared ledger/map edit.

Report: [SWAPCEGAR](../SWAPCEGAR_20261110.md). Receipts: `results/swapcegar_1255_20261110/`.

NEXT: {next_task}
'''
    (ROOT/'notes/pending/step1255_IDEAS_ROWS.md').write_text(pending)
    dump('FINAL1255',dict(utc=now,awake_seconds=elapsed,deadline=DEADLINE.isoformat(),
         kstar=kstars,counts=[dict(k=k,solver=s,certified=v,plants=2)for (k,s),v in counts.items()],
         lost_terminal_counters=lost,tracked_known_letters=None,new_readable_text=False,
         cohort='not eligible',stage4='not eligible',next=next_task))
    checkpoint('final report replay audit artifact budget and pending rows')


if __name__=='__main__':main()
