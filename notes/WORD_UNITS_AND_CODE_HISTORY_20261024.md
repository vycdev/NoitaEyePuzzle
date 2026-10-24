# Source word units and deleted public authoring code, October 24, 2026

No source text matched the complete first-stage E1/W1 word-unit mask. Therefore
none reached E2 or the all-nine tests, and no plaintext was recovered. The six
public repository histories supplied ordinary card/image/font/serialization
utilities, but no identified Eye authoring encoder or reproduced Eye property.
These are bounded Tier 1 negatives, not exclusions of word-based ciphers or
unpublished authoring code. The original-key gate remains unchanged.

## Authorization, clock and inputs

The owner/orchestrator authorized directions 6 and 9 from
[the agent-only directions](AGENT_ONLY_DIRECTIONS_20261024.md), with a
**3.5-hour wall-clock limit and at most 1.75 hours per part**. Start:
**2026-10-24 09:48:33 UTC**; hard deadline: **13:18:33 UTC**. The frozen
[scope](../results/word_units_code_history_20261024/SCOPE.json) preceded the new
target computation. The primary word search finished at 09:55:56 UTC and its
independent check at **09:58:32 UTC**. Public-history retrieval began at
**09:56:53 UTC**. Per-phase timing receipts retain exact starts, finishes and
timeouts; the closeout receipt records completion. The short overlap was one
independent word verification alongside public-history retrieval, on one agent.
Both parts remained well below their separate caps.

The earlier [text hunt](DIVERGENCE_PROFILES_AND_TEXT_HUNT_20261023.md),
[Purho repository survey](PURHO_CARD_MAGIC_20261023.md),
[developer-source register](DEV_STATEMENTS.md), [mechanism-source register](MECHANISM_SOURCES.md),
current ledger were checked for overlap during preflight; the direct map-entry
overlap check was completed at closeout, later than the repository's preferred
pre-test ordering. No duplicate exact word-unit/history test was identified. The former
hunt compared character units and coarse output rates; the repository survey
checked heads/trees rather than all historical snapshots. Neither result was
rerun under a new name.

The word-source allowlist is the earlier extraction inventory, whose SHA-256
`88e7d1c3853b8fd4184f5342684ae90094a33dd672628a30df08669b3af77b7d` was rechecked.
Every one of its **9,861 source bodies** independently matched its retained size
and SHA-256. They comprise the October 2020 WAK, installed WAK and loose text,
historical loose localization, separately attributed installed Finnish mod, and
the eight existing reference files: Finnish and English Kalevala, three Newton
tablet/commentary documents, the existing Finnish Gutenberg text and two cached
wiki pages. No new books or game versions were acquired. The committed
[source receipt](../results/word_units_code_history_20261024/SOURCE_MANIFEST.json)
hashes the complete ignored per-file manifest.

Only `data/derived/messages.json`, the already exposed public-derived all-nine
packet, supplied target values. Original `c0` is removed as a distinct marker;
token position zero corresponds to original `c1`, with the fifteen header events
retained. There is no fresh ninth-message holdout. No private fixture, unknown
key, game process, Steam session, login-dependent download, contact or external
post was used. The initial sandbox command helper failed before running a
command; the approved shell fallback performed the authorized local operations.

## Part 1: one frozen tokenizer and complete first-stage mask

The tokenizer applies NFC, Unicode uppercase, then NFC again. It emits maximal
`[A-ZÅÄÖ]+` words. Every other non-whitespace Unicode scalar is a separate explicit
separator token, including punctuation, digits and unsupported letters. Whitespace
separates tokens without emitting a token. Thus `CAN'T` becomes `CAN`, apostrophe,
`T`, and `A-B` retains the hyphen. There is no stemming, punctuation deletion,
tokenizer menu or spelling repair. Non-Latin scripts are preserved as separator
scalars rather than silently deleted; their matches would need separate semantic
interpretation.

