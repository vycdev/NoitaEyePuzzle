# Developer save passphrases — October 24, 2026

No readable Eye plaintext was recovered. The save-file encryption is confirmed, but neither its direct application to Eye bytes nor the declared literal-key menus produced coherent English or Finnish across several messages. These are bounded Tier 1 results, not exclusions of entire cipher families.

Owner/orchestrator direction: three wall-clock hours, **17:34:18–20:34:18 UTC**. One agent worked in the initially clean checkout without concurrent workers. Computation finished before 18:20 UTC; metadata and documentation checks followed. The run used already exposed nine-message data, not a reserved-message test. No unknown key was fitted and the original-key recovery gate receives no credit or change. [Start/allowlist](../results/developer_passphrases_20261024/START.json), [totals](../results/developer_passphrases_20261024/TOTALS.json), [verification](../results/developer_passphrases_20261024/VERIFICATION.json).

## Confirmed save scheme

Both installed executables contain these strings, indexed throughout the receipts:

| Index | Full developer phrase | First 16 ASCII bytes |
| --- | --- | --- |
| 0 | KnowledgeIsTheHighestOfTheHighest | KnowledgeIsTheHi |
| 1 | WhoWouldntGiveEverythingForTrueKnowledge | WhoWouldntGiveEv |
| 2 | ThreeEyesAreWatchingYou | ThreeEyesAreWatc |
| 3 | SecretsOfTheAllSeeing | SecretsOfTheAllS |

The algorithm is **AES-128 in counter mode**. The first argument contributes exactly its first 16 ASCII bytes as the AES key; the second contributes exactly its first 16 ASCII bytes as the initial counter. There is no password hash or other key derivation. The counter is a full 128-bit big-endian integer: increment byte 15, carrying toward byte 0, after each 16-byte keystream block. Encryption and decryption XOR the same keystream; there is no padding. The inspected wrapper adds no salt, authentication tag or IV prefix.

The retail wrapper at **0x809b40–0x809bda** passes the first string directly to key expansion at **0x42b100–0x42b205**, which copies 16 bytes and expands 44 words. It copies 16 bytes from the second string into context+0xb0. The routine at **0x42b2c0–0x42b4dd** applies ten AES rounds, increments the counter right to left and XORs individual bytes. Cross-references to all four strings were recorded for both executables. [Static trace](../results/developer_passphrases_20261024/STATIC_AES_TRACE.json), [scheme and executable hashes](../results/developer_passphrases_20261024/SAVE_SCHEME.json).

Read-only local save checks independently established the argument orientation:

| Save kind | Key phrase | Initial counter phrase | Valid XML |
| --- | --- | --- | --- |
| session_numbers.salakieli | 0: Knowledge… | 1: WhoWouldnt… | Yes |
| _stats.salakieli | 3: Secrets… | 2: ThreeEyes… | Yes |
| _streaks.salakieli | 3: Secrets… | 2: ThreeEyes… | Yes |

