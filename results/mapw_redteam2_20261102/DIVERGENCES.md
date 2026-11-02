# Stage-2 reconciliation; rebuild remains frozen

Inspected law871.py/census871.py and law875.py/census875.py/counter875.py, the source native scanner, common constants, stage1 seed/rejection driver, and detector875.cpp/independent875.cpp. The latter two scan ciphertext isomorphs, not the literal plaintext MAPW census, and are not called here. 875 adds revision-law branches, but its selected base laws and whole-phrase null retain 871's algorithms. No rebuild change followed these reads.

Every observed base-law divergence below is **prose-ambiguous**, rather than an established case of **code-departs-from-its-own-prose**. The original prose supplies the opening tree and public *post-opening terminals*; it does not require public prefix runs. Underspecified schedules are not proof of an original-code error. The table distinguishes the rebuild's chosen reading from the implemented original. No original-code/prose departure changing MAPW was found on these saved rows.

|Item|Frozen rebuild|871/875 implementation|Classification|
|---|---|---|---|
|Opening characters|Contiguous public tree-edge runs, conditional leaf-suffix redraws|Uniform distinct alphabet colors independently at each clock|Prose-ambiguous; opening character law unspecified|
|Prefix boundary|Prefix stops immediately before deepest fork character|Preserves through the divergent character, OPEN+1|Prose-ambiguous; exact forks agree|
|Seed representation|SHA256 of pipe-joined 892 tags|SHA256 of canonical JSON list beginning875|Prose-ambiguous; RNG unspecified|
|Rejected proposal schedule|Continue one PRNG stream|Increment trial and re-seed each source attempt|Prose-ambiguous|
|Alphabet normalization|Maps Å to A; original normalized public words are otherwise retained|Retains Å in the Finnish alphabet and corpus (47 occurrences across three study books)|Prose-ambiguous; normalization convention unspecified|
|Word terminal whitespace|Internal spaces, no terminal trailing space|Each word retains trailing space in public normalized book|Prose-ambiguous|
|Private lead-ins|Exactly one word|Uniformly one, two or three words|Prose-ambiguous|
|Lead-in/reference fit|Commit both only when both fit|Attempt private lead-in first, then omit shared ref if it does not fit|Prose-ambiguous|
|Final private fill|One long contiguous run clipped to capacity|Concatenate independently drawn12-word runs (24-word runs for prose), then clip final private terminal|Prose-ambiguous; every individual original terminal is contiguous|
|Book-start draw|randrange(len(words)-n), excluding last legal start|randrange(len(words)-n+1)|Prose-ambiguous boundary convention; not a wrong count control|
|Definition and body schedule|Make both frontier pools first; visit bodies in tree order|Construct each frontier and visit its bodies in random order|Prose-ambiguous|
|C1 labels/references|Shuffled labels, expanding alias parents; definitions only|Sampled labels; selected variant0 bodies refer to leaves; explicit serialized body roots|Prose-ambiguous; variant0 alias has identical literal expansion|
|G3L reuse draws|Shuffle initial pool and take up to two|Choose uniformly among eligible object identities at each slot|Prose-ambiguous; usually equivalent distributions, different RNG schedule|
|G3L rare collisions/fallback|Deduplicate initial patterns; fresh raw phrase if pool has fewer than2|Fresh fallback is also interned by pattern|Prose-ambiguous edge-case handling; possible semantic risk recorded below|
|Null frozen prefix|Preserve deepest prefix only; reject repacks that extend any exact fork|Retain divergent fork character as well, so no framing redraw is needed|Prose-ambiguous; both preserve exact forks|
|Null packer|Random body order; first subset-sum path, random permutation|Descending capacity order; bitset history and backward subset reconstruction|Prose-ambiguous; neither is uniform over all packings|
|Null atom identity|Text multiset; no object id in output|Object-id plus text multiset and occurrence manifest|Prose-ambiguous bookkeeping; complete copies retained|
|Window domain|All displacements, each start at/after pair fork; can clip at fork|Nonzero displacements only, no fork clipping|Prose-ambiguous in supplied literal-window description; original scanner explicitly documents nonzero offset|
|Empty census confinement|True vacuously|None|Prose-ambiguous; M/R/J already fail MAPW|
|Geometry machinery|24-gram lookup, union/find components|Diagonal maximal runs, native scanner; independent BFS shape|Equivalent on source saved rows; null domain difference below|

Additional risk, not an observed MAPW-changing original departure: if two initial G3L patterns intern to the same object and a fresh fallback interns to an already used object, the algorithm can defeat the stated at-most-one-object-per-body intention. Check saved placement manifests rather than assume this occurred; the saved-seed receipt records the result. Original prefixes are random supplied framing, so calling them non-public private filler would conflate the explicit post-opening qualifier.

## Saved-seed evidence

128 accepted original seeds per C1, G3L, their two matched nulls and study prose: 640 rows. All original source texts replay byte-for-byte; null windows and MAPW replay against the saved rows. The rebuild receives the same numeric seed but has a different frozen call schedule: no byte-identity requirement is applicable between these builds. Per-row rebuild-counter MAPW agrees on **640/640** original saved texts. Geometry differs on **11/128 C1 nulls and25/128 G3L nulls**, because the rebuild includes same-clock literal copies while the original excludes displacement0; no MAPW flips. Source geometry agrees on384/384. Detailed mismatching windows are in SAVED_SEED_COMPARE.json and the authenticated bulk row log.

Classification is about what the original prose asserts, not whether the rebuild's choice proves desirable. Reconciliation does not repair or tune the frozen source. A fresh same-size original-code reference is additionally run in stage4 for interpretation, even though the conditional requirement for a demonstrated code/prose departure was not triggered.

The saved G3L manifests have zero repeated-object-per-body violations in128 blocks. Saved nulls have no saved full-text artifact here:256 saved null window lists replay, and256 separate deterministic null-text repeats agree. Direct byte comparisons against saved source text cover384 parents. The copied original algorithms change imports, output paths and runtime clock only; fresh reference seeds use892, saved replays retain875.
