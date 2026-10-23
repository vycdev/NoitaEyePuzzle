# Research sources and evidentiary status

## October 23: headless world-seed tools

The owner's eyes-as-seed screen pins [TwoAbove/Noitool](https://github.com/TwoAbove/noita-tools/tree/c714ca373b93c6bf442d0aafe9de91d7388039aa), [Lymm37/Telescope](https://github.com/Lymm37/noita-telescope/tree/9e8b8a085649115630225b1b74563f91a53c02b4), [Binoculars web](https://github.com/chillie-ilya/lymms-binoculars-web/tree/e3517488b5780133bc5c9015c0565239cb5ffe5b) and [the original Binoculars Python script](https://gitlab.com/realgonzogames/lymms-binoculars/-/tree/96e233eccdb6738485cd17f0f7ad6a498501643d). Noitool and Telescope are MIT-licensed; the two Binoculars repositories do not state a license in their checked files, and their source is retained only locally. The latter viewers predict Eye placement over a fixed biome mask rather than producing seed-dependent terrain.

Noitool supplies published seed-123 recipe, perk, shop and biome-modifier vectors and a seed-1674055821 pixel-scene selector vector. Telescope reproduces these selected outputs after matching shop traversal order, and the Eye viewers reproduce Binoculars' published five-message overlap at seed239847392. Its coordinate RNG disagrees with two inherited provider vectors that Noitool and the repository's [native port](../scripts/noita_native_rng.py) reproduce. These are community implementations and provider tests, not authenticated live-engine or October2020 validation. The [screen report](EYES_AS_SEED_20261023.md) and [toolchain receipt](../results/eyes_as_seed_20261023/TOOLCHAIN.json) retain exact coverage, discrepancies and headless adaptations.

## October16: swap-or-not source for literal screen108

