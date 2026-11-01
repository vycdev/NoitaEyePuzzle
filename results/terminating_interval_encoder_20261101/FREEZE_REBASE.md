# Original seal preserved across concurrent-lane rebase

The literal contract/code/recipes commit was originally
`70fe5fdae01c8f4471ea6a2df997fffdc5c02e4c`, committed09:57:50Z, before
controls09:57:57Z, pilot09:58:05Z and production09:59:15Z.
FREEZE_ORIGINAL_COMMIT.txt preserves its exact Git commit-object payload;
hashing `commit <payload-byte-count>\0` followed by that payload with SHA1
reconstructs the original object ID. Existing runtime receipts preserve stage
times and commands. No seal is claimed from a newly generated outcome hash.

The first final push was rejected because other lanes had advanced origin/main.
The required `git pull --rebase origin main` completed at10:08:38Z. It replayed
the freeze as`7b96dd793be8763776d69a5ea340feb0e5b58a69`, preserving original
authored time, and replayed the result commit as`abd9b150146fbfbb976b0fc4051339a38344fb08`.
The nine frozen contract/source/recipe files compare byte-identically between
original and rebased seal commits. No scientific code was edited or rerun.
Any subsequent concurrent-lane rebase can change Git IDs again; the original
payload and before-outcomes timing record remain preserved here.

Final scientific protocol status remains CONTROL_ORDER_MISSED, independently
of this administrative rebase. See AUDIT_FINAL.json; mathematical construction
status remains ENCODER_COMPLETE. Artifact budget and whitespace checks pass.
