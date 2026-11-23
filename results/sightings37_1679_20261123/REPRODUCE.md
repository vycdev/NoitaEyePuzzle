# Step 1679 count-only reproduction

`STAGE0.json` records the exact two opened practice packet and root paths, bytes and SHA-256 pins under `cases`, along with the inherited freeze and dependency pins. The audit uses the Mac Python 3.12 environment with the NumPy and python-sat versions recorded in the 1665 freeze. It runs the stock builder with a counting sink and makes zero CaDiCaL propagation or search calls.

Run from the repository root with `python` pointing to the eye-loop virtual environment. These two commands write separate copies of the censuses alongside the original ignored receipts.

```sh
python -B scripts/gs1679_audit.py census \
  generated/sealed37_1668/inputs/pilot-en-960.packet.json \
  generated/sealed37_1668/inputs/pilot-en-960.root.json \
  generated/sightings37_1679/pilot-en-reproduction.json
python -B scripts/gs1679_audit.py census \
  generated/sealed37_1668/inputs/fi0-960.packet.json \
  generated/sealed37_1668/inputs/fi0-960.root.json \
  generated/sightings37_1679/fi0-reproduction.json
```

Compare the `gaps`, `stock_cnf`, `stock_clause_families` and `stock_topology` fields against the two committed case censuses. The ignored original censuses and logs have exact pins in `STAGE0.json`. Timing varies by host load. The start and stage receipts describe the original run.
