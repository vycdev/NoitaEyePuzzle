"""Human-readable report from sealed receipts; no raw Eye inputs."""
from tt1111_common import *

def render(power,ctl,ws,rows,fresh,elapsed,files):
    arm=power['arms']['L'];plants=sum(r['union']=='OPEN_RELAXATION'for r in arm['plants']);nulls=sum(r['union']=='DEAD'for r in arm['nulls'])
    ap=sum(r['tier_A_union']=='OPEN_RELAXATION'for r in arm['plants']);an=sum(r['tier_A_union']=='DEAD'for r in arm['nulls'])
    table=[]
    for key in ['0_24','24_49','49_83','83_137']:
        bins=[r['saturation'][key]for r in rows if r['saturation']]
        n=sum(x['positions']for x in bins)
        if not n:continue
        width=sum(x['mean_interval_width']*x['positions']for x in bins)/n
        count=sum(x['mean_q_values']*x['positions']for x in bins)/n
        full=sum(x['full_prior_interval']for x in bins)/n
        table.append(f'| {key.replace("_","–")} | {width:.3f} | {count:.3f} | {100*full:.2f}% |')
    namings=sum(r['naming_sum']for r in rows)/len(rows)
    ctl_times=[r['result']['seconds']for r in ctl['full']]
    books=read(R/'POWER_SOURCE1111.json')['books'];book_list=', '.join(str(b['book'])for b in books)
    note=f'''No readable Eye text appeared. Step 1111 did not read, hash or test an Eye packet.

# TICKTIER — step 1111, lane 3

Start: **2026-11-06T07:18:56Z**. Report checkpoint: **{dt.datetime.now(dt.timezone.utc).isoformat()}**, **{elapsed:.1f} measured awake seconds ({elapsed/60:.2f} minutes)**. The nonsleeping Mac has a 12,600-second cap. This task uses one serial research worker, with library threads fixed at one and no subagents. Stage checkpoints are committed and pushed.

**Control verdict: PASS. Research result: TICKTIER_POWER_WALL.** Both tiers retain all four fresh plants, but the strict nulls also survive. New Eye access is therefore unauthorized. This is a limit of this relaxation on the declared synthetic source/null law; it does not exclude LETTER_TICK or fail a recovery gate.

## Pins and mathematical scope

PINS1111 binds the 933/959 packet metadata SHA `{PACKET_SHA}`, the original 702-member 1105 catalogue, SOUNDNESS1105 and SOUNDNESS_EXTENDED1105, the 341 retained members, the strict null law and sealed null metadata, and the df1107 checker as a design reference. Only packet metadata was read. The Eye and sealed Eye-null packet paths were never opened or hashed.

All 341 retained LETTER_TICK members use R={{0}}; none from the original R={{0,1}} set survived 1105's synthetic screens. Source order, the 351 original normalized banks and the late chart switch at output index 49 are unchanged. The optional W arm freezes those 351 banks under R={{space}} or R={{space,e}}, without another quotient or source-order variant.

TICKTIER1111 and SOUNDNESS1111 were pushed before controls. Tier A evaluates the exact integer endpoint-clock relation for every same-glyph pair with other ticks free, projects it onto physical-site domains, intersects exact all-occurrence single-glyph paths, and propagates adjacent distinct-glyph facts. Tier B repeats forward/backward body paths, integer tick-count domains, forced/forbidden source-class ticks, adjacent distinctness and exact naming matching until no deletion remains. Integer sets retain holes; reported intervals are their enclosing bounds. The soundness proof shows that every full physical puzzle witness survives each deletion.

`OPEN_RELAXATION` means survival of necessary conditions. It supplies neither a joint schedule nor a nonempty exact legal naming census or plaintext. A cap is UNKNOWN. The owner gate still requires 98% correct characters plus certified ciphertext-equivalent residuals, exact re-encryption, at least 3/4 fresh successes and readable-free strict nulls; unique plaintext requires exact recovery.

## Controls

The **24 reduced packets**, 12 per arm, examine **{ctl['namings_examined']:,} namings** and **{ctl['source_words']:,} source/tick words**. Every exact legal witness retains its naming and tick-count values. Exact endpoint-pair projections also agree with exhaustive source histories. Empty-packet slack is **{ctl['slack_by_arm']['L']}/12 L** and **{ctl['slack_by_arm']['W']}/12 W**.

All **4 inherited full-size plants** survive with naming hidden; independent literal construction re-encrypts **4,108 characters**. All **5 independently proved premise faults** die: key-free F, the supplied-key lag-60 F2 insertion at positions 66/126, supplied-key wrong R, a broken supplied source prefix, and a 28-into-27 reset Hall obstruction. Supplied-premise controls do not claim unknown-key exclusion. Closeout also rechecks the fault premises with a literal chart/rank inverse that imports no production geometry or checker. All **12 R-empty mutants** reproduce exact static 1094 matching verdicts, and **128 matching graphs** agree edge for edge with exhaustive permutation enumeration. See CONTROLS1111 and FAULT_PREMISES1111.

The adjacent relation was transposed into site bitsets for speed, then every control replayed. Full-size calls fell from 11.23–29.55 seconds to **{min(ctl_times):.2f}–{max(ctl_times):.2f} seconds**. There was no scientific disagreement. ENGINEERING1111 records a Git retry overlapping that edit: an overly broad exception handler temporarily mislabeled a local receipt, which was restored exactly from the already committed PASS receipt before the full replay.

The first source bridge rule also exposed an impossible condition: a singleton tick-class letter cannot be replaced by an unequal letter of the same class. No parent or solver call was accepted. The initial freeze is preserved. The corrected bridge law and new parent/null seeds were pushed before all accepted pilot inputs; no failed case was regraded.

## Optional W admission

All **702 W members fail the inherited 1054 screen** on the two already exposed 1094 source packets, leaving **0 admitted members**. Later F/F2/1085 stages and W power tests consequently have zero eligible calls. W has no powered member. This is a finite source-prior admission result, not a universal word-boundary-tick exclusion. W_SCREEN1111 and W_ANATOMY1111 retain the exact checks and failures.

## Frozen synthetic power and price

The L sample is **35/341 members**, ceil(10%), chosen before plants. Four distinct true members are drawn from that sample and withheld from the solver. Four fresh English books, Gutenberg IDs **{book_list}**, supply natural windows with the declared opening forks, 18 shifted copies and 49-cell mask. Bridge windows match total ticks and pass the literal mask; the only source redraw condition is an actual chart-switch double, bounded at 1,000 draws. Accepted parent seeds are **1111220000–1111220003**; null seeds are **1111230000–1111230003**.

The inherited strict null law preserves body lengths and histograms, opening forks, the first-49 mask, all detected spans and borders, and no doubles. It changes at least 30 cells and the global equality pattern. It is a structural control law, not an exchangeability or significance claim. POWER_FREEZE1111 is pushed before accepted plants, POWER_INPUT_SEAL1111 before solver calls, and all **280 outputs** are sealed and pushed before answers are opened.

| Arm / tier | Plant unions surviving | Strict null unions dead | Verdict |
|---|---:|---:|---|
| L / A | {ap}/4 | {an}/4 | POWER WALL |
| L / B final | {plants}/4 | {nulls}/4 | {arm['status']} |
| W | 0 eligible | 0 eligible | NO_SCREENED_MEMBERS |

Tier-A call counts: `{canon(arm['tier_A_counts'])}`. Final counts: `{canon(arm['tier_counts'])}`. All four true-member plant calls separately survive. The final domains retain a mean **{namings:.2f}/6,889 naming edges ({100*namings/6889:.2f}%)**. The following aggregates cover every retained pilot call; ranges are half-open and include each body's terminal clock layer.

| Clock layer range | Mean q interval width | Mean q values | Intervals spanning the full prior range |
|---|---:|---:|---:|
{chr(10).join(table)}

The broad count intervals and almost unrestricted naming domains leave many local alternatives. Matching does not make those alternatives into a joint witness. Shared relaxation openness therefore offers no null discrimination. Per-call domain sizes, clock interval widths and saturation summaries remain in ignored bulk, with compact summaries in POWER1111; exact domain sets can be regenerated from the frozen checker and inputs.

Mean end-to-end call time is **{arm['mean_seconds']:.6f} seconds**. The five-packet full-family legality forecast, including 25% allowance, is **{arm['full_forecast_seconds']:.3f} seconds ({arm['full_forecast_seconds']/60:.2f} minutes)**. The frozen price rule would retain **{arm['subset_count_by_frozen_rule']} members** if power passed; price grants no access by itself. No decoder or gate price is attempted without an eligible Eye-open powered member.

## Eye, gate and queue disposition

Stage 3 closes without access: **0 new Eye calls, 0 tier-A deaths, 0 tier-B deaths, 0 OPEN, 0 new UNKNOWN calls, and 341 not accessed**. The prior 1105 status of all 341 unresolved members is unchanged. There are **0 new Eye cores and 0 Eye certificates**. Core minimization, the 300-certificate audit, and independent OPEN checks are conditional on an authorized sweep and are not claimed. There is no new basis to say whether Eyes behave like or unlike nulls.

Stage 4 has no eligible Eye-open powered member: **0 fresh gate cases, 0 successes, 0 Eye decode sweeps, 0 parent-null decode sweeps, 0 selectors and 0 readable outputs**. The 1105 draft stays unchanged, `REQUEST_DRAFT_1111_READY` is false, and no queue request or long-job action occurs. These are completed false conditional branches, not missing implementations or external blockers. The owner recovery gate is unchanged and earns no credit here.

## Replay, preservation and delivery

SEED_REPLAY1111 reproduces all four natural source parents and bridge windows, independently re-encrypts 4,108 characters, and independently replays all four strict nulls and their rejection histories without calling the production null kernel. Four inherited controls add 4,108 literal characters. RECOUNT1111 verifies all 280 unique call keys and output hashes. GENERATED_MANIFEST1111 binds **{len(files)} ignored files ({sum(p['bytes']for p in files):,} bytes)**, dependencies, seeds and regeneration commands.

The fail-closed source audit records **{fresh['audit']['observations']} accessible committed administrative observations** using explicit reservation/source descriptor basename allowlists, recursive `used_ids`/`books` parsing, an asserted AST predicate replacement and path tests. Missing or excluded steps are **{fresh['audit']['missing_steps']}**. Freshness is conditional on accessible disclosed metadata. Protected aliases, all 1109/1110 namespaces, nested generated paths and input-like descriptors are rejected before content reads. The four public books and their normalized/raw hashes are disjoint from this disclosed prior union.

Only new tt1111 scripts, this report, compact receipts, ignored generated/tt1111 bulk and the single owned pending handoff are written. No shared ledger, README, AGENTS, research map or other pending file is edited, and no map build runs. There is no private-fixture/scratch search, historical Eye-answer access, protected long-job/mc1109/kt1110 access, other-clone write, game/Steam/save/login, external post/contact, global install, other-process intervention, settings change or power/event-log access. Network use is public Gutenberg fetches and requested Git delivery. All own jobs end before the final response. Each checkpoint runs the staged artifact budget and whitespace checks.

NEXT: Qualify a two-glyph clock-path relaxation on fresh synthetic LETTER_TICK plants and strict nulls before any Eye access.
'''
    (ROOT/'notes/TICKTIER_20261106.md').write_text(note)
    pending=f'''Step 1111's tick and naming relaxation passes the required synthetic controls, but all four strict null unions survive, so power fails and no Eye packet is accessed. The optional word-boundary arm admits 0/702 members under the inherited finite source screen; all 341 LETTER_TICK Eye cases remain unresolved, with no recovery gate or decode run.

| Tier | Step | Proposal | Status | Evidence |
|---|---|---|---|---|
| 1 | 1111 | TICKTIER exact endpoint relations and tick/naming fixed point; 35/341 sample, four fresh parents and four strict nulls | TICKTIER_POWER_WALL; plants {plants}/4 survive, nulls {nulls}/4 die; zero Eye access | notes/TICKTIER_20261106.md; results/ticktier_1111_20261106/POWER1111.json |
| 1 | 1111 / new1708 | Word-boundary ticks on 351 banks and two rank sets; inherited 1054/F/F2/1085 admission | 0/702 admitted; finite source-prior screen, no universal exclusion | results/ticktier_1111_20261106/W_SCREEN1111.json |

NEXT: Qualify a two-glyph clock-path relaxation on fresh synthetic LETTER_TICK plants and strict nulls before any Eye access.
'''
    (ROOT/'notes/pending/step1111_IDEAS_ROWS.md').write_text(pending)
