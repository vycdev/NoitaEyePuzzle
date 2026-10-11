# Periodic-mask gap regeneration and scope

One original supplied word independently derives numeric_mixed83 and a repeating mask of its character indices in fixed Unicode-sorted82. Exactly K0001..K0008, one rule per key. No scorer/nulls/fitting. c0 is metadata; c1..c15 are decoded header slots; c16/event15 body carries phase and observed c15.

All72 FULL/header15/carried-body outputs manually read in four18-output chunks;0 sustained coherent Finnish/English passages.8 distinct configurations/8 new literal pairs,0 aliases/capacity skips.8,216 full/1,080 header/7,136 body slots;0 UNKNOWN;72 ordinary full and72 ordinary carried-body reencryption checks. Numeric wire replay checks remain separate from ordinary text validation.

Source locked before Eye access and unchanged after. Script raw=LF19,837B SHA256 e2ed56ac9be6cfed2cecb7c3b456704397dead1de67cc58d579396531b8ec617, exactly one EOF LF. Generated source/helper snapshots, config, fixtures, transcripts and inspection have raw/LF size/hash manifest in RESULT.json. Python3 standard library only; no random seeds.

Known-key fixtures validate implementation, not recovery. Periodic-mask substitution differs from the earlier primer-then-decoded-plaintext feedback. The83 nonzero-gap carrier is our invented classic-cipher adaptation; no Noita authorship, flatness or mod101 claim. Translation isomorphism requires the same plaintext and mask phase. Complete82 validity expected; NOTHING only these8 words/one rule. Allnine already exposed, no holdout/blinding.

Run from the geometry worktree or integrated root; replace root-repository with the pinned root input checkout and fresh-periodic-mask-output with a fresh owned output folder. Never mark without actually reading.

```text
python -X utf8 scripts/tier1_periodic_mask_gap.py --root <root-repository> --out <fresh-periodic-mask-output> --stage prepare
python -X utf8 scripts/tier1_periodic_mask_gap.py --root <root-repository> --out <fresh-periodic-mask-output> --stage run
python -X utf8 scripts/tier1_periodic_mask_gap.py --root <root-repository> --out <fresh-periodic-mask-output> --stage read --start 0 --stop 2
After actually reading all18 displayed FULL/header15/carried-body strings: python -X utf8 scripts/tier1_periodic_mask_gap.py --root <root-repository> --out <fresh-periodic-mask-output> --stage mark --start 0 --stop 2
python -X utf8 scripts/tier1_periodic_mask_gap.py --root <root-repository> --out <fresh-periodic-mask-output> --stage read --start 2 --stop 4
After actually reading all18 displayed FULL/header15/carried-body strings: python -X utf8 scripts/tier1_periodic_mask_gap.py --root <root-repository> --out <fresh-periodic-mask-output> --stage mark --start 2 --stop 4
python -X utf8 scripts/tier1_periodic_mask_gap.py --root <root-repository> --out <fresh-periodic-mask-output> --stage read --start 4 --stop 6
After actually reading all18 displayed FULL/header15/carried-body strings: python -X utf8 scripts/tier1_periodic_mask_gap.py --root <root-repository> --out <fresh-periodic-mask-output> --stage mark --start 4 --stop 6
python -X utf8 scripts/tier1_periodic_mask_gap.py --root <root-repository> --out <fresh-periodic-mask-output> --stage read --start 6 --stop 8
After actually reading all18 displayed FULL/header15/carried-body strings: python -X utf8 scripts/tier1_periodic_mask_gap.py --root <root-repository> --out <fresh-periodic-mask-output> --stage mark --start 6 --stop 8
python -X utf8 scripts/tier1_periodic_mask_gap.py --root <root-repository> --out <fresh-periodic-mask-output> --stage finalize
```
