# RETURNPHASE83 · Step 1644 · Lane 3

The joint position test rejected a physical six-touch example that the step 1643 path test accepted. The matched pilot found **0/4 contradictions in English and 0/4 in Finnish** on unrestricted decks. All **96** selected windows had checked width-four assignments, including the suffix shuffles. The pilot gate stopped the run before confirmation or public glyph access. No readable text appeared. [Pilot checkpoint](../results/returnphase83_1644_20261122/PILOT.json)

## Position constraint

Use the step 1616 before-emission frame. A common reset and deterministic updates give one deck per ciphertext prefix. At depth `d`, track a glyph at site `s` by its phase `(s + d) mod n`. These phases are distinct at each node. A sighting restricts its glyph to `R + d` modulo `n`, where `R` is the fixed floor-reader bank. Pure +1 advance pulls from site `s + 1` to site `s`, so a glyph's phase stays fixed. [Before-emission framing](COMPACTTOUCH83_20261122.md) · [Rotating frame in the full solver](FRAME31_20261120.md) · [Step 1643 path constraint](EDGETOUCHLIMIT_20261122.md)

On one edge, let `S` and `D` be the old and new phase sets of the tracked glyphs that change phase. Both sets are in the support of the edge permutation. A changed arc forces its source to move. Injectivity forces its destination to move as well. The resulting lower bound is `|S ∪ D|`. The tracked arcs form a partial bijection, and every stationary tracked glyph occupies a phase outside `S ∪ D`. Complete the partial bijection by pairing unused sources in `(S ∪ D) ∖ S` with unused destinations in `(S ∪ D) ∖ D`. Those sets have equal size and are disjoint. Fix every phase outside the union. This constructs an edge permutation attaining the lower bound exactly, even if some old phases are also new phases.

A Boolean guard shared by all glyphs at each phase on each edge permits an occupancy change at that phase. One-hot positions, collision exclusions, and at most four guards encode the capped constraint. The verifier checks all tracked positions and transports a complete literal deck on each edge. For a refutation, it regenerates the formula and checks each logged clause by reverse unit propagation using a separate engine. The model leaves untracked identities and reuse of a common update row across edges relaxed. Feasible assignments can therefore use different local completions across different edges. [Frozen selector, encoding and verifier](../results/returnphase83_1644_20261122/FREEZE.json)

## Checks before freezing

- **2,364** distinct one-edge projections agreed with exhaustive permutations on decks of two through six cards. They included 2,212 overlapping source/destination cases, 1,307 cases with a moving and a stationary tracked card, and 1,293 requiring an untracked completion arc. Checked minimum completions included 196 two-swap and 364 four-cycle permutations.
- **145** tiny forks agreed with exhaustive literal deck enumeration in all **580** arm comparisons. The verifier accepted 508 feasible assignments and replayed 72 refutations.
- The strict example uses two edges of a legal eight-card fork. Glyphs 2, 4 and 6 are emitted at the reset and again after glyph 0. Their three distinct old phases are even and their three new phases are odd, forcing support at least six on the shared edge. The 1643 witness charges three glyphs to that edge. The uncapped position witness attains six and the cap-four refutation replays in **73** steps. The parent has four outgoing glyphs.
- Separate width-four and pure physical forks have maximum outdegree three. Their 162 emissions and three selected projections replayed using literal decks and independently maintained inverse sites. The width-four key included a pair of disjoint swaps and a four-cycle. All five intentional corruptions were rejected. [Strict proof, physical forks and exhaustive checks](../results/returnphase83_1644_20261122/PRECHECK.json)

## Frozen matched pilot

Four groups per language shared the pinned step 1643 book selection, copied opening geometry, reset and floor readers. The fourth arm shuffled the width-four suffix while preserving the opening and each body's glyph counts. The selector used return paths of at most 32 edges, including paths between bodies. It seeded where the most distinct phase-incompatible glyphs crossed a single edge and expanded along whole connecting paths. Ties were resolved by encounter order after the declared path criteria. Phase-compatible returns remained eligible, which gave the pure arm genuine windows to check. The three-window limit, 64-edge limit and eight-glyph limit applied to all packets. Each selected window enforced every sighting of its tracked glyphs at its nodes.

