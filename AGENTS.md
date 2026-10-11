# Active goal — October 11, 2026 alphabet-first crib search

**Latest steering: fix the plaintext alphabet before more cipher/key trials.**
Keep searching for a reproducible solution to all nine messages under the two
tiers. Enumerate natural letter/digit/punctuation, Finnish/US keyboard, ASCII
and code-page inventories. Record exact characters, size, provenance and
ordering rule. Retain only exactly83 distinct symbols with a non-arbitrary
membership/order rule; do not truncate or pad a set to fit. The user reports
the loose game fonts (11/35/96/240/242/255) and English translations (93) are
already ruled out; preserve those as supplied findings, without repeating them.
Use surviving fixed alphabets in subsequent attempts, rather than selecting
a different plaintext inventory for each cipher.
The current fixed catalog is the original P83-001..029 registry plus the
P83-030 published Base83 supplement linked in notes/PLAINTEXT_ALPHABETS.md.
Keep historical registry bytes/receipts immutable; future attempts declare
eligibility over the combined30 orders without repairing unsupported cribs.

Prioritize known-plaintext attacks on plausible Finnish/English opening cribs,
including titles, greetings and sourced lore phrases. Derive the key under a
declared family, check the shared-opening groups, then actually read the rest.
Record a consistent crib-derived key as a crib hit, separately from readable
decryption beyond the supplied crib; identical ciphertext openings alone do
not give independent key confirmation. Substantive reproducible plaintext is
still the solve criterion. Deterministic crib derivations are authorized Tier1
work with meaningful implementation controls; do not reopen stopped fitted-key
solvers. Tier2 and fitted unknown-key recovery gates remain as below.

For every attempt record all assumptions: cipher,83-symbol adaptation,fixed
alphabet identifier/order,key derivation,actual key and framing. Negative
results close only that exact combination. Keep the daily five-line IDEAS
summary. Pending older82-symbol/literal-key expansions are paused by this
strategy change; their completed results remain historical.

## October 10 direction — retained with the latest steering above

**October 10 steering: prioritize direct decryption with small, lore-derived
keys.** Keep the two tiers and idea ledger, but run fewer statistical structure
screens. A p≈.01 hit among many exploratory tests does not by itself justify
more work. Rank cipher/key pairs by independent key count; begin with
ciphertext-autokey/GAK-style and keyed deck/progressive hand-cipher models
compatible with the known structure. Use game names, Finnish lore, Kalevala,
tablet text and keyword-mixed alphabets as literal keys/primers. Log each
family/literal-key pair as a Tier 1 row, with linked compact trial tables when
needed. Substantive readable Finnish/English under one reproducible rule is
the direct-decryption success criterion; it needs no p-value. Preserve invalid
positions and verify re-encryption; isolated words are not a solution.

Deterministic keyword trials are explicitly authorized Tier 1 work without
freezing, independent review or fitted-key recovery calibration. The existing
planted-key gate still applies to campaigns fitting unknown keys. Promote
credible readable output to Tier 2 immediately. Work through the nineteen
remaining ambiguity questions and distinguish missing rules from evidence
only the user can provide. Investigate primary accounts of Purho/Harjola's
solved secrets and earlier puzzles without assuming individual authorship.

The user has reopened the search for a reproducible solution to all nine Eye
Messages. This replaces the stopped October 9 decision phase. That phase's
frozen results and discovery-order correction remain historical evidence,
not a condition for continuing. The authoritative workflow is in
[notes/SOLVE_GOAL.md](notes/SOLVE_GOAL.md).

## Two tiers

**Tier 1: cheap screens, the default.** Keep notes/IDEAS.md with each idea's
one-line hypothesis, expected observation, test, and SIGNAL / NOTHING / UNCLEAR
result plus one numerical line. Check that ledger and the existing research map
before testing; do not repeat an exact test. A new twist on a previously closed
family is allowed. Aim for many ideas per day. Each screen gets at most about
one hour. Statistical screens compare a quick script with a simple shuffled-label
or structure-matched random-message null. Literal decryption trials use readable
plaintext and exact re-encryption, without needing a null or p-value.
Tier 1 needs no freeze, independent
review or research-map entry. A screen is a lead, not an exclusion or a solution.

**Tier 2: full rigor, only after credible SIGNAL.** Readable decryption can supply
SIGNAL directly; statistical leads must account for their tested menu and prior
selection. Tell the user immediately,
then apply the existing source/settings/budget freeze, independent prediction
checks, one independent review, and a research-map entry. Failed/capped recovery
runs remain failures for the planted-key gate and UNKNOWN for exclusion.

