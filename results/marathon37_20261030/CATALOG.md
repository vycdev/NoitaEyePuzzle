# Marathon37 pre-cipher source catalogue

12 proposals; 7 scoped new. All post hoc.

## REVISION_MASTER

Nine revisions of a shared64-word master. Prepend1+i%3 private words. Delete master word j when(j+i)%7=0; otherwise insert one private word when(j+2i)%9=0 and emit master word j. Take the exact pinned TB3 source only; protect each body through its maximum shared prefix plus the first distinct fork character. Rewrite only after OPEN+1. All words sampled uniformly by occurrence from the same normalized public book (EN27/FI30); each includes trailing spaces. Cards are contiguous public-book excerpts starting on a word boundary, truncated only at their declared length. Repeat the stated construction until suffix capacity, truncate at exact body length. No ciphertext, target letters, mask or machine result is consulted. Structural acceptance is deterministic in one outer attempt; inherited baseline retries are separately recorded. Seed SHA256[743000000,source,law,trial], fixed32-bit PRNG in source743.

Indels shift common passages; different entry words defer clock agreement.

Prediction: {"same_1_4": "no higher than baseline", "same_5_8": "not necessarily higher than1_4", "cross_1_64": "higher than baseline"}.

Word-scale repeated edits across the complete message family, rather than one local two-character reorder. Nearest: IM21-MOVE8, Step337 MOVE8_K0, IM23-QJ12.

Report rank=sum(size-1) over shared donor-coordinate components strictly after each OPEN+1; multiply by log2(A) under an illustrative iid uniform character prior. Conditional equality constraints only, not key bits or Eye bits. Accidental equal letters with different donor coordinates add no bits.

## CARD_PERMUTE

Draw four shared contiguous cards of28..36 characters. Per body prepend one private word, uniformly shuffle all four cards and concatenate. Take the exact pinned TB3 source only; protect each body through its maximum shared prefix plus the first distinct fork character. Rewrite only after OPEN+1. All words sampled uniformly by occurrence from the same normalized public book (EN27/FI30); each includes trailing spaces. Cards are contiguous public-book excerpts starting on a word boundary, truncated only at their declared length. Repeat the stated construction until suffix capacity, truncate at exact body length. No ciphertext, target letters, mask or machine result is consulted. Structural acceptance is deterministic in one outer attempt; inherited baseline retries are separately recorded. Seed SHA256[743000000,source,law,trial], fixed32-bit PRNG in source743.

Unequal card lengths and order shift shared material; long card interiors may raise map components.

Prediction: {"same_1_4": "no higher than baseline", "same_5_8": "not necessarily higher than1_4", "cross_1_64": "higher than baseline"}.

Whole variable-length passage permutations across nine bodies; old BLOCK8 exchanges two fixed four-character blocks. Nearest: IM21-BLOCK8, Step337 BLOCK8_K0.

Report rank=sum(size-1) over shared donor-coordinate components strictly after each OPEN+1; multiply by log2(A) under an illustrative iid uniform character prior. Conditional equality constraints only, not key bits or Eye bits. Accidental equal letters with different donor coordinates add no bits.

## RECORD_SLOTS

Repeat three shared labels/cards cyclically; before label j emit1+(i+j)%2 independently drawn slot words. Take the exact pinned TB3 source only; protect each body through its maximum shared prefix plus the first distinct fork character. Rewrite only after OPEN+1. All words sampled uniformly by occurrence from the same normalized public book (EN27/FI30); each includes trailing spaces. Cards are contiguous public-book excerpts starting on a word boundary, truncated only at their declared length. Repeat the stated construction until suffix capacity, truncate at exact body length. No ciphertext, target letters, mask or machine result is consulted. Structural acceptance is deterministic in one outer attempt; inherited baseline retries are separately recorded. Seed SHA256[743000000,source,law,trial], fixed32-bit PRNG in source743.

Variable slots move long common labels to unequal clocks.

Prediction: {"same_1_4": "no higher than baseline", "same_5_8": "not necessarily higher than1_4", "cross_1_64": "higher than baseline"}.

Repeated form labels with occurrence-specific slots, without equality-graph projection. Nearest: IM27-TRIE, 622, IM21-SHARED.

