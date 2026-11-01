# Independent sparse-anchor proof

The recipe, rather than the saved interval lists, defines the inputs. Assign
successive fresh integers along88 positions except24←0,25←1,26←2,54←30,
84←60,85←61,86←62. Add41 modulo83 for the second body. In the alternative,
replace only its position54 by39, which was absent. This is the only frozen
native switch. Cross-body symbol names are retained throughout the computation.

Quantifiers: for EACH of the two specified pairs of within-body equality
partitions, for EVERY injective assignment of names to classes of EACH body
(assignments may share names across bodies), for EVERY integer offset d and
EVERY nonempty interval inside the two body bounds, if the ordered pairs on
that interval are bijective and source richness is at least3, then
d∈{−60,0,60}. Any valid prefix-derived cuts, length or literal restrictions can
only discard intervals and cannot defeat this necessary statement. This is
not a theorem for arbitrary sparse-anchor partitions or arbitrary native data.

Each repeated source class has exactly two occurrences, distance24 apart.
Thus richness counts complete repeated pairs. Its first-position set is
P={0,1,2,30,60,61,62}. The target repeated-pair starts are Q=P in A and
Q=P\{30} in B. Bijectivity sends every included source repeated pair to a
target repeated pair, so its first position lies in P∩(Q−d). Three such
pairs require three members of this intersection. Exact subtraction of the
seven/six element sets leaves only d=−60,−1,0,1,60. The generated certificate
enumerates all175 bounded offsets per pattern; outside these bounds there
is no positional overlap at all. This finite subtraction proves an integer
set statement; the interval enumeration is a separate verification.

For d=1 the matched starts are0,1,60,61. Every triple uses a low and a high
start, so every containing interval includes source positions2 and26.
Their source labels are equal, while target3 and27 are unequal: a FORWARD
function conflict. For d=−1 the matched starts are1,2,61,62. Every triple
forces source3 and27, whose labels differ, while target2 and26 are equal:
an INVERSE function conflict. These inequalities follow from the equality
partitions alone and survive arbitrary permitted naming. The certificate
checks all four minimal triple spans for each sign and each pattern (16).
All remaining excluded offsets have fewer than three aligned repeated pairs.
There is no missing separator lemma: these explicit forced conflicts are it.

In the actual recipe, the complete scan domains at±60 are[60,88) and[0,28),
both bijective with three complete pairs. At0, A is globally bijective.
In B the only mapping conflict is source27 at30 and54, which maps to68 and39.
Every interval avoiding the conflict extends to either[0,54) or[31,88);
every interval containing both conflicting positions fails. These therefore
are exactly its two maximal intervals. The two surviving off-diagonal domains
are already maximal at their bounds. Their lengths/richness/literal counts
are28/3/0, while the zero-offset rows are88/7/0 in A and54/3/0,57/3/0 in B.
All satisfy native24,3,1/4; adjacent labels differ and all names are0..82.
First labels0 and41 give cuts[0,0]. The computation separately verifies every
map, guard, predicate and absence of other maximal intervals.

Both union lists are exactly(0,1,−60,60,88),(0,1,0,0,88),
(0,1,60,0,28). Consequently all144 named positional edges coincide.
For each p=0..27 there is a four-vertex component consisting of positions
p and p+60 in each body. Positions28..59 make32 two-vertex components.
These exhaust176 active vertices. Thus complete named G, not just its scalar
summaries or isomorphism type, is equal. A has no two same-offset raw windows.
B has exactly one unordered distinct pair at offset0; its overlap[31,54)
has positive length23. The inverse orientation gives the same walk; using
one window twice is forbidden. Raw closures are therefore0 and1, merged0
and0. Raw counts3 and4 on this same G prove that neither raw ingredient is a
function of G on this two-body domain.

A sufficient annotation (not asserted minimal) stores actual ordered label
pairs throughout every union and each one-position guard belonging to its
original scan domain. Enumerate all subintervals of each union, test
bijectivity and native predicates, and check both extension guards. Every
original retained maximal interval is included. Conversely an interval
passing these tests cannot have a longer bijective extension: heredity
requires its first added cell to pass. Thus this annotation reconstructs
exactly the maximal retained windows and maps. The source27/target68 versus39
conflict at54 exhibits why G alone is insufficient; one example establishes
no global minimum for additional information. No extra numerical study or
histogram-preserving extension is performed here.

This is not a changed Boolean card, a nine-body witness, conditional family
information, a positive-support null, a source law, a recovered bit or recovery.
The target histogram changes. Historical792's CONTROL_ORDER_MISSED and scaled
scope and790's INCREMENTAL_INFORMATION_UNIDENTIFIED remain;799/802 are not
repaired and no delayed recovery is authorized. No882 study is conducted.
