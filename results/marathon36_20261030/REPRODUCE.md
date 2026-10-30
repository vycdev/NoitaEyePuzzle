# Reproduction and preservation

Use `/Users/vycdev/eyeloop/venv/bin/python` (Python3.12), one serial process.
The fixed-fixture reproduction uses the standard library only. No corpora or extra packages are needed because the frozen
empty-menu branch never opens a natural-source factory. Original seeds are in
PRIME_CENSUS, COVARIANCE, MASK_CONSTRUCTIONS and the code; all are737000000+.

The original order was `prepare737.py`, `stage2_737.py`, authenticated copy of
the committed EYE_GAPS receipt, `replay737.py`, `finalize737.py`, and
`deliver737.py`. These original orchestration scripts preserve the experiment's
start and hard cap; do not rerun them later to overwrite frozen receipts.

Run the supported fixed-fixture reproduction instead. It requires a fresh
empty directory under this task's ignored generated directory, verifies all
original seals before reading the inputs, re-enumerates every binary/ternary
fixture, repeats physical codecs/covariance/masks, and rebuilds the final
eligibility, numerical tables and Markdown reports. It compares canonical
JSON and bytes without overwriting originals or reading the Eye. Its separate
20minute reproduction clock does not alter the historical measured-awake clock.

```sh
PYTHONDONTWRITEBYTECODE=1 \
TMPDIR="$PWD/results/marathon36_20261030/generated/tmp" \
XDG_CACHE_HOME="$PWD/results/marathon36_20261030/generated/cache" \
/Users/vycdev/eyeloop/venv/bin/python \
  results/marathon36_20261030/reproduce737.py \
  --out results/marathon36_20261030/generated/reproduction_fresh
```

The only original Eye operation authenticated committed
`results/coded_reader_cover_20261030/EYE_GAPS.json` against its Git blob, then
parsed an owned copy. This was the frozen Stage2 signature check. No raw
input or dependency receipt was opened. The standalone reproduction does not
repeat even that receipt read; its mechanical results need no target input.

Full finite key laws are in CATALOG/PROTOCOL/THEORY. Fixture constructors pick
explicit legal identity and nonidentity keys; they do **not** implement a
claimed unbiased full-group key sampler. Full-support positivity is proved
algebraically. Prime17 binary census rows and native iid expected-count ratios
are distinct estimands, neither a natural-language rate nor mean blockwise
Omega. The noncommuting ternary supplement prevents binary commutator collapse
from masquerading as a nonabelian test.

The separate `markdown737.py` delivery check uses the already installed
`markdown-it-py` package to render the actual reports and check table shape,
row order and both serialized pre-cohort branches. Its version and rendered
HTML hashes are in MARKDOWN_RENDER_QA. No installation occurred. This HTML
check is additional to the standard-library numerical reproduction.

PROVENANCE_CORRECTION supersedes the erroneous exact-subset/alias wording for
DESCENT_SHUTTER in the preserved original freeze. The transition code, law,
values and primary gap kill are unchanged. One conservative logic-correction
slot is charged and all mechanical values replay identically.

GENERATED_MANIFEST gives hashes/sizes for the ignored receipt copy, initial
import cache, rebuilt reports and independent reproduction outputs. Every
tracked addition is owned by step737; no shared ledger/map or previous script
is changed. The authorized Git push is delivery, not an external research post.
