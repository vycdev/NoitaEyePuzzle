Status: completed source-only packet,October15,2026.0 Eye inputs/cipher trials.

158 English PG5186 exact(group,text) hypotheses (80 G24/78 G20) and100 origin
aliases are extracted from the pinned historical Kalevala metadata. Each stored
prefix matches its whole source field, length, codepoints and UTF8 hash. Every
uppercase field is validated against the whole original line before prefixing.
Short fields, punctuation and replacement characters are preserved. No new
normalization, source repair or P83 inventory is used.0 exact aliases in the
existing312 small-plaintext packet. Developer source choice remains unknown.

The four unchanged small inventories have26/26/68/68 eligible rows,188 total.
All other source/inventory combinations are unsupported rather than repaired.
Eight public given-key adapter fixtures (four per action family) use3,000 known
characters and decode80-character tails exactly:640 combined,0wrong.50 counted
wrapper assertions plus internal slot/literal assertions pass. These controls
do not supply secret-key recovery or blind-gate credit.

The two subsequent actual runs are screens33/34 in sibling tier1_english_prefix
and tier1_english_inverse result folders. They have separate manifests. All
records in this directory remain source preparation, not cryptographic evidence.

Regenerate with Python3.12 standard library and a fresh path:

```
$taskReplay = Join-Path (Get-Location) 'results/english_kalevala_small_cribs_20261015/generated/reproduction'
python scripts/tier1_english_small_cribs.py prepare --out "$taskReplay"
```

The manifest pins the executed source, four source inputs and four generated
compact artifacts. Exact historical helper hashes are enforced by that source.
This interpretation was added after the manifest.

October15 command correction: use an absolute output path; original executed
source/manifests remain unchanged. See [path note](../../notes/REPRODUCTION_PATH_CORRECTION_20261015.md).
