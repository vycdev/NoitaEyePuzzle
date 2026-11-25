# DIVOFF1782 receipts

The pre-pilot protocol records the pinned framing, source editions, program
dependencies, candidate statistics, cutoffs, seed convention and power gate.
The input pin in that file came from the step 1781 protocol. Refer to the
stage 3 receipt for the actual access disposition.

- `START.json` and the stage start receipts record the UTC and awake clocks.
- `STAGE0.json` records the ledger review, mask replay, known-key controls
  and pure-advance controls. Each mechanism entry gives matches and eligible
  cells per deck, with and without the copy mask.
- `CALIBRATION_RULE.json` records each candidate statistic's best calibration
  rule and the selected rule. It was sealed before holdout generation.
- `CALIBRATION.csv` and `HOLDOUT.csv` contain one row per accepted practice
  deck and its matched null. The four feature columns sum their corresponding
  signed-offset hits. The separate `d0` columns are descriptive.
- `STAGE1.json` records the conditional draw rates, held-out grade and
  empirical distributions. `STAGE2.json` and `STAGE3.json` record the
  freeze and scoring disposition.

For seed replay, each CSV row supplies its public book, law, language, proposal
number and fold. The full draw label is
`<fold>/<law>/<language>/<cell_proposal>`. In that seed domain, hash the
UTF-8 string `DIVOFF1782/<draw label>/<part>` and interpret the first eight
digest bytes as a big-endian integer. Use `text`, `bank`, and `key` for
the full independent proposal and `null/<zero-based message index>` for
the matched relabelling. Use the public URLs, encodings and digests in
`PROTOCOL.json` to restore the eight source editions.
