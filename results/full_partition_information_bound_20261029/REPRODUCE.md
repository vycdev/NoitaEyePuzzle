# Reproduce step 181 without overwriting the retained receipts

Python 3.12 standard library only; no packages, network, books or historical generated inputs. Run from the repository root. The three frozen files are pinned in FREEZE.json. `census.py` uses path composition; `verify.py` independently constructs keys/sources and evolves explicit decks, with source-outer main enumeration. All loops are single-process and single-thread. No randomness is used.

The following creates a new isolated task-local output directory. Preserve original receipts. The fresh monotonic start is required for a later reproduction; original START.json intentionally enforces the original 3.5-hour cap.

```sh
step181_root="$PWD/results/full_partition_information_bound_20261029"
step181_replay="$step181_root/generated/replay"
mkdir -p "$step181_replay/generated/tmp"
cp "$step181_root/census.py" "$step181_root/verify.py" "$step181_root/PROTOCOL.json" "$step181_replay/"
export TMPDIR="$step181_replay/generated/tmp"
export PYTHONDONTWRITEBYTECODE=1
/Users/vycdev/eyeloop/venv/bin/python -B - "$step181_replay" <<'PY'
import datetime,json,sys,time
from pathlib import Path
p=Path(sys.argv[1])
s={'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),
   'monotonic':time.monotonic(),'cap_seconds':12600,
   'delivery_reserve_seconds':1200,'workers':1}
(p/'START.json').write_text(json.dumps(s,indent=2)+'\n')
PY
/Users/vycdev/eyeloop/venv/bin/python -B "$step181_replay/verify.py" pilot
/Users/vycdev/eyeloop/venv/bin/python -B "$step181_replay/census.py" main
/Users/vycdev/eyeloop/venv/bin/python -B "$step181_replay/verify.py" main
/Users/vycdev/eyeloop/venv/bin/python -B - "$step181_root" "$step181_replay" <<'PY'
import hashlib,json,sys
from pathlib import Path
original,replay=map(Path,sys.argv[1:])
assert json.loads((original/'SUMMARY.json').read_text())==json.loads((replay/'SUMMARY.json').read_text())
for name in ('JOINT.jsonl','JOINT_SECOND.jsonl','MODEL.json','AUXILIARY_N4.json'):
    assert hashlib.sha256((original/'generated'/name).read_bytes()).digest()==hashlib.sha256((replay/'generated'/name).read_bytes()).digest(),name
print('Exact summary and all four deterministic bulk hashes agree.')
PY
```

The post-census `supplement.py` derives capacity/collision/entropy tables from the completed original summary and pins allowed historical note/specification inputs. It is not required for the independent integer census and should not be run inside the nested replay directory because its provenance paths intentionally refer to the repository. `nonuniform_legal.py` is a supplementary legal-key realization of the nonuniform-deck counterexample: it can be copied into the isolated replay and run there; it needs only the copied census/verify modules. Neither helper alters the finite prior, observation contract or main counts. Their post-census status is disclosed in the report.

Expected N4: 768 legal factorized keys,64 sources,408 effective encoders,49,152 integrated cases,1,179,648 explicit deck cases,1,944 paths. Expected N5:21,120 legal factorized keys,1,370 effective action pairs,12,000 effective encoders,64 sources,32 plaintext classes,1,351,680 total integer mass,732,000 joint cells. Q/M/R supports136/4/3. The two complete joint serializations have SHA-256 `70f444c9704477640eaf9f46dc8abfd53872f35edc34ede5f53883c4b418b44b`.

The generated manifest records four ignored files totaling46,634,959 bytes. Frozen main scientific code was not modified after any enumeration. Timing and later delivery metadata are deliberately not expected to reproduce byte-for-byte.
