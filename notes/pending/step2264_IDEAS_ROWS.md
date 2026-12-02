# Step 2264 — Tier 1 rows for lane 1 to fold

Task: functional signs that are read and not read — determinatives, classifiers and polyvalent signs (step 2264,
lane 3). Full note: [`notes/gather/GATHER_2264.md`](../gather/GATHER_2264.md), receipts in
`results/gather_2264_20261202/`. Read-only gathering: 76 source documents read (three further source ids are a
redirect, a reference row and a placeholder), including Goldwasser & Grinevald 2012, Mora-Marín 2008, Valencia
Rivera 2021, Kettunen & Helmke 2025, the ORACC sign page for AN, the 1911 Britannica entry, and about 65 Wikipedia
articles on Egyptian, cuneiform, Chinese, Maya, Japanese, Hurrian/Urartian and undeciphered scripts; 173
information items and 23 unrun ideas, with 10 found-not-read rows and 6 dated refusals. Nothing was run, fitted,
scored or measured; no Eye input file was opened and no glyph, trigram, window or panel was counted.

Two-sentence summary for the ledger: I read how documented scripts use signs that are written but never pronounced
and how one sign can carry several words or sounds — Egyptian determinatives that mark a word's category, cuneiform
determinatives and Sumerograms read as another language's word, Chinese radicals used only for dictionary lookup,
Maya and Nahuatl classifiers, Japanese okurigana and kanbun reading marks — and the sources agree that the number of
signs in use depends on period, script form and method of counting (Egyptian about 700–900 in the classical language
but several thousand later, cuneiform about 1,500 falling to 600, Maya over 1,000 known with at most about 500 in use
at once). The consequence for the eyes is that a decoder assigning exactly one value to each of the 83 labels is
assuming a special case: a script with even a small mute layer would have fewer spoken units than labels, and a
script with polyvalence would have more values than labels, so the next step should be a synthetic test of those two
alternatives, not another read of the eyes.

