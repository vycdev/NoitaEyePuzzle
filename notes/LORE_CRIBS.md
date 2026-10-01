# Local book/tablet crib assessment

The installed English book descriptions do not supply a full nine-message plaintext under the frozen character framing and normalizations below. A separately declared, much broader pool containing every exact-body-length contiguous excerpt also fails the conditional common-reset prefix test. This is a finite source assessment, **not an Eye decoder** or an exclusion of unrelated lore, Finnish text, or other cipher framing.

Run `python scripts/lore_crib_probe.py --game-root "C:/Program Files (x86)/Steam/steamapps/common/Noita"`. This optional stdlib probe reads the local CSV and WAK archive without starting the game or changing its installation. Without the argument, it uses `source.installation` from the existing `results/game_assets.json` audit. It is not part of the offline corpus pipeline.

## Frozen source and policies

The local version metadata is `9dbd52ced019a643169a2db02f46c77f8766c6e5`. The unpacked `data/translations/common.csv` is 1,538,604 bytes, SHA256 `65bf2afded9ffaccb402eeae58685378448cf605c00ec0217d6da19869e9bc06`. Its columns are English, Russian, Brazilian Portuguese, Spanish, German, French, Italian, Polish, Chinese, Japanese and Korean. **There is no Finnish `fi` column.** This does not establish absence of Finnish content elsewhere.

The selection rule, chosen before crib matching, is every literal translation key beginning `bookdesc` or `itemdesc_book_`, plus `itemdesc_weathercrystal_book`. It selects 41 CSV records, including the eleven numbered tablet descriptions, other books and forged variants. Duplicate literal keys remain separate source records; the probe makes no unsupported choice about the game's first/last duplicate lookup. It records the description-key references and hashes of all 32 XML files in `data/entities/items/books/`. Unreferenced selected descriptions are retained, making the candidate pool broader than the directly referenced set.

Full text and all clipped material remain in process memory. Public results contain source keys, record numbers, hashes, lengths, offsets encoded by the complete enumeration rule, and counts. No game excerpts are exported. The source metadata does not add a Steam signature or historical-build provenance claim.

All policies first replace literal `\\n` with a newline and uppercase the text. They then apply one fixed rule:

| Policy | Rule |
| --- | --- |
| Uppercase ASCII letters and space | Retain A–Z and existing whitespace, delete punctuation/other characters, collapse whitespace, strip ends |
| Uppercase ASCII letters only | Retain A–Z only |
| Punctuation preserving | Preserve punctuation and other characters; collapse whitespace, strip ends |

No title is appended, no word is rewritten, and no language score selects an excerpt. ASCII filtering and punctuation deletion are explicit; alternate transformations remain outside scope.

## Whole-description lengths

Body lengths, with the leading marker separate, are `98,102,117,101,136,123,118,119,113` in canonical E1,W1,E2,W2,E3,W3,E4,W4,E5 order. Only four whole-description matches occur across all three policies:

| Policy | Source key | Message / length |
| --- | --- | --- |
| Letters and space | `itemdesc_book_s_b` | E5 / 113 |
| Letters only | `bookdesc02` | W1 / 102 |
| Letters only | `bookdesc_barren` | W4 / 119 |
| Letters only | `itemdesc_book_music_c` | E5 / 113 |

No policy has a complete set of nine correctly sized descriptions. A coincident length match is not evidence of decryption or of the source's intended use.

## Relaxed excerpt pool and exact prefix test

For each normalized description and message length `L`, the probe enumerates **every** offset from zero through `len(description)-L`. Equal excerpt strings are deduplicated; one exact source-record/offset/hash reference is retained and the complete reference-set digest is saved. Each source's normalized length and hash, together with the offset rule, specify the complete pool without publishing its text.

