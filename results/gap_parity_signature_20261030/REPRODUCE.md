# Step735 reproduction and provenance

This run starts2026-10-30T14:36:41Z, with a4-hour UTC-elapsed awake charge and25-minute delivery reserve. Source/key namespace735000000; excluded32-block pilot735100000+, paired main735200000+; bootstrap735090000. Actual main n1024 follows the frozen complete-pilot forecast. All scientific parameters, primitive definitions, job IDs, null subset and rank thresholds are in PROTOCOL.json, MAIN_FREEZE.json and the saved job maps. Overall verdict FAILED_CONTROL is mandatory: the separate Stage5 reporter was checked after natural census rows. The numerical contrast EDGE_SURVIVES earns no weights and changes no reference.

Use `/Users/vycdev/eyeloop/venv/bin/python`, Node24, NumPy and SciPy (versions in GENERATED_MANIFEST.json), with one numerical thread. Set `PYTHONDONTWRITEBYTECODE=1`, `OMP_NUM_THREADS=1`, `OPENBLAS_NUM_THREADS=1`, `MKL_NUM_THREADS=1`, `VECLIB_MAXIMUM_THREADS=1`, `NUMEXPR_NUM_THREADS=1`, `UV_THREADPOOL_SIZE=1`, `EDIT_NAMESPACE=735000000`. Put TMPDIR/XDG_CACHE_HOME under this task's ignored generated/. At most two active workers. No install or network source fetch occurred.

Do not overwrite historical outputs or rerun the Eye loader. `EYE_STARTED.json` is exclusive; `eye735.py` was executed exactly once after committed PRE_EYE_SEAL.json. All later consumers use EYE_RECEIPT.json. No raw Eye hash or raw label-array copy exists in this task.

## Saved census

INPUTS.json and CENSUS.json identify exact read-only completed study files and hashes. Required644/703 packet/row hashes match the committed730 authentication. The original sequential counter was interrupted through its own exec session, retaining its complete644/703/632 cohorts and preserving its unfinished prefix. `dispatch735.py` partitions remaining file line indices modulo2, importing exactly the same frozen `packetrow` consumer. The662 JSON row array requires a unique(trial,id) join, not its sorted position; an assertion stopped the positional join before a value was returned. Logs and schema repair are preserved.

The hard Stage3 limit ends at39min58.782057sec. For680, source job trial sets exactly certify complete S0_R_6_3, S3x_K0 and S3x_R_6_3; six longer arms are excluded. P5's resolved705 file was not fully recounted before the merge reserve, so every partial P5 row is excluded. UP_SUM2/DOWN_SUM2's alternate saved-bulk path was unresolved within that cap; the checked685 pilot has neither ID. Lane4 DP24 bulk was absent at the explicit path. These are not zero estimates. To reproduce canonical tables, use the completed cohort/arm sets in CENSUS.json, not a new machine's time-dependent partial prefix. All discarded prefixes remain in generated/ and the manifest.

`census735.literal` uses within-body pair loops; `positions` independently uses equal-label positions. Both agree on every accepted packet. Opening removal and node-pair deduplication use actual prefix trees. `CENSUS_TABLES.json` is an index of disjoint per-cohort JSON maps; `common735.load` assembles it with uniqueness/count checks. The initial oversized combined table and failed artifact check are retained; a later commit splits it without numerical changes and without rewriting history. DOSE_CURVE.csv joins current Omega to already committed632 S2/J5/C5 values; the component-J dose curve was not measured before the cap. Git normalizes CSV newlines; `inherited_curve735.py` recreates the original sealed CRLF working bytes with identical cells.

## Fresh packets and independent physical checks

`prepare735.py` originally copied the named644 `reused611/` JavaScript closure and nine public books into this task's generated/closure and generated/public. For reproduction, copy only those exact public/code inputs; do not rerun a historical receipt-writing setup in place. The worker uses the same exported `T.packet` source entrypoint as644. Its first attempted internal `editedSource` call produced a zero-byte packet file and was fixed without changing the source law or seeds. That failed attempt and its clock charge remain in the receipts.

