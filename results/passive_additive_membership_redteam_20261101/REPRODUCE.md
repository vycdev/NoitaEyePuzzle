# Exact regeneration

Use a fresh checkout at the scientific freeze; keep existing receipts and
generated directories intact. No seed or package install is needed. macOS,
owner Python3.12 standard library only. From repository root, execute each
line with non-login pipes and one-thread environment, serially:

```
/Users/vycdev/eyeloop/venv/bin/python3.12 -I -S -B results/passive_additive_membership_redteam_20261101/boot754.py results/passive_additive_membership_redteam_20261101/run.py budget
/Users/vycdev/eyeloop/venv/bin/python3.12 -I -S -B results/passive_additive_membership_redteam_20261101/boot754.py results/passive_additive_membership_redteam_20261101/run.py pilot
/Users/vycdev/eyeloop/venv/bin/python3.12 -I -S -B results/passive_additive_membership_redteam_20261101/boot754.py results/passive_additive_membership_redteam_20261101/run.py premain
/Users/vycdev/eyeloop/venv/bin/python3.12 -I -S -B results/passive_additive_membership_redteam_20261101/boot754.py results/passive_additive_membership_redteam_20261101/run.py main
```

The original absolute UTC deadlines deliberately prevent later launches;
a later re-execution requires a new authorized run and must preserve this
freeze and original receipts. This run has no scientific relaunch mechanism.
Generated report/physical/inverse/observer/law/decision/parsed/C streams and
all26small control reports are ignored bulk; GENERATED_MANIFEST.json records
their size/SHA256 after the own science seal. The compact stage receipts record
all stream hashes and semantic summaries, not a substitute for complete bytes.
Original paper/full scientific Git objects, UTC and rebase lineage are retained.
