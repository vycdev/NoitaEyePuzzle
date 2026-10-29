# Saved S01 face-ranking copied-passage traces — step 209

No readable Eye text appeared; this is synthetic-only descriptive analysis. The 32 saved pairs replayed exactly (64 packets, 65,728 characters); 2,070 eligible maximal common windows occur in all 32 trials. S01 has 1,316 first contradictions and S01F 1,571. These are overlapping opportunities within trials, not independent samples or population rates. Step 191's pilot STOP remains binding; no main experiment, new arm, source, seed, candidate, Eye input, or key fit was run.

## Inputs, selection and procedural correction

[Input pins](../results/s01f_copy_failure_traces_20261029/INPUT_PINS.json) enumerate all 34 frozen code pins, nine exact public book paths, the three saved pilot files and hashes of the additional requested files. All frozen code and books authenticated before generation. Pilot jobs, packets and scores match both the generated manifest and pilot seal. Factories were the pinned `W.totalEye(trial,.6)` and `E.key('S01', A, trial)` from the read-only lane-1 data root. The saved jobs contain exactly 32 trial identities; source and key hashes and every original and biased ciphertext matched. No stored historical answer or evaluator was used.

An initial implementation discarded a full maximal match whenever it began inside an opening. After inspecting the first census, validation identified that this missed eligible suffixes extending beyond an opening. The initial census was invalidated, the deterministic boundary rule corrected, the same four fixed pairs rehearsed again, and code and selector re-sealed at 17:14:08 UTC before the full rerun. After that rerun, explicit partial-map and mismatch-finalizer fixtures were added and rehearsed, the code was sealed again at 17:16 UTC, and the identical cases were rerun once more; the two corrected census files are byte-identical. Preliminary counts had already been inspected, so the corrected census is **not blind**; this is a disclosed protocol correction, not a fresh experiment. The superseded outputs are retained and manifested, not combined with the corrected results.

The corrected selector scans each pair of distinct bodies and every alignment for maximal equal substrings of at least eight characters in the post-opening regions. Positions inside either shared opening are excluded; a match extending through a boundary is clipped there. All overlaps are retained. A window is strictly nonoverlapping only when neither of its intervals intersects any other selected interval in the same stratum and body. Full maximal matches beginning inside an opening form separate engineering controls. Both encoders use the identical selected plaintext windows. The total is 2,070 eligible windows and 859 opening-control windows. The latter are not evidence about copied passages outside openings.

## Results

| Paired outcome on the same window | Windows |
| --- | ---: |
| Both survive | 316 |
| S01 survives, S01F fails | 438 |
| S01 fails, S01F survives | 183 |
| Both fail | 1,133 |

S01 has 754 right-censored windows and S01F 499. Among failures, the median survival prefix is seven emitted arrows in both arms; the ranges are 2–29 and 2–27, respectively. The full joint prefix/length and censoring distributions, all 32 trial rows, and counts by exact window length, language and overlap are in [SUMMARY.json](../results/s01f_copy_failure_traces_20261029/SUMMARY.json). English: **994** windows, with 648 S01 and 738 S01F failures; Finnish: 1,076 windows, with 668 and 833. Strict nonoverlap: 38 windows, with 12 and 17 failures; overlapping: 2,032, with 1,304 and 1,554. Opening controls have 232 and 359 failures. Shared openings here are engineering controls selected by the stated geometry, not a claim that every such window is identical throughout.

At each window start and first contradiction, the trace retains before-emission phase, queue, lock mask, previous emitted face, all ranked physical coordinates, membership and score, and the complete letter bank. The phase map is `phi(y)=L[(L_inverse(y)+h_right-h_left) mod 83]`; bank comparisons use the A defined letter positions. The table below records observed conditions at failure, not exclusive causes. A reversal is an actual pair of coordinates with the same within-side lock status whose relative rank changes and whose phase-dependent membership changes. It does not establish that the reversed pair selected the emitted letter or caused the contradiction.

| At eligible failure | S01 | S01F |
| --- | ---: | ---: |
| Previous-face guards incompatible under phi | 619 | 1,331 |
| Lock masks differ | 488 | 503 |
| Queue histories differ | 554 | 556 |
| Membership-associated ranking reversal witnessed | 0 | 1,558 |
| More than one of those conditions | 537 | 1,355 |
| None of those conditions witnessed | 626 | 9 |