Report rank=sum(size-1) over shared donor-coordinate components strictly after each OPEN+1; multiply by log2(A) under an illustrative iid uniform character prior. Conditional equality constraints only, not key bits or Eye bits. Accidental equal letters with different donor coordinates add no bits.

## VERSE_RUBATO

Repeat a shared29-character refrain six times. Each occurrence has1+(i+j)%3 new line words before it. Take the exact pinned TB3 source only; protect each body through its maximum shared prefix plus the first distinct fork character. Rewrite only after OPEN+1. All words sampled uniformly by occurrence from the same normalized public book (EN27/FI30); each includes trailing spaces. Cards are contiguous public-book excerpts starting on a word boundary, truncated only at their declared length. Repeat the stated construction until suffix capacity, truncate at exact body length. No ciphertext, target letters, mask or machine result is consulted. Structural acceptance is deterministic in one outer attempt; inherited baseline retries are separately recorded. Seed SHA256[743000000,source,law,trial], fixed32-bit PRNG in source743.

Unequal line lengths move a shared refrain; small entry lines might buy delayed common clocks.

Prediction: {"same_1_4": "no higher than baseline", "same_5_8": "not necessarily higher than1_4", "cross_1_64": "higher than baseline"}.

Extension of fixed refrain laws: variable complete-word line lengths, no new source principle claimed. Nearest: IM17-REF, TC fixed verse-refrain.

Report rank=sum(size-1) over shared donor-coordinate components strictly after each OPEN+1; multiply by log2(A) under an illustrative iid uniform character prior. Conditional equality constraints only, not key bits or Eye bits. Accidental equal letters with different donor coordinates add no bits.

## GLOSS_INTERLEAVE

A shared ordered sequence of four28..36-character quotations, cycled twice. Prepend1+i%2 private words and insert1+(i+j)%3 new gloss words after quotation j. Take the exact pinned TB3 source only; protect each body through its maximum shared prefix plus the first distinct fork character. Rewrite only after OPEN+1. All words sampled uniformly by occurrence from the same normalized public book (EN27/FI30); each includes trailing spaces. Cards are contiguous public-book excerpts starting on a word boundary, truncated only at their declared length. Repeat the stated construction until suffix capacity, truncate at exact body length. No ciphertext, target letters, mask or machine result is consulted. Structural acceptance is deterministic in one outer attempt; inherited baseline retries are separately recorded. Seed SHA256[743000000,source,law,trial], fixed32-bit PRNG in source743.

Insertion-only annotation history keeps quotation order while shifting their positions.

Prediction: {"same_1_4": "no higher than baseline", "same_5_8": "not necessarily higher than1_4", "cross_1_64": "higher than baseline"}.

Repeated ordered quotation/gloss layers, distinct from one alternate phrase and a common tail. Nearest: IM21-ECHO, Step337 MOVE8_K0.

Report rank=sum(size-1) over shared donor-coordinate components strictly after each OPEN+1; multiply by log2(A) under an illustrative iid uniform character prior. Conditional equality constraints only, not key bits or Eye bits. Accidental equal letters with different donor coordinates add no bits.

## RING_CITATION

A64-word master on a circle. Body i begins at word(3i)%32 and reads cyclically. Take the exact pinned TB3 source only; protect each body through its maximum shared prefix plus the first distinct fork character. Rewrite only after OPEN+1. All words sampled uniformly by occurrence from the same normalized public book (EN27/FI30); each includes trailing spaces. Cards are contiguous public-book excerpts starting on a word boundary, truncated only at their declared length. Repeat the stated construction until suffix capacity, truncate at exact body length. No ciphertext, target letters, mask or machine result is consulted. Structural acceptance is deterministic in one outer attempt; inherited baseline retries are separately recorded. Seed SHA256[743000000,source,law,trial], fixed32-bit PRNG in source743.

Different word-boundary citation entry points create cross-clock common runs. No same-clock rise is guaranteed.

Prediction: {"same_1_4": "no higher than baseline", "same_5_8": "not necessarily higher than1_4", "cross_1_64": "higher than baseline"}.

Whole-document circular excerpts at different word boundaries, not rotations of fixed four-character blocks. Nearest: IM21-ROT4, copy-graph.

Report rank=sum(size-1) over shared donor-coordinate components strictly after each OPEN+1; multiply by log2(A) under an illustrative iid uniform character prior. Conditional equality constraints only, not key bits or Eye bits. Accidental equal letters with different donor coordinates add no bits.

