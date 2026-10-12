Dependencies: Python3 standard library only; deterministic, no random seeds. Restore exact input pins at --input-root.

Use a fresh nonexistent package; prepare never reads canonical ciphertext.

```text
python scripts/tier1_body_crib_lfsr_mask83.py prepare --input-root . --out results/body_lfsr83_FRESH
python scripts/tier1_body_crib_lfsr_mask83.py run --input-root . --out results/body_lfsr83_FRESH
```

Fixed actual-run2700 second elapsed cap. Runtime may leave UNKNOWN_UNPROCESSED on a slower machine. Source copied before actual access; changing source invalidates prepared pin. No old module execution, private input, source fetch or fitted book. Root must actually read any full-body candidates; computed flags are preserved unread.