Extraction retains semantic CSV cells, XML attributes/text/tails and lexical
comments, Lua lexical strings/comments, and complete other text documents.
Existing escape/entity and HTML extraction semantics are retained. The old
two-word/20-character heuristic is removed so it cannot hide long token streams.
The extractor does not evaluate Lua or concatenate unrelated entries. Every
token boundary in each sufficiently long record is searched. Contiguous excerpts
may leave unused source text after their required complete message length.
Identical token records are deduplicated globally, with source aliases retained
in ignored output. Punctuation-only and code records are included rather than
retrospectively filtered for promising language.

The necessary-condition model is `c[t] = f_t(token[t])`, with common reset and
injective `f_t`. At an aligned position, output equality is therefore equivalent
to token equality. This premise does not apply automatically to arbitrary
stateful word-command ciphers.

The complete required lengths, in E1/W1/E2/W2/E3/W3/E4/W4/E5 order, are
**98/102/117/101/136/123/118/119/113** tokens. The first stage compares all **98**
E1/W1 positions, including **44 equal and 54 different** positions, in both role
orientations where the lengths permit. It does not accept the early 49-position
pattern alone. Subsequent declared criteria require the complete E1/W1/E2 masks,
all nine lengths, the exact 36-pair opening tree with forks at 2/5/9/20/24,
the full E4/E5 mask, and finally all 36 complete masks. A failure of the first
necessary pair prevents an all-nine assignment in this same source/model scope.

| Quantity | Completed result |
| --- | ---: |
| Hash-verified source files | 9,861 |
| Semantic records before deduplication, including redundant sentence views | 1,996,931 |
| Records with at least 98 tokens before deduplication | 4,392 |
| Distinct eligible token records | 2,582 |
| Tokens in those distinct records | 1,225,526 |
| Candidate token starts | 975,072 |
| Repeated 24-token-prefix groups | 294,583 |
| Oriented E1/W1 pair comparisons after prefix/length pruning | 1,717,580 |
| Complete 98-site E1/W1 matches | **0** |
| E1/W1/E2 candidates requiring reading | **0** |
| Candidates reaching all-nine lengths/tree or E4/E5 | **0** |

[The primary receipt](../results/word_units_code_history_20261024/WORD_SEARCH.json)
records the exhaustive completed first-stage search. Later filters were
**not reached**, rather than independent successful searches of every source
combination. Every candidate passing E1/W1/E2 had to be read; there were none.
No isolated source words are offered as recovered plaintext.

An independent algorithm keys on **all 44 required equal sites**, rather than
the primary 24-token prefix, then tests every required unequal site. It covers
the same **975,072** starts and performs **610,309** oriented unequal-site tests,
again finding **zero** full-mask pairs. Its exact lossless signatures avoid
probabilistic hash collisions. See the
[independent receipt](../results/word_units_code_history_20261024/WORD_INDEPENDENT_CHECK.json).
Four tokenizer fixtures, 5,832 tiny exhaustive pair/mask comparisons, a public
nine-record plant checking all 36 complete masks/tree relationships, and damaged
positive controls pass. They validate implementation and provide **zero**
original-key recovery or gate credit. This deterministic corpus screen makes no
statistical significance claim and needs no shuffled-language null.

Capacity is a separate necessary condition. Each hypothetical `f_t` domain has
at most the nine tokens simultaneously required at that position in a nine-record
assignment, which must be at most 83. A *single shared 83-token bank* would also
need the global union to fit 83; a global union over 83 is not by itself a
contradiction for independently varying `f_t` domains. No candidate survived to
either capacity calculation or rejection. The **44,118** distinct tokens across
the entire eligible corpus are not an asserted plaintext inventory. No action
bank, numeric mapping or decoder was inferred.

The negative is limited to this tokenizer, source inventory, contiguous semantic
records/excerpts, framing and common injective position-map premise. Private
prose, runtime combinations, other tokenizations and state-dependent word
serialization remain outside it.

## Part 2: complete reachable public histories, bounded requests

The six repositories were selected from the retained author-source trail before
network access. Public mirror clones provide full Git objects and advertised
refs, including deleted and renamed paths; a head-only connector read cannot
supply that scope. The cap was **18 public Git network invocation units**, with
at most a clone and two evidenced follow-ups per repository. Exactly **six**
were used, all anonymous public clones; there were no follow-up network requests.
This counts Git invocations, not individual HTTP exchanges within Git transport.
Each clone had a 240-second timeout; offline Git children also had explicit
timeouts. All clones are non-shallow, pass `git fsck --full --no-reflogs`, and
match the previous survey's head pins. The
[network/ref receipt](../results/word_units_code_history_20261024/NETWORK_REQUESTS.json)
records every invocation, pin and advertised ref.

