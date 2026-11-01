# Independent paper and design, step 854

Start: 2026-11-01T20:52:47Z. Author: one executor, no subagents.
This paper precedes reading 849's detailed theory, protocol, source or receipts.
The focused IDEAS/map review disclosed the claimed result, domain totals and
historical compact outcomes, including the residue-selector description. This
is independent derivation and implementation, not outcome blindness.

## Exact interface and proof

Let Q be a finite named wire alphabet, |Q|=N. Voice i has a finite named source
alphabet Si of size Ai. For each voice, a supplied static partition (Ci,a)a in
Si covers Q, with distinct bins disjoint. Di(c)=a is the inverse bin map. At
every event the selected voice receives its source symbol a and the ACTUAL
previous global wire symbol p in Q, and must immediately emit Ei(a,p) in Ci,a
different from p. The quantifiers include every p, not merely reset-reachable
p. A nonempty source alphabet admits this interface iff every bin has size at
least two: a singleton {c} fails at p=c; a pair or larger always has a member
different from p. Summing gives N>=2Ai for each voice, hence N>=2max(A0,A1).
Conversely when this inequality holds and Ai>=1, distribute Q into Ai bins
with at least two members; do so separately for each voice. Their full palettes
may overlap completely. The lower bound applies to THIS static independent
inverse interface, not arbitrary coordinated encoders. If Ai=0 and Q nonempty,
an empty family cannot partition Q; a silent/unused voice instead has no
encoding obligation and must be modelled separately. Epsilon is a source WORD,
not a requirement that Ai=0.

Supply an order for each bin. Define E(a,p) as the next cyclic bin member if p
is in that bin, otherwise its first member. This always avoids p. The alternative
order-successor-above-p/otherwise-first construction also works, but is not
asserted identical to this selector. At each event store the emitted label as
the new GLOBAL predecessor. For each voice, applying Di separately to its
routed subsequence recovers precisely its source sequence. Given source order,
routing/schedule, reset p and full rule, merged chronological replay reproduces
all labels and the final predecessor. Induction proves these statements and
no adjacent global equalities for every finite schedule and every stopping
point, including epsilon. Epsilon retains reset state; no source needs fairness
or a future event. One emission per source, zero extra-event delay. Schedule
and route are paid side information; labels alone do not identify voice.

For bin C, repeated a for |C|+1 events, with only this voice scheduled, visits
every member of C from every entering p. Thus each voice's possible output
palette is Q, without implying flat output frequencies or native source laws.
Identical entering full state (here actual p plus supplied immutable rules),
same future routing and sources imply identical outputs at every shared prefix
and identical states at every stopping point. Equality of a voice's own history
does NOT supply equality of full state after other-voice events.

## Independently derived obstructions and interventions

Take Q=(0,1,2,3), bins C0=(0,1), C1=(2,3), word (0,1,0).
Entering p=0 emits (1,2,0); entering p=1 emits (0,2,0). Both are lawful but
their within-word equality partitions differ: no label bijection can transport
the first output to the second. Therefore universal copied-block label-bijection
transport fails, although identical FULL-state prefixes replay identically.
With both voices using these bins, schedule (0,1,0), own source (0,0), reset0:
other voice source0 gives (1,0,1), source1 gives (1,2,0); voice0's last output
changes despite unchanged own source/history before the intervening event.
An own-last-output register instead of global p can emit a global double: with
schedule (0,1,0), all source0 and both own registers reset0, outputs (1,1,0).
This intervention intentionally lies outside the global-law guarantee. These
examples neither refute a stronger encoder-independence premise nor establish
minimal feedback bits, passive likelihood, flatness or unrestricted bounds.

## Paid metadata, naming and planned independent stack

Pay named source alphabets, Q, each complete bin partition and its order, actual
global predecessor register with reset, source lengths, voice/routing schedule,
body framing and stop. Decoding own subsequences uses no p; merged physical
replay uses all metadata. A wire renaming must conjugate bins, their orders,
reset, actual register updates and outputs. Merely renaming displayed labels or
re-sorting bins changes the rule. Whole-rule naming covariance is lawful, not
a null and not family evidence.

After this seal, read literal historical domain declarations only; independently
expand every unchanged row, including epsilon and paired bodies. Before physics,
seal A (lists), B (independent arithmetic/rank), C (separate reference consumer),
full observer/decision/report/ENTIRE parser and finite controls. No A scientific
imports into B; B reads no A outputs until its seals. C verifies every field and
body, including unchanged/bad/empty rows. Cold A/B, full minimum and full shifted
voice1 mutants must all complete before authorization of main A/B. Any required
failure stops dependent science without repair. Full domain counts are verified
before outcomes. Eight additional unused catalogue equivalents are jointly
reserved with actual work, doubled remaining main, preparation revisits and
delivery. Literal-loop arithmetic checker must reject omitted reserves and
duplicated preparation. No scalar-only authorization; all components must pass.
Main runs from absent storage only after renewed postpilot joint check. Historical
detailed comparison follows ALL own seals. Final 30 minutes reserved for delivery.

Ceilings: 400000 construction/verification occurrences, 32000000 coordinate
charges, 900 conservative inclusive CPU seconds. These are new ceilings only;
no historical cap is amended. Explicit component ceilings and complete loops
will be sealed before physics. No scientific outcome exists at this paper seal.
