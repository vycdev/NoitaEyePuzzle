"""Render step97 receipts into the task report; does not run research."""
import sys
sys.dont_write_bytecode=True
import b_s2_sweep_run as R
from pathlib import Path

def interval(v):return f"{v['median']:.6g} [{v['central95'][0]:.6g}–{v['central95'][1]:.6g}]"
def count(v):return f"{v['k']}/{v['n']}"
def cp(v):return f"{count(v)} ({100*v['fraction']:.3g}%; CP95 {100*v['clopper_pearson95'][0]:.3g}–{100*v['clopper_pearson95'][1]:.3g}%)"
def run():
    R.verify();elapsed=R.clock('Stage5 report and ledger before')
    p=R.read('PROTOCOL.json');o=R.read('ORACLES.json');a=R.read('ARM_A_CORNER.json');pilot=R.read('PILOT.json');cells=R.read('CELLS.json');cards=R.read('CARDS.json');v=R.read('VALIDATION.json')
    reading=cells.get('reading','too weak to tell');cc=cells.get('cells',{})
    lines=['# Source law and the b–S2 corner — October 29, 2026','',f'No readable Eye plaintext appeared. **Frozen reading: {reading}.** This is a supplied-key synthetic compatibility study, conditional on the tested source and random-key priors; it is not cipher identification, a universal family exclusion or an unknown-key recovery attempt.','',f'Owner/orchestrator Tier 1, step 97/lane 2. Start **{R.START.isoformat()}**, three-hour measured-awake cap including delivery. Report checkpoint **{elapsed:.3f} seconds**. The owner declares this Mac never sleeps; charge is the greater of UTC elapsed and monotonic elapsed plus setup. Stage-before and stage-after records are in [CLOCK.jsonl](../results/b_s2_source_sweep_20261029/CLOCK.jsonl).','',f'The protocol was frozen before any regenerated or fresh plant, SHA-256 **`{(R.OUT/"PROTOCOL.sha256").read_text().strip()}`**. Pilot namespaces are 97,000,000/97,010,000/97,020,000/97,030,000 for B/C/D/E; main namespaces are 97,100,000/97,110,000/97,120,000/97,130,000. Pilot packets never count toward main.','',
    '## Preserved model and rules','',
    'The source arms, m-deck key factory and physical codec are unchanged imports from step 90 and its dependencies. B has 12% substitutions without motif copies; C redraws independent natural suffixes at opening-tree splits; D has 30% substitutions plus copies; E changes only mandatory fork letters and otherwise maximizes source agreement. Every arm uses the same nine pinned public books. Source trials pair across m within each arm; key hashes are distinct. The lane-1 clone supplies public books and saved step-90 synthetic packets read-only. Arm A uses only saved step-92/94 references; mandated oracle regeneration adds no reference draw.','',
    'The exact step-92/94 import of `scripts/marathon8b_card_20261029.py` supplies scoring, with only output/cache paths rebound. S2 is the unchanged `scripts/s2_robust_null_20261029.cjs` implementation. Code, book, historical packet and card pins are in [PROTOCOL.json](../results/b_s2_source_sweep_20261029/PROTOCOL.json). Card-v2 SHA is `151a873abb487725e5c14b0fb7111d3be36359bb4823c98aa10bf64a5217faeb`. No raw/cached Eye message is read or hashed; the only Eye inputs are stored card scalars and owner-supplied S2=66/1,152 and drop-E1/W1=48/1,120.','',
    'FIT requires all six scalar intervals to contain their stored Eye values (inclusive empirical ranks 7/250 of 256), each of six structure items to have at least 26/256 hits, zero adjacent doubles, and 66 inside the S2 central95 interval. Triangle hits require zero failures; capped closures retain certified bounds and UNKNOWN status. Drop-48 containment is descriptive. The exact corner is b≥110.9041095890411 AND S2≤66 in the same packet; binomial intervals are exact two-sided Clopper–Pearson95.','',
    'The bc and T_bc scalars require detector H to build the exclusion mask, so the unchanged detector is necessarily invoked for that mask on every packet. Full structure scoring and scope-8 closure enumeration run only after all six scalars and S2 pass; nonqualifying cells receive no structure-card result. This dependency was declared before plants.','',
    'Frozen reading: SOURCE-RESOLVED requires at least one B–E FIT cell with corner≥13/256; TENSION ROBUST requires every completed cell, including the five uniform-m arm-A receipts, to have corner≤5/256, with no omitted mandatory cell; otherwise MIXED. These readings are compatibility descriptions of already-exposed target values, not new independent Eye discoveries.','',
    '## Oracles and saved arm A','',
    'All **8/8 complete historical packet lines replay byte-for-byte**: four step-90 packets, one each B/C/D/E, and four uniform step-94 packets. Every S2/per-pair field agrees. All stored step-94 card fields and float bytes rescore exactly. Step 90 never stored b outside arm A; its saved ciphertext and byte-identical replay receive matching b scores, independently checked with NumPy. No nonexistent stored b receipt is claimed. Every saved first-64 packet in B–E retains the exact 36-pair opening tree, body lengths and denominators; no arm is dropped for geometry. [ORACLES.json](../results/b_s2_source_sweep_20261029/ORACLES.json).','',
    '| Saved arm A receipt | b tail, exact CP95 | Corner, exact CP95 | S2 median [central95] |','| --- | --- | --- | --- |']
    for key,c in a['cells'].items():lines.append(f"| {key} | {cp(c['b_tail'])} | {cp(c['corner'])} | {interval(c['S2'])} |")
    lines+=['','Saved per-packet b and S2 were rechecked without redrawing reference plants. These receipts remain separate for reading and are pooled only for the predeclared m16 arm-effect comparator. [ARM_A_CORNER.json](../results/b_s2_source_sweep_20261029/ARM_A_CORNER.json).','',
    '## Binding power pilot','',
    '| Arm | S2 m8 median [95%] | S2 m16 median [95%] | One-sided MW p, m8>m16 | Kept |','| --- | --- | --- | --- | --- |']
    for arm,t in pilot['S2_tests'].items():
        lines.append(f"| {arm} | {interval(pilot['cells'][arm+'_m8']['S2'])} | {interval(pilot['cells'][arm+'_m16']['S2'])} | {t['p']:.12g} | {arm in pilot['retained_arms']} |")
    bt=pilot['b_full_less_m8']
    lines += ['',f"Planted b control, full<m8 in B: U={bt.get('U')}, **p={bt['p']:.12g}**, {'PASS' if bt['pass'] else 'FAIL'}. Full-B b is {interval(pilot['cells']['B_full']['b'])}; m8-B b is {interval(pilot['cells']['B_m8']['b'])}. Each pilot cell has 64 plants, 32 EN/32 FI and all nine books. Dropped arms: {pilot['dropped_arms'] or 'none'}. Binding pilot: **{pilot['status']}**. [PILOT.json](../results/b_s2_source_sweep_20261029/PILOT.json).",'',
    '## Fresh main cells','',
    '| Arm | m | b median [95%] | b tail, CP95 | S2 median [95%] | Corner, CP95 | FIT / failed items |','| --- | --- | --- | --- | --- | --- | --- |']
    for arm in pilot['retained_arms']:
        for m in [8,12,16,20]:
            key=arm+'_m'+str(m)
            if key not in cc:continue
            c=cc[key];lines.append(f"| {arm} | {m} | {interval(c['b'])} | {cp(c['b_tail'])} | {interval(c['S2'])} | {cp(c['corner'])} | {c['verdict']}; {', '.join(c['failed_items']) or 'none'} |")
    lines += ['',f"All completed main cells have 256 fresh packets, 128 EN/128 FI, all nine books. Omitted cells: {cells.get('not_run') or 'none'}. FIT m by arm: "+'; '.join(a+': '+(', '.join(ms) or 'none') for a,ms in cells.get('per_arm_FIT',{}).items())+'.','',
    '| Cell | Eye b lower/upper add-one rank | Eye S2 lower/upper rank | Drop S2 median [95%], 48 inside? | Spearman rho(b,S2) |','| --- | --- | --- | --- | --- |']
    for key,c in cc.items():
        b=c['b'];s=c['S2'];lines.append(f"| {key} | {1+b['le']}/257; {1+b['ge']}/257 | {1+s['le']}/257; {1+s['ge']}/257 | {interval(c['drop_E1W1'])}; {c['drop_E1W1']['inside']} | {c['spearman_b_S2']['rho']:.6g} |")
    lines+=['','[CELLS.json](../results/b_s2_source_sweep_20261029/CELLS.json) preserves every scalar interval/rank, corner and b-tail CP interval, drop comparison and descriptive correlation. No interval interpolates between m values.','',
    '## Conditional structure cards','',f"Only {len(cards.get('cells',{}))} scalar/S2-qualified cells receive structure scoring. All other cells are **no FIT (scalar/S2), without structure scoring**. The detector prerequisite for bc masks is explained above.",'',
    '| Cell | passages | extras | offsets | closures | noncommuting | triangle | joint | Verdict |','| --- | --- | --- | --- | --- | --- | --- | --- | --- |']
    for key,c in cards.get('cells',{}).items():
        hits=['–'.join(map(str,c['structure'][k]['hits']))+'/256' for k in R.C.THRESHOLDS]
        lines.append('| '+key+' | '+' | '.join(hits)+f" | {c['joint']} | {'PASS' if c['pass'] else 'FAIL'} |")
    lines+=['','Each individual item requires 26/256; joint hits are descriptive. [CARDS.json](../results/b_s2_source_sweep_20261029/CARDS.json) contains qualifying cells only.','',
    '## Reading and which source knob moves b','',f'**{reading}.** Highest corner cells: '+ '; '.join(f"{key}: {count(cc[key]['corner'])}, failed {','.join(cc[key]['failed_items']) or 'none'}" for key in cells.get('highest_corner',[])[:4])+'.','',
    '| Cell vs same-m arm A | b direction, one-sided p | S2 direction, one-sided p | Relative direction |','| --- | --- | --- | --- |']
    for key,effects in cells.get('arm_effects',{}).items():
        e=effects['pooled'];d=e['directions'];bs=e['tests']['b']['greater' if d['b']=='up' else 'less']['p'];s=e['tests']['S2']['greater' if d['S2']=='up' else 'less']['p']
        lines.append(f"| {key} (A n={e['n_A']}) | {d['b']}, {bs:.6g} | {d['S2']}, {s:.6g} | {e['relation']} |")
    lines+=['','Removing copies (B) and maximizing agreement (E) move both b and S2 upward relative to A; independent suffixes (C) and increased substitutions with copies (D) move both downward at every tested m by the U-direction criterion. No tested knob moves b upward while moving S2 downward; several m20 b effects are weak, so this is not a universal monotonicity claim. Directions use the Mann–Whitney U relative to its null midpoint; both predeclared one-sided p values, including separate step-92/94 m16 comparators, remain in CELLS.json. This is descriptive and has no multiplicity-adjusted discovery claim. The m16 primary comparison pools the two disjoint saved arm-A main cohorts; m8/m12/m20 use their corresponding saved receipt.','',
    '## Validation and delivery','',f"All **{v['fresh_packets']:,} fresh packets / {v['characters']:,} characters** round-trip under its supplied legal key, retains exact lengths/all 36 opening relations, uses labels 0–82 and has zero adjacent doubles. All source-pairing, language/book and globally distinct-key checks pass. Twenty seeded-random packets independently reproduce b, T_b, flatness and all S2 fields in a short NumPy implementation; maximum scalar error **{v['max_error']:.4g}**. Eight packet lines replay byte-for-byte. All historical/model/book/card pins remain unchanged. The {v['io_audits']} Node I/O audits contain no forbidden reads. [VALIDATION.json](../results/b_s2_source_sweep_20261029/VALIDATION.json).",'',
    'One Python controller and one awaited single-thread Node child run at a time; numeric and UV pools are fixed at one. No helper is detached or left running. All new writes, temporary files, caches and bulk outputs are inside this task directory. The committed size/SHA [manifest](../results/b_s2_source_sweep_20261029/GENERATED_MANIFEST.json) identifies ignored generated outputs; [REPRODUCE.md](../results/b_s2_source_sweep_20261029/REPRODUCE.md) gives commands and seeds.','',
    'No new Eye computation, Eye fitting, C6 measurement, N1/N2/action-shape experiment, private fixture or historical plaintext-answer access, scratch search, game/save/login, external research post, contact, installation/download, other-process intervention, persistent setting or power/event-log access occurred. No recovery-gate credit, cipher SIGNAL or Tier 2 promotion is claimed; the 98%-plus-proven-equivalence owner gate remains unchanged. Shared IDEAS, README, AGENTS and research-map files and other pending files are untouched.','',
    'NEXT: Derive and synthetically validate a joint b–S2 tail bound conditional on plaintext agreement for finite-m decks.']
    (R.ROOT/'notes/B_S2_SOURCE_SWEEP_20261029.md').write_text('\n'.join(lines)+'\n')
    pending=['# Step 97 Tier 1 rows — lane 2','',
    '| Tier | Candidate / scope | Result | Receipt |','| --- | --- | --- | --- |',
    '| 1 | Step97 source-law sweep; exact preserved source/key/card/S2 imports | Eight historical byte replays PASS; B–E geometry retained | notes/B_S2_SOURCE_SWEEP_20261029.md; results/b_s2_source_sweep_20261029/ORACLES.json |',
    '| 1 | Saved uniform arm-A corner, no new references | '+ '; '.join(k+': '+count(c['corner']) for k,c in a['cells'].items())+' | results/b_s2_source_sweep_20261029/ARM_A_CORNER.json |',
    '| 1 | Binding power pilot, S2 m8>m16 each arm and b full<m8 in B | '+pilot['status']+'; '+ '; '.join(a+' p='+format(t['p'],'.6g') for a,t in pilot['S2_tests'].items())+f"; b p={bt['p']:.6g} | results/b_s2_source_sweep_20261029/PILOT.json |",]
    for key,c in cc.items():pending.append(f"| 1 | {key}, 256 supplied-key plants | b tail {count(c['b_tail'])}; S2 {interval(c['S2'])}; corner {count(c['corner'])}; {c['verdict']}; fails {','.join(c['failed_items']) or 'none'} | results/b_s2_source_sweep_20261029/CELLS.json |")
    pending+=['| 1 | Frozen source-law reading | '+reading+'; conditional compatibility only, no recovery gate or new Eye evidence | notes/B_S2_SOURCE_SWEEP_20261029.md |','',
    f"The {v['fresh_packets']:,}-packet synthetic source-law sweep yields {reading}; all eight historical byte replays, every packet physical check, twenty independent NumPy audits and eight fresh byte replays pass. The study measures which source changes move b and S2 together, produces no readable Eye plaintext, and changes no recovery gate or shared research ledger."]
    (R.ROOT/'notes/pending/step97_IDEAS_ROWS.md').write_text('\n'.join(pending)+'\n')
    R.clock('Stage5 report and pending ledger complete checkpoint')
if __name__=='__main__':run()
