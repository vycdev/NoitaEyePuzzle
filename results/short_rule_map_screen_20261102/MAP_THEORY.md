# Six short rules: repeat transport, frozen before simulation — step932

2026-11-02. This derivation uses only the committed encoders, core751 clauses,
map coordinates and opening summary. It does not inspect Eye ciphertext. It
extends the already committed step914 I_ARC transport argument to six keyed
action generators, rather than claiming a new transport theorem.

For all six rules let D be a permutation from 83 positions to output faces,
R(a)=floor(83a/A), and h the preceding three plaintext symbols, with reset
sentinels omitted. Emit D(R((a+sum(x+1 for x in h)) mod A)); then compose D on
the right with S(p)=p+1 for the first three steps, otherwise U_(oldest h).
U_a is the rule's keyed matching followed by the common one-step pull. The
keyword, initial affine labels, stable column route and actions are shared
between bodies. Each body resets to the same initial deck.

## Exact condition, all six rules

For two aligned ciphertext blocks x,y, a fixed injective output relabelling
exists if and only if x_r=x_s iff y_r=y_s for every pair of indices r,s.
This is the necessary and sufficient finite-passage condition, even when the
plaintext differs. An injective partial map extends to a permutation of 83 faces.

For a universal state condition, suppose the preceding three plaintext symbols
match at the two passage starts. The read sites and subsequent action sequence
then match for equal following plaintext. For *any* two initial decks D,E, set
pi=E composed with inverse(D). Then E=pi composed with D persists under every
common right composition U, and outputs satisfy y=pi(x) for the entire copy.
There is no requirement that pi commute with U: pi acts on output faces and U
acts on positions, on opposite sides of the deck map. Earlier state differences,
different positions, and different bodies do not invalidate this argument.

Without matching preceding contexts, three copied letters flush both the read
sum and delayed action inputs. A copy of L letters therefore guarantees one
fixed relabelling on its last L-3 letters. An L=30 copy guarantees a 27-letter
isomorph core for every legal key. L=25..27 copies do not universally guarantee
a core of at least25; L=28..34 copies do. Copying the preceding three symbols
as well guarantees all25..34 requested positions. Same-body copies obey the
same proof, including overlap if the imposed plaintext equalities are consistent.

At the first different following plaintext symbol, the selected read sites can
immediately differ, although the delayed action streams diverge three steps
later. The old partial relabelling can still extend by chance, especially when
new faces appear. A repeat need not produce a maximal window with its exact
endpoints. Overlapping copies at the same offset can coalesce, while compatible
transients can create distinct overlapping maximal charts. Equality of a map's
positions is consequently a source hypothesis, not a logical consequence of
the map or a key-independent endpoint prediction.

## Rule-by-rule specialization and pre-simulation prediction

|Rule|Keyed action dependence|State condition and duration|Prediction for a30-letter copy|
|---|---|---|---|
|B2|Hinged reflection pairs; a+w[a%6] and w[(a+1)%6]|Arbitrary two decks; matching FIFO, or trim3; persists throughout copy|Core probability1; qualifying discovery roughly0.7, not an exact distribution|
|H3|Three marker-move/triple-cut rounds; a mod12 and w0..2 mod3,w3..5 mod4|Same condition; no special commutant needed|Core probability1; qualifying discovery roughly0.7|
|T1|GCD ranking using a+w[a%6] and w[(a+1)%6]|Same condition|Core probability1; qualifying discovery roughly0.7|
|H2|1+(a+w[a%6]) mod12 out-riffles|Same condition|Core probability1; qualifying discovery roughly0.7|
|B3|Round-robin pairs with keyed rotation|Same condition|Core probability1; qualifying discovery roughly0.7|
|L1|Four-bit reversal with keyed XOR mask|Same condition|Core probability1; qualifying discovery roughly0.7|

The0.7 figures are deliberately coarse predictions for the detector, motivated
by roughly four repeated faces in27 draws from83 faces, not claimed exact
probabilities. The restricted key distribution and prose trajectory are not
uniform draws. Richness, literal overlap, opening cuts and maximal extension
must be measured; only the probability1 partition statement is a theorem.

## Pinned discovery and limitations

core751 discovers maximal cross-body bijective windows of length>=24,
n-distinct>=3, 4*literal<=n, after the global earlier-body LCP cuts. Step932
reports its >=25, nonzero-offset subset without changing the underlying scan.
Two-sided maximality means a core passing the local tests is not automatically
a separately discovered passage. Fixed pair/offset overlapping windows merge
with strict positive overlap. The six MAPW clauses are M>=12,327<=R<=399,
100<=J<=122, largest class<=5, at least two unused bodies, and every nontrivial
class confined to either {0,1,2} or {4,6,7,8}. They are measured separately;
producing a long passage alone does not establish the complete Eye map.

All actions map reader positions into nonreader positions, including S. Thus a
face read at one step cannot be read at the next, for any plaintext or key.
Adjacent-double avoidance is exact, not an empirical distinguishing result.

Different plaintext can have the same equality partition by chance; an isomorph
does not imply equal plaintext. Even different action paths can revisit the same
face-equality pattern. Fresh unmatched prose controls measure this possibility
under the chosen source prior, not under all possible plaintexts. Imposing EQ
is therefore explicitly conditional on the equal-plaintext interpretation.

## Capacity arithmetic fixed before outcomes

The recorded passage graph uses363 positions,111 classes,252 copied-character
constraints. The opening graph uses109 constraints;867 free positions remain
after the shared opening fields. Extending the eighteen map relations three
positions left raises the marginal copy rank from252 to276, still below867.
For a measured qualifying opportunity rate q, a conservative planning estimate
is276/q copied characters for18 map-style opportunities. It fits if q>=276/867
=0.318339. Overlapping opportunities are correlated; this is capacity arithmetic,
not an independence estimate, exact joint-map likelihood or source entropy.
Actual full-map metrics and full18-relation witnesses will be reported alongside
this rate to expose coalescing and endpoint differences.
