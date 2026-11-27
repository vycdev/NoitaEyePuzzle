# Shared W4 row recovery · Step 1901

**Neither four-row practice deck read at 600 supplied letters.** Both searches reached their CPU caps without returning a key or readable text. The pilot closed the ladder and controls, so there is no passing supply and no basis for a sealed gate. The shared-row line rests. [Pilot](../results/sharedsolve_1901_20261127/ss1901_STAGE2.json) · [Ladder decision](../results/sharedsolve_1901_20261127/ss1901_STAGE3.json)

| Deck | Shape | Supplied letters | Result | Measured CPU s |
| --- | --- | ---: | --- | ---: |
| English R4 | Spread | 600 | Capped, unresolved | 1,202.47 |
| Finnish R4 | Spread | 600 | Capped, unresolved | 1,201.35 |
| Four R4 ladder decks | Spread and shortest-first | 300, 150, 75 | Gated | 0 |
| Opening and ciphertext-only follow-ups | Opening tree and none | About 50, 0 | Gated | 0 |

The spread mask used the step 1887 allocation and supplied only its raw prefix letters, with reader sites given. The 600 letters represented 494 distinct trie observations on each deck. Neither prefix search found a key in its initial 300-second allocation. The full formulas had about 814,000 variables each. The English CPU-limit signal ended the search after its last snapshot of 425,584 conflicts. Finnish recorded 410,494 conflicts and sealed its cap at 1,199.11 solver CPU seconds. Inclusive CPU exceeded the nominal 1,200-second cap by 2.47 seconds for English and 1.35 for Finnish. The search bottleneck was already present on the supplied prefixes. These caps leave the existence of keys unresolved. Both distinct-row controls, both shuffled controls and the optional six-row and withheld-site tests stayed gated. [English](../results/sharedsolve_1901_20261127/ss1901_CASE_pilot-English.json) · [Finnish](../results/sharedsolve_1901_20261127/ss1901_CASE_pilot-Finnish.json)

## Exact reader

The solver uses SAT because the move palette, letter assignments and reset are discrete and each update can be checked exactly. Four symbolic ports route the disturbed cards, while every other card advances one place, and the same reset and letter-to-row assignment apply to all nine messages.

The model accepts every palette of exactly four distinct legal width-at-most-four rows within the step 1899 non-adjacent reader and universal no-double law. First-use order fixes palette labels. The key determines the deck at each glyph prefix, so an observed glyph identifies at most one letter at that state. The solver first searches the supplied prefixes, then adds the unsupplied suffixes and seeks a full key. The grader uses independent forward encryption and reverse decryption on all nine messages. A read requires at least 98% correct letters and exact re-encryption by both legal keys, which certifies any differences. [Freeze](../results/sharedsolve_1901_20261127/ss1901_FREEZE.json) · [Solver](../scripts/ss1901_solver.py)

At each step, the occupied ports are distinct, and the selected wiring permutes them. Every other site takes its card from the bare advance. Starting from the reset bijection, induction gives the literal physical deck at every prefix. Conversely, a legal key fills the ports in site order, and its physical decks and emitted letters satisfy the circuit. The extra short-path clauses follow from the fact that a glyph stays at its bare-advance phase until a move touches that phase.

## Intake and verification

The overlap check distinguished full key recovery from step 1636's return augmentation, step 1646's local row ties, step 1785's symbolic replacements, and steps 1897 and 1899's letter-free scores. The earlier checks reproduced 12 round trips, 92,448 toy fork comparisons and 64 chart cases. Four new R4 decks added 36 exact round trips. [Overlap table](../results/sharedsolve_1901_20261127/ss1901_LEDGER.md) · [Intake](../results/sharedsolve_1901_20261127/ss1901_STAGE0.json)

Ten exhaustive fixtures on 6–10 cards agreed key for key, covering 55,797 legal move schedules and 22 compatible keys. Both six-card full-crib tests left all move rows free. Larger fixtures constrained some rows to keep enumeration finite, and two sparse-crib fixtures included unknown reader sites. Four duplicate-reset fixtures admitted no key. Singleton key domains reproduced all nine messages and all 1,027 letters on a fresh R4 deck with no letters supplied. [Correctness](../results/sharedsolve_1901_20261127/ss1901_STAGE1.json)

## Closeout

Started at 05:31:30 UTC and closed out after 3,132.99 awake seconds and 2,467.68 measured CPU seconds with one solver worker at a time. The freeze reached origin at `fca6f7a1a` before pilot generation. No Eye glyph stream was opened or fitted. The run yielded no new constraint for lanes 1–2, so fact 137 was omitted. The code, seeds, hashes and compact decisions support replay. All 113,429 bytes of task scratch, including the native helpers and synthetic packets, were removed. [Clock](../results/sharedsolve_1901_20261127/ss1901_CLOCK.jsonl) · [Retention](../results/sharedsolve_1901_20261127/ss1901_CLOSEOUT.json)

NEXT: Test whether 480-letter distinct-row W4 recovery transfers to fresh practice decks with independently chosen opening and copy layouts.
