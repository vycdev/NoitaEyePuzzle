# October 10 interpretation — incompatible positive-step alphabet

Status: completed Tier 1 trial; its all-nine failure was structurally predetermined. Original script and receipts are preserved.

The tested plaintext residues are 1..30. In the conjugated ciphertext-autokey
recurrence, an A-B-A ciphertext pattern requires the intervening two plaintext
residues to sum to zero modulo 83. A bijective keyword-derived relabeling
preserves that equality. The possible sum is 2..60, so no tested keyword or
primer can produce A-B-A.

The public messages contain A-B-A at zero-based starts W2:21, E3:27 and
W3:26,76,94. All also remain after removing the first 16 labels. Therefore the
0 nine-message candidates are not new evidence against GAK or unknown keyword
alphabets. The finite literal trial still records what was executed, without
concealing this limitation.

The separate signed-residue trial uses ±1..±15, permits opposite steps and is
recorded in `results/tier1_signed_keyword_autokey_20261010/`. Its failure is
limited to its own supplied keys and alphabet assumptions.

Regenerate the shared keyword packet locally with:

```powershell
python scripts/tier1_keyword_autokey.py --prepare
```

The pinned packet is `generated/KEYS.json`, SHA-256
`40e8bdd6b3aa404a1572742406e338d33f36b93cee3d68448582afd95568b835`.
Preparation uses only the exact named October archive members and does not
open Eye ciphertext. The original `--run` recipe is retained for reproduction,
not recommended as a new research task.
