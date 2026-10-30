# Instrument provenance

All body indices use the step701 named source order `east1, west1, east2, west2, east3, west3, east4, west4, east5`. Both pair implementations are local and do not call the producer reducer. The pair maximum is measured within first-mismatch-relative lags 1–64; equality-hit counts use lags 1–32. All-equal pairs have no eligible post-fork ticks. Shares are stored as integer numerator/denominator pairs, and zero denominators are null.
