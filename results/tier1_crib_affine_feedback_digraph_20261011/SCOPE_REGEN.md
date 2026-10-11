# Scope and fresh regeneration

Run from a repository with the exact input pins restored. No network is used.
Dependencies: Python3 standard library. No random seed or optimization.
FRESH_OUTPUT is a NEW empty package directory; historical output overwriting is rejected.

```powershell
python scripts/tier1_crib_affine_feedback_digraph.py --root . --out results/FRESH_OUTPUT --stage prepare
python scripts/tier1_crib_affine_feedback_digraph.py --root . --out results/FRESH_OUTPUT --stage run
python scripts/tier1_crib_affine_feedback_digraph.py --root . --out results/FRESH_OUTPUT --stage show --start 0 --stop 9999
# Mark only candidate IDs actually read, preserving every full/header/body character:
python scripts/tier1_crib_affine_feedback_digraph.py --root . --out results/FRESH_OUTPUT --stage mark --ids FDGC-001
python scripts/tier1_crib_affine_feedback_digraph.py --root . --out results/FRESH_OUTPUT --stage finalize
```

If zero complete hits occur, omit show/mark. No readability credit is granted for undisplayed text.
Regeneration must retain the original metadata snapshot pins, especially mutable instruction/ledger files.
The script pins its exact executed source before actual access and rejects source edits in subsequent stages.
All generated manifest paths are package-relative; gzip hashes refer to raw compressed bytes only.
Metadata allowlist: INPUTS.json input_metadata; conditional actual input only data/derived/messages.json.

Odd terminal mode requires det(M) and det(T) nonzero. It retains all symbols without filler/drop/padding.
Header15 straddles a pair: ordinary body reencryption retains p14 and previous actual pair c13,c14,
checks c15 separately, then c16 onward. Prefix final known half uses actual observed mate.
Repeated shared group equations do not establish independent evidence. Canonical labels unchanged.
N=0 equals the old SOC affine-digraph scope only; unrestricted pair feedback, GEN and KOC are not
excluded by that earlier receipt. No old source was imported/executed. Scalar adjacent two-tap feedback
and static trigraph are analytically different. No no-repeat guarantee/Noita attribution/isomorphism,
flatness/mod101 explanation, null/p-value/fitted solver or historical word-pair credit is claimed.
