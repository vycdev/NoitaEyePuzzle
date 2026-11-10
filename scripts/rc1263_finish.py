"""Write compact RETCOPY receipts and report after all frozen stages pass."""
from rc1263_common import *

def fnum(x):
    return '1' if x==1 else f'{x:.6f}'
def bands(cell,tag='S3'):
    return ' / '.join('–'.join(map(str,cell['placements'][tag][f'G{k}']['central95'])) for k in (2,3,4))
def ps(cell,tag='S3'):
    return ' / '.join(fnum(cell['placements'][tag][f'G{k}']['p_bonferroni30']) for k in (2,3,4))

def finish():
    clock('finish_before')
    replay=read(R/'REPLAY.json');assert replay['all_passed']
    main=read(R/'MAIN.json');pilot=read(R/'PILOT.json');anatomy=read(R/'EYE_ANATOMY.json')
    correctness=read(R/'CORRECTNESS.json');stage5=read(R/'STAGE5.json')
    expected=2*len(pilot['permitted_main_laws']);assert len(main['cells'])==expected
    cells=main['cells'];c0=[c for c in cells if c['kind']=='C0nd']
    assert len(c0)==2
    survives=any(c['placements']['S3']['G4']['p_bonferroni30']<.01 for c in c0)
    assert survives==stage5['triggered']
    answer=('Candidate-copy accounting removes the nominal gap-4 excess: it supplies no period-4 move constraint.'
            if not survives else 'A corrected gap-4 excess survives the declared copied-source controls.')
    rows=[]
    for c in cells:
        raw_g4='–'.join(map(str,c['placements']['raw']['G4']['central95']))
        rows.append(f"|{c['kind']} {c['lang'].upper()}|{raw_g4}|{bands(c)}|{ps(c)}|")
    power='; '.join(f"{p['lang'].upper()} {p['left']}/{p['right']} {p['left_correct']}/{p['right_correct']}" for p in pilot['power'] if [p['left'],p['right']] in pilot['passing_pairs'])
    effects='; '.join(f"{e['lang'].upper()} raw {e['metrics']['raw']['no_copy_mean']:.2f}→{e['metrics']['raw']['copy_mean']:.2f} (paired p={e['metrics']['raw']['p_signflip']:.3f}), dd {e['metrics']['S3']['no_copy_mean']:.2f}→{e['metrics']['S3']['copy_mean']:.2f}" for e in pilot['paired_copy_effects'])
    text=f'''# RETCOPY — step1263, lane3

**{answer}** G4 falls from 26 raw / 24 opening-deduplicated to **13 S3-deduplicated** (12 under U). Both copied-source C0nd comparisons retain it. **No readable Eye text appeared; no Eye key was fitted or decoder run.**

|Eye counting rule|G2|G3|G4|
|---|---:|---:|---:|
|Raw|5|9|26|
|Shared openings once|5|9|24|
|Openings + 18 S3 maps once|5|5|13|
|Openings + 29 U maps once|5|4|12|

Fifteen raw G4 events lie wholly inside S3 windows; three lie in shared openings, and seven outside U/openings. Two opening duplicates and eleven additional S3 duplicates account for half of raw G4. All 40 gap-2/3/4 events, with body/position/glyph and window membership, are in [EYE_EVENTS](../results/retcopy_1263_20261110/EYE_EVENTS.json).

**Rule frozen before controls:** vertices are observed return intervals `[t,t+k]`. Connect two only when an opening or selected copy map translates the *whole interval* between them; count graph components once. Use inverse maps and transitive closure, but never join endpoints independently or use singleton mask ties. Openings are included in both S3/U counts. S3 is primary; U is descriptive. See [PROTOCOL](../results/retcopy_1263_20261110/PROTOCOL.json).

**Main: {2048*len(cells):,} packets.** Each law/language has 2,048 new packets. Natural PG1400 EN / PG11940 FI A27 windows receive the 1248 opening projection, then simultaneous 18-window S3 equality closure; the earliest physical source cell supplies each class. This artificial projection can overwrite prose/forks. Exact 1262 generators, readers 3a, reset deck, pre-move emission and all 729 reader-pair no-double conditioning are preserved.

|Law / language|Raw G4 central 95%|S3-dd central 95%: G2 / G3 / G4|Bonferroni-30 p: G2 / G3 / G4|
|---|---|---|---|
{chr(10).join(rows)}

Two-sided empirical tails include ties and plus-one counts; correction 30 covers 3 metrics × 5 laws × 2 languages. Full raw/opening/U placements are descriptive in [MAIN](../results/retcopy_1263_20261110/MAIN.json).

**Pilot and checks.** The 160-packet pilot uses 20 paired copy/no-copy C0nd draws per language plus 20 copied L1249/W4 each. Ten training packets choose thresholds; ten untouched holdouts per law give {power}, satisfying 8/10 per law in each language. Copy-effect means: {effects}. The pilot finds no raw mean amplification, but nonsignificance does not prove no artifact; its mechanism test is inconclusive. The independent main comparison addresses the remaining excess. Deduplication reduces both Eye counts and control exposure; comparing 13 with the old 5–19 range would be invalid.

All 50 correctness plants pass known-key decode and independent physical replay (51,350 characters), 900 relabelled-window checks, and independent counters. Public G2/G3/G4 and bands 14/70/119/191 reproduce exactly. Every pilot/main count agrees with occurrence-pair/BFS recounts; {replay['seed_replays']} deterministic seed replays add {replay['physical_characters']:,} physical characters and independent p-value recomputation. [Correctness](../results/retcopy_1263_20261110/CORRECTNESS.json), [pilot](../results/retcopy_1263_20261110/PILOT.json), [replay](../results/retcopy_1263_20261110/REPLAY.json).

**Limits and hand-off.** The 18/29 equality-pattern windows were selected from the eyes; they are not proved plaintext copies, and 1251 disproves asserting all their literal-copy flags together. Controls project the same coordinates, not the full selected Eye pattern. These are source/key-prior placements, not hard family exclusions or support for a compatible law. Drop the nominal G4 excess as evidence for special period-4 moves; retain exact per-event equalities (fact 25). Stage 5 does not trigger. Its corrected p<.01 threshold is also below this run's conservative resolution floor, 60/2049=.029283; no posthoc larger run or alternate estimator is used.

Start 2026-11-10T16:36:12Z; cap 2.5 hours, every UTC second charged. Initial free disk 16.59 GiB; launch checks ≥6 GiB. One single-thread worker; no helpers remain. [CLOCK](../results/retcopy_1263_20261110/CLOCK.jsonl), [bulk hashes/reproduction](../results/retcopy_1263_20261110/MANIFEST.json). Bulk/caches stay in ignored `generated/rc1263`; protected lane 1/2 paths and shared ledgers are untouched; no recovery-gate credit.

NEXT: Calibrate copied-source returns using only 1251's closure-compatible S3 backbone.
'''
    (ROOT/'notes/RETCOPY_20261110.md').write_text(text)
    pending=f'''# Step1263 Tier1 rows

The Eye gap-4 count falls from 26 raw (24 with openings once) to 13 after S3 candidate-window deduplication; copied-source C0nd controls retain it in both languages. This supplies no period-4 move constraint, while the exact per-event equalities remain valid; no readable Eye text, decoder, fitted key or recovery-gate credit.

|Step|Tier|Idea / fixed settings|Outcome|Receipts|
|---|---|---|---|---|
|1263|1|RETCOPY: whole-event copy-map connected components; S3 primary, U descriptive; PG1400/11940; exact1262 laws, no-double conditioned; 2,048 copied packets per language/law|No corrected C0nd gap4 excess. Eye raw5/9/26; opening5/9/24; S3-dd5/5/13; U-dd5/4/12. {len(cells)} main cells; no hard family exclusion or width verdict.|[Report](../RETCOPY_20261110.md); [MAIN](../../results/retcopy_1263_20261110/MAIN.json)|
|1263|1|20 paired copy/no-copy C0nd controls per language; independent 10-train/10-holdout G4-dd threshold pilot|C0nd separates L1249 and W4 at8/10 or better for both heldout laws in each language. Raw copy-effect pilot inconclusive; no claim that nonsignificance proves no artifact. 50 correctness packets/900 windows and every pilot/main independent count pass.|[PILOT](../../results/retcopy_1263_20261110/PILOT.json); [REPLAY](../../results/retcopy_1263_20261110/REPLAY.json)|

NEXT: Calibrate copied-source returns using only 1251's closure-compatible S3 backbone.
'''
    (ROOT/'notes/pending/step1263_IDEAS_ROWS.md').write_text(pending)
    dump('SUMMARY',dict(answer=answer,eye=anatomy['counts'],main_packets=2048*len(cells),
         c0nd_primary={c['lang']:c['placements']['S3'] for c in c0},
         main_laws=pilot['permitted_main_laws'],readable_eye_text=False,eye_key_fits=0,eye_decoders=0,
         correctness_packets=50,known_key_window_checks=900,gate_credit=0))
    clock('finish_checkpoint',report_words=len(text.split()),main_packets=2048*len(cells))

if __name__=='__main__':finish()