The date boundary is **strictly before 2020-10-01 00:00:00 UTC**, using commit
committer timestamps; author timestamps are also preserved. All advertised-ref
commit metadata was enumerated, then every pre-cutoff commit snapshot was listed
recursively. Every historical blob's Git SHA-1 and SHA-256 was verified. Thus a
file deleted before the current head or renamed between directories still enters
the content pass. The rename labels use Git's 50% similarity heuristic; snapshot
coverage does not depend on that heuristic being correct.

| Public repository | All reachable commits | Pre-cutoff snapshots | Historical blob versions | Text versions screened |
| --- | ---: | ---: | ---: | ---: |
| [MemoBinTester](https://github.com/gummikana/MemoBinTester/commit/f0b8570541acefd1038e33fee57b3a3ec5d8187f) | 2 | 2 | 9 | 9 |
| [CardCreator](https://github.com/gummikana/CardCreator/commit/9a141ccd9e76a3e49d8fc42cc8deaffed3d3eb39) | 46 | 46 | 192 | 158 |
| [CardBackGenerator](https://github.com/gummikana/CardBackGenerator/commit/02f7bf1252ae0e3702ec9c15f052fc3310239ba4) | 3 | 3 | 602 | 551 |
| [qr_test](https://github.com/gummikana/qr_test/commit/9143353e59238a7767b02d18c446f2e47172a6b5) | 10 | 10 | 507 | 502 |
| [poro](https://github.com/gummikana/poro/commit/70162aca06ca5a1d4f92b8d01728e1764e4c6873) | 1,203 | 1,142 | 3,398 | 3,381 |
| [CombinatorialsAbstractGame](https://github.com/gummikana/CombinatorialsAbstractGame/commit/f9efeee5380e44dc329dd3161fbb7ad1e2e160d6) | 4 | 4 | 4 | 4 |
| Total, counting versions separately across repositories | **1,268** | **1,207** | **4,712** | **4,605** |

The text pass covers **48,665,599 bytes**. The retained
[path-event receipt](../results/word_units_code_history_20261024/HISTORY_PATH_EVENTS.json)
contains **65 deletion events and 78 rename events** before the cutoff, including
CardCreator's deleted card template and poro's graphics/platform/XML reorganizations.
Sixty-one later poro commits are metadata-only for this investigation, not
included source snapshots. Reachability and timestamps do not authenticate an
original public posting date or recover erased history.

The [initial content scan](../results/word_units_code_history_20261024/HISTORY_SCAN.json)
retains an index of 1,428 matching blob versions. A broader offline spelling and
arithmetic check adds explicit multiplication/division by five/seven and
identifier forms, with 368 distinct matching lines by repository/path and 66
outside the declared external/runtime filters. Those filters prioritize semantic
review; they did not remove the bundled source from initial content screening.
[Follow-up receipt](../results/word_units_code_history_20261024/HISTORY_RADIX_FOLLOWUP.json).
Selected lineage material contains **207 historical blob versions**. Review
followed complete relevant input/output methods, changed method contexts across
versions and the unique target hits; it was not a manual reading of every line
of all 4,605 framework and library revisions.

The concrete findings are:

- CardCreator's historical variants lay out CSV-selected art on printable PNG
  sheets, save screenshots and view/shuffle cards. CardBackGenerator builds
  decorative geometry and colours. qr_test's history progresses from marker
  detection to projecting an explicitly supplied card image into a photograph.
  No removed text-to-Eye authoring path was identified.
- poro's [image-array helper](https://github.com/gummikana/poro/blob/9e6b26af40a5d69b785c9b2c5d4b399664498194/source/utils/imagetoarray/imagetoarray.cpp)
  transfers RGB/alpha bytes to pixel words and PNGs. Its
  [network serializer](https://github.com/gummikana/poro/blob/5e17f28262aca3c19545dc085b9efe63d3de3541/source/utils/network/network_serializer.h)
  writes primitive values and length-prefixed strings; vertex and pointer
  serializers use ordinary XML records/IDs. The Base64 implementation has a
  literal 64-character inventory and credits René Nyffenegger. None supplies
  the sought five-direction/base-seven/83-symbol procedure.
- The previously audited checksum remains the same default 32-cell, modulo-94
  construction. No new Eye operation selector or cipher trial follows from it.
- [FontBuilder](https://github.com/gummikana/poro/blob/f437404070d92e285437e7706237aa813898e4d2/examples/FontBuilder/source/main.cpp)
  bakes ordinary ASCII fonts. Stroke-font `Ascii 83` comments and keyboard
  scan-code 83 constants are not 83-symbol alphabets. PNG headers cover 89
  image versions; none has exact 11-by-7 or 7-by-11 dimensions. All **26** unique
  small or font-named PNG candidates were viewed in a contact sheet: fonts,
  interface elements, palettes and decorative art, with no identified Eye set.
  This is not an exhaustive crop/OCR search of large/non-PNG images.
- Both apparent `% 7` operations in each generated EmTest runtime version
  belong to narrow/wide `__get_weekdayname` functions. The large constants and
  initialized arrays serve ordinary compiler/runtime roles. They are not an
  authored base-seven Eye serializer.
- The explicit [Noita branch comment](https://github.com/gummikana/poro/blob/8c282705973c34bc4de6955d413230c05b93aa3c/source/poro/poro_macros.h)
  configures Windows logging/assertions and includes an external debug header.
  It provides no output rule; no private/missing header or unrelated account
  was sought. The short MemoBinTester and subset-sum histories add no deleted
  encoder beyond the already audited implementations.

[The semantic receipt](../results/word_units_code_history_20261024/SEMANTIC_REVIEW.json)
separates these source roles from the success criterion. **No authored encoder
or serializer was identified that reproduces an Eye-message property.** Generic
shuffles, standard image/font packing and developer vocabulary receive no lead
credit. Unreachable/purged objects, unadvertised refs, private repositories,
other accounts/repositories and post-cutoff source remain outside the negative.

## Reproduction, preservation and closeout

The [runner](../scripts/word_units_code_history.py) uses Python 3.12 standard
library and Git, with existing cached Pillow 12.0.0 only for the image contact
sheet. The first contact-sheet attempt failed because Pillow was absent from
the default import path; the retained timing precedes the corrected cached-path
run. No dependency was downloaded. Clock checks, per-phase watchdogs and child
timeouts bound computation; no persistent power setting was changed.

The exact historical commands were (the search/clone phases refuse to overwrite
existing databases/clones):

```powershell
python scripts/word_units_code_history.py controls --timeout 30
python scripts/word_units_code_history.py word_search --timeout 1200
python scripts/word_units_code_history.py word_verify --timeout 600
python scripts/word_units_code_history.py history_clone --timeout 1600
python scripts/word_units_code_history.py history_scan --timeout 1800
python scripts/word_units_code_history.py history_review_material --timeout 600
python scripts/word_units_code_history.py history_followup --timeout 300
python scripts/word_units_code_history.py manifest --timeout 300
```

The absolute owner deadline is intentionally retained in the historical runner;
a separately authorized replay must add `--output results/<fresh-directory>` and
`--deadline <new-authorized-UTC-ISO-time>` to every phase rather than silently
rerun this closed task. The generated manifest
hashes the bulk text, source inventories, SQLite indices, review material and
Git object files; no public source bodies, cloned repositories, game assets,
archives or bulk plaintext are staged. Old scripts/receipts remain unchanged.

Tier 1 rows and the five-sentence daily summary are in [IDEAS](IDEAS.md).
Required closeout checks are the research-map build/test, staged artifact budget
and whitespace/diff review, followed by commit and push. No Tier 2 promotion or
new research-map node is warranted. The best next agent-only task is
**direction 7: inspect stored editable typography records in the already local
artwork sources**. It needs new owner/orchestrator direction and is not started
here. Stop after this task's closeout.