## CHAIN_HANDOFF

Body0 is private. Each later body i starts with1+i%3 private words, quotes34 characters from finalized body floor((i-1)/2), starting at that parent free boundary plus uniform0..7, then appends private words. Take the exact pinned TB3 source only; protect each body through its maximum shared prefix plus the first distinct fork character. Rewrite only after OPEN+1. All words sampled uniformly by occurrence from the same normalized public book (EN27/FI30); each includes trailing spaces. Cards are contiguous public-book excerpts starting on a word boundary, truncated only at their declared length. Repeat the stated construction until suffix capacity, truncate at exact body length. No ciphertext, target letters, mask or machine result is consulted. Structural acceptance is deterministic in one outer attempt; inherited baseline retries are separately recorded. Seed SHA256[743000000,source,law,trial], fixed32-bit PRNG in source743.

Acyclic message forwarding creates shared unequal-clock quotes with partial transitive ancestry.

Prediction: {"same_1_4": "no higher than baseline", "same_5_8": "not necessarily higher than1_4", "cross_1_64": "higher than baseline"}.

Extension of241 acyclic earlier-body copy operator, not new in principle. Nearest: copy-graph, 622.

Report rank=sum(size-1) over shared donor-coordinate components strictly after each OPEN+1; multiply by log2(A) under an illustrative iid uniform character prior. Conditional equality constraints only, not key bits or Eye bits. Accidental equal letters with different donor coordinates add no bits.

## RUNIN_REJOIN

Private complete-word proposals truncated to fill up to absolute clock31, then one common64-word master suffix in every body. Take the exact pinned TB3 source only; protect each body through its maximum shared prefix plus the first distinct fork character. Rewrite only after OPEN+1. All words sampled uniformly by occurrence from the same normalized public book (EN27/FI30); each includes trailing spaces. Cards are contiguous public-book excerpts starting on a word boundary, truncated only at their declared length. Repeat the stated construction until suffix capacity, truncate at exact body length. No ciphertext, target letters, mask or machine result is consulted. Structural acceptance is deterministic in one outer attempt; inherited baseline retries are separately recorded. Seed SHA256[743000000,source,law,trial], fixed32-bit PRNG in source743.

A common suffix starts after private run-ins and may lift later same-clock sharing; little off-clock gain predicted.

Prediction: {"same_1_4": "no higher than baseline", "same_5_8": "higher than1_4", "cross_1_64": "lower than baseline"}.

Fixed-clock common-tail extension ofTF; retained as an explicit source mechanism comparator. Nearest: 121-TF, IM21-SHARED.

Report rank=sum(size-1) over shared donor-coordinate components strictly after each OPEN+1; multiply by log2(A) under an illustrative iid uniform character prior. Conditional equality constraints only, not key bits or Eye bits. Accidental equal letters with different donor coordinates add no bits.

## CHECKLIST_RATCHET

At item j, emit a private value word then shared master words0..(3+(i+j)%5)-1. Repeat12 items before truncation. Take the exact pinned TB3 source only; protect each body through its maximum shared prefix plus the first distinct fork character. Rewrite only after OPEN+1. All words sampled uniformly by occurrence from the same normalized public book (EN27/FI30); each includes trailing spaces. Cards are contiguous public-book excerpts starting on a word boundary, truncated only at their declared length. Repeat the stated construction until suffix capacity, truncate at exact body length. No ciphertext, target letters, mask or machine result is consulted. Structural acceptance is deterministic in one outer attempt; inherited baseline retries are separately recorded. Seed SHA256[743000000,source,law,trial], fixed32-bit PRNG in source743.

Nested cumulative rubrics share differently sized fragments, with private values shifting item starts.

Prediction: {"same_1_4": "no higher than baseline", "same_5_8": "not necessarily higher than1_4", "cross_1_64": "higher than baseline"}.

Nested repeated rubric prefixes create a source graph different from a single fixed refrain or imposed kin graph. Nearest: IM27-TRIE, IM17-REF.

Report rank=sum(size-1) over shared donor-coordinate components strictly after each OPEN+1; multiply by log2(A) under an illustrative iid uniform character prior. Conditional equality constraints only, not key bits or Eye bits. Accidental equal letters with different donor coordinates add no bits.

