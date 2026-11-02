print('869_DELIVERY_ENTRY',flush=True)
import sys,faulthandler;faulthandler.enable()
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from common869 import *

clock('delivery_before')
b=read(D/'BOUNDARY_CONTROLS.json');m=read(D/'PRIOR_MASS_FINITE.json');f=read(D/'FINITE_SEARCH.json');s=read(D/'SOURCE_FINITE_CORRECTION.json')
assert b['status']=='PASS' and all(x['n']==1000000 and x['hits']==0 for x in m['results'])
assert f['screened_settings']==2176 and f['confirmed_region_settings']==f['region_settings']==0
p=ROOT/'notes/ARC_GAP_KERNEL_20261102.md';text=p.read_text()
text=text.replace('EXTENDED_SEARCH.json','FINITE_SEARCH.json').replace('[EXTENDED_SEARCH]','[FINITE_SEARCH]')
text=text.replace('At gap g the transport commits','Here x_j denotes the local letter at time t-d+j. At gap g the transport commits')
needle='The redraw screen is explicitly an approximation'
startup=(f'Empty-FIFO startup is included in the final finite-message calculation. For t<d set k=min(g,d−t). When g<=d use bᵀT_S^k M^(g−k)b/A². When g>d use the same residue DP with only t+1 correlated action letters, coefficient sequence (r,…,r,1), offset r t, and evaluate the starting reader after k inverse-S moves. Sum these start-clock probabilities and the stationary suffix over each actual body length. This is implemented in `expected_counts`; no initial clock is silently treated as stationary. **{b["exhaustive_tests"]} fresh exhaustive startup checks** at N11/19/23 pass with maximum error {b["max_error"]:.3g}; another32 full-size native finite-count checks pass at maximum error {b["native_max_error"]:.3g}. [BOUNDARY_CONTROLS](../results/arc_gap_kernel_20261102/BOUNDARY_CONTROLS.json).\n\n')
text=text.replace(needle,startup+needle)
text=text.replace('fixed-key iid kernel|fresh SB3L mean','fixed-key exact finite iid kernel|fresh SB3L mean')
old=read(D/'SOURCE_EFFECT.json')
for j,g in enumerate(range(2,13)):
 a=f'|{g}|{[5,9,26,11,12,12,11,18,11,10,7][j]}|{old["historical787"][j]:.2f}|{old["mean_iid_kernel"][j]:.2f}|'
 z=f'|{g}|{[5,9,26,11,12,12,11,18,11,10,7][j]}|{old["historical787"][j]:.2f}|{s["mean_exact_full_reset_counts"][j]:.2f}|'
 assert a in text;text=text.replace(a,z)
text=text.replace('These packets are calibration, not the planned cohort.','The kernel column includes every reset startup clock; the paired iid-draw comparison already included startup and is unchanged. These packets are calibration, not the planned cohort.')
needle='A second stationary bound is h4'
finite=('**The finite-message result does not rely on stationarity at reset.** In each four-clock window of the nonhomogeneous card-location chain, h2(t)+h2(t+1)+h3(t)>=4A−83. Every initial S and subsequent averaged legal inverse action preserves the uniform position marginal and has no adjacent bank visit. Sum over L−3 windows per body; the omitted endpoint h2 terms are nonnegative. Thus, for every FIFO depth>=3, **2 E[G2]+E[G3]>=1000(4A−83)/A²**, including empty-FIFO startup. The lower bound is **34.294 for A27 and41.111 for A30**, while the region permits at most31. This independently proves finite-reset iid I_ARC has zero region mass. 128 fresh full-size/depth calculations recheck this bound in addition to the separate binary-window truth table. It still says nothing universal about correlated SB3L or depths0..2.\n\n')
text=text.replace(needle,finite+needle)
text=text.replace('The exact analytic lower frontier and every visited bin','The stationary analytic lower frontier and every visited bin')
rows=read(G/'finite_rows.json');front={str(A):{}for A in[27,30]}
for A in[27,30]:
 for level in range(51):
  values=[r['mean_exact_gaps234'][0]for r in rows if r['A']==A and level<=r['mean_exact_gaps234'][2]<level+1]
  front[str(A)][str(level)]=min(values)if values else None
