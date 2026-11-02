# Reproduction — step912

Run from lane1 repository root on macOS Apple Silicon. Interpreter is
`/Users/vycdev/eyeloop/venv/bin/python -B`; the bare `python` command is absent
from this tool shell PATH. Dependencies are existing Python3.12, NumPy, SciPy
and clang++. No installation, download, raw Eye input or other lane is needed.
All Python modules limit numerical libraries to one thread before imports.
At most two serial workers overlap; do not parallelize the cell loop.

Preserve the original outputs. Copy this directory's committed .py/.cpp/.md,
PINS.json, FREEZE.json and START.json into a new ignored generated/reproduction
folder. Change only its START.json start_utc to current UTC; do not alter the
frozen prior or settings. Run the following with that mirror substituted for
`results/order_opening_priors_20261102` (called `$TASK` below). Set `$TASK` only
to the chosen repository-local mirror. Do not invoke closeout on the original
receipts. `renderer893.py` intentionally retains its pinned lane1 book path.

```sh
TASK="$PWD/results/order_opening_priors_20261102/generated/reproduction"
mkdir -p "$TASK/generated"
env TMPDIR="$TASK/generated" clang++ -O3 -std=c++17 "$TASK/topology909.cpp" -o "$TASK/generated/topology909"
"$TASK/generated/topology909" full_exact 0 912 2 "$TASK/generated/positive909"
env TMPDIR="$TASK/generated" clang++ -O3 -std=c++17 "$TASK/sampler912.cpp" -o "$TASK/generated/sampler912"
env TMPDIR="$TASK/generated" clang++ -O3 -std=c++17 -dynamiclib "$TASK/sampler912.cpp" -o "$TASK/generated/sampler912.dylib"
/Users/vycdev/eyeloop/venv/bin/python -B "$TASK/order912.py" pricing
/Users/vycdev/eyeloop/venv/bin/python -B "$TASK/order912.py" relabels
/Users/vycdev/eyeloop/venv/bin/python -B "$TASK/controls912.py"
/Users/vycdev/eyeloop/venv/bin/python -B "$TASK/independent912.py"
/Users/vycdev/eyeloop/venv/bin/python -B "$TASK/arms912.py"
env TMPDIR="$TASK/generated" clang++ -O3 -std=c++17 "$TASK/exact50_912.cpp" -o "$TASK/generated/exact50_912"
"$TASK/generated/exact50_912" "$TASK/generated/EXACT50_COPY.json"
env TMPDIR="$TASK/generated" clang++ -O3 -std=c++17 "$TASK/query_sampler912.cpp" -o "$TASK/generated/query_sampler912"
/Users/vycdev/eyeloop/venv/bin/python -B "$TASK/exact_checks912.py"
/Users/vycdev/eyeloop/venv/bin/python -B "$TASK/calibrate912.py"
env TMPDIR="$TASK/generated" clang++ -O3 -std=c++17 -dynamiclib "$TASK/recount893.cpp" -o "$TASK/generated/recount893.dylib"
/Users/vycdev/eyeloop/venv/bin/python -B "$TASK/failed_check912.py"
/Users/vycdev/eyeloop/venv/bin/python -B "$TASK/validate912.py"
```

`controls912.py` resumes only identical saved sampler output paths: delete
nothing in the original. Its ranking draws are2^18 per setting and its fresh
tested draws2^22. Seeds include the complete setting ID. The C++ test stream
XOR constant is committed; numerical ensemble RNG is not a cipher key. The
ranking bins are the50 most frequent observed in the independent ranking
sample, with a residual bin. Counts and expected probabilities are retained.
The sparse copy-law bins and this empirical ranking interpretation are
preserved empirical-bin limitations; no failed draw is reseeded or selected away.
The mandatory stronger control in EXACT_BINS.md then uses the exact top50
probabilities, separately ranked before its fresh2^22 test draws. Copy ranking
enumerates all12,818,912 labelled hierarchies with a certified upper-envelope
pruning rule; recursive ranking expands every history as exact Fractions.
EXACT_TOP50_CONTROLS.json retains all selected bins, tests and enumeration proofs.

Exact recursive prices are checked by a separate exhaustive expansion of
all ordered split histories, summing duplicate topology masks as Fractions.
Every support probability and normalization is compared. Copy-law prices use
an independent80-digit Decimal parent/depth DP against the compiled DP.
All5040 distinct relabellings are enumerated; Fraction comparisons resolve
recursive ties, and80-digit Decimal resolves copy near ties (equality at65
relative digits). Its minimum separation is recorded separately when audited.

The MAPW factory, Books schedule, null packer, metric/window counter and
frontier code are byte-exact909 copies. Fresh arms call those unchanged
functions with seed(912,stage,arm,TEXT/NULL,source,index); the fresh baseline
uses unchanged906 TGEN_DGEN including its native seed function. ArmA tree
seeds are seed(912,stage,A,index), armB seed(912,stage,B,index), shared across
C1/G3L. All source proposal/rejection records, texts, atoms, trees, metrics,
windows and language/book provenance are in ignored JSONL. There is no MAPW
selection or tree rejection. All public text is readable by construction.

Frozen expected cheapest probability1/432; raw8.754887502163468 bits;
menu log2(15)=3.906890595608519; total12.661778097771986. The construction
check is29.359650348666296 bits before909's menu. Other exact probabilities,
all sampler tests, language strata, shares and the final step label are in
PRICES/CONTROLS/PILOT/ARMS/RECOUNT/DECISION.json. Bulk hashes/sizes are recorded
in GENERATED_MANIFEST.json; final source hashes in FINAL_CODE_PINS.json.

Expected final label is **FAILED_CONTROL**. The mandatory exact-top50 checks
fail for RECENCY_COPYa1__WEST (p=.001324444311218046) and
RECENCY_COPYa2__WEST (p=.0056010953242511645);22/24 pass. The original
empirical-bin controls all pass. Failed checks are retained without new draws;
FAILED_CHECK_DIAGNOSTIC.json recomputes the same saved probabilities and
p-values independently. No share is credited. Conditional A counts are78/81,
unconditional B12/24 per1024 C1/G3L; baseline16/512 each; all4096 nulls0.

Keep that stage ordering: the original empirical checks permit construction
of the saved diagnostic arms, then the additional mandatory exact-bin checks
fail and override their interpretation. Calling arms912.py for the first time
after that failure correctly refuses another run. No later sampling or rescue
is authorized by this reproduction recipe. For Git delivery, use
`git -c pack.threads=1 -c index.threads=1 ...`; the initial synchronization pull
in the original run lacked explicit Git thread caps, so its internal thread
count is unverified. Numerical workers were limited to at most two.
