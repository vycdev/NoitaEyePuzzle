# Reproduce Marathon54

Use the owner's Python3.12 venv `/Users/vycdev/eyeloop/venv/bin/python`, NumPy,
SciPy, Node and clang++. No package download is required. All numerical library
threads and Node pool sizes are set to1 by runtime900. Work in a fresh checkout
with an empty task-owned generated/ directory; generation uses exclusive-create
files and will not overwrite a recorded cohort. The final scientific namespace
is `900, construction-repair2`; seed() is SHA256 of compact sorted JSON,
first16 hex digits. All packet IDs/trial formulas are in generate900.py.

1. Create `results/marathon54_20261102/generated/{tmp,cache}`. With this task
   directory on sys.path, import runtime900 and call `setup(build=True)`.
   It compiles the four pinned committed C++ sources into task-local dylibs.
   Read-only code relocation avoids the legacy observer's Eye-reporting imports.
2. Invoke `generate900.py controls SB3L` and `generate900.py controls FSL`
   with the explicit venv Python, at most those two workers concurrently.
   Both use512 packet indices,256 train then256 held-out. The I_ARC null arms
   share each freshly sampled source but have separate fresh keys.
3. After both workers have exited, invoke `analyze900.py controls`. It computes
   all candidate/control-only S2 comparisons,32×32 relabellings, and four
   operational faults through the production label wrapper. Invoke recount900
   after generation, or after the pilot for the complete final recount.
4. Prepare the pilot key caches **serially, before launching two workers**:
   import runtime900 as R and `trial` from generate900; call R.setup(); for
   each text in SB3L,FSL call
   `R.bases([dict(trial=trial('pilot',text,i,m),A=27 if i%2==0 else 30)
   for i in range(512) for m in ('K_N1','W_N1')], 'pilot_'+text+'_keys')`.
   The one Python parent and one Node helper are the only active work here.
   Subsequent workers load and verify these caches and spawn no helper.
5. Invoke `generate900.py pilot SB3L` and `generate900.py pilot FSL`, at most
   two workers concurrently, then `analyze900.py pilot`. There are seven
   machines per text,512 packets/machine:7,168 pilot packets. This descriptive
   pilot is authorized even when an empirical stage2 control fails, but cannot
   authorize main/Eye access in that case. FREEZE.json records the binding stop.
6. Only if FREEZE.main_authorized is true, prepare main natural-K/W keys
   serially in the same way using stage='main', range(1024), tags
   `main_`+text+`_keys`; omit those keys if KW has no passing names. Invoke
   `main900.py generate SB3L` and `main900.py generate FSL`, at most two
   workers, then `main900.py analyze`, then `main900.py placement`.
   The last command is the sole permitted committed Eye read, conditional
   on the recorded main separator gate. No raw read is allowed otherwise.
7. Invoke `recount900.py`, `rebuild900.py`, then `deliver900.py`. Recount uses
   a separately expressed literal counter and inverse decoder on every saved
   audit sample. Rebuild computes KDE values by direct exponent sums and AUC
   by bisect ranks, without importing stats900. It reconstructs final and
   injected-fault labels from saved rows. Deliver writes the compact note,
   FINAL and bulk SHA256/size manifest. Shared ledger/map housekeeping follows.

Exact source plans are read only from lane1's881 generated/plans/REAL_i.json,
or the same path under lane2 if absent locally. Their equality partition is
checked against committed884 SB3L. FSL is the committed884 fenced companion
used by887; redundant edges are derived only from its equality groups.
Public books are `results/eye_map_source_20261030/generated/books.json`;
metadata/rotation are committed884 SOURCE_MODELS.json. Missing public models
are regenerated in memory by sb878.model; no unavailable Windows data is used.
Source sampling repeats only for the frozen no24 admission, never for a score.

The discarded first control cohort under generated/controls_construction1
uses the earlier `construction-repair1` seed namespace. The original analyzer
was interrupted before any comparison receipt or viewed number. Its packet
bytes, logs and hashes are retained for audit, excluded from every final table.
To regenerate that audit-only cohort, replace only the seed namespace with
construction-repair1 in a separate fresh copy, preserving all final artifacts.
Precheck keys/seeds are recorded in their generated key jobs and repair receipts.

Gaussian bandwidth, LR sign, two-bit thresholds, replication rule, main Holm
family, selection tie-breaker and Eye placement procedure are specified in
PROPOSALS.md and FREEZE.json. The S2 control-only addendum was written during
the first generation before any comparison number, not before simulation;
it never enters the graded pilot. Calibration is held-out reliability assessment,
not a fit to held-out density values or an assertion of actual cipher-origin odds.

Bulk files are deliberately ignored; GENERATED_MANIFEST.json records exact
sizes/hashes. Scientific source/data results do not depend on UTC timestamps,
worker completion order, other clones' running studies or any Eye answer.
No file under either forbidden concurrent result directory is a dependency.