curve=['The corrected finite-reset search also supplies this observed frontier. Each point is the lowest exact-kernel **eight-key screen mean** in the gap4 unit bin, across the actual low-depth menu. It is a finite search estimate, not a proved attainable prior-mean frontier;64 fresh-key confirmations remain the reliable leading-candidate check.','', '|Gap4 bin [v,v+1)|Finite screen gap2 minimum, A27|A30|','|---|---:|---:|']
for level in[8,10,12,14,16,18,20,22,24,26]:curve.append('|'+str(level)+'|'+'|'.join(f'{front[str(A)][str(level)]:.2f}'if front[str(A)][str(level)]is not None else'not visited'for A in[27,30])+'|')
text=text.replace('## Search, prior mass and stopping branch','\n'.join(curve)+'\n\n## Search, prior mass and stopping branch')
t=read(D/'TRADEOFF.json');t['observed_finite_screen_frontier']=front;t['finite_definition']='Lowest gap2 exact finite-reset eight-key screen mean at each gap4 mean unit bin; bounded menu, not a global prior-mean frontier.';write(D/'TRADEOFF.json',t)
text=text.replace('It screened eight independently drawn keys per setting and confirmed24 leaders on64 fresh keys each.','After the startup correction it was rerun with new key namespaces, exact finite reset expectations, eight independently drawn keys per setting and24 leaders on64 fresh keys each. The stationary screening pass is preserved separately.')
text=text.replace('The stationary screening pass is preserved separately.','The stationary screening pass is preserved separately. Its24 earlier finalists were additionally rechecked with exact finite reset counts on64 fresh keys each, so the final comparison includes48 confirmations (3072 keys).')
text=text.replace('and all24 confirmations','and all48 finite confirmations').replace('and the24 confirmation rows','and the48 confirmation rows')
needle='## Controls, recount and unavailable cohort comparisons'
mass=('The paragraph above records the first, explicitly stationary mass calculation. A second **fresh million-bank/action sample per alphabet** evaluates exact full reset-message iid expectations, including startup: again0/1000000 region hits each. The finite kernel is independently checked on32 full-size keys. The same finite sampling-only95% upper bound is3.689×10⁻⁶, equivalent to at least18.048 bits; the finite-window proof establishes exact mass0 and infinite negative-log2 cost for FIFO3 iid. [PRIOR_MASS_FINITE](../results/arc_gap_kernel_20261102/PRIOR_MASS_FINITE.json), [FINITE_MASS_KERNEL_CHECK](../results/arc_gap_kernel_20261102/FINITE_MASS_KERNEL_CHECK.json). No zero-sample inference is presented as a proof.\n\n')
text=text.replace(needle,mass+needle)
text=text.replace('A fresh441-case direct kernel replay also passes.','A fresh441-case stationary direct kernel replay and1224 startup controls also pass.')
text=text.replace('expanded low-depth search00:47:25Z.','stationary low-depth search00:47:25Z. The final finite-reset search and fresh finite mass clocks are recorded below the earlier checkpoints in CLOCK.jsonl.')
text=text.replace('The initial stopwatch shadowing and pre-draw kernel/syntax/invocation corrections','The initial stopwatch shadowing, empty-FIFO correction and pre-draw kernel/syntax/invocation corrections')
# Repair simple prose spacing without altering code or mathematical identifiers.
for a,z in [('Another32','Another 32'),('On256','On 256'),('as759','as 759'),('with787','with 787'),('exactly787','exactly 787'),('about26','about 26'),('or25.254','or 25.254'),('upper15','upper 15'),('of199','of 199'),('sampled64','sampled 64'),('120000 proposals','120,000 proposals'),('2000000 per','2,000,000 per'),('expanded2176','expanded 2,176'),('confirmed24','confirmed 24'),('all24','all 24'),('on64','on 64'),('An additional **1000000','An additional **1,000,000'),('eight complete','eight complete'),('At close,16','At close, 16'),('from2176','from 2,176'),('the24','the 24'),('no2048','no 2,048'),('or512','or 512'),('the64','the 64'),('closure69','closure 69'),('the87.5th','the 87.5th'),('R363','R 363'),('at39.84th','at 39.84th'),('closure16','closure 16'),('R388','R 388'),('Start2026','Start 2026'),('the3-hour','the 3-hour'),('The98%','The 98%')]:text=text.replace(a,z)
p.write_text(text)
rep=read(D/'REPAIRS.json');rep['entries'] += [dict(kind='finite_boundary_value_correction',problem='Initial stationary probabilities were scaled by every finite-message opportunity; empty-FIFO startup needs its own kernel.',fix='Derive exact initial-clock DP and sum every clock. 1224 fresh exhaustive startup controls and32 native full-size checks pass. Repeat2176-setting search and million-bank/action samples in new namespaces; source draws are unchanged and only their kernel expectations are corrected.',status='No final label changed; final search/mass use finite reset expectations.'),dict(kind='syntax_before_execution',problem='Missing spaces in boundary-control conditional expressions.',fix='Correct before any boundary draw; failed log retained.')];write(D/'REPAIRS.json',rep)
rep['entries'].append(dict(kind='stronger_fault_control',problem='Initial wrong-sampler and wrong-parent controls were simpler corruption cases.',fix='Final controls use a lawful roundtripping bank from a fixed step3 sampler and an actual null from that other machine. Eight fresh source/key cases in a new namespace pass all48 checks and5 functional faults.',scientific_values_changed=False));write(D/'REPAIRS.json',rep)
original=read(D/'STAGE2_COMPLETE_CHECKPOINT.json');write(G/'STAGE2_COMPLETE_CHECKPOINT_ORIGINAL.json',original);original['seconds']=read(D/'FEASIBILITY.json')['seconds'];original['correction']='Stopwatch shadowing corrected from UTC awake fields; original CLOCK event is preserved.';write(D/'STAGE2_COMPLETE_CHECKPOINT.json',original)
write(D/'PRIOR_MASS_CONCLUSION.json',dict(finite_iid_fifo_at_least3=dict(probability=0,negative_log2_probability='infinite',reason='The finite four-window bound requires2 E[G2]+E[G3]>=34.294/41.111, versus target maximum31.'),monte_carlo={str(x['A']):dict(n=x['n'],hits=x['hits'],two_sided95_upper=x['exact95'][1],bits_lower95=x['bits95'][0])for x in m['results']},scope='Exact zero includes empty-FIFO finite reset messages, uniform iid letters and FIFO>=3. Not a conclusion about SB3L or FIFO0..2.'))
best={A:f['best_by_A'][str(A)] for A in [27,30]}
pending=ROOT/'notes/pending/step869_IDEAS_ROWS.md';q=pending.read_text();q=q.replace('441 fresh prime-size controls, max error below1e-16;32 full-size native checks','441 fresh stationary plus1224 startup prime-size controls;32 full-size native checks per kernel')
q=q.replace('2h2+h3>=4A−83; gap2<=8 forces gap3>=18.436/25.254 forA27/A30.','Finite bound2 E[G2]+E[G3]>=34.294/41.111 forA27/A30, versus target maximum31; startup included.')
q=q.replace('24 confirmations×64 fresh keys','48 finite confirmations×64 fresh keys')
a='Best gap234=9.386/15.389/20.290 atA27 and13.453/14.444/17.673 atA30.'
z='Best finite gap234='+ '/'.join(f'{v:.3f}' for v in best[27]['mean_exact_spectrum'][:3])+' atA27 and'+'/'.join(f'{v:.3f}' for v in best[30]['mean_exact_spectrum'][:3])+' atA30.'
assert a in q;q=q.replace(a,z);pending.write_text(q)
write(D/'PUBLICATION_CHECK.json',dict(status='PASS',final_label=read(D/'FINAL_VERDICT.json')['label'],fresh_startup_controls=b['exhaustive_tests'],finite_search_rows=f['screened_settings'],finite_mass_trials=sum(x['n']for x in m['results']),source_draws_unchanged=True,cohort_entered=False,scope='Final values include every empty-FIFO startup clock; stationary receipts remain labelled and preserved.'))
checkpoint('delivery_complete',label='NO_BANK_FOUND',awake_s_science_end=None)
files=[]
for p in sorted(G.rglob('*')):
 if p.is_file():files.append(dict(path=str(p.relative_to(ROOT)),bytes=p.stat().st_size,sha256=sha(p)))
write(D/'GENERATED_MANIFEST.json',dict(files=files,regeneration='See REPRODUCE.md.'))
