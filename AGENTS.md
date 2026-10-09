# Active goal — October 9, 2026 replacement

**Decision phase complete; research stopped.** Both final verdicts are
UNDETERMINED and neither positive follow-up trigger was met. REPORT.md and
README.md record the final stopping decision. Do not resume historical next
actions, solver work or source searches without a new user instruction.
The phase specification below is retained as the authoritative completed scope.

The user has replaced the open-ended goal of decoding all nine messages.
Work only on the following finite decision phase, in order, on one thread at
a time. The authoritative scope and stopping rules are in
[`notes/SOLVE_GOAL.md`](notes/SOLVE_GOAL.md).

1. Freeze a generous selection family before computation, then assess mod-101
   against structure-preserving null corpora. Include sums, differences,
   alternating sums and XOR; marker/first-symbol choices; messages, rows,
   subsets and prefix tries; both reading directions; every modulus 2..257.
   Compare smaller and larger families and report with/without a prior for 101
   from the wand rule. Verdict: SURVIVES, DOES NOT SURVIVE or UNDETERMINED.
2. Compare the complete May and later WAK indexes; identify later Eye entities,
   sprites and placement/rendering scripts and check May presence and identity.
   Search May executable code structurally for the decoder and glyph builder.
   Verdict: ABSENT, PRESENT AND IDENTICAL, PRESENT AND DIFFERENT or UNDETERMINED.
   Stop and ask the user if another download or Steam login is required.
3. If mod-101 survives or May contains different message data, write ONE focused
   plan with a falsifiable prediction, then stop for approval before executing it.
   Otherwise write the final report, update README, commit, push and stop.

No tangential audits, new source reviews, cipher families or solver work. No new
threads. One independent review per result; add reviewers only if it finds a
problem. No external posting; the Lymm issue draft remains unsent. All other
rules below still apply. This phase's explicit scope supersedes the older
requirement that every new task construct or exclude a cipher family.

# Eye Messages research rules

The puzzle remains unsolved. The finite goal above supersedes the previous
open-ended solve objective. These rules retain the user's October 8 research
safeguards, subject to the October 9 replacement scope above.

## Choose work that can change the conclusion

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