The prefix test assumes a precise cipher property: selected-rank emission `c=D[p]`, one fixed **injective** character-to-rank map, a common initial full deck/reset state, and deterministic updates from state and action. Shared plaintext prefixes then produce identical states and ciphertext prefixes. At the first different character, the selected ranks and cards differ, so plaintext and ciphertext longest common-prefix lengths are equal. This property does not follow for arbitrary fixed-slot GAK actions whose emission preimages can coincide. Other resets, homophones, block/noncharacter units and encoding/framing changes are outside this test.

The result checks all 36 pairwise prefix lengths for all nine messages. E1 and W1 already suffice: their ciphertext bodies share exactly 24 symbols, so candidate plaintexts would need the same first 24 characters and different characters at zero-based position 24.

| Policy | E1 excerpts | W1 excerpts | Shared 24-character prefix groups | Largest next-character union | Exact-prefix-24 supported pairs |
| --- | ---: | ---: | ---: | ---: | ---: |
| Letters and space | 4,615 | 4,511 | 4,511 | 1 | 0 |
| Letters only | 3,293 | 3,197 | 3,197 | 1 | 0 |
| Punctuation preserving | 4,893 | 4,789 | 4,789 | 1 | 0 |

Every compatible 24-character prefix in each pool has just one next character. Thus no E1/W1 pair can have longest common prefix exactly 24, and no full nine-message assignment from that pool can satisfy this cipher premise. This conclusion uses **no repeated-phrase/motif equalities**. The first trio E1/W1/E2 also requires pairwise divergence after 24; its three edges all fail. The letters-only pool additionally has three failing edges in the last trio at prefix length 20.

The grouped count is exact: for each shared prefix, multiply the two numbers of excerpts, then subtract all pairs with the same next character. It is not a probabilistic language score or a capped search.

## Separate conditional repeated-phrase test

The probe separately applies the 177 normalized-character equalities at registered relative columns 2..L-1, omitting the first two columns of each of 14 window pairs. This is a conditional same-plaintext/action interpretation of the ciphertext isomorphs; those patterns do not themselves establish it.

Finite arc-consistency propagation reaches a fixed point and empties the E1, W1 and E2 excerpt domains under each policy. The rounds are 147, 111, 151, respectively. No common reset or common-prefix relation is used in this lane. Empty necessary support proves failure of this finite source pool under the stated character equalities; nonempty support alone would not prove a full joint assignment. The implementation never promotes surviving clips to guessed Eye plaintext.

## Controls and reproducibility

The literal normalization examples are synthetic. The efficient exact-prefix counts match independent Cartesian enumeration on 840 small randomized cases. A machine-generated nine-record anthology of the same body lengths has an explicit joint assignment satisfying all 36 exact prefix lengths and all 177 character equalities. A literal 83-card selected-rank cipher with a common shuffled initial deck encrypts and inversely replays all 1,027 characters; all plaintext/ciphertext prefix lengths agree. All three normalization pools accept that known positive in both support lanes. It is calibration material, not a claim about game lore or Eye plaintext.

The optional artifact is regenerated from the specified installed sources and canonical Eye inputs, without a source refresh, solver, prior lore-result read, timing cap or guessed phrase. It writes UTF-8 with LF. A complete second run reproduced all 138,356 bytes and SHA256 exactly.

Root's independent review parsed all 41 CSV records with separate regex normalizations and rebuilt all nine deduplicated pools per policy without importing this producer. It reproduced all 108 exact-prefix support counts and the minimal certificates for zero compatible pairs diverging after 24 characters. A separate queue-based AC3 implementation using the raw registered contexts reproduced every fixed-point domain count in the three 177-equality lanes, including the three empty first-group domains. The review found no issue within the stated source and cipher scopes.

No spoken video claims were available for this work. These tests do not attribute a new clue or interpretation to FuryForged. Broader hermetic context can motivate source inspection, but the actual candidate pool here is selected by literal game keys and fixed transformations.

Result `results/lore_crib_probe.json` SHA256: `fb03b2aab7bea4fcfd3f0801f338a05b69679f13ffa1fcac7658b3feb2255a25`.
