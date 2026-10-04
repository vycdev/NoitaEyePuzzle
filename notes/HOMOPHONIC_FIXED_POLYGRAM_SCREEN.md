# Fixed-width polygram source screen

The first eight bodies have no complete matches in the two pinned Finnish and
English Kalevala editions when each label denotes exactly two characters, or
exactly three characters, under the fixed policies below. The independent
replication and maintained reproduction both cover **153,347,872 offsets**,
256 body cases and 32 potential shared-map settings, with zero body matches
and therefore zero complete eight-body joins. This is an exact-source result,
not an exclusion of either language or of variable-length polygrams.

## Fixed model and coverage

A label always emits the same entire width-two or width-three Unicode string.
Different labels may emit identical strings. Every repeated-label equality
must hold through a complete body. Each body may start at any contiguous
offset in the selected normalized source; the final eligible offset is
included. The global join additionally requires one consistent map across all
eight bodies. The body-only test is a relaxation of that global requirement.

The fixed menu uses the Finnish and English Gutenberg Kalevala snapshots
already archived under `data/reference_texts`, each with its pinned byte hash.
Only the outer Gutenberg START/END envelope is removed, leaving headings and
other text within it. Four policies apply Unicode uppercase with NFC or NFKD,
with or without collapsed whitespace; NFKD also removes combining marks.
Punctuation is deleted. Both forward and reversed **token order** are checked;
characters within an emitted chunk are not reversed. Width is fixed globally
at two or three for each setting.

The input is the eight previously examined bodies in the hash-pinned tracked
`results/breadth_first_eight_v1.json`. The first observed symbol of each row is
omitted in this input, and its role is not established as a header. These
negative fixed-unit results nevertheless also rule out prepending that symbol
under the same model: any full-row match would imply a body-tail match at a
source offset shifted by one whole unit, and every such offset was tested.
For reversed token order, the extra unit appends instead; the old body remains
a complete contiguous window. This implication does not extend automatically
to arbitrary digit regrouping or stateful decoders.

## Verification and correction history

Worker 10's first attempt included the outer Gutenberg envelope; it was
superseded by a corrected source-normalization attempt. Worker 23 later found
a false last-offset assertion in that producer's synthetic test. Its recorded
test-success claim therefore had unresolved execution provenance. The
original attempt history remains retained locally and is not retrospectively
described as a valid control run.

Worker 27 independently implemented the matcher with regex captures and
backreferences, using a positive lookahead to include overlapping starts.
Explicit failure checks compare it with an independent literal slicing oracle
on 3,066 tiny/control cases. These include a genuine rightmost-offset match,
a contradictory repeated label, and distinct labels sharing the same chunk.
The controls do not disappear under Python optimization. This fresh complete
run independently reproduced all original corrected body counts and results.

The maintained implementation changes that independent worker's file I/O to
use the archived input and an explicit fresh output directory. Its complete
run also passed the controls; all 256 case records and 32 join records exactly
match the independent worker's result. The saved STARTED record binds the
executed source, menu, reference files and input before opening the input.
No ninth message, RAW file or private fixture is opened.

## Reproduce

From the repository root, with a new output directory:

```powershell
python scripts/homophonic_fixed_polygram_screen.py --output-dir scratch/fixed-polygram-reproduction-new
```

Existing STARTED or result files are never overwritten. The maintained saved
run is `results/homophonic_fixed_polygram_v1/`, containing both records. The
language source pages are [Finnish Kalevala, Gutenberg 7000](https://www.gutenberg.org/ebooks/7000)
and [English Kalevala, Gutenberg 5186](https://www.gutenberg.org/ebooks/5186).
Other texts, noncontiguous excerpts, variable chunk widths, feedback rules,
and arbitrary framing remain outside this result.