[Hoang, Morris and Rogaway](https://arxiv.org/abs/1208.1176v2), generalized
domain Fig3, supplies the reflection-pair shuffle.108's mandatory head swap,
word hash and letter-action use are our adaptation, with no Noita attribution
or transfer of the paper's security claims. [Exact rule and negative result](SWAP_OR_NOT_LITERAL_20261016.md).

## October16: community method selection65

Status: bounded read-only source/overlap selection,0 actual ciphertext trials.
Root owns this section and results/community_method_selection_20261016/.
No downloaded program was executed, imported or ported.

[Azertinv's fuzzer](https://github.com/Azertinv/cipher_fuzzer) constructs and
scores synthetic cipher compositions; its README does not provide a recovered
Eye key. This is a mechanism search, not a ready decryption method.

[trapperl's findings](https://github.com/trapperl/noita-eye-puzzle/blob/main/FINDINGS.md)
describe fixed-depth insertion as a remaining candidate. Their correction
distinguishes one observed sibling re-match rate from a mechanism mean. Their
naive CP-SAT attempt reports an underdetermined short synthetic solution and
failure to solve three longer messages within600s. These exploratory simulation
claims are not universal exclusions of every deck cipher. The mechanism is
already the source cited by our insertion theorem; no solver was rerun.

The [repository README](https://github.com/trapperl/noita-eye-puzzle) uses
broader exclusion wording than its detailed scope. We do not adopt a claim
that only one cipher shape is possible. No new developer hint was found.

Access: these are observed public URLs, not newly pinned GitHub HEADs. The
hansborr page returned a shell without reviewed body content; a harness
directory request failed. No current-revision/content claim follows for either.
No login, private inputs, posting, bulk archive or research-map entry.

The next actionable change is local: the existing insertion owner theorem
also fixes the side of every first-occurrence read. Exact30/31 source inspection
shows their linear systems omit known-plaintext owner equalities. A fresh
Tier1 propagation screen66 can test that additional information without an
unknown-key optimizer or resuming31's capped source sweep. This is not a claim
that the invariant is new to the community.

## October16: bounded community implementation selection61

Status: completed source suitability/duplicate check;0 new cipher experiments.
Root owns this section and results/aki_source_suitability_20261016/. Three
read-only Luna selectors owned no files and read only instructions, IDEAS/map,
the phase summary and named linked method/lore notes. No concurrent implementation.
Creative declared constructions do not require a developer hint; missing
provenance alone was not treated as a prohibition on experimentation.

Aki's [cube cipher](https://git.ignore.pl/noita-eyes/tree/cube/cipher.lua)
uses24 symbols, merging j/i and v/u. Its
[rotation implementation](https://git.ignore.pl/noita-eyes/tree/cube/init.lua)
enumerates the24 orientations, including identity. The published form cannot
emit83 distinct symbols. Other cube constructions are not excluded; no
unspecified larger alphabet or geometric adaptation was invented or executed.

The generic [Wadsworth wheel code](https://git.ignore.pl/noita-eyes/tree/wadsworth/init.lua)
advances a shared offset to the next input symbol, using a whole turn on a
repeat. A proposed small input ring of N<=34 against an83-position output
ring has advances1..N. An A-B-A output needs two positive advances summing
to83, impossible when2N<83. Existing Eye A-B-A observations therefore preclude
this small-wheel adaptation for every ring order/alignment. This reuses the
known positive-increment obstruction; it is not another input run or a new
discovery. The historical82/83 literal-wheel results retain their own scope.

The [25-cell automaton](https://git.ignore.pl/noita-eyes/tree/automaton/init.lua),
[wrapper](https://git.ignore.pl/noita-eyes/tree/machine.lua) and
[trigram reader](https://git.ignore.pl/noita-eyes/tree/reading/trigrams.lua)
give the same five moves and3/19/3 tap cycle already represented by map node
aki-25cell-machine. Its named whole-Kalevala tests remain closed; arbitrary
text/changed mechanisms are not thereby excluded. No old run was repeated.

Other selectors: a proposed fixed-slot star-swap can reach at mostN+1<=35
card identities, below the already recorded56 in E1, so no test. A proposed
word-seeded permutation per plaintext letter is the existing October11
"Independent letter-seeded GAK shuffles" trial, not a new candidate. The
header-keyed Chaocipher remains deferred on research-direction grounds.
No fresh small-key mechanism was selected by this bounded ideation pass.

Access limits: pinned raw cube fetches/API heads were unavailable. Readable
Cgit pages supply observed blob identifiers, not newly computed file hashes
or a verified current GitHub HEAD. The October12 evening-analysis article is
already in23 and claims no decipherment; it was not counted as new evidence.
No code execution, package/media download, ciphertext access, developer quote,
Steam/Discord login, external post or new research-map entry. Source receipt
retains exact URLs/observed identifiers and scopes; no global freshness claim.

## October 9: Lymm's formal source already covers two local theory points

The July 31 commit
[`184bea7`](https://github.com/Lymm37/eye-messages/tree/184bea7e633e8cddd46ad56fa51bc9969d5c0da8)
contains a formalization not cited in our earlier wiki-based reviews. Root and
an independent reviewer inspected five exact files and verified their captured
hashes. We did not compile Lean or execute the downloaded sources. The
[source manifest](../results/lymm_formal_source_review_v1/SOURCES.json) records
file identities and acquisition commands; the
[review](../results/lymm_formal_source_review_v1/REVIEW.json) records the limits.

`Cipher.perfect_implies_coherent_of_stateTransitionReversible` assumes finite
state and ciphertext sets, bijective transitions for every plaintext symbol,
and universal perfect isomorphism. It concludes coherent perfect isomorphism
**without transitivity**. `Cipher.coherent_has_XGAK_realization` then constructs
a deck representation preserving every state's behavior. These are statements
in the pinned [transition source](https://github.com/Lymm37/eye-messages/blob/184bea7e633e8cddd46ad56fa51bc9969d5c0da8/isomorphic-ciphers-lean/IsomorphicCipher/XGAK/TransitionReversible.lean)
and [representation source](https://github.com/Lymm37/eye-messages/blob/184bea7e633e8cddd46ad56fa51bc9969d5c0da8/isomorphic-ciphers-lean/IsomorphicCipher/XGAK/Representation.lean).
Our transitive finite-machine classifier remains a checked implementation with
a narrower domain; its representation conclusion is not new to this source.
Neither theorem recovers unknown actions from Eye ciphertext, and similar
ciphertext passages do not establish the universal premise.

The [non-associativity module](https://github.com/Lymm37/eye-messages/blob/184bea7e633e8cddd46ad56fa51bc9969d5c0da8/isomorphic-ciphers-lean/IsomorphicCipher/Beyond/NonAssociativity.lean)
explicitly distinguishes an element's left inverse from the stronger law
`leftInv(q) * (q * x) = x` for every state. Its obstruction assumes that law,
the stated nonassociating triple, and the necessary elements in the plaintext
map. Our eight-element counterexample fails the stronger law: it refutes the
cited wiki's broader wording, **not this formal theorem**. The caveat therefore
was already present in the author's work before our October 8 review. Keep the
explicit local example and frozen receipts, but do not present the missing-law
observation as a newly discovered community gap. The old issue draft is
**superseded; do not send**. No external posting occurred.

Finally, the [coalescence module](https://github.com/Lymm37/eye-messages/blob/184bea7e633e8cddd46ad56fa51bc9969d5c0da8/isomorphic-ciphers-lean/IsomorphicCipher/Beyond/Coalescence.lean)
restricts two states merging under the **same plaintext action**: unequal
outputs on that step must be absent from every common continuation. It does
not infer that action or merge from matching ciphertext. No independently
applicable Eye constraint, key, plaintext, or recovery procedure follows from
this source pass. No new theory branch or synthetic solver gate was opened.

## October 9: scope of a published successful chaining solver

The [pinned workbench's GCTAK gate](https://github.com/hansborr/noita-eye-puzzle-scratchpad/blob/9751313b6a68758e5f033689014514b88bf0bc7f/src/attack/gak_attack/mod.rs)
defaults to groups of order 6 and 8, three plaintext symbols and forty repeats
of a twelve-symbol phrase. Its solver receives the phrase length and group
order. These are useful synthetic controls; their success does not establish
recovery for unknown Eye content. We inspected source, not a rerun of its tests.

The [completion routine](https://github.com/hansborr/noita-eye-puzzle-scratchpad/blob/9751313b6a68758e5f033689014514b88bf0bc7f/src/attack/gak_attack/solver/mod.rs#L599)
adds only observed transition edges and retains only complete action maps.
For any regular group action on N states, distinct plaintext actions have
disjoint edge sets: different group elements cannot send the same state to
the same successor. Thus m complete true action maps require at least m*N
distinct observed transitions. For N=83 and m=27 that is **2,241**, exceeding
our 906-transition benchmark even if its eight initial states supplied extra
edges. This prevents using that procedure unchanged for full-map recovery;
it does not exclude the cipher or algorithms that infer unobserved edges.

The separate hidden-state module targets four cards and a three-state rotor.
The separate Lymm deck interface **does** support 83 cards and 26 plaintext
letters, but requires known plaintext. Those scopes must remain distinct.
Root and an independent reviewer checked the six named files; sibling solver
implementations and success rates were not comprehensively audited. No Eye
recovery, new calibration or solver tuning followed. The
[scope receipt](../results/community_gctak_scope_v1/REVIEW.json) pins all six
sources and provides verification/fetch commands; source copies stay ignored.

## Initial source catalogue

Accessed 2026-10-01. Exact snapshots and hashes are in `data/raw/manifest.json`.

| Source | Use | Status |
|---|---|---|
| [Noita wiki, Eye Messages](https://noita.wiki.gg/wiki/Eye_Messages?oldid=84130) | Overview, reading convention, pointers, example coordinates | Community synthesis; cipher deductions require testing |
| [Xkeeper integer decoder](https://gist.github.com/Xkeeper0/a6eda18571ef889be291822c400cc6c8) | Nine constant groups, base-7 storage | Original reverse-engineering artifact; game binary not independently audited |
| [ngraham source repository](https://github.com/ngraham20/NoitaCryptographyResearch/tree/901123781c8af9a164bd71bda082391933611162) | Orientation JSON, numeric CSV | Original research artifact, exact cross-check performed |
| [Original Eye Messages introduction](https://docs.google.com/document/d/1s6gxrc1iLJ78iFfqC2d4qpB9_r_c5U5KwoHVYFFrjy0/edit) | Mechanics, transcriptions, reverse-engineering links | First-party community documentation, last substantial update 2021-03-25 |
| [Toboter progress](https://docs.google.com/document/d/1XMNXktCoSabnFWZf9rJFoaKMzsA1bbv7x1Xh9tXkKYk/edit) | Failed attempts, proposed constraints, group models | Accumulated research notes, not proof of every deduction |
| [CodeWarrior0 analytical overview](https://docs.google.com/document/d/1QeagH8TklJsd8iribMtT5LIRL91laOUU_tFcVl7OOqA/edit) | Classical cipher tests, counterexamples, gap statistics | First-party analysis to independently reproduce |
| [Lymm alignments](https://docs.google.com/document/d/12sCi3OrTuy4PPcu3zUykue7suHvAPyK-uFKcm8Rp4Go/edit) | Repeated equality patterns | Candidate correspondences; identical plaintext is an assumption |
| [Capybar research](https://docs.google.com/document/d/1CT4VW_A20peJBt49F93sQEbnrYogcnO_igvjAtzYpyo/edit) | Period-14 lead, diamond and other failed encodings | First-party negative results and speculation |
| [Isomorphism in classical ciphers](https://docs.google.com/document/d/1a4uOf7SkXEPCROEi1iHzU5Lbr3zMbtOqSq_J5c4kyOw/edit) | What equality-pattern matches imply | First-party explanatory analysis |
| [Ninji function](https://paste.wuffs.org/210324.183539.aez2chwf) | Hardcoded arrays and base-7 decoding | Original published decompilation; constants checked against PHP, not against an authenticated binary |
| [mvelzel research, pinned](https://github.com/mvelzel/eye-vibe/blob/0ba8ca9ed4660d74f68abafa3e4743935222e885/README.md) | CRC, greedy packing and mod101 leads | First-party leads reproduced independently here; broader claims not adopted |
| [CRC catalogue](https://reveng.sourceforge.io/crc-catalogue/17plus.htm#crc.cat.crc-32-bzip2) | BZIP2 parameters and check vector | Primary technical reference; downloaded exact bytes |
| [Glyph lore](https://noita.wiki.gg/wiki/Glyphs), [Emerald Tablet](https://noita.wiki.gg/wiki/Emerald_Tablet) | Related writing systems and candidate phrase context | Community transcriptions; neither supplies an eye decoder |

Recent [GarethLowe research](https://github.com/GarethLowe/Noita-Eyes) and
[hansborr workbench](https://github.com/hansborr/noita-eye-puzzle-scratchpad)
were inspected as leads. Their broad deductions are not adopted as facts.
In particular, zero doubled ciphertext does not prove a unique state machine,
and an absent symbol-to-letter table in a game decoder does not prove
cryptanalysis impossible. No reproducible public decryption was located.

At the initial October 1 checkpoint, developer-confirmation claims about
plaintext or solvability conflicted among secondary sources. The later
[video caption review](VIDEO_WRITTEN_SOURCES.md#october-9-full-caption-track-obtained-and-reviewed)
finds a clip presented as a developer interview containing confirmation of a
meaningful message, but no cipher instruction or solvability guarantee. The original interview and
speaker identity were not independently authenticated. The reported disassembly
concerns the rendering function; it does not constitute a full audit of all
game mechanics or all versions.

## Continued full-solve sources and local evidence

Five further reports from the same pinned mvelzel commit are archived:
`mvelzel_current_state.md`, `mvelzel_next_actions.md`,
`mvelzel_factoradic_headers.md`, `mvelzel_marker_bwt.md` and
`mvelzel_final_row_record.md`. Their factoradic finite counts, cyclic BWT
output, clean-loop anchors and two-phase equality signatures were recomputed
with new code here. The interpretations remain hypotheses; their discovery
selection is not calibrated by the finite conditional enumeration.
The GitHub commits API confirmed this repository's current head is still
`0ba8ca9ed4660d74f68abafa3e4743935222e885`, dated2026-07-31.

Local installation version metadata is
`9dbd52ced019a643169a2db02f46c77f8766c6e5`, branch `master`.
The installed executable contains `.detour` sections. A later cached-depot
audit matches every byte/chunk of the three named installed files to their
recorded SHA1/size; no Valve signature is available in those cached records.
Its SHA-256 is
`808d2a0ab51ea0b46e9ad2aeb3327a4b0ce3feae04f32ba26326bf585b5779bd`.
Fresh static audit locates all150 low-word instructions in canonical order
and all146 explicit nonzero high/low pairs. CPU-only emulation of the
constant-construction region reproduces all150 complete words in27 runs.
The sole substituted function is bounded `std::vector::push_back`; all other
external targets abort. The game process is never started.

The local WAK has14,745 entries, SHA-256
`c95a0c01a55ec29267afef6bbec8a0cae0ba2b350638e2203674ed4dfb9227c3`.
The seven literal keyword misses are narrowly scoped. Of146 unique packed
words, only integer140 occurs (twice); no nonzero-high full payload word hits.
Neither result proves there are no encoded or indirect clues.

Implementation references: [original WAK reader](https://github.com/zatherz/wpak/blob/master/wak.lua),
[Capstone API](https://www.capstone-engine.org/lang_python.html),
[Unicorn API](https://www.unicorn-engine.org/docs/tutorial.html).
Installed distributions: Capstone5.0.9 (binding API reports5.0.7), Unicorn2.1.4.
No game executable or archive is distributed with this repository.

The [cached-manifest audit](MECHANISM_SOURCES.md) records depot881101,
manifest1707227655636660075, created2025-01-25. Release EXE15/15 chunks,
developer EXE17/17 and WAK52/52 match. The parser's primary format sources
are pinned SteamKit and ValvePython schemas linked there. Empty signature
sections prevent cryptographic provenance claims. Public manifest history
agrees on identity/date but does not independently supply file hashes.
Petri's MemoBinTester and CombinatorialsAbstractGame implementations were
also inspected as operation leads; neither selects an Eye-facing cipher.

The [primary Finnish Grimm anthology](https://www.gutenberg.org/ebooks/45046)
is now archived as `gutenberg_45046_finnish.txt`. Its literal title page names
J. A. Hahnsson's Finnish translation and Helsinki1876; Gutenberg lists its
release as2014-03-01 and current update as2024-10-24. The539,923-byte current
snapshot has SHA256 `b386d3d4aefce523a7e35f6401dce9441b0c4825234516b0d1bbeb3b2ab6bab2`.
Its exact bytes are not asserted to predate2020 or to have been used by the
Eye author. The [corrected source proof](LUMIKKI_ALIGNMENT.md) tests the
literal Lumikki heading-to-next-story span under declared character framing.
It uses only14 conditional character equalities and no reset/prefix premise;
it does not turn the retrospective CRC word association into a cipher key.
The later [whole-archive screen](WHOLE_FINNISH_SOURCE.md) covers every
contiguous source offset under four fixed normalizations, including paratext.
Its separate common-reset/prefix premise and forty corrected suffix character
equalities reject all 152 initially supported first-trio assignments. This
finite result supplies neither an author-selected source nor a general
Finnish-language exclusion.

## Readable creator testimony, checked2026-10-01

On23 February2024, the [Hempuli forum account](https://forums.somethingawful.com/showthread.php?goto=post&postid=537966622)
described independently added developer secrets. He assigned the Sun quest
to himself and the Metal Egg quest to Antti; the two programmers added the
Cauldron and Eyes. He said he did not know the Eye method or content. The
post does not identify either programmer's individual puzzle. A
[follow-up](https://forums.somethingawful.com/showthread.php?goto=post&postid=537979767)
discourages expecting disclosure. The same account
[previously identified itself as Baba Is You's creator and linked hempuli.com](https://forums.somethingawful.com/showthread.php?goto=post&postid=533634155).
This is longstanding creator self-identification, rather than independent
platform authentication. The testimony supplies no generator, key or
solvability guarantee, and is independent of the then-unreviewed video narration.
Root independently reads the ownership and follow-up posts on
[thread page190](https://forums.somethingawful.com/showthread.php?noseen=0&pagenumber=190&perpage=40&threadid=3899511);
the reviewer checks all three stable post IDs against public HTML.

## Bounded primary operation archaeology, checked2026-10-02

[Author operation notes](AUTHOR_OPERATION_LEADS.md) preserve a dated Petri
Purho checksum implementation and its exact primary revision, source hash,
API defaults and indexed-callsite limits. Its literal nonempty default emits
32 characters from94 possible values after processing the whole input; no
Eye body has that length. No inspected caller selects a compatible Eye
configuration. This is authored background rather than an Eye-facing
instruction, generator attribution or decoder. The operation is not adapted
to83 states or panel lengths and no new Eye parameter scan is performed.

## Museum design archive, checked2026-10-09

[Kultima, Ojanen and Nylund's primary study](https://acris.aalto.fi/ws/portalfiles/portal/165507727/06_-_Kultima_et_al_-_Noita.pdf)
describes developer materials donated to the Finnish Museum of Games in May2021.
Figure3 (PDF page13, printed168) reproduces a lore brainstorm mentioning
encryption and leaderboards. Root and an independent reviewer inspected the
image: it gives no cipher operation, Eye-specific mapping or composition date.
The donation date does not date the note or the Eye cipher. The paper also
describes incomplete coverage and withheld design histories for some secrets.

A bounded public catalogue search found no Eye-authoring record; this does not
establish absence or denied access. Preserve the archive as a provenance lead,
without deriving a key from the brainstorm. The [receipt and reproduction
instructions](../results/museum_design_source_v1/SOURCE_REVIEW.json) pin the
locally held PDF and figure; neither is redistributed in Git.

## October 9: partial GAK feasibility requires a separate decoder check

The previously unavailable [partial-action solver](https://github.com/mvelzel/eye-vibe/blob/0ba8ca9ed4660d74f68abafa3e4743935222e885/src/eye_mystery/partially_known_arbitrary_state_gak.py)
has now been read at the existing pinned revision. It accepts known action IDs
and unknown schedule entries, sharing action permutations across independently
chosen initial decks. It does not accept the aligned equality partitions
directly. Encoding those relations would require constraints on unknown action
IDs, with no inferred cross-time letter identities. The fixed-hold/common-base
premise that justified the partitions would still need to be enforced separately.

There is another necessary distinction when importing this tool. Its
[completion helper](https://github.com/mvelzel/eye-vibe/blob/0ba8ca9ed4660d74f68abafa3e4743935222e885/src/eye_mystery/arbitrary_state_sparse_gak.py)
returns pullback arrays Q, and its [replay helper](https://github.com/mvelzel/eye-vibe/blob/0ba8ca9ed4660d74f68abafa3e4743935222e885/src/eye_mystery/arbitrary_gak_sat.py)
uses `new_deck[j] = old_deck[Q[j]]`, emitting the new top card. With distinct
cards and a known state, the next plaintext action is identifiable **if and
only if all action readout positions Q_i[0] are distinct**. This applies to
every deck and every action-permutation family, assuming all input strings
are allowed. Distinct positions suffice because their cards differ. If two
positions coincide, changing only the final action of any word between that
pair leaves its entire ciphertext unchanged.

The inspected solver and helpers enforce individual permutations and forward
replay, but not this cross-action condition. For example, distinct pullbacks
`Q0=[1,0,2]` and `Q1=[1,2,0]`, starting with deck `[0,1,2]`, send both
`000000` and `000001` to `101010`. The collision even has no adjacent repeats.
The [literal replay receipt](../results/partial_gak_source_review_v1/EXAMPLE_RESULT.json)
checks those explicit inputs; no downloaded code or solver was executed.

Permutation direction matters. The solver's internal functions map **old
positions to new positions**, so they need distinct true preimages of zero.
Completion inverts those maps into Q. Distinct forward images at zero, or
distinct `Q_i.index(0)`, is the wrong check; this example passes that incorrect
test. Free inverse-function values are also insufficient for unobserved actions
unless tied to actual preimages and preserved during completion.

This is an elementary decoder contract, not a claimed community discovery or
a bug report. The original helper describes feasibility rather than unique
key or plaintext recovery. A future adaptation must enforce the intended
invertible action model and reset policy before the existing recovery gate.
A broader replay witness alone does not identify an Eye mechanism. The
[source review](../results/partial_gak_source_review_v1/SOURCE_REVIEW.json)
records all three source hashes, independent direction review and the example
specified before replay. Source copies stay in ignored `generated/`; no new
Eye input, language scan or recovery run followed.

## October16 giveaway visual check90

The supplied video's loaded28:42 frame shows a rune-translation collage,
including an A--Z legend. It supplies no visible directional-Eye known-plaintext
sample or original giveaway post/date. The [visual record](GIVEAWAY_VISUAL_SOURCE_20261016.md)
distinguishes decoded footage from initial poster frames. Original provenance
remains unverified; no key or Eye trial follows.

## October16 Shiu paper check91

[Shiu's primary analysis](https://arxiv.org/abs/1909.06300) was submitted
September13,2019. Its modification discussion concerns reducing Solitaire
keystream repetition bias, not eliminating every repeat. This is no authored
Eye rule or specified83-symbol decoder. [Source, limits and local PDF hash](SHIU_SOLITAIRE_SOURCE_20261016.md)
are retained; no modification/key menu was run.