All three other ordered assignments failed XML parsing for each file. Node/OpenSSL and PyCryptodome agreed. No save plaintext was printed, quoted, written, hashed or committed; receipts retain only XML-validity booleans and generic save kinds. The named player/world-state saves were absent, so no claim is made about decrypting those local files. The [reverse engineer's save editor](https://www.lightbourn.net/games/Noita/editor.html) independently describes AES-CTR128 and XML; the executable trace and local checks supply the exact derivation and roles here.

The two full dictionary-sweep lists contained none of the four whole phrases as written or uppercase. Exact text searches of the existing notes/scripts found no previous use of the phrases as Eye keys; the old mechanism source note mentioned salakieli generally. Nineteen component-word spellings were already dictionary entries. Their exact completed historical settings were skipped. [Prior-key lookup](../results/developer_passphrases_20261024/PRIOR_KEY_LOOKUP.json).

## Direct AES application to Eye representations

The fixed menu has **56 byte forms**, each tested for nine messages and their concatenation, using both confirmed key/counter pairs and their reversals: **2,240 trials**. Each trial resets the counter; the concatenated case carries it continuously through the joined bytes.

The menu includes all 150 stored 64-bit constants in little- and big-endian order; raw and ASCII digits with and without row digit 5; 3-bit/4-bit most/least-significant packing with zero tail padding; base-five/base-six groups of two or three at every group offset and both digit significances; whole-stream base-five/base-six integers in both byte orders; and trigram-value bytes in full, c0-removed and body-from-16 frames, forward/reversed and shifted by 0, 32 or 33. The source is the pinned canonical message file and the named game-assets receipt, not live game execution.

**Zero outputs were all printable, valid UTF-8, XML, JSON or recognized ZIP/gzip/PNG/SQLite headers.** The maximum printable-byte fraction was 0.524752. The standard two-block AES-128-CTR test vector also passed. Output digests and form-level results remain ignored; no decrypted Eye bulk is committed. [AES receipt](../results/developer_passphrases_20261024/AES_EYE.json). This finite menu does not quantify over arbitrary byte transformations.

## Literal keys and implemented families

[KEYS](../results/developer_passphrases_20261024/KEYS.json) records **177 distinct exact spellings**: **117** from the four known phrases and **60** from eight additional review flags. The four-phrase menu covers original/uppercase/lowercase, words separated by spaces in those cases, concatenated words, individual component words, first 16 bytes in those cases, and both within-pair concatenation orders with/without an intervening space. Exact duplicate strings retain every origin. Each inherited family keeps its own explicit normalization or constructor restrictions; requested spelling does not override the source's domain.

The ordinary menu covers all **51 dictionary implementation groups**: the 13 main keyword/deck families, 16 supplemental implementations, 11 legacy families, ten physical Purho/card variants and Spritz. CRC seed-recipe variants are included under their seed family. Main families use all 1,104 inherited settings plus 552 full-frame counterparts, with direct passphrase, keyed alphabet and keyed plaintext-order usages; English has 27 symbols including SPACE, Finnish 30 including Å/Ä/Ö and SPACE. Supplemental settings keep their original alphabets, frames, reservoirs and keyed constructions. H6's literal syllable rule is separately included as a 52nd group. [Per-family/per-key rows](../results/developer_passphrases_20261024/FAMILY_KEYS.csv) are the expanded Tier 1 ledger, including skips and unsupported constructors.

| Key group | Declared family/key pairs | Newly supported pairs | Supported settings, including H6 |
| --- | ---: | ---: | ---: |
| Four phrases and variants | 6,084 | 5,087 | 158,197 |
| Additional flagged identifiers and variants | 3,120 | 2,979 | 84,198 |
| Total | 9,204 | **8,066** | **242,395** |

Across both groups there were 320,016 declared settings, 8,797 exact historical skips and 311,219 attempted settings. Of the attempts, 68,824 were source-unsupported, including the correction below. Counts represent settings/spellings, not independent effective keys. The 51 ordinary groups produced **zero all-nine valid opening sets**; the opening lengths were 24/24/24/30/30/30/20/20/20. Selected complete diagnostic streams retained invalid positions and were not repaired.

Known-key source comparisons preceded ordinary Eye runs: 1,656 per main run and 151 per supplemental run. The subsequent case-domain audit exercised all 177 spellings against source implementations: 10,134 main, 2,673 supplemental, 1,947 legacy and 1,502 physical-card source round trips passed, with unsupported constructors recorded separately. [Case audit](../results/developer_passphrases_20261024/CASE_DOMAIN_AUDIT.json).

### Paired phrases as two inputs

Both orientations of each supplied phrase pair, nine aligned spelling variants, six declared two-input interpretations and three frames gave **14,472 declarations /12,168 supported settings**. All 12,168 passed supplied-key source round trips before Eye access; 2,304 Gromark/LC4 declarations were unsupported. None yielded an all-nine valid opening set. [Protocol](../results/developer_passphrases_20261024/PAIR_PROTOCOL.json), [results](../results/developer_passphrases_20261024/PAIRS.json).

The six interpretations are independent Chaocipher discs; first-phrase XGAK deck plus second-phrase action bank; plaintext-autokey label book plus primer; Gromark alphabet plus five rank-derived primer digits; LC4 initial grid plus consumed known-plaintext nonce; and a Chameleon key plus 16 phrase bytes reduced modulo 83 as its initialization header. These are declared literal adaptations of existing transitions, not evidence that the developers use them. In particular, the Chameleon IV adaptation is newly declared here. Pair settings are not added to the single-input family/key counts.

### Magician procedures and classic card principles

The inherited **70 magician and 128 classic recipe names** provide 196 names with supported maps, collapsing to **2,359 magician +2,970 classic =5,329 action banks** after inherited aliases, historical-bank handling and unsupported declarations. For each literal key, numeric-mix and columnar rules derive initial 83-card decks. There are 354 key/deck declarations but **270 distinct decks**, none identical to the inherited unkeyed deck menu. Phrase-mixed plaintext alphabets relabel the same set of actions, so they are exact feasibility aliases; selected displays show those alternate labels.

All 83 read slots, before/after reads and both inherited c0 metadata/initial-left-cut frames give **477,691,560 distinct bank/deck/slot/timing/frame settings**. The implementation fully consumes E1 as a necessary condition and would test all nine if E1 completed. **No E1 completed; no decode cap occurred.** This is not 477 million complete nine-message decryptions. The longest matched prefix was 16 ciphertext symbols; a before-move read can infer one fewer letter. The supported recipe/key declaration count is **22,932 core +11,760 flagged =34,692**, with exact bank/deck aliases sharing decisions.

Before Eye execution, 10,624 scalar comparisons checked the native decoder against the unchanged Python decoder on public cut, random, aliased and fixed-site banks, both decks, all slots, timings and frames; 34 complete positive configurations passed. The actual native screen finished in 26.424 seconds. All 200 selected configurations replayed on all nine messages; 1,800 prefix re-encryptions passed and no selected full message appeared. [Protocol](../results/developer_passphrases_20261024/PROCEDURE_PROTOCOL_all.json), [controls](../results/developer_passphrases_20261024/PROCEDURE_CONTROLS.json), [native result](../results/developer_passphrases_20261024/PROCEDURE_NATIVE_all.json), [inspection](../results/developer_passphrases_20261024/PROCEDURE_INSPECTION_all.json).

### H6 and reading scope

The small supplied-key H6 diagnostic retains all legal inverse branches under its inherited 128-path cap. All 177 literal residue configurations completed without caps, generating **3,894 full numeric inverse paths**, all exactly re-encrypted. Its earlier full-dictionary ranking controls remain failures at ranks 148,347 and 487; this run does not repair or regrade that scorer. Numerical syllable fits are not recovered Finnish. [H6 protocol](../results/developer_passphrases_20261024/H6_PROTOCOL.json), [results](../results/developer_passphrases_20261024/H6.json).

Human inspection covered the best full nine-message diagnostic packet for every one of 57 implementation/CRC names (**513 full strings**), three leading packets per paired-input interpretation (**162 full strings**), all **156 distinct selected procedure prefix tuples** including mixed alphabets, and the leading legal branch in each message for the top 12 H6 key packets (**108 full strings**). No sustained coherent Finnish or English appeared across several messages. The full automatic replay menu is larger: 228 ordinary settings/2,052 diagnostics, with 2,052 source-prefix checks over 5,516 symbols; 120 paired settings; and 200 procedure settings. Those counts are not claims that every bulk string was read manually. H6's remaining inverse branches were not all read. Invalid runs were displayed with their length and position retained. [Exact manual selections](../results/developer_passphrases_20261024/MANUAL_REVIEW.json).

## CamelCase inventory

The strict extractor scans both complete executable files for maximal printable ASCII identifier tokens composed entirely of at least three title-case words. It found **715 retail /918 developer /918 union**. [Every strict phrase](../results/developer_passphrases_20261024/CAMELCASE.csv), [definition](../results/developer_passphrases_20261024/CAMELCASE.json). A conventional acronym/single-capital expansion found **1,839 retail /2,362 developer /2,391 union**, including 1,473 entries beyond the strict list. [Supplemental complete list](../results/developer_passphrases_20261024/CAMELCASE_BROAD.csv), [definition](../results/developer_passphrases_20261024/CAMELCASE_BROAD.json). Numeric/mangled alphanumeric tokens are outside these explicitly alphabetic word definitions; type prefixes were not stripped to manufacture phrases.

The four supplied strings are clear passphrase material because they are used as save keys/counters. Eight additional natural-language-looking identifiers were broadly flagged and tested: CanWePickUp, DebugSettingsPetrisDontTouchAndDontMoveToHeader, DirtyPeeNoise, GoNearHome, IsMainThreadForReals, JuhannusDayInJune, PlayToEndAndHide and ConvertEverythingToGold. Their contexts look like APIs, debug admonitions, noise, calendar or animation identifiers; none is authenticated as a secret passphrase. The expanded acronym list supplied no further convincing flag. This is an explicit human classification, not a proof that every identifier is irrelevant.

## Corrections and limits

The initial supplemental control harness routed a nonzero mixed-radix variant to the CRC reference. It failed before that stage read Eye data; routing was corrected, fresh controls passed, and the initial source/log are retained ignored with hashes. [Amendment](../results/developer_passphrases_20261024/PRE_TARGET_AMENDMENT.json).

The post-target source-domain audit found that the old physical Solitaire port assumed uppercase and mapped other characters to its last Finnish-letter count, while the original source rejects lowercase/SPACE. **1,376 core +768 flagged executions were discarded** as unsupported; none had a valid opening set. Only the affected source-eligible rankings were recomputed; historical code/receipts remain unchanged. The final counts and displays exclude those executions. [Correction](../results/developer_passphrases_20261024/SOLITAIRE_DOMAIN_CORRECTION.json).

The pure Spritz setup asserts uppercase, while its unchanged absorption state machine accepts codepoints modulo 83. Requested mixed/lowercase trials are therefore explicitly a **literal-case constructor extension**, independently compared against that state machine for all 177 spellings, not claimed as native uppercase-only source behavior. Uppercase results are unchanged. The diagnostic assertion failure is preserved. [Amendment](../results/developer_passphrases_20261024/SPRITZ_CASE_AMENDMENT.json), [all-spelling controls](../results/developer_passphrases_20261024/SPRITZ_LITERAL_CASE_CONTROLS.json).

A paired-output renderer stopped on an invalid None only after all controls passed and the first Eye opening packet was scored; the renderer was corrected to preserve the invalid stop. No cipher or ranking rule changed. A metadata-only count check later omitted a zero field for the flagged group; using an explicit zero default reconciled the counts without rerunning cipher trials. Initial default-sandbox shell initialization and public package access failed; explicit approved PowerShell and public PyPI subsequently worked. No automatic approval review rejected an action.

No private fixture or historical answer was accessed. No game process, Steam login, login-dependent download, contact or external post occurred. Public packages were downloaded into the ignored task venv. Save checks were the sole authorized personal-data access and retained only boolean XML results. All historical research scripts/receipts remain unchanged; the sparse width-one proposal remains retired.

## Reproduction and retained artifacts

[Manifest](../results/developer_passphrases_20261024/MANIFEST.json) pins exact public input/source files, both executable hashes through the scheme receipt, dependencies, source versions and the ignored generated tree. No executable bytes, save contents, venv, compiled program or bulk text is committed. The complete per-file generated manifest is itself ignored and pinned by hash/size. Python 3.12.10 uses numpy 2.5.4, numba 0.68.0, llvmlite 0.50.0, pycryptodome 4.2.0, capstone 5.0.9 and pefile 2024.8.26; the manifest records the precise interpreter/platform. Native compilation uses LLVM clang++ 21.1.8. The public procedure-control seed is 2026102451; the H6 numerical control seed is 2026102452. Literal target runs are deterministic.

The scripts retain this run's hard deadline intentionally; a later execution requires new owner/orchestrator direction and a newly declared time window. With the task venv activated, these are the exact stage commands, each subject to the external cap or its explicit stage guard:

~~~powershell
$env:NUMBA_CACHE_DIR = Join-Path (Get-Location) 'results/developer_passphrases_20261024/generated/numba_cache'
python scripts/developer_passphrases_20261024.py prepare --timeout 60
python scripts/developer_passphrases_20261024.py static --timeout 300
python scripts/developer_passphrases_runner_20261024.py main --group core --seconds 3300
python scripts/developer_passphrases_runner_20261024.py main --group flagged --seconds 3300
python scripts/developer_passphrases_runner_20261024.py extra --group core --seconds 3300
python scripts/developer_passphrases_runner_20261024.py extra --group flagged --seconds 3300
python scripts/developer_passphrases_audit_20261024.py
python scripts/developer_passphrases_runner_20261024.py pairs --group core --seconds 600
python scripts/developer_passphrases_runner_20261024.py h6 --group all --seconds 600
python scripts/developer_passphrases_runner_20261024.py inspect --group all --seconds 600
& 'C:/Program Files/LLVM/bin/clang++.exe' -O3 -std=c++17 scripts/developer_passphrase_procedures_20261024.cpp -o results/developer_passphrases_20261024/generated/procedures.exe
python scripts/developer_passphrase_procedures_20261024.py controls --group all --timeout 600
python scripts/developer_passphrase_procedures_20261024.py prepare --group all --timeout 600
python scripts/developer_passphrase_native_runner_20261024.py --group all --seconds 3300
python scripts/developer_passphrase_procedures_20261024.py inspect --group all --timeout 600
python scripts/developer_passphrase_catalog_20261024.py
python scripts/developer_passphrase_totals_20261024.py
python scripts/developer_passphrase_finalize_20261024.py
~~~

The corrected physical-Solitaire domain guard makes a fresh supplemental run reject the invalid constructors before decryption; original receipts plus the correction preserve this run's actual history. A [closeout bookkeeping amendment](../results/developer_passphrases_20261024/CLOSEOUT_SOURCE_AMENDMENT.json) distinguishes those constructor rejects from historical skips and prevents the totals script from subtracting them twice on regeneration. No target cipher trial was rerun for this metadata change. Manual selections/verdicts require reading and are not automatically regenerated by cipher scripts. The audit/catalog/totals/manifest stages have internal caps of 600/60/600/120 seconds; every executed child command also had a tool timeout. Main/native wrappers temporarily inhibit idle sleep and restore it in finally; persistent power settings are unchanged.

Final research-map build/test, staged artifact-budget check and Git checks are recorded in [closeout](../results/developer_passphrases_20261024/CLOSEOUT.json). Stop after documentation, commit and push.

Single proposed next agent-only task: **Compare these phrases and their save call sites in the already-local October 2020 executables to establish which predate the Eye puzzle.** This provenance question requires new owner/orchestrator direction; it is not started in this run.
