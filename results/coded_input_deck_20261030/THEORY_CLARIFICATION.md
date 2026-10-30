# Phase terminology clarification (report-only, after main)

The frozen theory's prefix example uses the displacement of corresponding
letter boundaries. That displacement remains l-l' under an unchanged suffix.
It is distinct from both parsers happening to reach some boundary at the same
absolute tick. With code {0,10,11}, changing initial0 to10 before all-0 letters
does allow simultaneous parser boundaries after tick2, while corresponding
letter indices remain displaced by1. Thus that example must not be read as
proving that simultaneous parser boundaries never return.

For the stronger claim there is a separate counterexample: use the same code
but follow the edit by an infinite sequence of letter10. The original has
boundaries1,3,5,... and the edited stream2,4,6,... . They never share a positive
boundary after the initial fork. Therefore prefix-freeness gives no universal
finite equal-tick phase-recovery bound either. Fixed-width equal-length edits
still align at the next common letter. These distinctions change no source,
key, data, statistic, selection, verdict or frozen code; the clarification is
not claimed as pre-fresh evidence.
