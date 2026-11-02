# Natural forms menu — frozen before any card computation

Step907, 2026-11-02. Five natural genres, English KJV and Finnish Biblia1776,
from the public Scrollmapper Bible database. This is a deliberately narrow
anthology menu: translation, editorial verse divisions and shared religious
formulae limit transfer to other genres. It does not sample private writing or
claim that verse boundaries are original manuscript record boundaries.

|Genre|Whole-document list in order|Record splitter|
|---|---|---|
|annals|1 Kings, 2 Kings, 1 Chronicles, 2 Chronicles|successive numbered verses of regnal chronicles, including narrative and registers|
|epistles|Romans through Jude, canonical order, excluding Acts and Revelation|successive numbered verses within each complete letter|
|hymns|Lamentations, Psalms|successive numbered poetic verses within each whole collection|
|maxims|Ecclesiastes, Proverbs|successive numbered wisdom verses within each whole collection|
|statutes|Leviticus, Deuteronomy|successive numbered verses within each law collection, including framing narrative|

Within each row, even list indices (0-based) are calibration; odd are fresh
confirmation. Thus documents, never records, are split. Each language uses the
same document identities. Confirmation is fresh to this step, not a claim of
historically untouched books or an independent language replication.

Normalization is the byte-identical source901.normalize: NFC uppercase, English
A–Z plus space; Finnish A–Z Å Ä Ö plus space; everything else becomes space,
collapse spaces, strip. No ASCII folding. Chapter/verse numerical metadata are
not inserted into the text. There is no structural token run before the first
content word, so all nine normalized record headers are empty. No generated
header or imposed opening tree is used.

For every consecutive start in a document, records s..s+8 fill slots 0..8 in
order with lengths 98/102/117/101/136/123/118/119/113. Each slot begins at the
first word of its own record. Truncate at its length; if short append a space
and the immediately following records in order until the length is reached.
No wrapping across the end of a document; insufficient-tail starts are invalid.
This required padding can overlap consecutive slots. Retain and report it.
There is one arrangement only; arrangement price is 0 bits. No rearrangement,
repeat filtering, cipher test or card test enters construction or selection.

Pilot: uniformly sample 64 distinct available starts without replacement per
calibration genre/language using SHA256-based namespace907 seeds, 4 fresh keys
per set on I_ARC (graded) and K_N1 (report-only). Select at most two genres by
pooled I_ARC joint proportion, then pooled MAPW proportion, then lexical genre
name, descending on proportions. Selection never uses confirmation records.

Matched null per set: preserve its empty headers and every pair's exact natural
longest common prefix and first unequal character. Extend each fixed prefix to
the end of its word (or body end). Replace each remaining suffix by a same-length
window starting at a word boundary in the same whole document. Reject a window
if any of its 12-character runs occurs in any other body's fixed prefix or
accepted suffix, including joins; reject if the LCP matrix changes. Fixed common
prefixes themselves are allowed (they are required matching constraints).
No two replacement suffixes may share a run of 12; no *new* shared run of 12 may
involve a replacement suffix. A set with no mutable suffix or no feasible null
after 10,000 attempts is a construction failure, retained explicitly; never
silently replaced based on a card. Document hash and all source coordinates are
saved. Natural set and paired null use identical keys.

Frontier-free statistic (report-only): retain the frozen literal-map merged
shifted windows of length>=24, M and union-find R; also report J and largest.
FF_MR is M>=12 and 327<=R<=399. It removes unused-body and confinement clauses
(and does not grade J or largest); no replacement card threshold is selected.
MAPW first failures are M, largest, unused bodies, confinement, R, J in the
frozen predicate order. Also list all failed clauses, so a set can be identified
as failing *only* unused/confinement rather than being masked by first failure.
LATE5 first failure remains the frozen observer's order. Deep slots retain 894
budgets [0,11,18,62,1] I_ARC and [0,11,16,46,0] K_N1.

Power uses text-set clusters of four keys, never packet-independent intervals.
Estimate design effect by variance of cluster means / Bernoulli variance,
multiplied by four, truncated to [1,4]; if joint variance is unestimable use 4.
Take the maximum of joint, MAPW, LATE5 and paired-discordance design effects.
Using the pilot floor and this frozen design effect, find the smallest multiple
of four with exact binomial power>=.8 both for CARRIES at true joint 1.5*floor
(zero paired-null rate assumed) and for a two-sided95% upper bound below floor
at true joint .5*floor. The CARRIES test also demands point>=floor, lower95%>
half floor and paired p<.01. Planned n_eff=floor(n/design_effect); the integer
set requirement is ceil(n/4). Report conditional assumptions and document-set
capacity. No resampling the same start to manufacture extra independent sets.
Confirmation clusters use a two-sided95% Wilson interval on effective sample
size under that conservative pilot design effect, plus a cluster bootstrap
interval (20,000 resamples). The graded lower bound is the smaller lower bound;
its upper counterpart is the larger upper bound. Paired significance is an
exact sign-flip test on cluster sum differences (dynamic programming), one-sided.
A selected cell lacking enough distinct document starts is UNPOWERED; run all
available confirmation sets, explicitly descriptive, without power credit.

Labels and precedence are those in the task: FAILED_CONTROL > BUILD_BLOCKED >
NATURAL_CARRIES > NATURAL_MAP_ONLY > NATURAL_NONE > NATURAL_CARD_UNREACHABLE >
UNPOWERED. INCOMPLETE records an actual time-cap interruption. CARRIES is
language-specific; pooled shares never establish a second language. NONE needs
all powered genres' pilot MAPW<1% and their first failures on M/R/J. A genre is
CARD_UNREACHABLE only if every failed pilot MAPW set fails exclusively unused
bodies/confinement; otherwise zero frontier-only sets cannot earn that label.

A positive would retain Eye-exposed lengths/cards, our genre selection, and
translation/collection dependence. It would not be Eye plaintext recovery.
