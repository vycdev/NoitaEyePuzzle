Python3.9+ standard library; no seed/network/book/canonical input. Read authoritative primary --root.
Fresh deterministic source compilation to new output:
python scripts/prepare_small_plaintext_cribs.py --root . --out results/small_plaintext_cribs_FRESH --mode all

Executed separate controls/compile from attached codebooks worktree:
python scripts/prepare_small_plaintext_cribs.py --root C:/Users/Vycto/Documents/GitHub/NoitaEyePuzzle --out results/small_plaintext_cribs_20261012 --mode controls
python scripts/prepare_small_plaintext_cribs.py --root C:/Users/Vycto/Documents/GitHub/NoitaEyePuzzle --out results/small_plaintext_cribs_20261012 --mode compile

Verify saved bytes/data without recompiling/rereading original inputs:
python scripts/prepare_small_plaintext_cribs.py --out results/small_plaintext_cribs_20261012 --mode verify
