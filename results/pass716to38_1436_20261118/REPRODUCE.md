# Reproduce the 3/8 practice transfer

Run from the repository root on the Mac with the owner's existing local
Python 3.12 environment. The solver is the SHA-256-pinned 1393 Mach-O binary.
No packages, downloads or corpus draws are needed. The input freeze lists the
supplied practice packets and their provenance through step 1430, including
the step-1413 text and key seed plans. The 1400 alternate packet inputs are
read-only in lane 2. The independently audited fg1412 files are read-only in
lane 3 and verified against the published freeze and seals.

The reconstruction commands below create ignored bulk under `generated/pt1436/`.
Preserve the original receipts in their published commits. A subsequent run
will generate new times and new receipt hashes. The already-published freeze
is the one used for the recorded decode.

```sh
p=/Users/vycdev/eyeloop/venv/bin/python
mkdir -p generated/pt1436/{assets,inputs,runs,tmp,cache}
printf '*\n' > generated/pt1436/.gitignore
"$p" -B scripts/pt1436_gate.py audit
"$p" -B scripts/pt1436_gate.py replay
"$p" -B scripts/pt1436_practice.py prep
```

The practice stages verify the published protocol and its original audit,
packet and script pins before launch. On the original run, the following
commands used the freeze committed and pushed before any unknown-key attempt.
To repeat them with regenerated wall-clock receipts, publish a separate
replication freeze that explicitly pins those new receipts. Do not replace
the historical freeze.

```sh
"$p" -B scripts/pt1436_practice.py stage1
"$p" -B scripts/pt1436_practice.py stage2
"$p" -B scripts/pt1436_close.py stage3
```

[Original freeze](PROTOCOL.json) · [Stage 0 assets, inputs and controls](STAGE0_PRACTICE.json)
