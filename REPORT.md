# Noita Eye Messages: research report, 2026-10-01

**The mystery remains unsolved.** The strongest supported explanation is a
structured, fixed numerical payload rendered as eyes. The 83-symbol reading
alphabet, shared prefixes, forbidden immediate repeats and recurring equality
patterns support a designed encoding; they do not uniquely identify a cipher
or prove its units are letters. A mod-101 construction/checksum lead survives
a substantial explicit search correction and deserves further work.

**Active objective:** the user subsequently required a complete decoder for
all nine messages. The earlier unsolved-case research milestone is historical;
the goal is active. New evidence from the resumed investigation is recorded
below and in [the solve log](notes/SOLVE_GOAL.md).

## How the displayed messages are generated

The [original decompiled function](https://paste.wuffs.org/210324.183539.aez2chwf)
selects hardcoded integer arrays by message ID. It combines 32-bit halves,
discards a low base-7 padding digit, extracts digits minus one, reverses the
stream, and passes symbols 0..5 to another renderer. Symbols 0..4 represent
orientations; 5 marks a row break. This selected string does not depend on
seed or coordinates in the published function. The whole executable,
separate spawning code and other game versions were not audited.

Our independent port matches the orientation JSON, numeric CSV and original
introduction's digit rows. The C listing's 150 low words and 146 explicit
nonzero word pairs match the decoder constants as multisets. Source lineage
may overlap; no authenticated game binary was inspected. All **150 constants**
also match greedy maximal unsigned64 base-7 packing, including every boundary.
Thus variable storage chunk lengths require no additional hidden information.
This explains storage generation, not the authors' pre-storage cipher.

The nine lengths are **99,103,118,102,137,124,119,120,114**: 1,036 trigrams,
3,108 eyes. Lossless rows, coordinates and triangular grouping are retained.
See [data provenance](data/README.md) and [source inventory](notes/SOURCES.md).

## Reproduced structure

| Finding | Evidence and limit |
|---|---|
| Exact alphabet 0..82 | Unique among 36 up/down digit orders. A 4,320-setting label/order scan finds only the original reading and the complemented interval 42..124. |
| Physical numeral structure | 300 row-wise orientation shuffles, each searching all 36 orders, leave at least 188 values above 82; observed zero. The finite-null result is not a posterior probability of meaningful text. |
| Direction unresolved | 144 stream recuts recover the orthodox trigram sequence and its reversal. Columnar widths 2..40 produce at least five adjacent repeats, versus zero orthodox. This is a finite traversal survey. |
| Shared sections | E1/W1/E2 share [1,25); E4/W4/E5 share [1,21); E1/W1 also share [37,50). The nine initial symbols differ. All indices are zero-based. |
| Flat frequencies | Per-message normalized IoC 0.872..1.043; pooled 1.066. Entropy 6.273 bits versus log2(83)=6.375. Shared headers bias pooled statistics. |
| No adjacent repeats | Zero over 1,027 transitions; still zero over 568 after dropping the first 51 symbols of each message. Frequency-matched tail null mean 6.5502; prespecified lower-tail p=0.00140. This does not identify a feedback law. |
| Recurring equality patterns | Window mining over lengths 12..24 gives maximum score 15. None of 500 no-repeat nulls preserving actual first-51 prefixes matches it; add-one p=0.001996. This supports structure, not equal plaintext. |

The often-quoted `(83/125)^1036` assumes independent uniform eyes and a
prespecified range. It is not a calibrated probability that the puzzle has
meaning; our row-matched null supplies a separate check.

**Lag 4 does not identify the mechanism.** Its coincidence count is 26 full,
15 in tails. Across 20 lags, tail frequency-matched two-sided Bonferroni
p=0.04799; a uniform no-repeat Markov null gives 0.12797. No period 1..30
passes the family-maximum IoC test; period 14 has pointwise tail p=0.36763.

## Construction clues

The [pinned mvelzel workbench](https://github.com/mvelzel/eye-vibe/blob/0ba8ca9ed4660d74f68abafa3e4743935222e885/README.md)
supplied leads independently tested with new code here.

**Modulus 101:** E1/E3/E5 sums are 4040/5656/4545, all divisible by 101.
Remove each initial symbol and merge identical prefixes into a trie:
**918 distinct edges sum to 37,774 = 374 x 101**. The trie histogram adds a
tenth independent equation to the nine message histograms over F101;
diagonal equations plus trie have rank four.

A common random symbol relabeling preserves equality structure, headers and
forbidden successors. The declared search covers primes 3..257, any subset
of at least three zero-residue messages, and 14 tries at offsets 0..6 in both
directions. Score: `(zero-message count + any trie closure)*log(prime)`.
Only **3/20,000** controls match/exceed the observed score, both when all
labels move and when nine initial labels stay fixed: add-one p approximately
**0.00020**. This corrects that family, **not all historical searches**.
No zero-hit estimate is an exact probability. The unused residues 83..100
have no established role or assignment. This is a construction lead, not a
decoding rule.

**Snow White hash:** reflected CRC32 of lowercase `lumikki` is 0x5bfc21b9
and does not match. CRC-32/BZIP2 is **0x7486f6ac**; its big-endian bytes
`74 86 f6 ac` match little-endian storage of **0xacf68674**, E1's first high
word. Our code passes the [CRC catalogue](https://reveng.sourceforge.io/crc-catalogue/17plus.htm#crc.cat.crc-32-bzip2)
check vector. Case, variant and byte order matter. The original reverse-word
search is unreported, so neither naive 2^-32 significance nor a Finnish key
is justified. A runtime game string hash was not verified.

## Eliminated hypotheses and useful negative results

| Precisely scoped family | Exhaustive result |
|---|---|
| Straight mod83 progressive `c=a*p+s*i+k` | All 83 slopes require at least 82 plaintext symbols. Invertible a and constant k cannot shrink support. |
| Straight first-order numeric feedback | 1,328 direction/lag/coefficient settings require at least 82 full-corpus symbols, 81 in tails. |
| Straight second-order numeric feedback | All 6,889 coefficient pairs require at least 82 symbols. |
| Affine adjacent-plaintext memory | 6,889 settings per message, with independently optimized initial states, require at least 57 symbols. Letter-sized versions fail. |
| Arbitrary shared additive position key with affine feedback | 27,306 settings need a consecutive plaintext interval of at least 66 without feedback, 65 with lags 1..4. Mixed wheels and arbitrary sparse alphabets are outside this test. |
| Direct binary orientation partitions -> ASCII | No wholly printable nine-message result in 7,200 settings. Keyed, compressed and padded binary remain outside scope. |
| Extra channel in storage chunk lengths | Greedy packing exactly reproduces all 150 constants. Payload choice may still be deliberate. |

These are bounded exclusions, **not blanket rejections** of Vigenere,
autokey, homophony, syllables, compressed data or every classical cipher.
Synthetic controls recover the tested numerical mechanisms correctly.

An unknown cyclic wheel also fails a **conditional** test: assume the
documented `ab-c----b-ac` windows E4:51, W4:53, E5:52 encode identical
plaintext with constant relative wheel offsets. Their equations force
**x26=x58**, impossible for a bijective wheel. A four-equation certificate is
preserved and independently tested. Dropping relative position **2 or 6**
removes the forced equality. The earlier six-occurrence `a-b-cb-ac` family
has rank20 and no forced collision; passing is only a necessary condition.
The contradiction rejects the conjunction of cipher and correspondence
assumptions, not every cyclic cipher.

## Strongest remaining hypotheses

| Hypothesis | For | Against / missing |
|---|---|---|
| Metadata/checksum construction plus body encoding | Selective mod101 diagonal/trie closures, initial-symbol role, independent trie equation | Retrospective selection; no generating rule, hidden-label assignment or plaintext |
| Non-cyclic permutation actions, plausibly a deck | Can generate flat 83-symbol output, no doubles and isomorphs; avoids cyclic-offset restriction | No action/key recovered; actual resynchronization and lag-4 profile unexplained |
| Mixed cyclic wheel with imperfect motif matches | First-family algebra passes; two local relaxations remove the last-core collision | Exact motif correspondence fails; wheel and plaintext underdetermined |
| Larger units, homophony or non-text data | Small letter-alphabet exclusions do not apply; 83 labels could encode other units | No coherent codebook, language, format or full decode |

Our synthetic permutation-action witness visits all 83 labels, has IoC
1.008, round-trips and preserves isomorphs across initial decks. It is **not
fitted to the eye data**. The observations do not establish an exact state
count, common initial state or that position0 is outside the cipher.

Related [glyph lore](https://noita.wiki.gg/wiki/Glyphs) contains Finnish and
English writing systems, and [Emerald Tablets](https://noita.wiki.gg/wiki/Emerald_Tablet)
motivate cribs. Neither identifies the eye alphabet. `ASABOVESOBELOW` has
14 letters, but period14 is unsupported here. Reported seed dependence,
mod restrictions and placement concern spawning, not a demonstrated key.
The wiki's single coordinate example has paired X differences 71,680 and
equal Y; it cannot establish multi-seed relationships. No primary developer
confirmation or complete all-game interaction audit was verified here.

## Reproduction and next steps

Run `python scripts/run_all.py`, then
`python scripts/verify_reproduction.py --git-snapshot`, offline from the
repository root. Python3.12.10 is the reference. All 24 tests pass. JSON
records seeds, nulls, bounds, certificates and 15 rebuilt artifact hashes;
three optional local-build audits are hashed as archived evidence. All26 raw
sources have provenance. See [the detailed log](notes/INVESTIGATION_LOG.md).

A fresh clone from GitHub at research commit `244d8ce` ran the full pipeline,
passed all 18 tests, matched every archived-source and generated-artifact hash
against the committed Git blobs, and left the checkout clean. The
[historical completion audit](notes/COMPLETION_AUDIT.md) maps the original
fallback objective to deliverables, not the active full-solve requirement.

Prioritize a frozen mod101 construction rule before new data acquisition;
verify payload/initial markers against authenticated game builds; use the
x26/x58 certificate to validate or relax precise motif correspondences;
and test compact permutation actions against **all** headers,
resynchronizations and equality patterns with matched controls. Obtain a
justified crib or action assignment before an unconstrained language-driven
key search. A solve must reproducibly explain and decode all nine messages.

## Continued full-solve investigation

An independent implementation now reproduces the candidate factoradic header
reading, the graph-selected East5-first order and cyclic-BWT output `!Fi`.
The finite header predicate has2 survivors among12,096 graph-conditioned
assignments. One-cycle BWT has2,520/22,680 observed-multiset orderings;
1,031 also recover three in-range triplets, and one gives the retrospectively
chosen text. Centre fixing is automatic below rank120. These exact counts
calibrate the declared conditional calculations, not the history of chosen
representations or country/language semantics. The bodies are not decoded.

The final-row clean gap11 loops have anchors75/81/48 at trimmed starts16/18/17.
Their differences recover headers27/77/33. A clean loop requires11 distinct
values followed by its first value; exactly two total body occurrences is
incorrect for E4. W4 also has a nonsimple gap11 pair. The reported phase1
bridge lengths20/21/20 and equal first17 signatures, and the phase2 shared30
signature, are reproduced. Selecting these records remains retrospective.

Direct installed-file evidence strengthens the raw corpus audit. All150
constant lows and146 nonzero high pairs match the compiled initializer.
An isolated CPU emulator constructs every word in allnine branches under
three coordinate controls (27 runs), stopping before base7 unpacking/rendering.
Only vector append is substituted; unexpected external targets abort.
This does not execute Noita. The executable includes `.detour` sections and
has not been authenticated against stock depot bytes. The native audit is
optional and cannot be regenerated without a local game installation.

New exact feedback tests permit an **arbitrary lookup table** F rather than
a polynomial: `c_i=a*p_i+F(c_(i-d))`, d1..4, mod83/101. All raw models fail
the registered equal-plaintext correspondences. Allowing arbitrary injective
ciphertext coordinates also forces collisions in the combined contexts.
Omitting the first d positions of every window to allow entry resets leaves
one forced pair for each lag:6=25,21=25,41=57,19=49. These are conditional
exclusions; the correspondence assumption remains material.

A separate bound uses all transitions and requires no motif correspondence:
raw consecutive-letter codes need at least71..72 symbols for a shared F,
54..56 for message-specific F (mod83). Mod101 minima are80..83 and66..68.
Both fields pass nonlinear raw/mixed planted controls; certificate tests
reconstruct each equation from the actual corpus. Unknown mixed-coordinate
small alphabets, multiple-predecessor/deck state and non-text units are not
rejected by this bound. They remain decoder targets, not identified answers.

The full offline pipeline now runs24 tests and rebuilds15 artifacts from26
source snapshots. Three optional local-build audit artifacts are hashed as
archived evidence rather than claimed as offline-regenerated outputs. No
full decoder or verified body plaintext has been recovered.
