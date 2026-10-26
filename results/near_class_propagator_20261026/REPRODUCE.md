# Reproduction and input boundaries

Python 3.12, the already available clang++ compiler, and the C++17 standard
library suffice for generation, native solving, and independent physical replay.
The optional token-oracle diagnostic also uses the existing repository-local
NumPy installation under the preceding task's generated/python-cp directory.
This run installs and downloads nothing. The native solver does not import a
SAT/CP package or language model, discover files, or access evaluator storage.

All historical corpus/model prerequisites are pinned in SCOPE.json. The public
Finnish false-crib source is additionally pinned in WRONG_SOURCE_ADDENDUM.json.
No historical evaluator answer or Eye file is a prerequisite.

Set temporary/cache paths before any helper or compiler invocation:

```powershell
$taskGen = Join-Path $PWD 'results/near_class_propagator_20261026/generated'
New-Item -ItemType Directory -Force -Path (Join-Path $taskGen 'tmp'),(Join-Path $taskGen 'pip-cache') | Out-Null
$env:TEMP = Join-Path $taskGen 'tmp'
$env:TMP = $env:TEMP
$env:PIP_CACHE_DIR = Join-Path $taskGen 'pip-cache'
$env:PYTHONDONTWRITEBYTECODE = '1'
```

The recorded original run stages were setup, build, controls, tiny; a pre-freeze
inverse-singleton enhancement and exclusive-name revalidation; freeze, generate,
full and partial. The analysis stages were witnesses, wrong_generate, wrong,
language, probes and exhaustive_audit. Full, partial, wrong, and some diagnostic
workers overlap; their awake elapsed limits include shared-load scheduling.
Current C++ source is the frozen final solver. BUILD.json describes the first
pre-enhancement build; BUILD_v2.json and PROTOCOL.json identify the final build.
DEVELOPMENT_LOG.json commits both source versions. Do not rerun original stages
into the preserved results directory: receipts and outputs are exclusive.

For one native reproduction into a **new** output path, compile the current
source to a new ignored executable and use an existing committed-by-hash
synthetic packet:

```powershell
clang++ -O3 -std=c++17 scripts/near_class_propagator_20261026.cpp -o "$taskGen/solver/propagator_repro.exe"
& "$taskGen/solver/propagator_repro.exe" "$taskGen/solver/en_01_full.txt" "$taskGen/solver/en_01_full_repro.out.json" 240
# The optional fourth argument is an explicitly supplied synthetic-key file.
# Do not pass one for an unknown-key recovery benchmark.
```

Packet format is whitespace-separated integers: `n a messages`, then per
message `cipher_length known_prefix_length`, all ciphertext labels, and the
known plaintext prefix. The native result is JSON. An oracle file starts with
mask bits `1=Q`, `2=reads`, `4=swaps`, followed by all Q cells, all read sites,
and one pair per letter (`-1 -1` for identity). Initial deck is always identity.

The controller guarantees a new destination. The native executable itself
opens the explicitly named output path for writing, so a manual caller must
choose an unused task-owned output path and preserve old receipts.

To regenerate the synthetic packets without touching old files, use a fresh
repository-local directory and the unchanged seed. This setup-only example
does not run a long benchmark:

```powershell
@'
import os, sys
from datetime import datetime, timezone
sys.dont_write_bytecode = True
sys.path.insert(0, 'scripts')
import near_class_propagator_20261026 as c
c.OUT = c.GEN / 'reproduction_new'  # choose a new name for every run
assert not c.OUT.exists()
c.GEN = c.OUT / 'generated'
c.START = datetime.now(timezone.utc).isoformat()
for name in ['tmp','pip-cache','solver','evaluator','controls','source_versions']:
    (c.GEN/name).mkdir(parents=True, exist_ok=True)
os.environ.update(TEMP=str(c.GEN/'tmp'), TMP=str(c.GEN/'tmp'),
                  PIP_CACHE_DIR=str(c.GEN/'pip-cache'), PYTHONDONTWRITEBYTECODE='1')
c.setup()
c.build()
c.controls()
c.tiny()
c.freeze()
c.generate()
# With a separately authorized new measured-time budget:
# c.batch('full')
# c.batch('partial')
# import near_class_propagator_analysis_20261026 as a
# a.witnesses(); a.wrong_generate(); a.wrong(); a.language()
# a.probes(); a.exhaustive_audit()
'@ | python -
```

The benchmark seed is 20261026155526, controls use base+1/base+2, witness
sampling uses base+300, wrong-crib source sampling base+400, the token oracle
base+500 (solver name-search seed base+501), component/renaming witnesses base+600,
and independent exhaustive audits base+700, with base=20261026155426.
English wrong-crib draws in generate consume the same RNG stream as the case
generator; do not omit them when reproducing later case keys/inputs.

IDENTITY_ORDER_DEVELOPMENT_PROTOCOL.json records one separate development
variant as an exact literal old/new source transformation. Apply that replacement
once to the frozen C++ source, write only a new generated source/binary, and use
the two specified supplied-key controls followed by its two 60-second existing
known-plaintext packets. Keep the canonical propagator.exe untouched. These are
post-answer development probes, not new validation cases or benchmark reruns.

The independent transposition-domain audit has no corpus or evaluator input:

```powershell
clang++ -O3 -std=c++17 scripts/near_class_propagator_domain_audit_20261026.cpp -o "$taskGen/controls/domain_audit_repro.exe"
& "$taskGen/controls/domain_audit_repro.exe" "$taskGen/controls/domain_audit_repro.json"
```

It enumerates every complete identity/single swap against 512 partial-domain
systems at 4/6/64/83 cards, comparing feasibility and all supported cells. Its
seed is base+800. Choose unused output paths and preserve the original audit.

No new run is implicitly authorized by this document. A timed reproduction
needs a new owner/orchestrator instruction. Use UTC plus
QueryUnbiasedInterruptTime for measured awake elapsed time, including setup and
closeout; do not use UTC or perf_counter alone as a suspend-sensitive watchdog.
SetThreadExecutionState requests must reset on exit. The task controller only
permits termination of its own child if its awake watchdog is exceeded.

No result here authorizes Eye access. A future campaign must pass the separately
frozen exact-plaintext gate first; these exploratory diagnostics have zero credit.

Closeout checks, after staging only task-owned compact artifacts and documents:

```powershell
python scripts/build_research_map.py
node tests/test_research_map.cjs
python scripts/check_artifact_budget.py
git diff --cached --check
```
