# Research sources and evidentiary status

Accessed 2026-10-01. Exact snapshots and hashes are in `data/raw/manifest.json`.

| Source | Use | Status |
|---|---|---|
| [Noita wiki, Eye Messages](https://noita.wiki.gg/wiki/Eye_Messages?oldid=84130) | Overview, reading convention, pointers, example coordinates | Community synthesis; cipher deductions require testing |
| [Xkeeper integer decoder](https://gist.github.com/Xkeeper0/a6eda18571ef889be291822c400cc6c8) | Nine constant groups, base-7 storage | Original reverse-engineering artifact; game binary not independently audited |
| [ngraham source repository](https://github.com/ngraham20/NoitaCryptographyResearch/tree/901123781c8af9a164bd71bda082391933611162) | Orientation JSON, numeric CSV | Original research artifact, exact cross-check performed |
| [Original Eye Messages introduction](https://docs.google.com/document/d/1s6gxrc1iLJ78iFfqC2d4qpB9_r_c5U5KwoHVYFFrjy0/edit) | Mechanics, transcriptions, reverse-engineering links | First-party community documentation, last substantial update 2021-03-25 |
| [Toboter progress](https://docs.google.com/document/d/1XMNXktCoSabnFWZf9rJFoaKMzsA1bbv7x1Xh9tXkKYk/edit) | Failed attempts, proposed constraints, group models | Accumulated research notes, not proof of every deduction |
| [CodeWarrior0 analytical overview](https://docs.google.com/document/d/1QeagH8TklJsd8iribMtT5LIRL91laOUU_tFcVl7OOqA/edit) | Classical cipher tests, counterexamples, gap statistics | First-party analysis to independently reproduce |
| [Lymm alignments](https://docs.google.com/document/d/12sCi3OrTuy4PPcu3zUykue7suHvAPyK-uFKcm8Rp4Go/edit) | Repeated equality patterns | Candidate correspondences; identical plaintext is an assumption |
| [Capybar research](https://docs.google.com/document/d/1CT4VW_A20peJBt49F93sQEbnrYogcnO_igvjAtzYpyo/edit) | Period-14 lead, diamond and other failed encodings | First-party negative results and speculation |
| [Isomorphism in classical ciphers](https://docs.google.com/document/d/1a4uOf7SkXEPCROEi1iHzU5Lbr3zMbtOqSq_J5c4kyOw/edit) | What equality-pattern matches imply | First-party explanatory analysis |

Recent [GarethLowe research](https://github.com/GarethLowe/Noita-Eyes) and
[hansborr workbench](https://github.com/hansborr/noita-eye-puzzle-scratchpad)
were inspected as leads. Their broad deductions are not adopted as facts.
In particular, zero doubled ciphertext does not prove a unique state machine,
and an absent symbol-to-letter table in a game decoder does not prove
cryptanalysis impossible. No reproducible public decryption was located.

Developer-confirmation claims conflict among secondary sources. No primary
record has yet been verified here. We do not infer either that meaningful
plaintext is guaranteed or that the puzzle is a hoax. The reported disassembly
concerns the rendering function; it does not constitute a full audit of all
game mechanics or all versions.
