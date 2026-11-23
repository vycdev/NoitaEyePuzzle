# Replay step 1641

The 29-card practice encoder emits from the supplied floor reader, advances the deck by one slot and applies the current letter’s move. A move permutes up to five positions. Each of the nine bodies starts from the same reset deck. The worker received the complete source and ciphertext with empty reset-name and move lists. It received no key hint, language-score table or other practice packet.

`FREEZE.json` pins the prior worker and solver files, seed 1409, reader positions and 900-second inclusive budget. The case input receipts pin the archived 960-letter plant, crop, shuffle and evaluator answer, along with the two derived full crops. All inputs are in the lane 1 checkout and the prior receipts supply their digests. The adapter extracts the answer’s plaintext field in the controller. The worker opens only its own full crop, outcome file and temporary outcome file through the existing read allowlist.

The original controller command, after creating the owned scratch subdirectories and writing the current uptime anchor, was:

```sh
~/eyeloop/venv/bin/python -B scripts/wf1641_fullcrop.py
```

For a fresh replay of a dispatched packet, rebuild its full crop from the matching archived plant or saved shuffle and the answer’s `plaintext` field via `full_crop` in that script. Check its digest against the case input receipt before dispatch. Use the original prefix worker with a 900-second deadline that includes startup and formula construction. Pass `-` for the prior certificate. The controller checks disk space, collects child CPU time, limits dispatch to one worker and reaps it.

For a quick replay of a retained key, run from the repository root with the pinned Python environment:

```sh
PYTHONPATH=scripts ~/eyeloop/venv/bin/python -B - <<'PY'
from fm1577_common import read
from wf1641_fullcrop import OUT, checked, verify_key

retained = read(OUT / "RETENTION.json")
for row in retained["certificates"]:
    packet = read(checked(row["input"]))
    key = read(checked(row["output"]))["certificate"]
    print(row["label"], verify_key(packet, key))
PY
```

The saved 960-letter control uses `generated/wf1635/packets/FI0-prefix.json` and `generated/wf1635/outputs/FI0-prefix.json`. Its exact replay uses the same `verify_key` helper, with 960 letters across nine cropped bodies. The control remains outside every full-crop worker’s read allowlist.
