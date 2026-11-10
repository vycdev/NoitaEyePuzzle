"""Compact owned hand-off for the predeclared unpowered WIDTHSPEC stop."""
from ws1262_common import *

def finish():
    clock('stage4_before')
    pilot=read(R/'PILOT.json');assert not pilot['powered']
    assert read(R/'REPLAY.json')['all_passed']
    by={(r['kind'],r['lang']):r for r in pilot['acceptance']}
    power={(r['kind'],r['lang']):r['rejected'] for r in pilot['rows']}
    table='| Law | Pilot separation EN/FI, out of10 | No-double row acceptance EN/FI |\n|---|---:|---:|\n'
    for kind in KINDS:
        table+=f"| {kind} | {power[kind,'en']}/{power[kind,'fi']} | {100*by[kind,'en']['row_acceptance']:.2f}% / {100*by[kind,'fi']['row_acceptance']:.2f}% |\n"
    n=sum(r['attempted_rows'] for r in pilot['acceptance'])
    summary=("WIDTHSPEC1262 stops at the power gate: W(4) separates from free C0nd in only 3/10 English and 2/10 Finnish packets, below8/10 per language. "
             "No compatible width set, minimum required width, or L1249 Eye verdict is established; no readable text appeared and no Eye decoder or key fit ran.")
    report=f'''# WIDTHSPEC — step1262, lane3

**The eyes' allowed widths remain unresolved.** The frozen pilot fails: W(4) versus C0nd separates only **3/10 EN, 2/10 FI**, below the required 8/10 in each language. Per the requested stopping rule, no main Eye placement or random-step sensitivity runs. **L1249's compatibility is untested**, not rejected or accepted. Neither a compatible W(s) set nor its smallest member can be supplied to the solver lanes.

{table}
These are 240 fresh nine-body packets, ten per law/language, paired on source and independent on keys. “Separation” means a whole packet rejects the archived independent C0nd reference by 1248's max absolute standardized deviation over its 52 nonconstant pilot-kept metrics. The reference has 512 training/4096 calibration packets per language, exact historical hashes verified. Ties count as extreme; Bonferroni 30 covers 24 proposed main and 6 sensitivity placements. The entire rule was written before pilot generation. Excluding unused sensitivity placements would still fail (W4:3/10 EN,3/10 FI); no decision was changed.

**Width resolution:** no neighbouring rung meets 1248's original per-metric pilot criterion in both languages. EN W16/W24 alone flags G4; all other language/rung pairs have no flags. A separate frozen ten-sample plug-in maxT diagnostic flags many neighbours, but its in-sample envelope is not independently calibrated and supplies no supported resolution claim. Thus no calibrated width resolution is established. Pilot groups must not be recycled into an Eye compatibility test.

**Exact laws and acceptance.** The live `encode` uses `banks()=3a`; the `readers()` floor helper does not define its N83 geometry. L1249 uses the exact uniform even-defect≤2 endpoint generator: T0 identity, others identity/3-cycle/two-disjoint-swaps. Its 520 variable moves contain 14 three-cycles and 506 two-swaps; the 20 forced T0 identities are separate. W(s) uses a uniform s-subset and uniform derangement, with T0 identity. Both emit, advance+1, then apply T. C0nd uses independent full random pulls. All draws reject each row unless every reader pair forbids doubles, exactly as 1248; this conditions on all 729 pairs, more than the actual used bigrams.

The table counts accepted/attempted candidate rows before that no-double condition: 6,260/{n} across the pilot. Internal derangement sampling is part of the W prior, not a no-double rejection. These are small-sample rates, not whole-key survival probabilities. The latter multiply across independent rows: free C0nd's exact prior survival is `(56/83)^27`≈{((56/83)**27):.6g}. No tested law suffers near-zero **row** acceptance. Language differences reflect independently sampled keys, not a language-dependent legality rule.

**Controls:** 40/40 full-size supplied-key round trips (41,080 letters; ten each L1249/W4/W16/C0nd) pass pull decoding and independent physical replay. Independent counters agree on 20 plants; four hand-built small keys agree with the exact reader-product identity on 1,104 pairs. Public Eye recount exactly reproduces bands 14/70/119/191, first returns 14/82/182/320, and deduplicated G2/G3/G4=5/9/24. Twenty-four pilot seed/physical/counter replays and all pilot p-values reproduce exactly. No readability search was performed.

Start 2026-11-10T16:18:55Z;2.5-hour cap; stage clocks record conservative nonsleeping-Mac UTC elapsed and disk (initial16.67GiB free). One numerical worker, no helper left running. Source PG1400/PG11940, A27 accent folding, exact body lengths and opening-only projection are inherited unchanged. Any future rejection is conditional on this prose/key prior and fixed readers; compatibility would not be evidence for the law. No hard cipher exclusion, recovery-gate credit, shared-ledger edit, or private/historical-answer input.

Receipts: [protocol](../results/widthspec_1262_20261110/PROTOCOL.json), [correctness](../results/widthspec_1262_20261110/CORRECTNESS.json), [pilot and acceptance](../results/widthspec_1262_20261110/PILOT.json), [replay](../results/widthspec_1262_20261110/REPLAY.json). Reproduction commands, seeds and bulk hashes are in MANIFEST.json. Main/sensitivity are **not run because the mandatory pilot power condition failed**, not because of missing implementation or time.

NEXT: Develop and independently calibrate a return-spectrum instrument that separates exact W(4) from C0nd at 8/10 per language before another Eye width comparison.
'''
    (ROOT/'notes/WIDTHSPEC_20261110.md').write_text(report)
    pending=f'''# Step1262 — WIDTHSPEC (lane3)

{summary}

| ID | Hypothesis / expected observation | Test | Tier1 result / numerical line |
|---|---|---|---|
|1262a|Exact lane laws may force a wider Eye solver than L1249/W4.|Inherited1248 counters and fixed maxT;10 packets per 12 laws per language.|UNCLEAR: mandatory pilot fails W4 EN 3/10, FI 2/10; main/sensitivity stopped; no compatible set or L1249 verdict.|
|1262b|The return instrument and exact law implementation agree.|40 supplied-key full-size round trips,20 independent plant counters, four small-key identities,24 seed replays.|NOTHING wrong found:41,080 round-trip letters;1,104 identity pairs; all known Eye counts and pilot p-values exact.|
|1262c|No-double conditioning may make certain width priors scarce.|Accepted candidate rows/attempts, not packet filtering.|L1249 EN 98.11%/FI 96.65%; W(s)85.25–99.24%; C0nd 63.38%/67.84%; no near-zero row acceptance.|

Report: [WIDTHSPEC](../WIDTHSPEC_20261110.md). No readable text, Eye fit, decoder, owner-gate credit or hard family exclusion. Neighbouring widths have no bilingual original 1248 per-metric pilot flag; the uncalibrated ten-sample plug-in envelope is descriptive only.

NEXT: Develop an independently calibrated W4-versus-C0nd return-spectrum instrument before another width comparison.
'''
    (ROOT/'notes/pending/step1262_IDEAS_ROWS.md').write_text(pending)
    facts=ROOT/'notes/EYE_FACTS.md';text=facts.read_text()
    if '## Width-spectrum power stop — step1262' in text:
        start=text.index('## Width-spectrum power stop — step1262')
        end=text.index('## Constraints for the solver lanes',start)
        text=text[:start]+text[end:]
        text='\n'.join(line for line in text.split('\n') if not line.startswith('- **WIDTHSPEC1262:**'))
    entry='''## Width-spectrum power stop — step1262

37. **Controlled measurement, unpowered: no compatible width set is established under the exact lane laws.** L1249 (identity/3-cycle/two-swaps after+1) and W(s), s=3/4/5/6/8/10/12/16/24/32, use their exact generators, fixed readers 3a, and per-letter all-pair no-double rejection. The 240-packet inherited 1248 maxT pilot distinguishes W4 from C0nd in only 3/10 EN and 2/10 FI (required 8/10 each; Bonferroni 30). Main Eye placements and random-step sensitivity therefore do not run. **L1249 compatibility and the minimum compatible s remain UNKNOWN**; this is not an Eye rejection or compatibility claim. No neighbouring pair meets the original 1248 per-metric pilot criterion in both languages. An in-sample ten-packet maxT diagnostic is explicitly uncalibrated and cannot establish resolution.

No-double candidate-row acceptance: L1249 EN 98.11%/FI 96.65%; W(s)85.25–99.24%; free C0nd 63.38%/67.84%. These are not whole-key acceptance rates; free prior survival of all 27 rows is exactly `(56/83)^27`. Forty full-size known-key round trips (41,080 letters), 20 independent plant counters, four small-key return identities (1,104 pairs), 24 pilot seed/physical/counter replays and all p-values pass; the public Eye bands 14/70/119/191, first returns 14/82/182/320 and G2/G3/G4=5/9/24 reproduce exactly. Limits: two public prose books, opening-only projection, uniform subset/derangement or uniform endpoint priors, fixed reader geometry, stronger-than-observed universal no-double condition. Compatibility would not be evidence for a law; prior-conditioned rejection would not be a whole-family impossibility. No decoder, key fit, readable text or recovery-gate credit. [Report](WIDTHSPEC_20261110.md), [protocol](../results/widthspec_1262_20261110/PROTOCOL.json), [pilot](../results/widthspec_1262_20261110/PILOT.json).

'''
    marker='## Constraints for the solver lanes\n'
    assert text.count(marker)==1
    text=text.replace(marker,entry+marker+'\n- **WIDTHSPEC1262:** no smallest compatible s is established; L1249 remains unresolved after the mandatory W4-versus-C0nd pilot failed (EN 3/10, FI 2/10). Add no width-based exclusion or minimum-width constraint from this run.\n')
    facts.write_text(text)
    dump('RESOLUTION',dict(neighbour_original1248_bilingual_flags=[],supported_width_resolution=None,
        plug_in_warning='Frozen n10 plug-in maxT has an in-sample envelope; its many flags are descriptive, not calibrated resolution. The independent archived-C0nd power test fails.',
        compatible_set=None,L1249_verdict='UNRESOLVED_POWER_STOP',main='NOT_RUN_MANDATORY_POWER_STOP',sensitivity='NOT_RUN_MANDATORY_POWER_STOP'))
    clock('stage4_checkpoint',answer='UNRESOLVED_POWER_STOP')
    dump('MANIFEST',dict(
        seeds='1262000000000 + phase_id*1000000000 +100000000*(language==fi)+index; kind-specific key seed adds10000000*(1+kind index); exact code in ws1262_common.py.',
        commands=['~/eyeloop/venv/bin/python -B scripts/ws1262_replay.py --restore-only',
                  '~/eyeloop/venv/bin/python -B scripts/ws1262_run.py prepare',
                  '~/eyeloop/venv/bin/python -B scripts/ws1262_run.py check',
                  '~/eyeloop/venv/bin/python -B scripts/ws1262_run.py pilot',
                  '~/eyeloop/venv/bin/python -B scripts/ws1262_replay.py'],
        dependencies='Python3.12,numpy,scipy; one numerical thread. Existing public PG1400/PG11940 bytes pinned. Archived1248 C0nd arrays have exact manifest hashes.',
        own_code=[pin(ROOT/'scripts'/n) for n in ('ws1262_common.py','ws1262_run.py','ws1262_replay.py','ws1262_finish.py')],
        bulk=[pin(G/'pilot.json')]+[pin(p) for p in sorted((G/'reference').glob('*.npz'))],inputs=read(R/'PROTOCOL.json')['source_pins']+read(R/'PROTOCOL.json')['pilot_reference_pins'],
        frozen=read(R/'PROTOCOL.json')['implementation_pins'],stop='Power gate failure; no main or sensitivity arrays generated.'))

if __name__=='__main__':finish()
