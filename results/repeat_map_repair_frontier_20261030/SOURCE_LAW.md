# S3 and S3x, frozen before source or ciphertext statistics

S3 is a **new source law**, not a repair that preserves the 632 source prior.
Start with the exact 632 TB3 draw and its non-opening `baseline_events`.
Sort each body's events by original start, breaking ties by original event index.
For each event in that order set new start to max(original start, previous extended
end). Increase length by three, reading the same public donor starting at the
same `source` offset. If its extended end exceeds the exact body length, drop it
and count it; a dropped event does not advance the cursor. Do not resample.

Filler is the same body's unplanted P.source(trial,0) stream at the same absolute
body coordinates, with the draw's TB3 edits applied. Filler resumes at the next
absolute coordinate after each inserted interval; insertions replace coordinates,
never consume another body's stream. Preserve each body's original prefix through
OPEN[body] inclusive (the mandatory fork letter). All event starts are after it.
The planted donor overwrites any later TB3 edits within its interval. Thus all
retained copies contain their complete donor continuation, unlike an overwrite
ordering that breaks earlier events. Lengths and opening relationships stay exact.

S3x uses exactly the S3 event identities, new starts and dropped events, with each
copy's original length. Its intervening three positions use its own filler stream.
It is a spacing-only control relative to S0, subject to the same explicit drop law.
The 512 seed controls use 680010000+, not the fresh timing/main/confirmation domains.
If retained event count / proposed event count is below .80, source arms are
SOURCE_ARM_BLOCKED. Other controls check every interval, donor and filler coordinate.
No detector, corner or repeat-map statistic selects source draws.
