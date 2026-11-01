# Step 865 prospective paper, domain and accounting freeze

Start UTC 2026-11-01T23:25:27Z; deadline 2026-11-02T02:25:27Z;
science deadline 01:55:27Z. macOS monotonic elapsed is the awake clock here.
Raw Git 3ceefb7b55fa5ffddac5118113261833c43517f2. One author, one serial
scientific worker, no subagents. Shared schema, literal recipes and strict
JSON parser are disclosed; independent A/B/C kernels are not human independence.
No randomness, outside data, language model, statistical null or Eye access.

## Paper and quantifiers

Let sites be 0..N-1, distinct readers r_a, actions U_a permutations, and
D a bijection from sites to labels. Composition is functional: (FG)(x)=F(G(x)).
Emit D_t(r_a), then D_(t+1)=D_t U_a. For a nonempty primitive supplied
word w of length k, induction gives D_(nk+j)=D P^n A_j, where
A_j=U_w0 ... U_w(j-1) and P=A_k. Thus v_j=A_j(r_wj) and
 y_(nk+j)=D(P^n(v_j)). The leftmost action in the written product is
applied last to a site. This is a consequence of right composition, not a
commuting-action assumption.

For each observed site take its P-cycle length; L is their lcm. E=kL is
an output period, whether or not unobserved cycles return. For d=hk+s>0,
0<=s<k, put j'=(j+s)%k and c=floor((j+s)/k). Then d is an infinite
output period iff, simultaneously for every j,
 v_j = P^(h+c)(v_j').
Necessity uses n=0 and injectivity of D; sufficiency applies P^n and D.
Equivalently the two sites have the same P-cycle and
 h+c = pos(v_j)-pos(v_j') modulo that cycle length.
This is an exact finite all-key phase certificate. No deck-state enumeration.

The least positive period p divides E: extend the E-periodic word to Z,
its shifts fixing it form a subgroup of Z, pZ. This also proves all positive
periods are precisely p,2p,3p,... . Find p among divisors of E. A short
independently checkable certificate supplies the equalities for p and, for
every distinct prime q dividing p, a failing phase for p/q; any smaller
period would divide p and divide one of these p/q. Full-deck order ord(P)
gives k*ord(P) as an upper bound only. k=1 reduces to the observed reader
cycle. Epsilon is NO_INFINITE_SOURCE with no period, not period zero.
Nonprimitive input is rejected, never normalized after outcomes. Out-of-bank
source letters are rejected. Source phase rotation changes the prefix/reset;
with D'=D A_s and the rotated source its output is the original suffix.
Bijective label renaming and conjugate site/source renaming preserve all
site equalities and least periods. A different untransported reset bijection
also preserves equality/periods, but changes literal labels. There is no
transient for this infinite periodic construction. Finite observed lag peaks
without the supplied model/source/phase information do not prove its premises.

Universal no doubles is exactly U_a(r_b)!=r_a for every a,b. The forward
condition holds at every deck; necessity is witnessed by the two-letter word.
For N4/A2/R=(0,2), each U_a has the preimage of r_a outside the two readers:
2*3!=12 choices, independently, hence 144 legal of 24^2 ordered menus.
All 576 menus per name are retained with legal/rejected tags.

## Exact domain and recipes (no outcome-dependent choices)

All permutations in lexicographic order; ordered pairs lexicographic.
Two names: identity; cyclic +1 of sites, deck labels AND source-letter
names, with readers/actions/reset/source transported together. Tiny reset
D(x)=3-x. Sources: the ten primitive binary words of length 1..3 in
length then lexicographic order (2+2+6). Exactly 2880 physical rows.
Native N83/A27,30, r_a=2a, D=id; U_a=C83^e for every a, e=1,3;
both names; sources (0),(0,1),(0,0,1): exactly 24 physical rows.
For the entire source bank, 2b+e cannot equal 2a mod83: its unwrapped
range is 1..61 and is odd, so no wrap and no even reader equality.
Additional analytic unobserved-cycle fixture: N5/A2/R=(0,2), all actions
(1,0,3,4,2), D=id, source (0), both names: 2 physical rows.
Its observed block return is 2, full order 6, output least period 2.
Total 1162 tagged menus, 1162 epsilon rows, 2906 physical rows = 5230
record rows per complete report. Every physical row emits TWO E envelopes.
Native events exactly 8*(166+332+498)=7968. Tiny events <=2880*24=69120;
extra 8; total <=77096 events. Event-site bound
 S=69120*4+7968*83+8*5=937864. Native full sizes are illustrative only.

A predeclared legal nonaligned fixture, included in the tiny domain, is
U0=(1,0,3,2), U1=(0,2,3,1), w=(0,1), R=(0,2), D=reverse.
P=(1,3,2,0), v=(0,3), wire=(3,0,2) repeated, p=3, k=2, E=6.
Enumeration must audit every tiny row for all nonmultiple periods, including
absence if the claimed fixture/proof is wrong. Do not repair any failed gate.

## Representations, routes, reports and controls

A maintains chronological site->label decks. B starts from literal recipes
without A storage and maintains label->site positions. C reconstructs the
monodromy matrix-free by reverse action-word application, builds cycle
coordinates, checks all d=1..E phase rows and prime witnesses, all physical
emissions/final states, original inverse/replay, observer, reset/copy/naming,
all domain tags/rows and exact summary. C imports neither A nor B kernels.
Each report traverses THREE entire strict JSON parses and THREE C calls;
there are no empty/cap0 shortcuts. Byte comparison covers the whole report
and all 12 stream projections, followed by parsed semantic comparison.

Every case records actual physics, ORIGINAL-law inverse decoding, ORIGINAL
known-source replay, observer least cyclic period of the entire 2E word,
phase criterion, decision, copy and reset checks. Failed inverse decoding
becomes absorbing and is never counted as recovered. The finite cyclic-word
observer on a mutant is not an infinite-period claim under the original law.
Original replay mismatch states retain the actual and original full decks
at the first failing event. Input key, block and phase are supplied and paid.

Lawful routes: baseline, zero/unchanged M2 with common involution and 01,
source phase rotation with D A_s, whole naming, epsilon, empty domain,
genuine cap0 INCOMPLETE. Faults: period alias; wrong product order; wrong
wrap carry; ignored observed cycle; false full-order equality; omitted,
duplicate and all-empty rows; wrong inverse/reset/naming/witness/verdict/
summary/completion; malformed/trailing/duplicate-key/nonfinite JSON;
nonprimitive and invalid source. All use their complete promised boundary.
Syntax errors must fail the entire parser and receive no semantic C credit.

M1 performs action before emission, retaining the same chronological deck
updates: v'_j=A_j U_wj(r_wj). It differs from original iff
U_wj(r_wj)!=r_wj, which holds at EVERY legal event. Its actual infinite
period uses the same general criterion with v', not v. M2 really resets
D at every k-block, so its site at nk+j is v_j; its original replay failure
is exactly P^n(v_j)!=v_j, and its actual period divides k. The M1 infinite period uses vprime and its own
observed-cycle lcm; the M2 period criterion is v_j=v_((j+s) mod k),
independent of h/carry. Each report retains the exact actual-law least period,
envelope and sites; all are independently recomputed by C. The ORIGINAL decoder
uses xhat=hatD_t^(-1)(D(z_t)), returns the unique reader letter if xhat is in R,
and otherwise enters absorbing failure. Full source/inverse/replay success is
equivalent to equality with the original known-source output. These source,
rule, replay and period equations commute with both whole-law names. Both full
mutants regenerate ALL menus/epsilon/physical cases, run three parser/C
passes under ORIGINAL inverse/replay and keep honest false-rule states.
All equations commute with the named transports. Period statistics may be
preserved and must be reported, not used to claim discrimination.

Six actual catalogues: cold pilot A/B, M1, M2, main A/B. Eight ADDITIONAL
catalogue allowances remain UNUSED throughout. Two further nonspendable
forecast slots fund twice the two remaining main runs at pre-main.
No main unless all controls, full cold deterministic effects, independent
forecast and component budgets pass. No repair, retry, reseal or domain
change after a required failure. Interrupted attempts are charged in full.

## Inclusive component envelope and static obligations

Global ceilings: CPU2000 seconds; records5000000; coordinates320000000;
scalar/parser visits500000000; processed bytes4000000000.
Per complete catalogue frozen charges: CPU80; records299000;
coordinates17500000; scalar28000000; bytes180000000.
Fixed charges: CPU600 (prep150, controls180, delivery250, tails20);
records200000; coordinates30000000; scalar40000000; bytes900000000.
Initial funding SIX actual + EIGHT unused + TWO forecast=16 equivalents:
CPU1880; records4984000; coordinates310000000; scalar488000000;
bytes3780000000, strictly below every ceiling. No aggregate rescue/refund.

Independent derivation: 5230 records, <=77096 events, S<=937864.
A/B physics+copy+original replay+inverse+conditional inverse replay charge 6S; reset <=40000;
menu/recipe/cycle/phase/divisor/prime work <=300000 coordinates. Independent
cyclic-word observer uses divisor comparisons, <=8*77096 labels (at most eight divisors for the declared lengths).
Each of THREE C passes charges inverse and conditional replay <=2S, original/actual/copy/reset
and observer <=9*77096, cycle/phase/key/witness <=350000.
Total <=6S+40000+300000+8*77096+
3*(2S+9*77096+350000)+1600000=16942728 <17500000.
The additional1600000 funds four complete actual-false-law phase computations.
The prime-reduction observer needs at most six shift scans for these lengths,
leaving three scans for original/actual/copy/reset label checks in the 9V term.
Record occurrences are primary menu/epsilon/physical rows, issued phase,
equality and prime-witness rows, plus actual-law divisor-candidate checks;
cycle vectors and all nested containers are also charged as coordinates/scalars.
Independent length-sensitive upper bounds are phases31636, equality6962,
prime witnesses5226 (rather than charging all words as k3). Four construction/C
passes give4*(5230+31636+6962+5226)=196216. Recipe/menu/source regeneration
adds16272, hence212488. Mutants' actual-law candidate checks use divisors:
<=4*(2880*6+24*4+2*2)=69520, so282008. Baseline actual-period fields reference
the already verified original criterion; their whole-stream comparisons cost
<=83000 per catalogue, yielding295488<299000. Fixed200000 includes controls,
repeated prep, delivery traversal and manifests. No uncounted comparison pass.
Scalar bound covers <=17.5M scientific visits plus <=9M parser/tree/schema,
constructor, serializer, comparison and projection visits. The independently
bounded valid report tree has at most 1.5M visits per complete traversal;
three parsed/C traversals plus comparison/projection reserves fit this allowance.
All comparisons and delivery have separate frozen fixed/per-catalogue funding. Three full serializations/parses, stream projections, C inputs and
comparison copies total <180MB (literal serialized report cap 12MB,
maximum 14 whole-report-equivalent passes=168MB +12MB recipes/tails).
Every report is <=12MB; any exceedance fails rather than expanding caps.
One catalogue receives an 80 CPU second watchdog; supervisor/tails fixed.
Controls <=180CPU and fixed component reserves; preparation repeated at
freeze/static/prediction/delivery is included, never silently free.

Static checker must reject missing third parse, missing reserves, omitted
repeat preparation, undefined C callable/result/finally, and bypass of C
for empty/cap0. Control mutations of this plan are required before science.
Every stage checkpoints UTC, elapsed, inclusive child CPU and frozen spent
charges. Every owned child is awaited, including an interruption rehearsal
on a newly owned child. Before main require ACTUAL frozen spent + TWICE
remaining + EIGHT unused + remaining fixed/delivery within EACH ceiling.

Nearest prior: specified notes' equations/conclusions only; 852-U5 is marked
UNSTARTED in IDEAS, general periodic-source phase certificate absent from
focused IDEAS/map matches. Prior periodic substitutions/calibration/finite
program loops do not prove this arbitrary-menu infinite-source theorem.
No 863/864 dependency, old raw tables/searches/nulls or private data opened.
Historical lag results/p-values are untouched; this construction cannot
explain the Eye lag. No statistical main is authorized. Rest periodic-source
extensions absent a new consumer. Owner 98%+equivalence gate unchanged.