| # | Idea | Test | Result | Number |
| --- | --- | --- | --- | --- |
| I2264-1 | Two-class mute/read model: fit a mixture in which a subset of labels is never emitted as a spoken segment and the rest are read, against the one-value-per-label model | On synthetic near-class plants, ask whether a fitted mixture recovers a classifier subset with near-constant per-window density as in the Aten hymn; no target use | Unrun | 2–3 h, synthetic only |
| I2264-2 | Closed determinative list test: is the inventory consistent with ~19 closed functional labels plus a larger phonetic set, as in Akkadian? | A 19-label closed subset should show much higher per-label frequency; a flat profile refutes the Akkadian analogy | Unrun | 1 h, counts only |
| I2264-3 | Full phonetic complementation: model sign sequences that also spell their own sounds and ask what redundancy rate the observed lengths imply | Redundancy of 2–3× would mean the spoken message is far shorter than the label count | Unrun | 3 h |
| I2264-4 | Positional determiner test: in adjacent label pairs, is one label confined to word-final position as a mute determiner should be? | Strong positional bias supports a determiner class; uniform positions count against it | Unrun | 2 h |
| I2264-5 | Pure-sign test: could a small label set only distinguish words, carrying neither sound nor meaning (Chinese 18% class)? | Pure signs should sit in fixed collocations and never vary; needs collocation statistics | Unrun | 2 h |
| I2264-6 | Polyvalence stress test: build a synthetic encoder where one sign has 30+ values spanning three orders of magnitude in frequency | Such a sign creates one very frequent label and a long tail; the record's flat counts would be unexpected | Unrun | 2 h |
| I2264-7 | Reading-mark hypothesis: a small label subset may be instructions (like kaeriten) rather than text | Reading marks should be positional, repeat in fixed patterns and sit outside isomorph relations | Unrun | 2 h |
| I2264-8 | Omission test as a formal criterion: for each label, delete all its occurrences and ask whether a well-formed text remains | Deletable labels are candidate mute signs; labels whose removal breaks word structure are read | Unrun | 3 h, needs a model |
| I2264-9 | Indus criteria applied as an argument: brevity, many rare signs, no random-looking repetition | The eyes are short and lack adjacent repeats; if their distribution is flat with many singletons the Indus-style non-linguistic argument would apply, but 2261's finding that pseudo-scripts can fake statistics weakens it; argument only | Unrun | 1 h |
| I2264-10 | Total-versus-working inventory: is 83 a catalogue count or a working count (Maya >1,000 vs ≤500; Linear A >300 vs 90)? | If working, rare variants should exist and the set should not be a clean 83 | Unrun | 1 h |
| I2264-11 | Merged-inventory test: could the 83 labels be merged signs, as Chinese simplification merged distinct characters? | Merged signs show two unrelated collocational profiles; no such partition is in the record | Unrun | 2 h |
| I2264-12 | Script-form versus content: could the panel differences be script-form differences (hieroglyph vs hieratic) rather than different texts? | Script-form variants agree in sign count and order while differing in shape; the eyes have no cursive forms, so this is an argument only | Unrun | 1 h |
| I2264-13 | Heterogram test: could a short label sequence be read as a whole word in a language unrelated to the sign's origin-language value? | A heterogram reading makes the same sequence yield different sounds in different bodies, which the shared windows would forbid | Unrun | 2 h |
| I2264-14 | Classifier-order test: do the eyes' label orders show any fixed partial order analogous to meronymic-before-taxonomic? | Fixed ordering would appear as a partial order among labels; the no-double rule alone does not imply it | Unrun | 2 h |
| I2264-15 | Inventory estimate from phonology: use the Byblos consonant × vowel check, leaving the arithmetic symbolic, and ask what inventory sizes a plausible small phonology would give | A syllabary model's expected inventory should bracket the label count; if it does not, that model is strained | Unrun | 1 h, formula not evaluated |
| I2264-16 | Omission-tolerant model: allow unwritten grammatical material (zero morphemes) as `ch'ok` does, and test a length-exact decoder on synthetic plants | If the eyes omit as well as add, a one-glyph-per-segment model will fail on plants whose sign map is right | Unrun | 2 h |
| I2264-17 | Pseudoglyphic control: use documented Mayan pseudoglyphic passages as a second null for "looks like writing but is not" | If the record's statistics cannot separate documented pseudo-writing from real text, they carry no cipher evidence | Unrun | 2 h |
| I2264-18 | Allograph-tolerant matching: score candidate plaintexts under all legal spellings, as `ajaw`'s five forms require | Fixed-spelling decoders should lose score on plants with variable spellings; tolerance should recover them | Unrun | 3 h |
| I2264-19 | Homophone-inflation test: a one-sign-one-sound model manufactures spurious homophony (Champollion's error); count how many a monotonic model needs on synthetic plants | A model requiring an implausible homophone count is mis-specified whatever its score | Unrun | 2 h |
| I2264-20 | Absence-as-signal test: treat the absence of a classifier as grammatical information (auxiliaries lack one) and ask whether the eyes need a "null label" | If absence is informative, 83 positive labels are an incomplete model | Unrun | 1.5 h |
| I2264-21 | Growth-stage model: a historically emergent classifier layer means a corpus can be at a stage with few functional signs; test mixture fits across synthetic growth stages | A young system's functional-sign density should be low, an old one's high | Unrun | 2 h |
| I2264-22 | Silence typology test: require each candidate mute label to be inert (alternating with a sounded counterpart) or empty (never sounded) | Inert labels appear both in and out of function; empty ones should be positionally fixed | Unrun | 2 h |
| I2264-23 | Idiolect test: if signs can be silent for some writers and not others, multi-hand corpora should show inconsistent mappings | Mixed-hand plants should show label-value inconsistency that single-hand plants do not | Unrun | 2 h |

Coverage note for the dedupe: none of these duplicates an existing row. I2264-1/I2264-2 touch the record's
inventory and frequency work (2132, 2158, 2234) but ask a functional-class question those rows do not; I2264-9
depends on 2261's pseudo-script finding and is marked as an argument, not a test.
