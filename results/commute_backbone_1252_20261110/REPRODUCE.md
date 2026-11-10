# Reproduction — COMMUTEBB1252

Start2026-11-10T11:54:48Z; all elapsed UTC seconds charged against10800s.
Every stage checks6GiB free disk. At most one numerical controller plus one
own single-thread CP-SAT child; no other process is interrupted. Large CP
children have a total call cap, are killed only on that cap, and are reaped.

From the repository, with `/Users/vycdev/eyeloop/venv/bin/python` (Python3.12.15):

```
python scripts/cb1252_run.py stage0
python scripts/cb1252_sources.py
python scripts/cb1252_exact.py correctness
python scripts/cb1252_exact.py extra_correctness
python scripts/cb1252_controls.py roundtrips
python scripts/cb1252_controls.py pilot
python scripts/cb1252_fill.py
python scripts/cb1252_run.py mixtures
python scripts/cb1252_run.py stage3
python scripts/cb1252_run.py compact
python scripts/cb1252_handoff.py
python scripts/cb1252_audit.py run
python scripts/cb1252_finish.py
python scripts/cb1252_audit.py manifest
```

The historical START constant deliberately refuses a later three-hour run;
for reproduction copy these task scripts to a new owned namespace and record
a new start. Do not overwrite these historical receipts. Authenticate downloaded
raw/normalized bytes against SOURCES.json before claiming a byte-identical replay.
An updated public book is a new source, not the same cohort.

Dependencies: ortools9.15.6755, python-sat1.9.dev17; the computation itself does
not require numpy/scipy. All library thread env vars are set to1 before imports.
No package installation was needed. macOS/Apple Silicon; no Windows helpers.

`stage0` regenerates all maximal survivors from the committed1251 monotone
clauses and authenticates any locally available original generated census.
Thus missing ignored1251 outputs are not a blocker. It pins the contract,
census, windows and1164/1247/1248/1251 source commits. The all48 S3 sets and
largest U set are tested; all736 U sets also receive direct squares.

Public books: [Fear Stalks the Village, PGA](https://gutenberg.net.au/ebooks14/1402101h.html)
and [Setä Samulin ylioppilaana, PG79956](https://www.gutenberg.org/ebooks/79956).
SOURCES describes the exact metadata audit, aliases rejected, and FI legacy
candidate-range qualification. These are development sources, never a blind
recovery gate. All36 source forks are conditioned before drawing keys; other
source equalities are projected from the selected1251 backbone/background.

Pilot source seeds:1252200000 +100000*(U) +10000*(FI) +case, case0..9.
Key seeds add1000000,2000000,3000000 for free,abelian,cyclic. The abelian prior
is a random conjugate of a faithful C2^2×C3^2 action on eight4-card/five9-card
orbits plus six fixed sites. The cyclic prior uses a uniform random83-card
permutation, not necessarily an83-cycle. All three use27 independent letter
moves/exponents, readers3a, and a random common reset deck. No all-pair
no-double prior is imposed. Exact copy-map algebra does not need it.

Each packet has a literal arm and a bounded menu of one-physical-cell edits
inside declared copies. Half the cases begin inside overlaps, half outside.
The first unselected draw records detection. The first closure-undetected edit
is then used for the stronger contamination challenge, without source/key
redraw or extension-outcome selection. All misses/exhausted menus are retained.
If a region menu exhausts, `cb1252_fill.py` extends it to all copied cells
and all26 alternative letters, keeping the same source/key and recording the
old exhausted menu. The rate-matched mixture reuses these exact pairs at the
inherited1251 language/region miss rates (pooled S3.025/U.125);
it is not a second independent sample. See PLAN/POWER/RATE_MATCHED for the
pre-Eye admission rule and its qualification.

Input seeds/bytes are deterministic. Timing-dependent capped solver responses
may change with machine load; replaying one does not regrade the retained run.

Bulk is only under ignored `generated/cb1252`; BULK_MANIFEST gives hashes,
sizes and commands. Development attempts are retained separately and receive
no final-cohort or rejection credit. REPAIRS records the supplied-witness
wrapper issue, full verification, performance-only construction and source-fork
tightening. No task writes under tw1249/sb1250 or any other lane.

The Eye input is solely committed `data/derived/messages.json`, nine named
header-removed bodies. Only copy-map facts are measured: no Eye key, decoder,
language score or readable-text selector. No owner recovery-gate credit.
