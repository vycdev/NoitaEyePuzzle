"""Prose interpretation after all frozen calculations; no selections or regrading."""
from common870 import *
import re
z=read(D/'MAIN_COMPACT.json');t=read(D/'MAIN_TABLES.json');c=read(D/'MAIN_CONTRASTS.json');geo=read(D/'MAIN_GEOMETRY.json');guards=read(D/'MAIN_GUARDS.json');v=[read(D/f'MAIN_VALIDATION_PART{i}.json') for i in [0,1]]
label=z['result']['label'];assert label=='BRIDGE_MIXED'
p=ROOT/'notes/K0_ARC_BRIDGE_20261102.md';s=p.read_text();at=s.index('\n\nStart **')
lead='''

The small unbroken support helps, but does not reach the reference rate. K0Q F1L/FSL have LATE5 **47/58 of1024**, versus K0P **9/26** (paired p=3.4869e-8 /0.000313974). Their CMm5 counts are **18/9**, versus K0P **6/12** (above-parent p=0.0113279 /0.808345). I_ARC has **306 LATE5 and52 CMm5**. Selection chooses F1L by CMm5. It reaches only15.36% of I_ARC's LATE5 rate and34.62% of its CMm5 rate, below both requested halves. Its own-null LATE5 comparison passes (matched512:24 primary events versus3 null events; p=2.46167e-5).

K0_CANNOT also fails its frozen rule: the conservative quarter-rate p values are0.00958258 and0.122652, above0.002. The bridge witness does exist: K0Q+FIFO3+IRREG on FSL has182 LATE5, above half of I_ARC's306. TEXT_ONLY fails because fixed-reader/no-delay K0Q SB3L has only7. Thus **BRIDGE_MIXED** moves no family weight. All24 bridge cells and the anchor are built; no cell is NOT_BUILT or imputed as zero.

Most late matches come from the **FIFO3 × IRREG combination**. With IRREG and FIFO3, F1L/FSL/SB3L give124/182/276 LATE5 (CMm5=10/10/45). Without FIFO3 the same IRREG cells give38/7/0; FIFO3 with K0Q's fixed reader gives13/17/0. The averaged delay×reader interaction is+19.12 percentage points on LATE5. SB3L helps within that combined machine, but SB3L alone does not explain the result. The SUPPORT main effect is only+0.724 percentage points, with no CMm5 main-effect gain. These are descriptions of the frozen factors; the reader factor combines bank, frame and naming.

Gap2 increases by3.211 for SUPPORT and5.584 for FIFO3; the pooled reader main effect is+0.398 (descriptive p=0.115). Gap4 increases by2.541 for SUPPORT and4.818 for FIFO3, and drops5.377 for IRREG. Delay×reader interactions are−12.045 on gap2 and−6.296 on gap4, so main effects alone hide substantial dependence. Text main effects on these two gaps are small. No cell's pooled mean gap2/3/4 lies inside the requested region. Individual region-plus-LATE5 trials occur: one each in K0Q F1L/FSL and two in I_ARC; every cell's full joint fractions and exact binomial intervals are retained below.
'''
s=s[:at]+lead+s[at:]
needle='The sampler agrees with exhaustive permutation counts'
at=s.index(needle)
extra=f"Main K0Q geometry:1024 unique frames, WF14/WN13 throughout, physical prefix span13/13/52 edges (min/median/max), proposal acceptance{geo['groups']['all']['proposal_acceptance']:.8f}, maximum1061 attempts for one letter, and zero100000-cap hits. On every Q-admitted frame, K0P's earliest-site padding also yields exactly the same14-site support. K0Q is therefore K0P conditioned on the frame event; this SUPPORT comparison includes a frame-prior change, rather than a support-shape intervention holding the frame fixed.\n\n"
s=s[:at]+extra+s[at:]
old='Precise validation status is recorded separately below rather than inferred from this sentence.'
new='Both main validation receipts pass: independently recounted'+str(len(v[0]['checks']))+' English and'+str(len(v[1]['checks']))+' Finnish packets; all selected null checks also pass. REBUILD.json records canonical equality after rebuilding every verdict table from serialized rows.'
s=s.replace(old,new)
s=s.replace('Dose display buckets and narrative factor interpretation are post hoc;', 'Dose display buckets, the guard census, the conditional-K0P identity observation and narrative factor interpretation are post hoc;')
s=s.replace('Separate bookkeeping repairs restored pickle transport and source-provenance fields.', 'Separate bookkeeping repairs restored pickle transport and source-provenance fields, moved atomic receipt staging into generated/tmp, and corrected a final checkpoint keyword after all outputs had been written.')
s=re.sub(r'\n{3,}','\n\n',s);p.write_text(s)
inside={a:g['gap_region']['joint']['with_LATE5'] for a,g in z['groups'].items() if a.endswith('/all') and g['gap_region']['joint']['with_LATE5']}
write(D/'RESULT_SUMMARY.json',dict(label=label,all_cells_built=True,main_blocks=25600,null_blocks=1024,selected=z['result']['primitives']['selected'],best_other=z['result']['primitives']['best_other'],quarter_p=[t['comparisons'][a+':quarter_I_ARC']['p_conservative'] for a in ['K0Q_D0_FIXED_F1L','K0Q_D0_FIXED_FSL']],individual_region_LATE5=inside,pooled_mean_region_cells=[],validation_recounts=[len(q['checks']) for q in v],posthoc_interpretation=True,initial_commit='9dc9ffa0954b4811b48b5a55fe9647b2438e8ee2'))
checkpoint('interpretation_complete',label=label)