Screen the seven user starters first: expanded CRC dictionaries; Gaussian-base
complex readings; turtle walks; ordered October game codebooks; pixel pictures;
game coordinates/seeds/spells/recipes; and eye/i/I, Horus fractions and Finnish
wordplay. Then generate at least 30 additional ideas ranked by cheapness times
plausibility. Hunt outside the ciphertext too: primary developer statements
(exact quote/link/date in notes/DEV_STATEMENTS.md), lore, solved-secret design
and ordered game lists. The wand coincidence is retrospective support and does
not retroactively establish a prior for 101.

At the end of each research day put a five-line dated summary at the very top
of notes/IDEAS.md: ideas tried, SIGNAL, unresolved work and what comes next.
No external posting. Ask the user before any download needing Steam login.
Use isolated worktrees for concurrent implementation; record owned paths and
exact input allowlists. All privacy, artifact and input safeguards below remain.
Tier 1 explicitly supersedes the older family-only task and freeze/review rules;
the full rigor and recovery rules apply to Tier 2.

# Eye Messages research rules

The puzzle remains unsolved. The October 10 two-tier workflow supersedes the
stopped phase and earlier task restrictions. The following rigor rules apply
to Tier 2; privacy, preservation and artifact rules apply to both tiers.

## Choose work that can change the conclusion — Tier 2

- New research tasks must either construct a concrete encoder accounting jointly
  for the 83-symbol range, no adjacent repeats, shared headers, approximately flat
  output and mod-101 observations, or derive/test a property of an entire clearly
  defined cipher family. State what would falsify the proposal, which parameters
  are universally quantified and which assumptions remain. Another bounded menu
  of settings is not a family-level exclusion.
- Do not extend narrow parameter exclusions or repeat solver tuning. The current
  legal-seed and large-block coordinate searches are stopped/deferred. Reopening
  requires a substantively new model or family-level discriminant, not new seeds,
  more budget or another scoring tweak.
- Before an actual-input recovery run, require at least 3 of 4 fresh planted keys
  recovered exactly within the frozen budget. Count capped runs as failures for
  this gate and UNKNOWN for exclusion. Report exact plaintext recovery separately;
  equivalent keys need a predeclared equivalence rule. Passing is necessary, not
  sufficient: require matched nulls and independently checked predictions too.
- Freeze source, settings, budget and success/failure rule before opening the
  test packet. Select and seal outputs before the evaluator reveals answers.
  All-eight-body fitting is calibration, not held-out validation. Post-answer
  diagnosis cannot be called fresh validation or justify tuning on that suite.
- Read relevant community work before claiming novelty. State assumptions in
  proofs; equal ciphertext is not automatically equal plaintext. Negative results
  apply only to their stated family and quantifiers.

## Protect inputs and concurrent work

- Never read, hash or search `scratch/finnish_language_fixture_private.json`.
  Do not run broad recursive searches over scratch, results, raw or truth folders.
  Use exact allowlisted paths. Do not run `run_all.py` during this investigation.
- Published facts using all nine messages are already known. In particular, the
  existing mod-101 sums/trie analysis is not eligible as a fresh message-9 test.
  Before reserved raw-input access, record exactly what prediction is unexamined
  and what prior all-nine information the protocol used.
- Give concurrent implementation agents separate task worktrees; integrate their
  reviewed changes explicitly. Read-only reviewers may share a checkout with
  exact named files. Record each agent's owned paths and input allowlist.
- Worktrees prevent editing collisions, not answer access. For new blind tests,
  export only the input packet into solver worktrees, excluding historical truth
  artifacts. Keep answers in a separate evaluator location outside those worktrees;
  use process/file permissions when technical isolation is needed. Do not claim
  blinding merely because the agent was told not to look at nearby files.
- Preserve historical answer artifacts and audit receipts without moving or
  deleting them casually. Report accidental exposure immediately, mark the
  affected claim, and replace the compromised control before claiming blindness.

## Keep the record usable and small

- Keep README.md to a short current brief. Put exact assumptions and evidence in
  the research ledger and detailed report. Update existing nodes before adding
  another calibration node. Preserve corrections alongside frozen historical data.
- Commit compact scripts, protocols, receipts and summaries. Put new large
  generated outputs in an ignored `generated/` subdirectory, with a committed
  SHA-256/size manifest and exact regeneration command, dependencies and seeds.
  Do not commit duplicate archives, executables, caches or plaintext bulk dumps.
- Run `python scripts/check_artifact_budget.py` on the staged changes. It rejects
  results blobs over 1 MiB, generated binary/archive additions, or over 5 MiB of
  newly added results in one commit. Historical tracked blobs remain untouched;
  the check is prospective. Do not rewrite Git history or purge scratch as routine
  cleanup. Git history preserves previous source revisions.
- After ledger edits, run `python scripts/build_research_map.py` and
  `node tests/test_research_map.cjs`. Do not rerun unrelated experiments.
- For GitHub comments, reviews or issue updates, use `gh` so posts are attributed
  to the user's account. External posting still requires user authorization.
