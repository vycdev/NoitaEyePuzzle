# Keyword card book and crib-derived affine actions58

Status: preflight; no actual58 ciphertext access or candidate result yet.
Root owns this note, scripts/tier1_keyword_book_affine.py and
results/tier1_keyword_book_affine_20261016/. No concurrent implementation.
Local screen budget ends2026-10-16 11:05UTC; actual cap300s. Global hard
deadline October17 05:46:59UTC is unchanged. Tier1 exact crib propagation,
not a fitted-key optimizer; zero blind/planted recovery-gate credit.

## Hypothesis, non-overlap and predictions

A lore keyword fixes the nonlinear initial ordering of83 card identities;
small plaintext letters select independent affine POSITION actions.27/54
assumed card labels themselves were affine coordinates. Their numerical-gap
contradictions do not transfer through a nonaffine card book.29 used known
books but inverse-J actions. The October11 multiplicative plaintext-autokey
trial used these eight numeric books with fixed linked a,b actions and a
c0-derived reset;58 independently derives a_p,b_p and a common rho. No source,
punctuation, framing or fitted-solver expansion is introduced.

Exactly eight literal words, in this order: LUMIKKI, KOLMISILMÄ, NOITA, SAMPO,
KALEVALA, VÄINÄMÖINEN, ILMARINEN, LOUHI. NFC-uppercase; B is stable-unique
[ord(ch) mod83 for ch in word], followed by unused0..82 in numerical order.
The keyword need not belong to the plaintext inventory. This is a guessed
key recipe, not attributed Noita code. No CRC/RNG/dictionary expansion.

Deduplicate B under affine INPUT reindexing before actual trials. For
u=B^-1(0),v=B^-1(1), canonical B*(x)=B(u+(v-u)*x) mod83. If
B2(x)=B1(s*x+t), actions transform as a2=a1,b2=b1/s,rho2=(rho1-t)/s.
An identity canonical book is the already tested raw-label family; do not
rerun it. Record all literal aliases and each representative's full book.

