BLANKSEEDS1368 uses only the open 1365/1367 synthetic practice packets. The
requested 1367 source was actually at `scripts/fb1367_refill.cpp`; its task-owned
copy is `bs1368_refill.cpp`. All runs use one numerical worker with one thread,
background QoS, a checked 6 GiB disk floor, an internal elapsed-time cap and a
timed parent that kills if necessary and reaps every child.

The original default branch selection is retained. `--seed UINT32` shuffles
the available values at each binary decision and uses reservoir sampling for
equal MRV/weight variable ties. This applies to rows, names and requested
inverse cells. The exclusion branch recursively makes another randomized
decision. Each external restart starts from completely blank names and rows;
the model itself forces row zero to identity. Readers and 449/1027 known
characters are supplied. No saved starting key is supplied.

`--order lm` tentatively assigns each available value, propagates, and scores
newly determined unknown characters using the frozen conditional language
table. It orders by their mean log probability. A value fixing no new unknown
character receives a common lower priority; an inconsistent value ranks last.
Equal scores prefer the cyclic shift baseline when available, then ascending
values; this deterministic tie rule also applies to name cells. No answer
enters this operation.
Both arms retain the exact legal row catalogue, lazy trajectory tracing and
same-text blocking before key completion. Extra ordering work counts against
the cap. No parameter changes follow the open-answer diagnosis.

The seeded arm uses eight fixed seeds, 136800001 through 136800008, at 120 s
each per plant; the language arm uses one 960 s call per plant. The control
uses the unmodified 1367 binary and order for 960 s on en0. The historical
fi0 120 s control is reported separately, without an equal-time comparison.

The frozen 1360 rule is a legal key, complete exact all-nine re-encryption,
and conditional four-character suffix mean >= -2.46. All used scripts and
tables are checked against 1367 pins. Because the task explicitly forbids
opening `portfolio_1360`, its recorded FREEZE hash is inherited from the 1367
receipt instead of reopening that file. The saved -2.730924 rejection and
four planted-key round trips are reproduced; the C++ grader is cross-checked
against unchanged Python `assess()` on all four known keys and a sample from
each nonempty search call and arm.

Selection deduplicates exact texts across all calls in an arm. One accepted
text is the decoder output; two or more cause abstention; zero means none.
Neighbourhoods are exact sets of wrong character positions relative to the
open dev answer. Accuracies and neighbourhoods are evaluator-only diagnostics.
Every distinct text is independently checked for permutations, L1249 legality,
known characters, physical encryption, suffix score and accuracy.

Ignored witness records are little-endian: float64 seconds, uint64 key visit,
then int32 names, row entries, and concatenated plaintext, with dimensions
given by the pinned serialized input. `.csv` grader rows identify the input
file number and rank, accuracy count, total, suffix mean, verdict and numeric
neighbourhood. Every file is pinned in BULK_MANIFEST; summaries stay committed.
The unmodified control writes its original JSONL, then is converted losslessly
to the same evaluator record format. Optional binary logging changes recording
overhead in the new arms; this is a budgeted decoder comparison, not an isolated
measurement of ordering overhead or speed.

Reproduce from repository root with the pinned open 1365/1367 inputs present,
Python 3.12, NumPy and clang++. Choose a new replay directory each time:

    export BS1368_REPLAY_ROOT="$PWD/generated/bs1368/replays/replay_001"
    /Users/vycdev/eyeloop/venv/bin/python -B results/blankseeds_1368_20261117/bs1368_run.py stage0
    /Users/vycdev/eyeloop/venv/bin/python -B results/blankseeds_1368_20261117/bs1368_run.py stage1

Only after STAGE1 GO, run the same driver with `stage2`. All outputs belong
under the ignored replay directory, with a newly initialized three-hour clock;
original packets, historical results and protected cases remain untouched.
Do not run the historical closeout helper during a replay: it writes this
task's report and pending row. Replay results already have their own stage
receipts and per-text grades. Delete no historical outputs.
