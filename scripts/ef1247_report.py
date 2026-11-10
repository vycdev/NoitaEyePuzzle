"""Render the compact final hand-off from sealed natural-prose receipts."""
from ef1247_common import *
def polish_prose(s):
    import re
    words='Its|All|Both|For|at|from|for|has|with|all|per|of|and|in|only|needs|leaves|both|have|over|exact|ranks|passes|touching|supports|maps|cycles|drop|support|independent|four|a|the|at|through|about|copies|cores|contradiction|state|clause|clauses|body|sum|rank'
    return re.sub(r'(?<![A-Za-z0-9_./])('+words+r')(?=\d)',r'\1 ',s)
def run():
    assert COHORT=='prose'
    checkpoint('report_before')
    comp=read(str((R/'EYE_COMPARISON.json').relative_to(ROOT)))
    primary=[c for c in comp['comparisons'] if 'holm_primary_p' in c]
    out=[c for c in primary if c['outside']]
    closure=read(str((R/'COPY_CHART_CLOSURE.json').relative_to(ROOT)))
    runs=read(str((R/'RELEASED_RUNS.json').relative_to(ROOT)))
    rank=read(str((R/'REACHABLE_CARD_RANK.json').relative_to(ROOT)))
    replay=read(str((R/'REPLAY.json').relative_to(ROOT)))
    assert rank['minimum_total_generator_rank']==56 and replay['exact_row_equality']
    assert runs['results']['S3']['closure']['row_collisions']==0
    assert runs['results']['D1242']['closure']['row_collisions']==73
    prefix='../results/eyefacts_1247_20261110/'
    facts=f'''## Fresh admitted facts — step 1247

20. **A27 common-reset right actions need total generator rank at least 56; some full move must touch at least four cards.** Let `ind(U)=83−number_of_cycles(U)`, including fixed points. The generator cycles have a spanning forest with at most `sum ind(U_a)` edges. Every emitted card lies in an orbit meeting one of the 27 fixed readers, so `83 ≤ 27 + sum ind(U_a)`. Support at most three gives rank at most two per move, hence at most 81 reachable cards, a contradiction. This is source-free within the stated family, with no copy premise. Control: 3,678 exhaustive tiny reader/move configurations, 270 native random keys; C0 reaches 83/83 cards in 30/30 keys, support-two keys reach 37–48 and support-three keys 53–68. The matched prose emission ranges are recorded separately. [Rank proof and controls]({prefix}prose/REACHABLE_CARD_RANK.json).
21. **Strict cores 8, 10 and 14 cannot all be literal hidden-text copies.** At the shared aligned states, map10 gives `26→54`, map8 gives `26→21`, and map14 gives `21→73`; therefore two paths force glyphs 54 and 73 to occupy one site in body8/state72. This three-edge certificate holds under every legal move table and glyph naming. Both selections have 30 lifted row collisions. Control: exact-copy C0 has colliding charts in 0/50 packets per selection; with two random hidden-letter edits, 11/50 per selection collide. This excludes the conjunction of copy assertions, not the cipher family. [Certificate and controls]({prefix}prose/COPY_CHART_CLOSURE.json).
22. **The old two-cell release does not repair the expanded discovery source.** Dropping clauses10/11, releasing incoming ties at (7,97)/(8,95), splitting into fresh maximal runs, then trimming leaves S3 with 11 maps/184 arrows and zero necessary chart collisions, but discovery with 15 maps/256 arrows and 73 collisions. S3 survival is only a necessary check, not a complete legal key. Control: 50 exact-copy C0 packets per selection all survive; two-edit collision central95 is [0,0] for S3 and [0,42] for discovery. [Fresh-run sensitivity]({prefix}prose/RELEASED_RUNS.json).
23. **If the coherent S3 fresh-run copy hypothesis is true, one invariant card orbit has at least 78 glyphs, total generator rank is at least 77, and its maps cannot all be powers of one permutation.** Its arrow union has a 78-card component and 8/11 failed supported commuting squares. Consequently a fixed 41+42 split and powers of one common 83-cycle are conditionally impossible. Control: matched C0 component central95 is [74,81] without edits and [71,82] with two edits; noiseless cyclic/split pilot maps obey their exact group constraints. The condition remains unproved; the sampled affine/involution families are not excluded. [Run evidence]({prefix}prose/RELEASED_RUNS.json), [synthetic map audit]({prefix}prose/CORE_VALIDITY_AUDIT.json).
24. **A genuine primary map must complete its observed open paths, including a six-arrow chain, so that named prefix-difference product has a cycle of length at least seven and order at least seven.** Neither primary selection requires any nontrivial closed cycle; the closed-cycle order divisor is only one. Thus these data provide no affine cycle-type refutation. Control: full per-map C0 chain/cycle ranges are in the main comparison; the exact independent-uniform-map benchmark has only 3.36% S3 / 2.59% discovery power to see an affine-forbidden cycle. About 176–204 independent 23–24-arrow maps, or four 65-arrow maps (81.8% benchmark power), are needed. These are planning domains, not a claim of independent Eye windows. [Shapes]({prefix}prose/EYE_MAPS.json), [exact power benchmark]({prefix}prose/CYCLE_POWER_PLAN.json).

## Controlled measurements and limits

The final prose pilot has 360 packets (10 per kind/selection/edit-rate), and
the main comparison has 800 C0 packets (200 per selection/edit-rate).
There are **{len(out)} nominal central95 outliers among {len(primary)} powered primary comparisons;
none survives Holm correction** (smallest adjusted p=1). For example, the S3
largest component is 69 versus two-edit C0 [22,66] (two-sided empirical p=.01990),
and triangle support is49 versus exact-copy C0 [36,48] (p=.01990). The histogram
chi-square is155.4469 versus [85.2970,152.2142] (p=.05970). These are descriptive
contrasts with one manufactured English source prior, not universal cipher laws
or new cipher SIGNAL. See [every comparison]({prefix}prose/EYE_COMPARISON.json).

Exact deletion of zero/one/two observed repeat-evidence cells can reduce the
largest strict S3 component 69→63→39, and discovery 35→18→15. The conflict-drop
shorter-core sensitivity is less fragile: S3 78→76→74, discovery75→74→72.
These are evidence deletions, not a model of changed hidden letters; hidden
changes can affect many later arrows. [Exhaustive sensitivity]({prefix}CELL_DELETION_SENSITIVITY.json).

Unequal closed-cycle lengths and affine-forbidden cycles are unpowered throughout
the primary pilot; nontrivial-cycle/order evidence is sparse and edit-sensitive.
The per-metric planning estimates, undefined denominators and zero-effect cases
are retained in the power receipts. No robust involution-generator separator is
established: their products need not be involutions. Fixed points versus a true
intervening word gap cannot be tested from these cross-body clock offsets;
that requires genuine same-body repeats or independent relative-prefix evidence.

## Constraints for the solver lanes

- For A27, impose `sum ind(U_a) >= 56`; forbid all full moves having support<=3. With A30 the corresponding rank bound is53 and this argument excludes only support<=2. If all full moves are even, support<=4 also gives rank<=2, so some full move must touch at least5 cards. This does not constrain small perturbations `T_a` after a common rotation to have the same support as `U_a`.
- Introduce copy-premise flags and impose `not(copy8 and copy10 and copy14)` for the strict cores. Do not impose all original18 copies. Store S3 and discovery flags separately.
- A literal copy's map is a partial permutation extending the exact observed arrows. Its closed cycles must appear in the relevant word product; its open paths must embed in completed cycles. Use `D_p W_pq D_p^-1` only within one body; across bodies use `D0 P_j P_i^-1 D0^-1`.
- If choosing the coherent S3 fresh-run hypothesis, require an orbit containing its78 connected glyphs and rank>=77; forbid a41+42 invariant split and common cyclic-power moves for that hypothesis. Do not apply those exclusions after silently changing the copy premise.
- Reject the expanded discovery hypothesis even after the old two releases unless additional copy assertions/letters are relaxed; its73 row collisions are an explicit obstruction. Zero closure collisions alone never certify a complete model key.
- Impose no blanket affine or involution exclusion. Carry the full per-map shapes and the conditional product order>=7; the present closed-cycle information does not identify a simple rule.
'''
    p=ROOT/'notes/EYE_FACTS.md';s=p.read_text();s=s.split('## Fresh admitted facts')[0].split('## Constraints for the solver lanes')[0].rstrip()
    p.write_text(polish_prose(s+'\n\n'+facts))
    note=f'''# EYEFACTS — step 1247, lane 3, 2026-11-10

**The A27 model cannot use only full letter moves touching at most three cards.**
Its83 observed glyphs require total generator rank>=56 and at least one full
move of support>=4. This is a source-free constraint within the common-reset,
fixed-reader family. The repeats do not yet identify a simple move rule.
**No readable Eye text appeared; no key was fitted or decoder run.**

Start **2026-11-10T09:36:49Z**; hard deadline12:36:49Z. All UTC elapsed is charged
awake on the owner-declared never-sleeping Mac; stage clocks are in the receipts.
Numerical work is serial with one library thread. No subagents, installs, long
job, external post, protected1245/1246 input or private fixture is used.

## What is forced

For a move U, let ind(U) be83 minus its number of cycles. Joining each generator
cycle by a tree shows that outputs reachable from27 fixed readers number at most
`27 + sum ind(U_a)`. Hence the83 glyphs force sum>=56. If every move touches<=3
cards, each contributes at most2, allowing at most81 glyphs. This excludes C1
support2/3 without assuming any repeat is plaintext. It does **not** exclude
small perturbations after a global rotation. For A30 the rank bound is53 and
the support-three exclusion does not follow.

The invariant is exact: emit D(r_a), then D<-D U_a. Equal words at D,E have
map E D^-1. Within a body this is conjugate to the intervening move product;
across bodies it is conjugate to P_right P_left^-1. Clock offset is not that
product's length. All30 known-key texts/60 windows/1,930 arrows pass;11,400
emissions replay independently. The reachability proof passes3,678 complete
tiny configurations and270 native key checks.

The strict S3 cores have4 maps/94 arrows; discovery has3/71. Cores8/10/14 give
the explicit contradiction26→54 versus26→21→73. Both selections have30 chart
collisions. All50 exact-copy C0 controls per selection have zero; with two edits,
11/50 per selection collide. This rejects a joint copy premise, not the family.

The faithful old release (drop10/11, remove two incoming cells, create fresh
maps per run) leaves S3 at11 maps/184 arrows with zero chart collisions, but
discovery at15/256 with73. The S3 arrow graph has a78-card component and8/11
failed commuting squares: if those copies are genuine, it needs an orbit>=78,
rank>=77, and excludes a41+42 split and powers of one common permutation.
Neither conditional exclusion proves those copies genuine.

## What beats the controls, and what does not

The final matched prose study has360 pilot packets and800 C0 packets:200 per
selection/edit rate. It compares independent random moves with support2/3/5/10,
cyclic powers, affine maps, a41+42 split and involutions. Copies use the exact
18-window/378-tie S3 and separate25-window/404-tie discovery geometries in
projected PG1400 prose, with zero or two random different-letter target edits.
Two edits is a nominal anchor from1231, not an estimated Eye edit rate.

Five of70 powered primary comparisons fall outside central95; **none survives
Holm correction** (all adjusted p=1). Examples: S3 component69 versus two-edit
C0[22,66], empirical p=.01990; triangle support49 versus exact C0[36,48],
p=.01990. Histogram chi-square155.4469 exceeds[85.2970,152.2142], but p=.05970.
These are descriptive source-conditional outliers, not a new cipher SIGNAL.

Neither primary selection has a nontrivial closed cycle. Affine-cycle shape and
unequal-cycle-length measurements are unpowered; order evidence is sparse,
and involution generators have no robust separator. An exact independent-map
benchmark gives only3.36%/2.59% chance of an affine-forbidden cycle here; roughly
176–204 independent23–24-arrow maps, or four65-arrow maps (81.8% power), would
be needed. True-gap/fixed-point analysis lacks a valid cross-body word-distance
axis. Existing open chains still force a named product cycle/order>=7.

Deleting two observed repeat-evidence cells can reduce strict components69→39
and35→15; shorter conflict-drop cores retain at least74/72. Such deletions are
not a hidden-letter error model. All24 replayed control rows and12 conjugation
checks pass; the independent raw count recovers128/182 failed squares.

## Preservation and hand-off

The initial verse controls and a419-tie discovery-mask adapter are preserved
as diagnostics. Final controls use natural prose and exactly378/404 ties;
the adapter repair regenerated only discovery rows. Constant-score NaN p-values
were corrected to1 without redrawing that pilot. Fresh-run release results are
kept separate from the earlier point-deletion sensitivity. No failed result is
used as a family exclusion or recovery-gate credit; the98%+equivalence rule is
unchanged. The pre-measurement fact list was committed in01e3a98e0 (pushed asaadd73ff4).

[Cumulative facts and concrete solver constraints](EYE_FACTS.md), compact receipts
under `results/eyefacts_1247_20261110/` (final controls in `prose/`), owned scripts
`ef1247_*`, ignored bulk `generated/ef1247/`. Shared ledgers/maps remain untouched.

NEXT: Test one- and two-letter transport changes at the conflicting8/10/14
triangle against matched prose controls.
'''
    note=polish_prose(note)
    assert len(note.split())<1050,len(note.split())
    (ROOT/'notes/EYEFACTS_20261110.md').write_text(note)
    pending='''The 83 glyphs force total generator rank at least56 and a full move touching at least4 cards in the A27 common-reset family, without assuming any copied plaintext. The separate repeat selections remain source-ambiguous: their strict cores conflict, no primary statistical contrast survives correction, and no readable Eye text appeared.

|ID|Tier|Hypothesis / test|Result and scope|
|---|---|---|---|
|EF1247-RANK|1|Reachable cards from27 fixed readers bound the total move rank.|Hard A27 constraint: rank>=56; all full moves support<=3 impossible. 3,678 tiny exhaustive cases and270 native key checks pass. [Report](../EYEFACTS_20261110.md).|
|EF1247-INVARIANT|1|Repeat relabellings constrain conjugate word products.|30 texts/60 windows/1,930 arrows and11,400 independent emissions pass; cross-body clock offset is not the product length.|
|EF1247-CORE|1|Certified pattern cores can all be literal copies.|NOTHING for the conjunction: cores8/10/14 force26→54 and26→21→73;30 row collisions; exact C0 zero/50 per selection, two-edit C0 collisions11/50 each. No family exclusion.|
|EF1247-RELEASE|1|The old two-cell release transfers to the expanded discovery set.|S3 fresh runs0 collisions; discovery73. Conditional S3 orbit>=78/rank>=77 and8/11 noncommuting squares; copy premise remains unproved.|
|EF1247-C0|1|Exact-coordinate natural-prose controls identify a new rule.|UNCLEAR:360 pilot/800 main packets;5/70 nominal central95 outliers,0 Holm-significant. S3 component69 versus[22,66], p=.01990.|
|EF1247-POWER|1|Partial cycle shape distinguishes affine/involution moves.|UNPOWERED: zero primary nontrivial cycles; independent-map affine power3.36%/2.59%, needs176–204 small maps or4 maps of65 arrows. Involutions unresolved.|
|EF1247-REPLAY|1|Final adapters preserve exact sources and public invariants.|24 control rows,12 conjugation checks and128/182 independent raw squares agree; source ranks378/404. Earlier verse/419-tie controls retained as diagnostics.|
'''
    (ROOT/'notes/pending/step1247_IDEAS_ROWS.md').write_text(polish_prose(pending))
    checkpoint('report_complete',step_note_words=len(note.split()),nominal_outliers=len(out),primary_menu=len(primary))
if __name__=='__main__':run()