| Language | Arm | Checked feasible windows, both position arms and 1643 | Covered short returns | Covered incompatible returns | Contradicting packets |
| --- | --- | ---: | ---: | ---: | ---: |
| English | Width four | 12/12 | 216/1,757 | 99/256 | 0/4 |
| English | Unrestricted | 12/12 | 214/1,692 | 135/596 | 0/4 |
| English | Pure advance | 12/12 | 316/1,882 | 0/0 | 0/4 |
| English | Suffix shuffle | 12/12 | 223/1,770 | 118/510 | 0/4 |
| Finnish | Width four | 12/12 | 252/1,762 | 105/311 | 0/4 |
| Finnish | Unrestricted | 12/12 | 247/1,748 | 149/639 | 0/4 |
| Finnish | Pure advance | 12/12 | 265/1,834 | 0/0 | 0/4 |
| Finnish | Suffix shuffle | 12/12 | 251/1,771 | 131/516 | 0/4 |

Every packet had three eligible windows. The 96 windows covered 1,984 of 14,216 short returns and 737 of 2,828 incompatible returns, counting a return once per packet across overlapping windows. All **24,648** emissions in the 24 plants replayed. The unrestricted physical rows reached width 83 in all eight cases, and their independently projected tracked moves reached support 16 in every selected window. The same windows admitted other positional assignments with support at most four. All 96 capped assignments were constructed directly. Their maximum support was two in 85 windows and four in 11. A node with at most two tracked sightings and enough vacant reader phases can always be reached by moving those two glyphs independently at a cost of at most four phases. The sampled feasible outcomes were identical for unrestricted plants and shuffles. [Per-packet witnesses and full coverage counts](../results/returnphase83_1644_20261122/)

All packets resolved within the 12-second inclusive cap. The slowest took 0.323 seconds. The gate required at least 3/4 unrestricted contradictions in each language alongside the positive controls. The planned 6/8-per-language confirmation and 120-second public test remained closed. There is no public width conclusion, numbered fact, guarded solver handoff or recovery-gate credit.

## Clock and retained files

Conservative start **2026-11-22 23:28:35 UTC**. The pilot checkpoint landed at **459.996 measured awake seconds**. One worker ran at a time. The first precheck launch stopped after PySAT exhausted the process's native proof handles. A process-local descriptor limit resolved the setup issue before the freeze and before any matched packets were generated. The two recorded launches used **9.33 worker CPU seconds** across **9.54 awake seconds**. Disk checks showed about **127 GiB** free. Both launches exited and were reaped. [Start](../results/returnphase83_1644_20261122/START.json) · [Setup checkpoint](../results/returnphase83_1644_20261122/PRECHECK_SETUP_STOP.json) · [Run checkpoint](../results/returnphase83_1644_20261122/RUN.json)

The receipts keep the strict proof, tiny physical transcripts, pilot witnesses, seed and input hashes, and coverage. The four pinned books in `generated/eg1279/books/` remain the named inputs for synthetic regeneration. The task's ignored scratch directory was empty after the worker exited and was removed. The active long job and its staged successor were left in place.

To replay the saved strict proof and both positive certificates from the repository root:

```sh
PYTHONPATH=scripts ~/eyeloop/venv/bin/python -B - <<'PY'
from rp1644_positions import verify
from rp1644_run import OUT, read
from rp1644_windows import PrefixReplay, returns

s = read(OUT / "PRECHECK.json")["strict"]
cipher, n, readers, window = (s[k] for k in ("ciphertext", "n", "readers", "window"))
replay = PrefixReplay(cipher, n, readers, 8)
_, paths = returns(cipher, n, readers, 8)
assert replay.baseline(window, paths)["status"] == "SAT"
problem = replay.problem(window)
for arm, cap in (("uncapped", None), ("capped", 4)):
    assert verify(problem, cap, s[arm], lambda: None) == s[arm]["checked"]
print("Strict certificates verified")
PY
```

NEXT: Test whether linking repeated uses of a supplied update row across short-return windows separates fresh width-four and unrestricted synthetic forks.