For example, trial 191020005, bodies 0 and 3, offsets 57 and 57, length 8, first fails at relative position 6. The two contradictory arrows at absolute positions (59,59) and (63,63) are `49→19` and `12→19`. At failure the phases are 75 and 71; both locks are 63 and queues `[4,1,-1]`, but the previous-face guard is incompatible under phi and the banks are not equivariant. For physical coordinates 10 and 25, the left scores are `8*4+0=32` and `8*12+0=96`; on the right they are `8*4+83=115` and `8*12+0=96`, reversing their order. The full banks and ranked witness are in [REPRESENTATIVE.json](../results/s01f_copy_failure_traces_20261029/REPRESENTATIVE.json). This establishes that a membership change can reverse the actual ranking in this state, alongside an incompatible guard; it does not isolate which condition caused the arrow contradiction. No state was transplanted or ablated, and no causal assignment is forced for the remaining failures.

## Rehearsal and independent checks

The separate literal-list selection and queue codec decodes causally and re-encodes the supplied letters. It reproduces the published penalty-83 ciphertext and zero-penalty original law on all cases. The initial four fixed trial pairs took approximately four seconds; the conservative full forecast was under two minutes. [Rehearsal](../results/s01f_copy_failure_traces_20261029/REHEARSAL.jsonl) exercised repeated-source and repeated-target contradictions, bijection and empty windows, phase wrap, lock precedence, queue denial/expiry, previous-face exclusion, a real saved legal surviving pair and a breaking pair, ranking crossing, boundary clipping, empty/pilot finalizer outputs and invalid decoder input. The explicit partial-map and mismatch-summary fixtures were added after the first corrected census, then rehearsed before the final seal and rerun; actual codec mismatches abort, while the finalizer records mismatch summaries supplied to it. The boundary correction and its nonblind timing are the principal procedural limitations.

The independent [audit](../results/s01f_copy_failure_traces_20261029/audit.cjs) reconstructs every selected relation from the full saved ciphertext arrays, checking all 99,490 arrows and 1,029,060 within-window arrow-pair comparisons, including both exact contradictory positions of each failure. A separately coded sort/queue decoder independently decoded and re-encoded all 64 packets and checked 9,336 start/failure state witnesses, including banks, queues, masks, phases and reversal order. The independent implementation shares the pinned source/key factories, so it is not an independent source generator. [AUDIT.json](../results/s01f_copy_failure_traces_20261029/AUDIT.json) contains totals. [Seal](../results/s01f_copy_failure_traces_20261029/SEAL.json), [bulk manifest](../results/s01f_copy_failure_traces_20261029/GENERATED_MANIFEST.json), and the all-trial summary retain reproducibility. The ignored corrected census has every start/failure witness; its exact SHA-256 is in the manifest.

Commands, from the repository root, with a single Node worker and no concurrent numerical pools:

```sh
node results/s01f_copy_failure_traces_20261029/rehearsal.cjs
node results/s01f_copy_failure_traces_20261029/trace.cjs 32 results/s01f_copy_failure_traces_20261029/generated/census_final.json
node results/s01f_copy_failure_traces_20261029/finalize.cjs results/s01f_copy_failure_traces_20261029/generated/census_final.json results/s01f_copy_failure_traces_20261029/SUMMARY.json
node results/s01f_copy_failure_traces_20261029/audit.cjs
```

Start 17:11:32 UTC; authentication completed before the four-pair pilot at 17:12:17; first census began 17:12:59; correction rehearsed and sealed 17:14:08; corrected census and audit completed before 17:15:10; final fixture seal and repeat began 17:16:04. Closeout stays within the three-hour awake limit. The source/key factories do consume their pinned random streams to regenerate the original cases; tracing itself makes no draws and changes no packet. These are descriptive results for the saved source/key prior only, with no universal failure-rate claim, gate credit, cipher signal or Tier 2 promotion.

NEXT: Independently examine whether the observed coordinate reversals directly alter emitted-bank positions in the existing saved witnesses, without changing cases or fitting Eye data.
