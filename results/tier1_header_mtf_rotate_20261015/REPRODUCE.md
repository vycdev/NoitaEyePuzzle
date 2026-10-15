# Reproduce screen24

Status: completed once; use a NEW output directory for reproduction.
Python3 standard library only. No old scripts/modules imported.

From the repository root (replace OUT with a new destination):

```powershell
python scripts/tier1_header_mtf_rotate.py --root . --out OUT --mode prepare
python scripts/tier1_header_mtf_rotate.py --root . --out OUT --mode actual --authorization ROOT_SOLE_LAUNCH_SCREEN24
```

Preparation runs four public known complete-key/body fixtures, validates only
the five exact pinned Grimm source files, clips source-start9/5 before
eligibility and preserves all original rows/origins. No canonical data is read.
The actual command physically reads canonical messages.json once. Never rerun
an actual into the original directory. All nine messages are exposed public
data. Controls do not count as a blind arbitrary-key recovery gate.

Model: c0 metadata; start fresh book0..82, remove/prepend each public c1..15
card label; bodyc16 uses j=p+v then Dnext[i]=D[j+Q(i)] modulo83. Each keyword
Q0=0; positions1..82 sort by(key[(i-1)modlen],i). Same Q/inventory/v acrossnine.
First body crib symbol identifiesv. No rho, missing entries, text repair,
modulo-small-alphabet wrapping, body gap skipping or header plaintext credit.
Literal key names/Qs are in KEYS.json; exact clips/inventories in BODY_CRIBS.

RESULT records counts and raw/decoded hashes for generated JSONL.gz streams.
TRIALS preserves every unique-Q/inventory/crib status and all checked shared
members. COMPLETE_KEYS preserves local crib-compatible complete parameters
(including known-invalid global keys), OUTPUTS their stopped ordinary decoded
prefixes, JOIN_KEYS only equal-v/Q/inventory group joins. READINGS deduplicates
nonempty uncribbed text with all origins and needs human reading. Empty streams
mean no candidate was generated; wire and ordinary-prefix/full-body checks have
separate credit. FORCED_CUT_SUPPORT is a deterministic all-body diagnostic,
not a statistical test; it did not skip local crib checks.

Large generated files remain ignored under generated/, including the public
control fixtures. Hashes and sizes in MANIFEST allow exact regeneration.
Current-time and timing metadata need not reproduce byte-for-byte. The script
and scientific source packet are SHA256-pinned before canonical access.
