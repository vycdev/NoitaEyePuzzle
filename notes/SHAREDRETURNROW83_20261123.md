# SHAREDRETURNROW83 · Step 1646 · Lane 3

## Physical row constraint

In the before-emission frame, a glyph at site (s) and depth (d) has phase ((s+d)\bmod n). For an edge leaving depth (d), translate both endpoint phases by (-(d+1)\bmod n). The old glyph then sits at its physical site immediately after the bare advance, and the new glyph sits at its physical site after the perturbation. This translation lets two uses at different depths constrain the same physical permutation.

The projection has one position per tracked glyph at each selected prefix and enforces distinct positions and every tracked sighting there. It includes the emitted glyph at each tied edge and enforces the same physical reader site across tied occurrences in all three arms. The independent width-four arm gives each edge its own permutation. The two shared arms use a single physical permutation across each active tie class, with and without the support-four bound. Only selected variants of the repaired S3 premises enter the graph. The projection leaves unspecified equalities free, omits untracked identities between edges and relaxes update conditions outside the chosen bundle.

Forward and inverse physical mappings enforce that the union of tracked arcs in a tied class is a partial bijection, including stationary arcs. Each changed arc requires both endpoints in the support. Stationary arcs lie outside that union. Pairing the unmatched sources and destinations inside the union, and fixing sites outside it, completes a permutation with exactly that support. The independent positive verifier performs this completion and moves literal decks. A separate engine checks each learned refutation clause by reverse unit propagation on the reconstructed formula. [Projection and verifier](../scripts/sr1646_projection.py)

## Exact checks

All **576** tiny comparisons agreed with complete literal deck enumeration. These came from 64 projections with different absolute depths, overlapping tracks, forks, disconnected prefix components and selectively retracted guards. There were **562** checked feasible verdicts and **14** checked refutations.

The strict eight-card example has readers at sites 0, 2, 4 and 6 and two uses of the target row at depths 0 and 2. Three additional side-reader ties identify the distinct source sites of the other three letters between the two uses. Each target edge has two immediate tracked returns. Together they require the common row to send three distinct even reader sites back to even reader sites. Each source site advances to an odd site first, so those three sends use six distinct support sites. Literal enumeration checked all **771** support-at-most-four permutations and found at most two such reader returns. Independent width four and shared uncapped both have checked witnesses, shared width four has a checked refutation, and retracting the target tie restores feasibility with the side-reader ties still active. [Strict and tiny receipts](../results/sharedreturnrow83_1646_20261123/PRECHECK.json)

## Frozen pilot

The selector uses ciphertext and guarded source geometry. It ranks local paired blocks of guarded edges by short-return pressure, grows them along whole overlapping return paths and requires a guarded pair crossed by returns at both uses. It retains up to two bundles per packet with at most 14 edges and 12 tracked glyphs each. Return paths come from the step 1644 cutoff of 32 edges. Each S3 parent window contributes a separately retractable guard for its selected, unedited cell pairs. Background pairs also have separate guards.

Each group uses one repaired S3 practice passage and one common reset for both physical plants, with the established floor readers. The suffix shuffle uses the width-four ciphertext. It freezes the opening prefixes, every nominal copy-window glyph including the repair holes, and background cells. It shuffles the remaining suffix cells within each body and verifies same suffix counts, exact opening tree and no adjacent doubles. The 12-second inclusive timer covers packet encryption or shuffling, geometry, solving and verification. The protocol fixes eligibility and the thresholds separately for English and Finnish. [Frozen protocol and source pins](../results/sharedreturnrow83_1646_20261123/FREEZE.json)

| Language | Packet type | Eligible packets | Bundles feasible in all three arms | Short returns covered | Incompatible returns covered | Checked new contradictions | Caps |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| English | Width four | 3/4 | 6/6 | 15 | 2 | 0/4 | 0 |
| English | Unrestricted | 3/4 | 6/6 | 17 | 11 | 0/4 | 0 |
| English | Suffix shuffle | 3/4 | 6/6 | 15 | 2 | 0/4 | 0 |
| Finnish | Width four | 3/4 | 5/5 | 16 | 6 | 0/4 | 0 |
| Finnish | Unrestricted | 4/4 | 8/8 | 21 | 15 | 0/4 | 0 |
| Finnish | Suffix shuffle | 3/4 | 4/4 | 12 | 6 | 0/4 | 0 |

All **16 physical plants** replayed, checking **16,432 emissions**. All **eight shuffles** passed the matched-construction checks and changed 307–317 glyphs each. In the selected unrestricted bundles, the planted positions themselves require **16–29** moved sites for the widest projected row. Other positions on the same ciphertext satisfy the shared width-four constraint in all **14** of these bundles. Across all three packet types, 35 bundles yielded **105** checked feasible verdicts. The longest packet took **6.854 seconds**. Five packets had no bundle meeting the fixed geometry rule.

Both languages fell short of the 3/4 unrestricted requirement, and the pilot also failed coverage in both languages. The confirmation groups were withheld and the public test stayed closed. The verified width implication applies to the eight-card example. The pilot yielded no guarded Eye width exclusion or readable puzzle text. [Pilot decision and per-packet certificates](../results/sharedreturnrow83_1646_20261123/)

## Clock and retained files

The measured-awake clock started at **2026-11-23 00:01:42 UTC**. The final precheck checkpoint was at **391.929 awake seconds**, the pilot began at **646.587 seconds**, and research stopped at **722.184 seconds**. Five serial research worker launches totaled **81.384 awake seconds** and **79.499 CPU seconds**, including all toy work. Two exploratory one-spine menus yielded no candidate with the requested verdicts. After constructing the two-use example, a stale progress-print field stopped one launch after the witness checks. The corrected driver completed the witness and tiny enumeration before the freeze. Disk checks showed about **127 GiB** free, and each worker exited. [Start](../results/sharedreturnrow83_1646_20261123/START.json) · [Run](../results/sharedreturnrow83_1646_20261123/RUN.json) · [Closeout](../results/sharedreturnrow83_1646_20261123/CLOSEOUT.json)

The receipts keep the projection cases, strict proof, replayed pilot witnesses, paired seeds, source pins, shuffle audits and stopping decision. The four books in `generated/eg1279/books/` remain the named inputs for regeneration. Cleanup removed the 1,870 bytes in the task's ignored scratch directory. The task produced no large scratch output. The active long job and its staged successor were left in place.

To replay the strict verdicts from the repository root using the pinned environment:

```sh
PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=scripts ~/eyeloop/venv/bin/python -B - <<'PY'
import json
from pathlib import Path
from sr1646_checks import abstract
from sr1646_projection import verify

path = Path("results/sharedreturnrow83_1646_20261123/PRECHECK.json")
strict = json.loads(path.read_bytes())["strict"]
problem = abstract(strict["projection"])
for name, item in strict["verdicts"].items():
    arm = "shared_four" if name == "retracted" else name
    result = item["verdict"]
    replayed = verify(problem, arm, set(item["active"]), result, lambda: None)
    assert json.loads(json.dumps(replayed)) == result["checked"]
    print(name, result["status"])
PY
```

NEXT: Test fresh synthetic bundles in which every edge on the selected return paths is tied within one repaired copy block.
