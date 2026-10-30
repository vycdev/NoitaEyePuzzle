# Reproduction and input allowlist

Python 3.12 standard library only; no packages, network, corpora, game or Eye
inputs. All imports are task-owned files. No 496/553 enumerator or classifier
is imported. Read-only historical inputs:

- `notes/SINGLE_REGISTER_COMMUTATION_20261030.md`
- `notes/MINIMUM_FAITHFUL_REGISTER_ESCAPE_V2_20261030.md`
- `results/minimum_faithful_register_escape_v2_20261030/witness_comparison.json`
- `results/minimum_faithful_register_escape_v2_20261030/census.json` (reference
  expectations only; no census function consumes this file)
- `AGENTS.md`, targeted duplicate checks in `notes/IDEAS.md` and
  `data/research-map.json`, and `scripts/check_artifact_budget.py`.

The new enumerator constructs S3 from normal forms r^i s^j and enumerates
presentation homomorphisms on 1..5 labels. The main DP uses the relative group
state g^-1 q. The independent rebuild uses literal ordered pairs of six
physical states. The final consumer reconstructs right updates by composing
the serialized output permutations; it has no group/enumerator import. It
checks every full-depth count again, literal depth-4 paths for all 570 tuples,
selected witnesses and mutated time/return flags.

From the repository root, choose a name that does not already exist:

```sh
PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 NUMEXPR_NUM_THREADS=1 /Users/vycdev/eyeloop/venv/bin/python results/delayed_register_rejoin_census_20261030/replay589.py --name replay_new
```

This runs pilot, full census, empty-storage physical rebuild, comparison and
independent consumption serially. A fresh three-hour clock applies to a future
reproduction; it does not extend the original task. It updates compact receipts
and writes bulk only under the new owned `generated/replay_new/` directory.
`SUMMARY.json`, `WITNESSES.json`, `legal_domain.json` and `per_tuple.json` have
deterministic scientific content. Clock records and measured durations vary.
The certified original bulk is `generated/certified/`. `MANIFEST.json` records
SHA-256 and byte size for retained ignored files, including logs. Early
certificate-format intermediates were removed after count agreement; no
historical source or receipt was changed.

Original staged commands (the historical CLI enforces the original deadline):

```sh
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python results/delayed_register_rejoin_census_20261030/census589.py pilot --storage results/delayed_register_rejoin_census_20261030/generated/certified
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python results/delayed_register_rejoin_census_20261030/census589.py full --storage results/delayed_register_rejoin_census_20261030/generated/certified
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python results/delayed_register_rejoin_census_20261030/census589.py rebuild --storage results/delayed_register_rejoin_census_20261030/generated/certified
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python results/delayed_register_rejoin_census_20261030/census589.py compare --storage results/delayed_register_rejoin_census_20261030/generated/certified
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python results/delayed_register_rejoin_census_20261030/verify589.py --storage results/delayed_register_rejoin_census_20261030/generated/certified
```

All numerical pool variables were set to one for the original runs, though
these scripts import no numerical libraries. The shell's `python` alias was
absent at preflight; the explicit venv interpreter above was used thereafter.
