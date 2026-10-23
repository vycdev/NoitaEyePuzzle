# Purho's card-magic practice, October 23, 2026

**No readable Eye decryption resulted.** All **11,760 declared settings and
105,840 message trials** completed, with **zero complete valid messages**.
All **111 distinct preselected full strings** were read without sustained
Finnish or English. Mnemonica is documented in Purho's own code, but none of
the sources supplies his rule for turning it into an 83-card text cipher.

The owner/orchestrator authorized this bounded Tier 1 task at **15:53:50 UTC**,
with a cap of **18:53:50 UTC**. The finite work finished before the cap; this
does not claim three hours elapsed. Baseline was
`f3d8b9f1f7f09681f33b07a6c9fd794c8b43da86`. One worker used this checkout.
The [scope](../results/purho_card_magic_20261023/SCOPE.json),
[supplement](../results/purho_card_magic_20261023/SCOPE_SUPPLEMENT.json),
[pretrial protocol](../results/purho_card_magic_20261023/PROTOCOL.json),
[source audit](../scripts/purho_card_sources.py) and
[cipher adapter](../scripts/purho_card_magic.py) retain the exact rules.
The earlier IDEAS ledger, research map, literal sweeps, class audit and faro
exclusions were checked first. No unknown key was fitted or recovered, and the
original-key gate is unchanged with zero credit. All nine inputs were exposed
historically; nothing here is a blind test or fresh ninth-message prediction.

