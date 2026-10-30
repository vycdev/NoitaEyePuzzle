"""Render task-owned report/handoff and compact delivery receipts."""
from common504 import *
import csv
import math
import statistics

NEXT='Test complete pinned-book fork trajectories under unchanged canonical K0 to separate source-memory effects from mechanism transport.'

def main():
    clock('outputs_start')
    pred=read('PREDICTIONS.json');menu=read('MENU.json');verdict=read('VERDICT.json')
    exact=read('EXACT_PRIMARY_CERTIFICATE.json');audit=read('ARITHMETIC_AUDIT.json')
    assert not pred['kept'] and verdict['verdict']=='RISING_UNREACHABLE_IN_MENU'
    assert exact['kept_exact']==[] and all(not x['qualifies_exact'] for x in exact['rows'])
    for p in read('PROTOCOL.json')['frozen_files']:
        assert pin(p['path'])==p,'Frozen scientific file changed'
    # Keep the final receipt compact; the duplicate incremental checkpoint is
    # preserved as ignored bulk rather than committed a second time.
    cp=OUT/'PREDICTIONS_CHECKPOINT.json'
    if cp.exists():cp.rename(GEN/'PREDICTIONS_CHECKPOINT.json')
    addendum=dict(persona_scope='Five roles absent from the42 prior marathon-note persona inventories: siteswap juggling choreographer, hourglass throat calibrator, combination-lock fence designer, rigid origami crease sequencer, belt-trick rotation demonstrator. They contribute10 ideas. Change-ringing is an acknowledged reused sixth role contributing2 additional ideas; M8B and M24 already used it.',
        new_scoped=6,total=12,unchanged_after_predictions=True,
        closest_prior_corrections=[dict(id='PN41',prior='M8B-B01 reader-safe24-row place-notation lead',
            difference='Prior row fixes one place and swaps adjacent pairs on each side; new rail layer fixes one congruence class of rungs (about1/3 of all rungs), addressed by three ternary digits across12 alternating layers. New topology/prior credit only, not a new place-notation principle.'),
            dict(id='THROAT',prior='CC commutator of two5cycles; IM6-M04 reversal commutators; IM12-T4 segment polarity loop',
            difference='The new constrained pair has nested long31/37 cycles and the same linear winding in all four strokes, producing moving throat boundaries. Scoped geometry/prior credit, not a new commutator principle.'),
            dict(id='Q80',prior='IM12-O5 regular nonabelian42-point block',
            difference='Q8xZ10 has80 sites and order4 central-sign transport. A42-element group has no order4 elements. New concrete regular prior, not a new group-action principle.')],
        sources=[pin(ROOT/'notes/MARATHON8B_20261029.md'),pin(ROOT/'notes/MARATHON24_STRUCTURED_KEY_LATE_RETURNS_20261030.md'),pin(ROOT/'results/marathon8b_20261029/CATALOG.json'),pin(ROOT/'results/marathon12_20261029/CATALOG.json')])
    save('NOVELTY_CLOSEOUT.json',addendum)
    save('WORDING_ERRATUM.json',dict(source='THEORY.md, Isomorph preservation section',
         original='They are implemented as registers; their permutation representations are used only for exact prediction and validation.',
         clarification='These are register machine designs with exact state/update formulas. Stage1 implemented their equivalent site permutations for moments; no physical register encoder was built or run after the binding stop.',
         scientific_effect='None. The formula, group covariance proof, exact predictions and selection decisions are unchanged. Frozen source bytes and pins are preserved.'))
    rows=pred['rows'];best=max(rows,key=lambda x:x['ratio'])
    with (OUT/'PREDICTIONS_TABLE.csv').open('w') as f:
        fields=['id','kind','new_scoped','early','late','ratio','D','expected_S2_isolated','tail33_64','early_pass_exact','ratio_pass_exact','kept']
        w=csv.DictWriter(f,fieldnames=fields,lineterminator='\n');w.writeheader()
        for x,m,e in zip(rows,menu['rows'],exact['rows']):
            w.writerow(dict(id=x['id'],kind=m['kind'],new_scoped=m['new_scoped'],early=x['early'],late=x['late'],ratio=x['ratio'],D=x['late']-x['early'],expected_S2_isolated=x['expected_S2_isolated'],tail33_64=x['tail33_64'],early_pass_exact=e['early_pass_exact'],ratio_pass_exact=e['ratio_pass_exact'],kept=False))
    note=[
      '# Marathon29: rising post-fork onset — step504',
      '',
      '**RISING_UNREACHABLE_IN_MENU. No readable unknown text appeared or was sought.** Twelve fixed mechanisms were evaluated: eight decks and four actual register formulas. None passes the balanced primary exact screen, early occupancy≤.05 and late/early≥1.5. Eight have a modest positive slope; this verdict does **not** mean that every mechanism has a falling curve.',
      '',
      f"The closest arm is **{best['id']}**: predicted lag1–4 **{best['early']:.9f}**, lag5–8 **{best['late']:.9f}**, ratio **{best['ratio']:.9f}** and difference **{best['late']-best['early']:.9f}**. Its isolated-fork S2 expectation is **{best['expected_S2_isolated']:.6f}**, with lag33–64 mean **{best['tail33_64']:.9f}**. These are exact finite-source-law expectations evaluated numerically, not observed natural-prose groups. The primary gate was additionally decided in arbitrary-precision rational arithmetic.",
      '',
      'The owner explicitly orders “if no arm qualifies ... skip to Outputs.” Accordingly Stage2 physical controls, the eight-group power pilot and the32-group main/null runs are **NOT_RUN_RULE_STOP**. Observed occupancy, observed S2/E8/flatness, hazards/risk denominators, all six floor rates, joint floors,13-run/E1–W1 mask rates and corner rates against K0/null are **unavailable because no physical groups were generated**. They are not zeros, failed controls or unpowered results. No external blocker is claimed; the selection rule forbids the dependent stages.',
      '',
      'Owner/orchestrator task504, lane2, Tier1. Conservative UTC start **2026-10-30T05:10:16Z**, four-hour cap, every UTC second charged on the owner-described nonsleeping Mac. The complete integer-checked Stage1 checkpoint was **05:28:10.774315Z**,1,074.774315 charged seconds. CLOCK.jsonl records before/after checkpoints. One numerical worker and one numerical thread; Python used by absolute path `/Users/vycdev/eyeloop/venv/bin/python`. A short-lived own receipt process observed inherited nice10; an attempted further own nice increment was sandbox-denied. Earlier exited workers’ priorities were not separately measured. No helper remains.',
      '',
      '**Theory and isomorphs.** The frozen [THEORY.md](../results/marathon29_rising_onset_20261030/THEORY.md) proves the reader-transport sufficient condition, its unequal-phase contribution and the K mixture. A common suffix returns exactly when its transported reader enters the fork-relative fixed set. Avoiding that set in early path lengths, while transporting sufficient reader mass into it at lengths4–7, proves a late rise. K0’s isomorph symmetry itself neither forces a fall nor forbids this conveyor.',
      '',
      'The geometry costs are explicit. Zero early shared returns requires the moved set to cover the entire early reader-image union, at least A sites; if that union covers all83 sites there is no fixed corridor left. A one-fork m-swap perturbation has support at most4m, hence m≥ceil(A/4) is already necessary to cover all readers. With36 uncensored pairs, E[S2]=144 o1–4+144 o5–8+864 o9–32. At the quoted4/144 and11/144 example, the remaining mean must lie in[.0347222,.0925926] to place S2 in[45,95]. Under irreducible aperiodic common iid site transport, the eventual isolated-fork plateau is E|Fix(Delta_K)|/83; this supplies a33–64 cost only if mixing by those lags is justified. Finite tails were therefore computed, not assumed.',
      '',
      'An explicit algebraic witness supplements the condition: N8, readers[0,4], U0=[1,2,3,4,5,6,7,0], U1=[2,3,4,1,5,6,7,0]. Fork(0,1) then all-common0 gives occupancy **0,0,0,0,1,1,1,1**. It has injective readers and universal no doubles. Its ideal late contribution alone would force S2≥144 if imposed on all36 pairs, demonstrating the S2 cost. This proof witness is not the separately encoded Stage2 positive control, which was not authorized after the stop; it supplies no prose or floor credit.',
      '',
      'Every deck has a fixed input-indexed right permutation, so E=sigma D implies E U_a=sigma D U_a throughout every common word. Every proposed register has the analogous group/affine right action: one fixed left map conjugated by the output lookup carries all outputs of a common word. This proves step198’s equality-kernel criterion universally. The register designs specify state/update formulas; Stage1 implements their equivalent site permutations for moments, and no physical register encoder was built or run. WORDING_ERRATUM.json clarifies the proleptic implementation wording in the frozen theory without changing its bytes. Register representation is not claimed to be a disjoint mathematical family. The two-rail lift sends every even reader to an odd site, proving universal no doubles; register parity or coefficient constraints prove their respective no-double laws.',
      '',
      '**Frozen menu and novelty.** MENU.json gives every equation, nearest prior, parameters and key count; NOVELTY.json pins the full reviewed ledger/map and42 prior marathon notes. Six mechanisms receive narrow, concrete topology/prior novelty credit; six are declared extensions. Unexecuted IM13-GL/MH, IM14-EB, IM12-B3 and LPI158-grid were treated as prior art. No generic conveyor, commutator, finite-memory or group-action principle is claimed new.',
      '',
      'Five unused reasoning roles supply10 ideas: siteswap juggling choreographer, hourglass throat calibrator, combination-lock fence designer, rigid origami crease sequencer and belt-trick rotation demonstrator. Change-ringing is a reused sixth role, acknowledged against M8B/M24, and supplies two additional ideas. No subagents were used. The closeout novelty addendum strengthens the PN41/THROAT/Q80 nearest-prior citations without changing any equation, score, selection or result.',
      '',
      '|ID|Implementation / reasoning role|Exact fixed rule|Novelty|',
      '|---|---|---|---|',
    ]
    role_short={'Change-ringing method conductor':'change-ringing (reused)','Siteswap juggling choreographer':'siteswap','Hourglass throat calibrator':'hourglass','Combination-lock fence designer':'lock fence','Rigid origami crease sequencer':'origami','Belt-trick rotation demonstrator':'belt trick'}
    for m in menu['rows']:
        note.append(f"|{m['id']}|{m['kind']} / {role_short[m['persona']]}|{m['exact_rule']}|{'Scoped new' if m['new_scoped'] else 'Extension'}; {m['nearest_prior']}|")
    note += ['',
      'For deck rules, each rail has41 sites, its second-rail action is the first-rail inverse, site82 is fixed before S(i)=i+1 mod83, and readers are2a for A27/30. All actions/register coefficients are public and fixed. The only free formal key is an83-label lookup D: **log2(83!)=413.899301 bits**, with **zero secret action bits**. Initial register state is the public identity. Q80’s three unreachable inputs add a3! representation redundancy, so its distinct used lookups have log2(83!/3!)=411.314338 bits. Equality statistics identify none of D’s naming bits. No unknown-key recovery is attempted.',
      '',
      '**Exact source law and predictions before physical generation.** The nine public books and their pins match490. Normalization strips Gutenberg headers/footers, uppercases and collapses nonalphabet runs to one space, in the same27/30 alphabets. For each book, the exact order0 counts n_a define pi_a; unequal pairs have probabilities pi_a pi_b conditional a≠b; common letters have law pi. The measured K histogram is independent of these letters. Each book retains its own paired K/pi law, books are uniform within language, and the two language means have equal weight. K≥128 stays divergent through64. This is a declared natural-duration/order0 surrogate, **not natural prose** and not the471 book schedule.',
      '',
      'The covariance moment H(i,j)=Pr(Delta(j)=i) has only83² entries. Common updates use sum pi_a H(U_a(i),U_a(j)); unequal updates use the independent pair sum minus the **pi_a²** diagonal terms, divided by1−sum pi_a². The stopped/continuing-age recursion is proved in THEORY.md. Replacing pi_a² by pi_a is wrong for natural frequencies and is explicitly caught by the independent arithmetic audit. Selection uses the balanced primary law; no language, width, winding or source was retuned after seeing predictions.',
      '',
      '|Arm|Predicted1–4|Predicted5–8|Ratio|S2 isolated expectation|Predicted33–64|Binding primary failure|',
      '|---|---:|---:|---:|---:|---:|---|',
    ]
    for x in rows:
        e=next(z for z in exact['rows'] if z['id']==x['id'])
        fail='ratio<1.5'+('; early>.05' if not e['early_pass_exact'] else '')
        note.append(f"|{x['id']}|{x['early']:.9f}|{x['late']:.9f}|{x['ratio']:.6f}|{x['expected_S2_isolated']:.6f}|{x['tail33_64']:.9f}|{fail}|")
    en=best['languages']['en'];fi=best['languages']['fi']
    note += ['',
      f"COR30’s English prediction is {en['early']:.9f}→{en['late']:.9f} (ratio{en['late']/en['early']:.6f}); Finnish is {fi['early']:.9f}→{fi['late']:.9f} (ratio{fi['late']/fi['early']:.6f}). The Finnish-only secondary calculation clears1.5, but the frozen balanced primary does not. It was not promoted or used to replace the primary law. For the balanced surrogate, COR30’s mean count equivalents are {144*best['early']:.6f}→{144*best['late']:.6f} per144 opportunities; these are fractional expectations, not measured counts. Its142.51 isolated S2 is an additional model tradeoff, not a pilot S2 kill.",
      '',
      'The published reference used for motivation is FULL4/144→11/144, drop-E1/W1-dyad3/140→8/140, and drop-E1/W1-bodies3/84→6/84, exactly as quoted in the task. No Eye body was read or recounted. In the isolated exchangeable-pair surrogate the normalized rates do not change under body omission; actual nine-body FULL/omission tables cannot be inferred because no prose groups ran.',
      '',
      '**Arithmetic verification, not physical-control credit.** The independently organized exact rational N7/N8/N9 fixtures use three symbols with probabilities1/6,1/3,1/2 and K masses1/4,1/2,1/4 at K1/3/9. Every lag agrees with the optimized moments. A separate fixed-K decomposition checks all108 fullsize book/arm primary curves; maximum discrepancy is '+f"{audit['fullsize_max_error']:.3g}."+' Finally the independent integer implementation evaluates **864 primary lag expectations exactly**, using integer numerator matrices and exact rational denominators, then compares all12 gates as Fraction inequalities. Its maximum Float64 discrepancy is '+f"{exact['float64_max_error']:.3g}."+' Every gate decision agrees, including COR30’s strictly negative margin2 late−3 early=−.003107943697. EXACT_PRIMARY_CERTIFICATE.json pins the ignored full rational bulk. These audits were written after the first predictions and earn no independent blind experiment or Stage2 physical-control credit.',
      '',
      '**Prospective later stages, correctly unrun.** PROTOCOL.json fixed the requested corner (early count≤6, late count≥8, S2∈[45,95]), whole-group resampling, six floors18/13/4/69/119/25 with UNKNOWN failing, omission geometry and kill precedence. It retains canonical worker462 NAT,471’s first-available4EN4FI schedule, unchanged EDIT_NAMESPACE271000000, and471’s empirical8-group S2 reference[59,100] as the proposed pilot veto. The proposed main corner S2 band[45,95] is distinct. The source generator was not modified, invoked or replaced. No K0 negative physical cohort, conveyor positive physical cohort, group bootstrap, group-count power estimate, protected-block null or main was run. Thus490’s requested dependence-aware group-count estimate remains unanswered under this earlier binding stop. No recovery gate was drafted or credited.',
      '',
      'The task-predeclared finite-menu bookkeeping is **Heavy+1, Letter-dependent−1**. The report does not prove source necessity: it proves that none of these12 frozen balanced surrogate arms clears the chosen50% rise screen. Eight smaller rises, the algebraic conveyor witness, the Finnish secondary exception and unmeasured prose correlations remain explicit. In particular the findings do not exclude right-action decks, register families or any unknown developer cipher.',
      '',
      'All writes are in the three task-owned destinations. The shared IDEAS/README/AGENTS/research maps and every other pending file remain untouched; no research-map build ran. Exact public source paths only; no scratch traversal/private fixture/historical Eye answer, game/saves/Steam/login, package installation/download, contact/external research post, other-process intervention, persistent setting/power change or event-log access. Git delivery is owner-authorized. The98% plus proven-equivalence gate remains unchanged and untested. [Reproduction](../results/marathon29_rising_onset_20261030/REPRODUCE.md), compact receipts and the ignored-bulk SHA/size manifest accompany the report.',
      '',
      'NEXT: '+NEXT,
    ]
    (ROOT/'notes/MARATHON29_RISING_ONSET_20261030.md').write_text('\n'.join(note)+'\n')
    hand=[
      '# Step504 Tier1 handoff — Marathon29',
      '',
      'Twelve frozen mechanisms, including four non-deck register designs and six scoped-new topology priors, were screened with exact natural-duration/order0 moment predictions; none cleared the balanced early≤.05 and late/early≥1.5 gate. COR30 came closest at.032535890→.047249863 (ratio1.452238), so the binding Stage1 stop prevented physical controls, pilot/main/null runs and any observed floor/corner claim; no readable unknown text appeared.',
      '',
      '|Date / Tier / ID|Hypothesis / rule|Test|Result / numerical receipt|Novelty / limit|',
      '|---|---|---|---|---|',
    ]
    for x,m in zip(rows,menu['rows']):
        hand.append(f"|2026-10-30 / Tier1 / IM29-{x['id']}|{m['exact_rule']}|Exact N² natural K/order0 law,9 books; primary8 lags additionally arbitrary-precision rational; no physical groups.|NOTHING for the frozen screen: {x['early']:.9f}→{x['late']:.9f}, ratio{x['ratio']:.6f}; isolated E[S2]={x['expected_S2_isolated']:.3f}; ratio<1.5. [Report](../MARATHON29_RISING_ONSET_20261030.md)|{'Scoped new' if m['new_scoped'] else 'Extension'}; nearest {m['nearest_prior']}; surrogate only, not a natural-prose exclusion.|")
    hand += [
      '|2026-10-30 / Tier1 / step504 conveyor theorem|Move reader demand off the fork moved-set after an early refractory corridor.|Proof of sufficient weighted path condition, support/S2/tail costs; N8 algebraic witness0/0/0/0/1/1/1/1.|THEORY capability; no Stage2 physical control credit; primary864 exact lag values,0 gate discrepancies.|Right-action isomorph preservation does not force falling occupancy.|',
      '',
      '**Run verdict:** RISING_UNREACHABLE_IN_MENU; eight modest rises exist, but0/12 balanced primary qualifiers. Requested weights: Heavy+1, Letter-dependent−1; finite-menu bookkeeping only, no shared file edited. Stages2–4 NOT_RUN_RULE_STOP, not externally blocked and not UNPOWERED/FAILED_CONTROL. Observed S2, floors and K0/null corner rates unavailable, not zero.',
      '',
      'Persona correction: change-ringing was used in M8B/M24; it is acknowledged as reused. The other five roles supply10 ideas and meet the four-new-persona requirement. PN41’s closest prior is M8B-B01; THROAT’s include CC/IM6-M04; the frozen narrow topology novelty counts are retained with those stronger citations in NOVELTY_CLOSEOUT.json.',
      '',
      'Report: [MARATHON29_RISING_ONSET_20261030.md](../MARATHON29_RISING_ONSET_20261030.md). Compact receipts: results/marathon29_rising_onset_20261030/. Owner recovery gate unchanged; no Eye body/hash/fit or readable unknown text.',
      '',
      'NEXT: '+NEXT,
    ]
    (ROOT/'notes/pending/step504_IDEAS_ROWS.md').write_text('\n'.join(hand)+'\n')
    (OUT/'REPRODUCE.md').write_text('''# Step504 reproduction

Python3.12 plus NumPy; all other Python dependencies are standard library.
Use one worker and the absolute owner-venv interpreter. No installation,
network fetch, physical encoder or historical run driver is required.

The original sequence is common504.py, prepare504.py, predict504.py,
audit504.py, exact_integer504.py, deliver504.py, then staged-artifact checks.
Only the three task-owned paths are written. The ninth-book corpus paths
are explicitly pinned in SOURCE_LAWS; this clone is preferred, then the
main checkout is a read-only fallback. K histograms are pinned step490
receipts. No actual Eye array is an input. All settings are public and
fixed, no generated text or key seeds enter this Stage1-only result.

For an empty-directory replay, from repository root run the owner's absolute
Python in an environment with PYTHONDONTWRITEBYTECODE=1. Copy the compact
Python files and THEORY.md into a new sibling directory under results,
create its generated/tmp and generated/cache, then use this in that process:

```python
import sys, datetime as dt
from pathlib import Path
dst = Path('results/marathon29_rising_onset_20261030_replay').resolve()
# Create dst and copy files before this block; refuse a pre-existing replay.
sys.path.insert(0, str(dst))
import common504 as C
C.START = dt.datetime.now(dt.timezone.utc)  # clock-only replay exception
import prepare504, predict504, audit504, exact_integer504
prepare504.main()
predict504.main()
audit504.main()
exact_integer504.main()
```

Compare PREDICTIONS rows/kept, the864 exact rational primary values, and
EXACT_PRIMARY_CERTIFICATE rows against the original. Runtime paths, note
inventories, clock fields and bulk-pin absolute paths naturally differ.
Do not invoke deliver504.py from a replay: it owns the original note and
pending-file names. It moves the duplicate predictions checkpoint into
ignored generated storage and renders the task report, handoff and manifests.

The N7–N9 arithmetic fixtures are purpose-written rational transfer tests,
not the unrun small-N physical menu-control route. No physical-control or
natural-prose agreement is claimed. Fullsize gate inequalities are exact
integer/rational comparisons; lag9–64 and isolated S2 in PREDICTIONS are
Float64 evaluations of the same finite moment law. Stage1's explicit
selection stop forbids downstream controls, pilot and main in this run.
''')
    manifest=[]
    for p in sorted(GEN.rglob('*')):
        if p.is_file():manifest.append(pin(p))
    save('GENERATED_MANIFEST.json',dict(files=manifest,regenerate='REPRODUCE.md; exact_integer504.py and predict504.py produce the ignored rational and duplicate-checkpoint bulk. No physical packets exist.'))
    save('DELIVERY_CHECKPOINT.json',dict(utc=dt.datetime.now(dt.timezone.utc).isoformat(),
       report_pin=pin(ROOT/'notes/MARATHON29_RISING_ONSET_20261030.md'),handoff_pin=pin(ROOT/'notes/pending/step504_IDEAS_ROWS.md'),
       scientific_frozen_pins_verified=True,physical_groups=0,null_groups=0,unknown_readable_text=False,
       outstanding='Staged artifact-budget/diff checks, commit and push only.'))
    clock('outputs_checkpoint')

if __name__=='__main__':main()
