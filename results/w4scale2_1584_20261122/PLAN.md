# W4 whole-text scaling · frozen step 1584

This open practice benchmark uses only *The Moral Pirates* and *Puhetaito* and the
published geometry recipe. The 32-byte master is in OPEN_MASTER.hex. The generator
uses one fresh source draw per language, held constant across new deck sizes, and
independent size-specific streams for reset deck, W4 rows and suffix shuffle.
All 1,027 letters and the 27 floor reader slots are supplied. The solver receives
zero copy ties, reset names or move rows. The shuffle preserves each body's
histogram, the 899-letter prefix mask and fixed background, while the solver still
receives all 1,027 original letters on the shuffle. The pre-existing 29-card open
pair anchors the comparison. The extra 83-card open pair is for formula sizing.

- **Pins.** Replay the step 1581 English query with the committed step 1577 worker
  and verify its exact inputs, formula, visible move entries and 14,112-byte
  packet rebuild from the open key. Test the original generation callbacks with
  an explicitly supplied master. Neither test needs earlier entropy.
- **Size.** At 29, 33, 37, 43, 57 and 83 cards, stream the eager formula into the
  count-only sink for both languages. Reuse the step 1568 packed-mask adapter
  above 64 cards, with a paired 29-card count and family check. Record current
  resident memory immediately after load and the child high-water mark. For each
  size predicted to fit, load the same formula and solve with the planted reset
  and row entries as unit assumptions, then independently replay all messages.
  Count and keyed probes have up to 240 and 300 awake seconds each. For the memory
  launch estimate use 180 bytes per clause plus 128 MiB before any load fits, then
  the highest observed load-build peak bytes per clause, multiplied by 1.20, plus
  128 MiB. Skip predicted loads at or above 6 GiB. Report both measured and
  predicted boundaries and fit clauses and observed load RSS by log-log OLS.
- **Search.** Use the unmodified step 1577 eager worker, single thread, in order
  33 EN (900 s), 37 EN (2,700 s), 37 FI (2,700 s), 43 EN (3,600 s). Stop climbing
  on the first search cap. 37 FI needs 37 EN certified and 43 EN additionally
  needs 37 EN certified within 1,800 s and the 43 EN successful load. A control
  follows every certificate immediately with a 300-second cap. Preserve unresolved
  controls as caps. A valid shuffle certificate is a soundness alarm and stops
  the ladder. Physical replay uses both pull and push implementations. Every
  planted move entry that feeds a later emission must agree. The certificate
  text must equal the supplied text. A time or RAM cap leaves feasibility open.
- **Verdicts.** W4-STEEP for a time cap at 33 or 37 English. W4-MEMWALL for a
  memory-limited English climb before time. W4-EN37 after a valid 37 EN result
  without a valid 37 FI result or without evidence for W4-SCALES. W4-SCALES
  requires valid 37-card certificates in both languages and elapsed growth of at
  most 21.7× English and 34.2× Finnish relative to the historical open 29-card
  baselines (56.40 and 124.37 s). Report CPU growth separately and treat ratios
  as descriptive across different plants and loads. Pin failure gives STAGE0-FAIL.
- **Resources.** Start at 01:13:03 UTC and measure 10,800 awake seconds with
  CLOCK_UPTIME_RAW. One child at a time and one computational thread. Before
  each computational child require at least 6 GiB free disk and 7 GiB free plus
  inactive memory, checked with vm_stat. Stop a child at 6 GiB RSS or its awake
  cap and reap only its PID. Record kernel CPU and peak RSS. Allow up to 120 s
  for launch RAM to recover when time permits. Protect the last 600 s for
  packaging and closeout. If a full search and its control cannot fit, drop 43
  EN and then 37 FI in that order. The 57-card generation is optional only if
  the earlier time windows run long.
- **Package.** Stage only open practice queries, verification keys and shuffles
  under generated/ws1584/job. Freeze any future long-run settings separately.
  The package is prepared for a later request after FULLTEXTLONG. This run
  earns zero recovery-gate credit.