The four retained memberships/orders are EN27 A..Z+SPACE, FI30 A..Z+ÅÄÖ+SPACE,
EN31 A..Z+SPACE+.,!?, FI34 A..Z+ÅÄÖ+SPACE+.,!?.83 is NOT plaintext size.
Let D0(x)=B(x+rho); each active letter p has T_p(x)=a_p*x+b_p over F83,
a_p!=0, b_p!=0 and b_p distinct. Compose D <- D o T_p, then emit D(0).
Equivalently alpha0=1,beta0=rho; beta'=beta+alpha*b_p,alpha'=alpha*a_p,
C=B(beta'). Transform y=B^-1(C) BEFORE taking differences. Exact27 log-gap
equations over F2/F41 recover active actions and rho if full-rank/consistent.
No inactive action is filled. At an unmapped b during decoding, halt before
updating. Plaintext is uppercase with the fixed L/S preprocessing below.

c0 is discarded metadata; c1 begins text; header15 is text and carries into
body c16. Same B/actions/rho resets each message. Nonzero gaps imply no adjacent
TEXT repeats. Conditional isomorphs are B o affine o B^-1; neither equal
plaintext nor all observed isomorphs/common deck states follow automatically.
c0 boundaries, flatness and mod101 remain unexplained. No statistical claim.

Use exactly54's24 retained current-English tablet first98-character models,
including their source hashes/origins and L/S formats. L removes everything
except A..Z/ÅÄÖ after NFC-uppercase; S additionally preserves collapsed spaces;
literal backslash+n is SPACE. They have October entity-reference provenance,
not verified October wording. No new source offset/concatenation/quote/window.
The17 old full-rank sources retain their source-only rank. The three rank
failures remain untested UNCLEAR. Four formerly skipped raw-label prefix
contradictions do NOT transfer through B; check their source-only ranks first.
53's underidentified greetings remain stopped. Deduplicate inventory aliases.

Before actual access require four public given-key cases using firstfour
ready source models, seeds58300..58303 and four different starter books.
Recover every active a,b and rho exactly, read the unchanged normalized
uncribbed tail "THESE ARE THE SECRETS" twice, and compare literal83-card
and scalar states/ordinary reencryption. Also check affine-book equivalence,
both CRT fields, nonzero/distinct b, inactive-action stopping, header carry,
Unicode book rules and forced collision detection. These are implementation
and usefulness controls, not fresh blinded recovery or language evidence.

Only full-active-rank sources proceed. A contradiction or forced b collision
closes that exact combination. A fit must be checked across every shared
opening member, then allnine continuations decoded only under known actions.
Mask E1's full98 source characters and transferred shared prefixes; do not
count supplied text as SIGNAL. Reencrypt each identified prefix with literal
cards and scalar states. Credible readable uncribbed FI/EN supplies SIGNAL
and triggers immediate Tier2 notice; isolated words/short prefixes do not.
Store/check contradiction certificates; no claim against arbitrary books,
other source text, reset rules or GAK/XGAK families. Do not expand after failure.

## Exact input allowlist

Instructions/IDEAS/map and notes/{LETTER_AFFINE_LOG_PREFLIGHT_20261015,
RECORDED_INVERSE_BOOKS_PREFLIGHT_20261015,TABLET_AFFINE_PREFLIGHT_20261016,
GREETING_AFFINE_PREFLIGHT_20261016}.md; already read41 books function and
October11 ledger entry. The read-only non-overlap helper owned no files and
read only these notes/ledger/map; no independent Tier2 review is needed.

- scripts/tier1_letter_affine_logs.py,21484B,SHA256
  134e74e76230e0e9f9de02fcbd85a59f5c94c3e5bf47bd757b8d263dbfa4e4cd;
  import pure arithmetic/model functions only, never old actual/controls.
- results/tier1_tablet_affine_20261016/{MANIFEST,PREPARE,MODEL_METADATA}.json,
  metadata only, and generated/MODELS.json,19534B,SHA256
  d6943f7b1578e6d877ed3febf1ca10db9878b0c264dd272069b77a02aec1ce86.
  Reuse the fixed source pack; no CSV/WAK/raw/result-tree scan.
- data/derived/messages.json,834847B,SHA256
  b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08,
  ONLY after book/rank preparation and new controls pass. Allnine exposed.

No private fixture/scratch/truth, run_all, retired P83 catalog, broad search,
download/login, external contact/posting or new thread. Bulk source/candidate
traces ignored under generated/, compact scripts/receipts/manifests retained.
No freeze, independent reviewer or new research-map node for this Tier1.

Preparation correction, before controls or ciphertext:54's four formerly
skipped models omit historical source_ranks. The original driver assumed the
field existed and exited. Preserve its executed bytes/error; a separate
scripts/keyword_book_affine_prepare_adapter.py computes those fresh source-only
ranks as planned and compares historical ranks only when present. The adapter
owns this same result path and adds no scientific settings. No actual attempt
or control completed under the failed reader. Use the adapter for regeneration.

Second input-schema correction: after controls passed, the driver read the
hash-verified canonical JSON but expected a list instead of its name-keyed
dictionary. It exited before any candidate trial. Preserve both executed
sources, original ACTUAL_STARTED and PAYLOAD_SCHEMA_ERROR.json. A separate
scripts/keyword_book_affine_payload_adapter.py only wraps the name/value pairs
in fixed canonical order as list rows; no values/model/settings change. It
retains the initial started receipt and records the retry separately. This
is one experiment menu, not two candidate batches or independent evidence.

## Outcome

Completed at10:15:34UTC in0.468s after the two recorded input-reader repairs.
All eight literal books are distinct nonaffine input classes. Of24 unchanged
long sources,20 have full active rank; T007/T008/T009/T021 remain underidentified
and untested. T008 is the newly checked rank failure among the four formerly
skipped sources. T014/T016/T024 newly pass the source-only rank gate. No old
raw-label cipher contradiction was transferred through a nonlinear book.

Four public controls recover every active action/rho and their36/43/36/43
uncribbed tail characters exactly (158 combined), stop at an inactive letter,
and verify the affine-book alias transformation.609 assertions include550
literal83-card state comparisons. These are given-key propagation checks,
not blind recovery and not Eye plaintext.

All160 word/source combinations have F2 contradictions, with first witnesses
atc8..c45.640 small-membership aliases are not640 independent tests. None
reaches a consistent key, shared-member continuation or reading stage. Zero
outputs, uncribbed characters, completed full-inventory keys or free entries.
The root check verifies all160 witnesses/968 terms using source-letter counts,
pinned actual wire pairs, inverse books and direct gap-product multiplication,
without a log table or linear solver. Each source coefficient combination is
even but its transformed gap product is a nonsquare. This checks the saved
certificates, not a second candidate run or independent Tier2 review.

Tier1 result NOTHING only for these eight complete books,20 source openings,
four small memberships and the declared action/reset/framing assumptions.
Other initial books, sources, nonaffine letter actions and header handling
remain open. No SIGNAL, selection/p-value or novelty claim. Do not expand this
literal book/source menu after the negative result.

Use Python3.12 standard library and exact pinned27/54 inputs. Fresh-path
regeneration invokes scripts/keyword_book_affine_payload_adapter.py with
prepare, controls, actual, manifest, each with --out FRESH_OWNED_RESULTS_PATH;
the historical error receipts pin its two preserved dependencies. Original
deadline guards remain in effect. ROOT_CHECK.json is reproducible with
scripts/check_keyword_book_affine_receipts.py after binding OUT to that fresh
result path. MAIN manifest plus SUPPLEMENT_MANIFEST pin the source adapters,
original errors, root check and ignored bulk packets. No rerun is needed here.
