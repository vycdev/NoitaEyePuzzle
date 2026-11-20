# MARGIN38 protocol

Stage 0 uses the 1505 archive, including the 1502 calibration and pre-pin
views it already replays, and the opened 1503 pilot and archive re-solves.
The four 1503 development unions and their shuffle are used only for exact
decision replay until a qualified rule has been frozen and pushed. Archive
views can share a plant across different search steps. Keep the 1505
packet-and-ordered-pool duplicate rule and the historical watchdog admission.
The split uses the latest search step that contributed to each view. Source
steps through 1493 calibrate. Later steps hold out, including the 1495
`pilot_en1` truth-removed view. For the 1502 calibration labels use the
underlying search step. The extra pinned views belong to 1503.

Use the mean hidden-position five-gram score from C1, in natural-log units
per hidden letter. Test exactly this grid before seeing any archive margins:

```
0.000, 0.005, 0.010, 0.020, 0.040, 0.080, 0.160, 0.320
```

Preserve the order of first appearance when scores tie. On a C1 abstention,
find the union leader and the highest-scoring legal text more than 20
letters away. Return the leader only if this rival exists and the difference
is at least the threshold. On plants, truth removal drops every certificate
with at least 1,007 of 1,027 letters correct. For the 1503 re-solves, also
measure the published views in which re-solving could regain a qualifying
text after removal from the input arms. The original and reduced ordered
pools are graded independently.

Choose a threshold with zero wrong returns from C1 followed by the margin
fallback across the calibration views. Maximize the additional correct
returns and break ties toward the larger threshold. Score only the selected
threshold on the holdout. Qualification requires zero wrong returns from
the unchanged C1 followed by the margin fallback, silence on every
shuffle, and a correct return added by the fallback on at least one side of
the split. Record which selector made each return. Record the exact
historical C1 or C1-plus-agreement decisions on development by matching
the saved decision objects, including the witness bytes.

If qualified, publish the threshold, this protocol and implementation before
development. Development runs C1 on the full union, then the 1502 shared
top-20 agreement fallback on H59 and H14, then the frozen margin rule.
Require at least three qualifying plants, zero wrong returns and a silent
suffix shuffle. Check each selected text and key against the nine original
synthetic messages. Full exact ciphertext replay certifies the residuals.

If development qualifies and at least 120 awake minutes remain, reserve two
English and two Finnish works with alias checks against past plants and
C1 training. Commit the frozen inputs and one matched suffix shuffle before
solving. Run the frozen 1503 pipeline with H59 and H14 at 1,200 seconds and
400 texts each, whole-pool unanimous pins freeing each message's last
six letters, and the pinned E+P re-solve at 900 seconds and 2,000 texts.
Use the development selection order. Seal every output and selection before
answer reveal. Grade all four plants and the shuffle with the same success
rule and include the best certified text per pool. Two solver workers at
most. Check at least 6 GiB free before every child and use the frozen
4 GiB per-child watchdog. The run has a four-hour awake limit.
