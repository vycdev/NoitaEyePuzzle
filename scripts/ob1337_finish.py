"""Write task1337's descriptive decision and short research hand-off."""
from ob1337_orbits import ROOT, R, G, LAWS, read, write, dump, clock, pin
import math

def main():
    clock('stage3_before')
    s0=read(R/'STAGE0.json'); pilot=read(R/'STAGE1.json'); eye=read(R/'STAGE2.json')
    assert s0['passed'] and read(R/'AUDIT.json')['passed']
    assert pilot['gate']=='STOP_DESCRIPTIVE_ONLY'
    assert eye['all940']['one_component']==0
    s,u=eye['selected']
    assert s['metrics']['sizes']==[81,1,1] and u['metrics']['sizes']==[83]
    assert [x['deleted_window'] for x in u['leave_one_window_out'] if x['component_count']!=1]==[17]
    bits81=math.lgamma(82)/math.log(2)
    bits83=math.lgamma(84)/math.log(2)
    decision=dict(
        status='UNPOWERED_DESCRIPTIVE_ONLY',new_numbered_fact=False,
        reason='The user-prescribed >=16/20 power gate fails all three transitive laws. Stage1 explicitly forbids a new fact; Stage3 records a limitation instead.',
        group_promotion=False,hard_solver_constraint=False,recovery_gate_credit=False,
        selected_S3='81+1+1, isolates28/35; these components are not proved G-orbits.',
        selected_U='83; deleting original window17 gives81+1+1, isolates27/52.',
        conditional_candidate=dict(name='S81 x 1 x 1, fixed glyph partition [all except28,35], [28], [35]',
            evidence='Compatible with the arrow union only; not a complete puzzle-key witness or favored model.',
            reader_counts_if_exact_orbits=[25,1,1],known_large_orbit_reset_reader_glyph=66,
            singleton_reader_glyphs_if_invariant=[28,35],named_plaintext_letters='UNKNOWN',
            bits_per_unconditioned_move=bits81,unconditioned_27_move_bits=27*bits81,
            unconditioned_S83_27_move_bits=27*bits83,nominal_saved_bits=27*(bits83-bits81),
            accounting='Fixed labelled partition, 27 independent moves. Excludes readers/reset naming, quotient gauges and no-double constraints; not attack complexity.'),
        theorem_reference=dict(url='https://deductivepress.ca/dmorris/papers/Permp2.pdf',
            title='Dobson and Witte, Transitive Permutation Groups of Prime-Squared Degree (2002)',
            pages='43-44',theorems=[1,2],
            intended_logic='Genuine connected arrows imply transitivity; degree83 implies primitivity. Burnside plus prime-degree classification leaves affine or A83/S83. No projective prime-power degree83 exists and exceptions11/23 do not apply. Fact48 would remove affine on its selected full branch. The failed pilot blocks promotion in this run.'),
        next_task='Power a test of U window17\'s literal-copy premise with fresh edited-copy and no-copy plants before revisiting an A83 claim.')
    dump('DECISION',decision)
    table='\n'.join('|'+r['law']+'|'+str(r['one_component'])+'/20|'+str(r['refines_orbits'])+'/20|'+str(r['exact_orbits'])+'/20|' for r in pilot['table'])
    note=f'''# ORBITS — step 1337, lane 3

**S3 does not connect all 83 glyphs: it has 81+1+1, with isolates 28 and 35. U connects 83, but loses connectivity when window 17 is removed. The power pilot fails, so this run adds no orbit fact, A83 promotion or solver exclusion.** No readable Eye text appeared or was sought; no key was fitted.

Stage 0 passes 500 exhaustive tiny-group checks on 7–11 cards, half transitive and half intransitive. Sampled partial restrictions never merge true orbits; an independent graph flood fill agrees, and full generator restrictions recover the enumerated group orbits. All 3,504 arrows from one known-key Eye-geometry plant equal the true `D_j(t) D_i(s)^-1 = D0 P_j P_i^-1 D0^-1`; independent physical encryption/decryption checks 1,027 characters. Saved S3/U maps replay exactly: 69/217 runs, 3,473/3,999 summed arrows, and 48/50 maximum support floors. [Correctness](../results/orbits_1337_20261116/STAGE0.json).

The [protocol](../results/orbits_1337_20261116/PROTOCOL.json) froze 20 fresh plants/law, with paired sources: 10 EN + 10 FI, alternating two existing 1279 books/language, unchanged T(q=.75), openings, lengths, simultaneous full-copy projection and selected two edits. The same extraction rebuilds source and chart closure; no detector-selected accidental copies enter. All 83 vertices count, including unobserved synthetic glyphs.

|Law|One component|Refines true orbits|Exactly true orbits|
|---|---:|---:|---:|
{table}

Required: each transitive law ≥16/20 and every intransitive packet refines truth. **STOP_DESCRIPTIVE_ONLY:** the three power checks fail. All 60 intransitive plants remain disconnected. Fixed-card controls place readers on singleton orbits; unavoidable self-letter exceptions produce 42/55 doubles in FIX1/FIX2. Other arms have zero. No packet was replaced. All 120 physical round trips and every extracted arrow pass; total 123,240 practice characters. [Pilot and component/isolate distributions](../results/orbits_1337_20261116/STAGE1.json).

The permitted [Eye census](../results/orbits_1337_20261116/STAGE2.json) is descriptive:

- **S3:** components are `{{0,…,82}}\\{{28,35}}`, `{{28}}`, `{{35}}`; 485 distinct directed arrows, 402 nonfixed. Exactly two isolates occur in transitive L1249/W4/free controls in 2/20, 2/20, 5/20 (at least two: 2/20, 3/20, 6/20).
- **U:** one component `{{0,…,82}}`; 894 distinct directed arrows, 811 nonfixed. Zero isolates occur in 8/20, 7/20, 6/20 transitive controls. Its extra source premises remain separate from S3.
- **All 940 certified S3 repairs:** 0/940 connected; 920 have 81+1+1 (isolates 28/35), 20 have 80+1+1+1 (28/35/76). Every branch is rebuilt and direct-equality versus chart-closure unions agree.
- **Leave one original window out, rebuilding closure:** S3 never connects (0/18). Sixteen retain 81+1+1; dropping 0 gives 80+1+1+1 (adds 61), dropping 17 gives 79+1+1+1+1 (adds 27/52). U remains connected 28/29 times; dropping 17 gives 81+1+1 (27/52). Fixed background remains throughout.

Reset-reader glyph 66 is known from the common first output; other named readers are unknown. If the S3 components were exactly invariant orbits, fact 20 and the injective A27 bank would require 25/1/1 readers, with singleton reader glyphs 28/35. This is a hypothesis, not inferred plaintext. A concrete maximal split family is `S81 × 1 × 1`: 27 unconstrained move tables have **{27*bits81:,.3f} nominal bits**, versus {27*bits83:,.3f} for S83 (saving {27*(bits83-bits81):.3f}). This excludes reader/reset freedoms and legality/gauge adjustments; it is no attack-cost estimate or complete-key witness.

Connected **genuine** arrows would imply transitivity. At prime degree 83, Burnside and the prime-degree classification reduce the choices to affine or A83/S83; fact 48 supplies conditional non-affinity. [Dobson–Witte, Theorems 1–2, pp 43–44](https://deductivepress.ca/dmorris/papers/Permp2.pdf); [degree 83 specialization](PRIME_DEGREE_GROUP_REGISTERS_20261030.md). The explicit failed-power stop prevents promoting U's measured connectivity into a new group fact here. [Decision](../results/orbits_1337_20261116/DECISION.json).

[Audit](../results/orbits_1337_20261116/AUDIT.json): all input pins unchanged, six glyph-renaming replays pass; bulk has a [manifest](../results/orbits_1337_20261116/BULK_MANIFEST.json). Start 2026-11-16T19:32:29Z; all UTC elapsed is charged awake under the 2h cap, one worker, [stage checkpoints](../results/orbits_1337_20261116/CLOCK.jsonl). All task writes stay local; named running-job/prohibited paths, shared ledgers, private fixture, game/accounts/processes/settings stay untouched. Owner recovery gate unchanged and uninvoked.

NEXT: {decision['next_task']}
'''
    (ROOT/'notes/ORBITS_20261116.md').write_text(note)
    pending='''# Step 1337 Tier 1 rows — ORBITS

|Step|Tier|Direction|Outcome|Evidence|Limits|
|---|---|---|---|---|---|
|1337|1|Repaired-copy arrow-union orbit census|UNCLEAR / unpowered: L1249/W4/free one-component 8/7/6 of 20; all 60 intransitive refine truth. S3=81+1+1 (28/35), U=83; all 940 S3 repairs disconnected; U loses connectivity without 17.|notes/ORBITS_20261116.md; results/orbits_1337_20261116/STAGE0.json, STAGE1.json, STAGE2.json, DECISION.json|Failed ≥16/20 gate forbids a new fact or A83/sub-deck exclusion; copies not authenticated; no Eye key fit, readable text or recovery credit.|

The selected repaired S3 maps leave glyphs 28 and 35 isolated in an 81+1+1 union, and none of 940 certified S3 repairs connects all 83 glyphs; U connects 83 but depends on window 17. Fresh transitive controls connect only 8/20, 7/20 and 6/20, so the mandated power gate fails and the notebook records a descriptive limitation instead of a new orbit fact or solver cut.

NEXT: Power a test of U window17's literal-copy premise with fresh edited-copy and no-copy plants before revisiting an A83 claim.
'''
    (ROOT/'notes/pending/step1337_IDEAS_ROWS.md').write_text(pending)
    clock('stage3_complete',new_numbered_fact=False,solver_exclusion=False,
          report_words=len(note.split()))

if __name__=='__main__':
    main()