Purho's [MemoBinTester commit](https://github.com/gummikana/MemoBinTester/commit/f0b8570541acefd1038e33fee57b3a3ec5d8187f)
is dated **2015-06-06 11:35:53 UTC**. All nine repository files were read,
including the build files and all three data files. The
[main program](https://github.com/gummikana/MemoBinTester/blob/f0b8570541acefd1038e33fee57b3a3ec5d8187f/source/main.cpp)
loads [workdir/mnemonica.txt](https://github.com/gummikana/MemoBinTester/blob/f0b8570541acefd1038e33fee57b3a3ec5d8187f/workdir/mnemonica.txt).
Its complete order, in file order, is:

```
 1..13: ri4 he2 ru7 ri3 he4 ru6 pa1 he5 pa9 pa2 he12 ru3 ri12
14..26: he8 pa6 pa5 he9 ri13 ru2 he11 pa3 pa8 he6 ri10 ru5 ru13
27..39: ri2 he3 ru8 ri5 pa13 ru11 ri8 pa10 he13 ri11 pa7 he10 ru1
40..52: pa4 he7 ru4 ri1 ri9 pa11 ru12 ri7 pa12 ru10 ri6 he1 ru9
```

Here ri = risti/clubs, he = hertta/hearts, ru = ruutu/diamonds, pa =
pata/spades; ranks 1, 11, 12, 13 are ace, jack, queen, king. The file and
`mnemonica_orig.txt` are byte-identical, with 52 distinct cards and 26 of each
colour. The test file has 52 entries but only **35 distinct cards**; it is a
binary-pattern experiment, not a valid single physical deck.

The active procedure sets black to zero and red to one. At three cyclic
positions i, j, k it returns `B[i] + 2 B[j] + 4 B[k]`. It exhausts the
**22,100 increasing offset triples**, testing each at shifts 0 through 7.
There are **20 successful triples** for the original stack, all including
zero-based position 38, the ace of diamonds at stack position 39. For example,
offsets **5, 7, 38** give **7, 0, 5, 6, 2, 1, 3, 4**. This distinguishes eight
candidates in that particular shifted run. Three answers cannot identify an
arbitrary one of 52 cuts, and the search does not require uniqueness across
all 52 positions.

The fixed demonstration at offsets **0, 7, 15** instead prints
**2, 5, 1, 6, 7, 1, 2, 5** on the original stack: it repeats and is not a
successful helper. On the test file it prints a permutation of all eight
codes, and the full search finds **668** helpers. `IsPicture`, unused by the
active search, includes aces alongside ranks 11–13. The unused
`IsHigherThan7` actually tests **even rank**, despite its name. The two-card
swap search is commented out. There is no text encoder, faro operation,
83-card extension or five-direction conversion in this program.

The [Python receipt](../results/purho_card_magic_20261023/MEMOBIN.json) and
[original-source execution](../results/purho_card_magic_20261023/CPP17_CONTROL.json)
agree on every demo and every helper for all three supplied files: **708
helper rows**, including the duplicate original file. The first compile used
C++11 and failed in the installed modern MSVC headers. That failure is retained;
the unchanged source then compiled with clang 21.1.8 and C++17 and passed all
three headless comparisons. No Noita/game process was launched.

The [repository survey](../results/purho_card_magic_20261023/REPOSITORY_SURVEY.json)
records all **29 public repository heads and complete, untruncated trees**;
[branch checks](../results/purho_card_magic_20261023/BRANCH_SURVEY.json) agree on
all 29 pins. Thirty selected Purho-repository files were captured with exact Git blob
matches, including all MemoBinTester files and the public gummiblog sources.
Current indexed owner searches returned one Mnemonica file, zero faro files
and zero cipher files; the broad magic search was capped at 30 and mostly
matched programming vocabulary. This is a current-tree/index survey, not a
complete history, private-code or online-source census.

The other checked implementations are concrete but do not select an Eye rule:

| Source | Observed procedure and limit |
| --- | --- |
| [CardCreator](https://github.com/gummikana/CardCreator/blob/9a141ccd9e76a3e49d8fc42cc8deaffed3d3eb39/Source/deckviewer_app.cpp) | Loads card art into a deck viewer and calls `std::random_shuffle` twice consecutively. No perfect-riffle or memorized-stack cipher in this file. |
| [CardBackGenerator](https://github.com/gummikana/CardBackGenerator/blob/02f7bf1252ae0e3702ec9c15f052fc3310239ba4/Source/procedural_triangles.cpp) | Geometric triangle/quad construction and colour selection for decorative backs; no letter-to-card transition. |
| [MonteCarlo_NoMoreMoney](https://github.com/gummikana/MonteCarlo_NoMoreMoney/blob/18686cf4eba45cdbdf2bf9c06159b5877c181908/Source/main.cpp) | Dice/crash simulations and random card removal by replacing the drawn slot with the final slot. No deterministic magic shuffle. |
| [CombinatorialsAbstractGame](https://github.com/gummikana/CombinatorialsAbstractGame/blob/f9efeee5380e44dc329dd3161fbb7ad1e2e160d6/run_me.py) | Counts two-, three- and four-item subsets summing to each chosen value. |
| card-creator, NoMoreMoney, ColdWar_CardGame, GameOf20 | Checked card-layout data/rules describe game design, not a memorized-deck text cipher. |
| [qr_test active card path](https://github.com/gummikana/qr_test/blob/9143353e59238a7767b02d18c446f2e47172a6b5/Source/qr_test.cpp#L48) | Calls `DoCard` with an input photograph and an explicitly chosen card image. The [implementation](https://github.com/gummikana/qr_test/blob/9143353e59238a7767b02d18c446f2e47172a6b5/Source/qr_parser.cpp#L1437) detects four corner regions, fills/blurs marker areas, projects the selected card through four triangles, composites and saves. It does not infer a card from a stack or provide a text cipher. |

The [QR/card-path receipt](../results/purho_card_magic_20261023/QR_SOURCE_AUDIT.json)
follows the community's image reference. It supplies an additional implemented
card-image procedure, rather than an authenticated QR-payload decoder. No missing
images were downloaded and the image application was not executed; its general
image-processing implementation was not validated.

Purho's [public blog source](https://github.com/gummikana/gummiblog/blob/7d7c4629dff6940558786fe4444cbb6c6799a7bc/about.rst)
identifies magic tricks among his interests. Its checked posts concern blog
tooling, GIF recording, development logs and serialization; its talk list
concerns game development. The primary [March 2009 interview](https://hypercombofinish.com/post.php?id=85)
describes lifelong magic and early performances, while the [April interview](https://hypercombofinish.com/post.php?id=89)
also identifies him as a magician. The [reported profile](https://www.killscreen.com/profile-petri-purho/)
describes card performances and paid magic work. These support serious practice,
without supplying a shuffle cipher. The [Ropecon program](https://2015.ropecon.fi/en/program-2015/index.html)
lists his account of making twelve board games in 2014. The 2020
[Purho/Harjola episode description](https://eggplant.show/website/into-the-depths-noita-part-5)
mentions magic and The Magic Way; the existing unverified speech transcript
was not promoted to an authenticated rule. Indexed 2024 thesis excerpts
attribute Tamariz/persona discussion and a spectator-led card effect to Purho,
but the full PDF returned 403. Live blog access also failed. The
[web receipt](../results/purho_card_magic_20261023/WEB_SOURCES.json) separates
read text, indexed excerpts, listings and unavailable sources.

The community connection is **not new**. All **96 pinned corpus/threads files**
were searched and their bytes checked. At [thread line 107943](https://github.com/lamia-zamia/Noita_eyes/blob/6dfd9022505e73b46e5481450cea65f2b9b0ef7f/corpus/threads/silm%C3%A4-cryptography-817530812454010910.md#L107943),
Setanta explicitly described MemoBinTester, Mnemonica, Finnish suits and sliding
binary triplets on July 10, 2026. Nearby discussion explores move-top-to-k,
no-double caveats and XGAK; earlier June 2025 messages discuss faros generally.
April 2025 discussion mentions Tamariz, and April 2026 messages discuss ordering
Markku Purho's trick book. Those are community observations and conjectures.

Both linked analyses are present in the repository's separate file archive
and were read fully. [MEMOBINTESTER.md](https://github.com/lamia-zamia/Noita_eyes/blob/6dfd9022505e73b46e5481450cea65f2b9b0ef7f/corpus/files/1525118512782245908_MEMOBINTESTER.md)
reports prior unsuccessful direct-key attempts using the stack order,
red/black word and file hashes, but omits reproducible cipher/framing/budget
tables. Its count of 20 helpers and common position 39 reproduce; its claim
that the fixed demo is a helper does not. Its arbitrary-cut interpretation
exceeds the eight-code information limit. The [repository field notes](https://github.com/lamia-zamia/Noita_eyes/blob/6dfd9022505e73b46e5481450cea65f2b9b0ef7f/corpus/files/1525304424975569050_gummikana_repo_field_notes.md)
are explicitly caveated AI output and report earlier RNG/alphabet screens,
including 71,200 candidate alphabets and four million seeds. Their broad
negative wording is not adopted as an exclusion. Exact direct-key overlap
cannot be resolved without the missing settings/source receipts.

Two source corrections are retained in the
[attachment receipt](../results/purho_card_magic_20261023/COMMUNITY_ATTACHMENTS.json):
early commentary incorrectly said the attachment contents were absent, before
the separate file archive was checked; and the connector transcoded one
UTF-16 attachment to UTF-8 text. Its original public raw bytes were subsequently
retrieved and matched to the pinned Git blob, with the earlier capture preserved
and normalized text equality verified. Neither correction changes cipher inputs
or completed trials.

For the new finite tests, **83 is card/carrier count**, with plaintext exactly
`ABCDEFGHIJKLMNOPQRSTUVWXYZ ` or `ABCDEFGHIJKLMNOPQRSTUVWXYZÅÄÖ `.
The [deck receipt](../results/purho_card_magic_20261023/DECKS.json) verifies this
packet sequence against Purho's exact file:

1. Start AS through KS, AH through KH, KD through AD, KC through AC.
2. Apply four 52-card out-faros, retaining each intermediate order.
3. Reverse the top 26 cards.
4. Interleave the top 18 with the next 18, retaining the bottom 16.
5. Move the top nine cards to the bottom: the result equals Mnemonica exactly.

This is a verified mathematical reconstruction, not evidence Purho used that
setup. These eight stages use two suit-number conventions, CDHS and the file's
first-occurrence CHDS, with card ID `13*suit + rank - 1`. Either append extras
52 through 82, or interleave them with the first 31 cards and append the
remaining 21. This gives **32 complete initial decks**. The extras and their
placement are declared adaptations with no authored selector; no two-deck
adaptation was tested. Solitaire interprets the 83 physical IDs as 81 ordinary
cards plus its existing two jokers: 52 original cards, 29 ordinary extras and
two jokers before literal relabeling.

There are **67 key entries including the empty factory key**: MNEMONICA,
TAMARIZ, JUANTAMARIZ; the complete stack's Finnish codes, compound names and
colour word; the three requested altar phrases; four Finnish suit names and
their sequence; and all 52 declared Finnish compound card names. Exact spellings
and accent handling are in the protocol. Factory trials use all 32 decks;
nonempty keys use Mnemonica/CDHS with appended extras. The existing numeric-mix
key convention relabels the physical stack; XGAK additionally uses its existing
Unicode-sort action construction, and Solitaire uses its key schedule. These
are literal adaptations, not claims about Purho's intended key usage.

Every family uses both small plaintext alphabets, dense or spread read
positions, and three predeclared frames: full text from c0; common reset at c1
with c0 metadata; or cold reset at c16. Direction is canonical forward. No
unsupported slot is silently deleted or repaired. Ciphertext-determined
updates continue through invalid slots; class decoders halt when the missing
letter would select an unknown next shuffle.

| Literal rule | Structural result on the fixed controls |
| --- | --- |
| Cyclic GAK using the stack as output alphabet | Nonzero rank steps guarantee no doubles and reach 83 labels. Compensating edits can rejoin. |
| Existing keyword XGAK | Read, swap to held position, then key/rank-selected tail shuffle: no doubles; 83-label support. |
| Held-tail out/in faro | Read and swap to position zero, then perfectly interleave the two 41-card tail packets. Both prevent doubles. Out-tail support is 80/81/82/83 across EN-dense/EN-spread/FI-dense/FI-spread; in-tail reaches 83 throughout. |
| Pure odd-83 out-faro to the letter's read-rank power | No swap. It fixes position zero, which is unread: at most 82 labels for every initial deck. The four read palettes have 9–15 repeat-producing letter pairs. |
| Pure odd-83 in-faro to the letter's read-rank power | No swap. Dense palettes omit the fixed endpoint and have support 82; spread palettes reach 83. There are 6–16 repeat-producing pairs. |
| Red/black class XGAK | Letter j takes the colour of Mnemonica card j; black selects out-faro, red in-faro. Support 83, but 4–15 ordered letter pairs cause adjacent repeats. |
| Altar class XGAK | MGICRTK selects out-faro; ABDEFHJLNOPQ selects in-faro; remaining declared letters/space select four out-faros. Support 83, but 6–18 repeat-producing pairs. These classes are assumptions. |
| Existing Solitaire with nonzero 83-position gap channel | Guarantees no doubles and produces 83 labels in controls. |
| Same Solitaire with direct additive 82-position channel | At most 82 labels and permits adjacent repeats; retained as a diagnostic rather than an 83-support candidate. |

The pure odd shuffles have gather maps `O(j)=42j mod83` and
`I(j)=42(j-1) mod83`. They are not the old swap-plus-single-82-cycle model,
which remains closed under its [existing certificate](CYCLE82.md) and was not
rerun. All three actual frames expose 83 labels, as checked in the
[support receipt](../results/purho_card_magic_20261023/RANGE_CHECK.json).
The literal class permutations permit doubles on some plaintext pairs;
that is not a proof that no particular text could avoid them.

Before actual trials, **23,520 known-key round trips**, two published Solitaire
vectors, 40 fixed-seed 2,000-letter structural controls and the packet
reconstruction passed. Explicit GAK and class examples reproduce the early
**24 equal / 4 different / 4 equal / 4 different / 13 equal** mask with all 83
labels and no doubles. Class examples deliberately choose same-class changes
and avoid repeats; ordinary random class texts do produce repeats.
An [independent implementation check](../results/purho_card_magic_20261023/INDEPENDENT_CONTROLS.json)
adds **240 complete encryptions / 19,200 events** using physical packet weaving,
rotation and a separate Solitaire implementation. These controls recover no
unknown original key.

A clearly labelled [supplement after the actual trials](../results/purho_card_magic_20261023/FULL_PROFILE_SYNTHETIC.json)
constructs the **full 98-position E1/W1 equality mask** with a supplied fixed
key for every rule. Eight rules also reach all 83 labels on their synthetic
extensions; pure out-faro and direct Solitaire remain limited to 82. The
generated plaintexts are artificial choices made to meet the already known
binary mask, with a shared first 24 letters. Later letters may differ even
where outputs match. This is an existence check, not natural-language evidence,
an equal-suffix claim, a new key fit, or a post hoc change to the trial menu.
Shared openings and that mask alone therefore do not select Mnemonica.

The literal position-code idea fares worse. Three bits give at most eight
codes; three four-suit observations give at most 64. Across the original 20
helper triples plus offsets (0,7,15) and (0,1,2), the declared five-category
83-position extensions have at most **66** distinct rank-residue codes or
**48** suit/extra codes: neither is an invertible 83-position dictionary.
The real messages fail fixed cyclic 52/83-period traversal. The numerical
base-five reading of canonical integers also violates consecutive sliding
trigram overlap: its best of 12 direction/digit-order readings has
**1,574 violations among 2,036 comparisons**, versus 19 of 199 globally
relabelled controls at least as good, plus-one **p = .10**. This is an
exploratory numerical reading, not every possible original glyph reading or
five-category extension. An arbitrary label-to-stack-position dictionary
without an observation/update rule makes no testable prediction.

The [result](../results/purho_card_magic_20261023/RESULT.json) records **10,584
effective settings and 1,176 exact aliases** within the 11,760 declarations,
covering **670 literal key/family pairs**. Their
[compact rows](../results/purho_card_magic_20261023/PAIR_ROWS.md) retain every
pair. All 105,840 message trials failed complete ordinary-text validity.
The longest valid fragment was **15 characters**. The predeclared reading
policy selected 119 items, deduplicated to 111 full strings; all were read.
The [inspection receipt](../results/purho_card_magic_20261023/INSPECTION.json)
preserves that narrower manual-reading scope. There were **77,340 complete
internal-token replays** and **28,500 prefix replays**, but zero complete valid
ordinary-text re-encryptions. Numeric replay is an implementation check, not
readable text or recovery-gate credit.

This closes the declared literal menu, not all memorized-deck ciphers, all
83-card adaptations, all keys or Purho's unpublished practice. Sources,
executables and bulk transcripts remain ignored, with hashes and regeneration
instructions in the [manifest](../results/purho_card_magic_20261023/MANIFEST.json).
There was no private-fixture access, broad protected-folder search, unknown-key
fit, gate change, game process, Steam login, login-dependent download or external
post. Research stops after documentation/map checks, artifact-budget check,
commit and push. The single best next proposed task is to verify the existing
2020 Purho/Harjola interview's magic discussion against its audio for an explicit
card or shuffle rule, under a new owner/orchestrator task.
