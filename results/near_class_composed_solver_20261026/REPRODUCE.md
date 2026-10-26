# Reproduction and input boundary

This is a synthetic feasibility experiment, not an exact-plaintext gate. No Eye
file or historical evaluator answer is an input. Only the public corpus paths
and historical implementation/receipt paths in SCOPE.json are read. The wrong
Finnish cribs use the separately pinned public Gutenberg 45046 text.

Dependencies: existing Python 3.12, clang++, C++17 standard library, Windows
QueryUnbiasedInterruptTime. No packages, downloads or installation are needed.
All temporary/compiler/cache files belong in this task's ignored generated/.

```powershell
$taskGen = Join-Path $PWD 'results/near_class_composed_solver_20261026/generated'
New-Item -ItemType Directory -Force -Path (Join-Path $taskGen 'tmp'),(Join-Path $taskGen 'pip-cache') | Out-Null
$env:TEMP = Join-Path $taskGen 'tmp'
$env:TMP = $env:TEMP
$env:PIP_CACHE_DIR = Join-Path $taskGen 'pip-cache'
$env:PYTHONDONTWRITEBYTECODE = '1'
```

The native packet format is `n a message_count`, then for each message its full
ciphertext length and known-prefix length, its complete ciphertext labels, and
the known plaintext prefix. Bodies reset to identity; output precedes update.
The optional explicit synthetic component file starts with a mask:
1=Q, 2=read bank, 4=letter transpositions, then n Q cells, a reads, and a pairs.
An identity pair is -1 -1. Unknown-key benchmark runs have no component file.

Compile a **new** executable and choose an unused task-owned output name:

```powershell
clang++ -O3 -std=c++17 scripts/near_class_composed_solver_20261026.cpp -o "$taskGen/solver/reproduction_new.exe"
& "$taskGen/solver/reproduction_new.exe" "$taskGen/solver/en_01_full.txt" "$taskGen/solver/en_01_full_reproduction_new.json" 240
```

The native program opens the explicitly named output for writing; it does not
itself protect an existing destination. The Python controller enforces unused
destinations and seals input/output/source/binary hashes before evaluation.

Original order: setup; initial failed compilation and nonlaunch; corrected v1
build; v1 component controls and tiny controls; local-domain audit correction;
v2 composition/isomorph/orbit source adoption and compilation; final component,
tiny, exhaustive, forced-restart and domain audits; freeze; generate; full;
partial; wrong-crib generation/rejection; complete-key/renaming witnesses;
independent seed replay; summary and closeout. DEVELOPMENT_LOG.json records
the corrections. Earlier task-owned source versions and outputs are preserved
under generated/, hashed in GENERATED_MANIFEST.json. The canonical C++ source
is the final frozen v2 source. No benchmark was tuned after its answers.
BUILD_v2_METADATA_CORRECTION.json clarifies that BUILD_v2.json inherited the
v1 clock and lists a canonical reproduction command; the actual v2 compilation
used the byte-identical generated/source_versions/composed_candidate_v2.cpp.
After search, independent wrong-word certificates and three deterministic orbit
fixtures are added as correctness checks without changing the frozen solver.
The existing Git text normalization stages these source/controller files with
LF, while their frozen Windows worktree bytes have CRLF. SOURCE_TRANSPORT.json
records both hashes and exact reconstruction into a new task-owned copy.
No Git setting or frozen file is changed. On a checkout with different newline
rules, normalize a new copy to CRLF before comparing the raw frozen hashes.

Base seed 20261026171650. Component source/key draws use base+1; initial tiny
controls base+2; eight main cases base+100; wrong source roots base+400;
full-key/renaming/alternative witnesses base+600; exhaustive reset-consistent
tiny controls base+700; forced-restart finite audit base+800. The local-domain
C++ audit uses seed 26171650. The solver's restart value order uses 20261026.

To regenerate into a fresh directory, use the following single Python process
so OUT/GEN overrides persist across stages. Source generation
uses the exact public development corpus JSONs in SCOPE.json. Every full/partial
packet and newly generated key/plaintext is independently replayed by the
`regeneration` analysis stage. Never point generation at preserved outputs.

For a separately authorized timed reproduction (choose a new directory name):

```powershell
@'
import ctypes,json,os,sys,time
sys.dont_write_bytecode=True
sys.path.insert(0,'scripts')
import near_class_composed_solver_20261026 as c
import near_class_composed_analysis_20261026 as a
c.OUT=c.GEN/'reproduction_new'
assert not c.OUT.exists()
c.GEN=c.OUT/'generated'
c.START=c.stamp()
for sub in ['tmp','pip-cache','solver','evaluator','controls','source_versions']:
    (c.GEN/sub).mkdir(parents=True,exist_ok=True)
os.environ.update(TEMP=str(c.GEN/'tmp'),TMP=str(c.GEN/'tmp'),
                  PIP_CACHE_DIR=str(c.GEN/'pip-cache'))
first=dict(stage='Reproduction start',utc=c.START,epoch=time.time(),
           awake=c.awake(),initial_active_seconds=0)
(c.OUT/'CLOCK.jsonl').write_text(json.dumps(first)+'\n',encoding='utf8')
assert ctypes.windll.kernel32.SetThreadExecutionState(0x80000001)
try:
    c.setup();c.build();c.controls();c.tiny();c.freeze();c.generate()
    c.batch('full');c.batch('partial')
    a.wrong_generate();a.wrong();a.certificates();a.witnesses()
    a.regeneration();a.summary()
finally:
    ctypes.windll.kernel32.SetThreadExecutionState(0x80000000)
'@ | python -
```

These original paths now exist: use a fresh OUT/GEN and matching initial clock
for any rerun. Reproduction is not an implicit authorization for a new run.

The local-domain audit has no corpus/evaluator input. Compile
scripts/near_class_composed_audit_20261026.cpp and pass a new JSON destination.
The current auditor includes the original 1,152 random/exhaustive checks and
three deterministic gcd/orbit fixtures (DOMAIN_AUDIT_CONFIRMATION.json).
The restart wrapper sets the first restart threshold to one conflict, then
keeps the production schedule; its 48 tiny cases are exhaustively enumerated
by the `restarts` analysis stage. It is not the benchmark binary.

Every native/controller long stage requests temporary system wakefulness and
resets it on exit. UTC and the unbiased awake clock are sampled before/after
each native case and at stage checkpoints; the global cap includes setup and
closeout. Only an own-child awake watchdog may terminate its own subprocess.
No power/event logs or persistent settings are used. The benchmark is serial;
some short pre-freeze correctness audits overlap component controls.

After staging compact artifacts and documentation:

```powershell
python scripts/build_research_map.py
node tests/test_research_map.cjs
python scripts/check_artifact_budget.py
git diff --cached --check
```