## DIALOGUE_CROSSCUT

Use two shared28..36-character voice passages. Body class i%3 follows AAB, BAB or BBA cyclically. Before each speech insert1+i%2 private response words. Take the exact pinned TB3 source only; protect each body through its maximum shared prefix plus the first distinct fork character. Rewrite only after OPEN+1. All words sampled uniformly by occurrence from the same normalized public book (EN27/FI30); each includes trailing spaces. Cards are contiguous public-book excerpts starting on a word boundary, truncated only at their declared length. Repeat the stated construction until suffix capacity, truncate at exact body length. No ciphertext, target letters, mask or machine result is consulted. Structural acceptance is deterministic in one outer attempt; inherited baseline retries are separately recorded. Seed SHA256[743000000,source,law,trial], fixed32-bit PRNG in source743.

Unequal speaker recurrence and responses create off-clock speech reuse.

Prediction: {"same_1_4": "no higher than baseline", "same_5_8": "not necessarily higher than1_4", "cross_1_64": "higher than baseline"}.

Specific repeated two-voice intercut graph; prior antiphonal dependency alone supplies no concrete AAB/BAB/BBA law. Nearest: IM17-ANT, IM21-BLOCK8.

Report rank=sum(size-1) over shared donor-coordinate components strictly after each OPEN+1; multiply by log2(A) under an illustrative iid uniform character prior. Conditional equality constraints only, not key bits or Eye bits. Accidental equal letters with different donor coordinates add no bits.

## MARGINAL_CATCHUP

Repeat three shared cards cyclically, each preceded by16 characters of fresh word proposals; last word truncated to annotation width. Take the exact pinned TB3 source only; protect each body through its maximum shared prefix plus the first distinct fork character. Rewrite only after OPEN+1. All words sampled uniformly by occurrence from the same normalized public book (EN27/FI30); each includes trailing spaces. Cards are contiguous public-book excerpts starting on a word boundary, truncated only at their declared length. Repeat the stated construction until suffix capacity, truncate at exact body length. No ciphertext, target letters, mask or machine result is consulted. Structural acceptance is deterministic in one outer attempt; inherited baseline retries are separately recorded. Seed SHA256[743000000,source,law,trial], fixed32-bit PRNG in source743.

Fixed-width annotations realign same-class bodies at record boundaries; early suppression is uncertain.

Prediction: {"same_1_4": "no higher than baseline", "same_5_8": "higher than1_4", "cross_1_64": "higher than baseline"}.

Extension of fixed-width common-tail and donor continuation ideas; no new principle claimed. Nearest: 121-TF, 680-law-legality.

Report rank=sum(size-1) over shared donor-coordinate components strictly after each OPEN+1; multiply by log2(A) under an illustrative iid uniform character prior. Conditional equality constraints only, not key bits or Eye bits. Accidental equal letters with different donor coordinates add no bits.

## PALINDROME_QUOTE

Prepend1+i%3 private words, quote eight shared words forward, one private turning word, then the shared words in reverse word order; repeat five times. Take the exact pinned TB3 source only; protect each body through its maximum shared prefix plus the first distinct fork character. Rewrite only after OPEN+1. All words sampled uniformly by occurrence from the same normalized public book (EN27/FI30); each includes trailing spaces. Cards are contiguous public-book excerpts starting on a word boundary, truncated only at their declared length. Repeat the stated construction until suffix capacity, truncate at exact body length. No ciphertext, target letters, mask or machine result is consulted. Structural acceptance is deterministic in one outer attempt; inherited baseline retries are separately recorded. Seed SHA256[743000000,source,law,trial], fixed32-bit PRNG in source743.

Quote and word-reverse quote create two reusable passage orders at variable clocks.

Prediction: {"same_1_4": "no higher than baseline", "same_5_8": "not necessarily higher than1_4", "cross_1_64": "higher than baseline"}.

Extension of reversal and refrain ideas; whole-word mirror is not counted new. Nearest: IM21-REV4, IM17-REF.

Report rank=sum(size-1) over shared donor-coordinate components strictly after each OPEN+1; multiply by log2(A) under an illustrative iid uniform character prior. Conditional equality constraints only, not key bits or Eye bits. Accidental equal letters with different donor coordinates add no bits.