The historical production calls are:

```sh
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python results/gap_parity_signature_20261030/controls735.py
node --single-threaded --v8-pool-size=1 results/gap_parity_signature_20261030/certify735.cjs
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python results/gap_parity_signature_20261030/census735.py pilot
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python results/gap_parity_signature_20261030/study735.py
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python results/gap_parity_signature_20261030/final_control735.py
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python results/gap_parity_signature_20261030/rebuild735.py
```

They retain this run's clock and exclusive destinations; do not execute them against already populated historical paths. A fresh reproduction needs an explicitly declared new administrative execution budget/output directory, without changing any science/seed/job setting.

To regenerate packets without touching original output, set the environment above including `NOITA_DATA_ROOT` to this task's generated/public, make a new directory under generated/, and invoke:

```sh
node --single-threaded --v8-pool-size=1 results/gap_parity_signature_20261030/worker735.cjs results/gap_parity_signature_20261030/generated/main/jobs.json NEW_OWNED_PACKET_PATH NEW_FINITE_UTC_DEADLINE_SECONDS
```

The destination must not exist. If a job file must be regenerated, use `study735.balanced(735200000,1024)` in order, stage=`main`, null=`index<512`; pilot uses735100000,n32,null=true. The exact worker code/source/public input pins are retained. Every original uses a separate inverse-card-location encoder/decoder; every null has histogram/opening/divergence/protected-permutation/no-double checks. Main validation audits16 distinct balanced all-role blocks and regenerates8 complete seed blocks.

## Report-only rebuild in a new empty owned directory

`rebuild735.py` independently reconstructs primitive summaries, exact Fraction ranks, paired combinatorial tails, all tables, and2,000 whole-block book/language/null-stratified resamples. The original recorded empty rebuild is complete. For a subsequent read-only numerical replay, copy only compact reference files into a new generated/ root, link the four exact serialized inputs read-only, and redirect the consumer's administrative output/clock bindings. No science or draw plan is changed:

```python
import pathlib, shutil, sys, time
p = pathlib.Path('results/gap_parity_signature_20261030').resolve()
sys.path.insert(0, str(p))
import common735 as C, rebuild735 as R
out = p/'generated'/'report_replay_NEW'
out.mkdir()
ng = out/'generated'; ng.mkdir()
for name in ['STAGE4.json','STAGE4.md','BOOTSTRAP.json','CENSUS_TABLES.json'] + C.load(p/'CENSUS_TABLES.json').get('_parts', []):
    shutil.copyfile(p/name, out/name)
# load() assembles the index; obtain the physical part names from the JSON index.
import json
for name in json.loads((p/'CENSUS_TABLES.json').read_text())['_parts']:
    shutil.copyfile(p/name, out/name)
for name in ['main','census_rows.jsonl','resamples.npy','resample_plan.npy']:
    (ng/name).symlink_to(p/'generated'/name, target_is_directory=(name=='main'))
R.P, R.G = out, ng
R.clock = lambda stage: None  # historical guard replaced by the new replay's budget
R.save = lambda name, value, base=out: C.save(name, value, base)
start = time.monotonic()
R.run()
assert time.monotonic()-start < 1800
```

`rebuild_eye735.py` independently rebuilds all645 Eye placement tables using aggregate receipts only, with no raw read/hash. Gaps4/9 and Omega2–12 are placed against every accepted census arm; extended Omega/max2–64 are explicitly unavailable for optional short-reference spectra, never extrapolated. `gap_bands735.py` applies the frozen doubled-inclusive-tail rule to the already independently rebuilt per-gap ranks. The maximum over aggregated gaps2–64 is the selection-adjusted descriptive statistic. All targets remain exposed/post hoc; no family-wide exclusion or plaintext claim follows.
