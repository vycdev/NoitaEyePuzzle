# Selecting readings from legal practice pools · November 23, 2026 · Step 1648

## Practice design

Each plant used 1,027 letters across nine resetting 29-card bodies. The supplied
crop covered 840 positions. The starting key was legal, and one replaced update
row damaged the weak ending while preserving the supplied crop and the other
eight bodies. The complete step 1642 sweep retained one legal key for each
distinct reading. The fresh generator used physical checks and applied no
language-score cutoff to the source or starting key.

Each matched control shuffled the glyphs after the crop in the weak body. All
sixteen fresh controls preserved the opening glyphs, the supplied letters,
the crop ciphertext, and every body's suffix glyph counts. They used the same
starting key and constraints as their plants. Separate works supplied training,
development and test text. The public source paths, catalog entries and hashes
are in the receipts. [Plan](../results/poolselect_1648_20261123/PLAN.md) ·
[Sources](../results/poolselect_1648_20261123/SOURCES.json) ·
[Source checks](../results/poolselect_1648_20261123/SOURCE_AUDIT.md)

## Frozen decision

The five-gram model uses interpolated conditional letter probabilities. It
scores unsupplied positions whose context includes a position that varies among
the legal readings. The winner must exceed the best score in the other matched
same-language null pools by more than 1 bit per scored letter. It must also
lead the 95th percentile in its own pool by at least 3.5 bits and the runner-up
by at least 0.03 bits. The rule requires at least two informative null pools
and four varying letters. An exact score tie abstains. Both pools in a pair
use the same references, which exclude that pair. The rule, model hashes,
holdout works and seeds, pool budget and success criterion were frozen before
holdout generation. [Freeze](../results/poolselect_1648_20261123/FREEZE.json) ·
[Development tuning](../results/poolselect_1648_20261123/TUNING.json)

## Correctness

The rebuilt step 1642 English plant had 301,095 legal keys and 64,736 distinct
readings. Its native candidate stream, count file, and stock C1 top twenty and
selection matched the archived bytes and scores. An independent forward codec
re-encrypted each distinct reading on all nine bodies and checked its supplied
letters. Shuffling candidate order preserved all scores used in the decision,
the winner and any abstention. The smaller checks matched 198 conditional
probabilities to direct counts, exercised seven API conditions, and rejected
both a changed hidden letter and a malformed row. [Parity](../results/poolselect_1648_20261123/PARITY.json) ·
[Checks](../results/poolselect_1648_20261123/CHECKS.json)

## Development and held-out test

The selector recovered **all 16 exact practice readings** across development
and test. The test supplied four fresh works in each language and produced
eight exact readings, zero wrong picks and zero shuffle picks. It passed the
predeclared requirement of at least three qualifying readings per language,
each at 1,007 or more correct letters with all differences certified by
exact re-encryption. All eight test picks reached 1,027 of 1,027. Their keys
re-encrypted every body.

| Panel | Language | Selector plants, exact | Selector shuffle picks | C1 plants picked, exact | C1 shuffle picks |
| --- | --- | ---: | ---: | ---: | ---: |
| Development | English | 4/4 | 0/4 | 4/4 picked, 0 exact | 4/4 |
| Development | Finnish | 4/4 | 0/4 | 4/4 picked, 1 exact | 1/4 |
| Held out | English | 4/4 | 0/4 | 4/4 picked, 2 exact | 2/4 |
| Held out | Finnish | 4/4 | 0/4 | 4/4 picked, 0 exact | 2/4 |

All stock C1 plant picks met the character and legal-key thresholds. Its
nonexact test picks scored 1,015 and 1,017 in English and 1,022–1,025 in
Finnish. The four stock test false picks were EN0, EN1, FI0 and FI2
shuffles. The new selector's top-to-95th-percentile lift was 5.457–8.974
bits per scored letter on the test plants and 2.489–3.020 on the shuffles.
All eight shuffled pools also failed the rule's matched-null margin. Test
plant pools contained 17,227–156,197 distinct readings and shuffle pools
1,100–101,317. The exact reading was present once in every plant pool.

The test used three other same-language nulls as references for each
pair. Its counts describe this finite panel. The books were held out by
work, and all four Finnish test works share an author. The setting assumes
complete one-row pools and a strongly constrained starting key. Selector
success supplies zero owner recovery-gate credit. The [lane handoff](../results/poolselect_1648_20261123/HANDOFF.md)
names the frozen files and integration scope. [Development grades](../results/poolselect_1648_20261123/DEV_GRADES.json) ·
[Test seals](../results/poolselect_1648_20261123/TEST_SEAL.json) ·
[Test grades](../results/poolselect_1648_20261123/TEST_GRADES.json)

## Archived Finnish diagnostic

The seed's published accuracy was 1,007 of 1,027. The rebuild reproduced
step 1642's 24,322 plant readings and 272 shuffle readings, with matching
byte streams and C1 scores. The frozen rule picked the exact 1,027-letter
reading. Its key independently re-encrypted all nine bodies, and the text
digest matched the published exact digest after sealing. Both selectors
abstained on the shuffle. Stock C1 also abstained on the plant, where the
exact reading's pooled four-gram score of −2.473244 missed its −2.460 floor.
The diagnostic used the four held-out Finnish shuffle pools as references.
It carries zero gate credit. [Archive seal](../results/poolselect_1648_20261123/ARCHIVE_SEAL.json) ·
[Archive grade](../results/poolselect_1648_20261123/ARCHIVE_GRADE.json)

## Timing and retained files

Start was 00:23:13 UTC on November 23. The first awake-clock anchor followed
33.284 seconds later. Research finished after 1,446.868 measured awake seconds
against the 9,000-second cap. The 38 sequential child runs, including the
builds and standalone checks, used 860.772 CPU seconds through reaping.
The completed controller invocations used another 70.508 CPU seconds.
Every child launch had at least 125.9 GiB free.

Across all 35 complete pools the sweep checked 209,292,020 keys and retained
2,010,217 distinct readings counted within their pools. The independent codec
passed 18,091,953 body re-encryptions. The shuffled-order check passed in every
pool. Cleanup removed all 216 files under the owned scratch directory, totaling
690,234,583 bytes, including 35 candidate streams. The tracked scripts, two
compressed models and compact receipts support the handoff and reproduction.
Initial results discovery exceeded the named-path rule. It listed filenames
and searched source and freeze manifests without opening private fixtures or
archived answer files. [Stage clock](../results/poolselect_1648_20261123/STAGES.jsonl) ·
[Child timing](../results/poolselect_1648_20261123/CHILDREN.jsonl) ·
[Closeout](../results/poolselect_1648_20261123/CLOSEOUT.json) ·
[Reproduction](../results/poolselect_1648_20261123/REPRODUCE.md)

NEXT: Validate the frozen selector on complete pools from independently recovered starting keys with fresh matched nulls.
