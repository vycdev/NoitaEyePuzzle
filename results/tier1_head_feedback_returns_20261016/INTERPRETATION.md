#69 head-feedback swaps: whole initial-key-space contradiction

Status: completed Tier1 exact necessary-condition screen, October16,2026.
No plaintext/SIGNAL/key recovery. This extends68's finite literal-book result
to every initial83-card permutation within the action family below.

Before each event, h is the head CARD ID and plaintext chooses a fixed action
residue r. Choose j=1+((h+r) mod82), swap0,j, emit newhead. All real-character
actions belong to one cyclic interval of N consecutive residues mod82, with
ANY offset and ANY permutation of character assignments within it. N27/30/31/34
are the four fixed small inventories. Per-message initial decks can differ.
This does not include arbitrary noncontiguous action palettes, another label
map, head multiplier or shuffle/update rule. It does not change83 into a
plaintext alphabet. No developer provenance or community novelty claim.

## Key-independent proof

Let consecutive occurrences of emitted card A be at events s<u, with no A
between. Immediately after s, A is head. The swap at s+1 places it at slot

    j_(s+1) = 1 + ((A+r_(s+1)) mod82).

A remains in that slot until u: selecting its slot sooner would emit A
sooner. Therefore j_u=j_(s+1). The head before u is C[u-1], so

    r_u-r_(s+1) = A-C[u-1] (mod82).

Two members of one cyclic length-N interval have circular distance at most
N-1. Hence every return must satisfy dist82(A,C[u-1])<=N-1, independently
of initial deck/offset/character order. A,B,A is the u=s+2 case. Physical
labels0 and82 stay distinct although congruent as feedback residues.

W3 c76..c78 is **37,0,37**. The required action distance is37, exceeding33
for even the largest allowed N34 palette. E3 c27..c29 is13,60,13, distance35.
These are body-only windows: arbitrary header initialization cannot repair
the condition. A W2 return c73=23,c76=64,c77=23 requires distance41, so any
consecutive palette of length<=41 fails. That is a palette-span lower bound,
not a claim that every cipher would require42 plaintext letters.

## Controls and exact corpus counts

Four fresh public shuffled-deck controls, seeds69300..69303, sizes27/30/31/34,
offsets0/27/58/81,20,000 plaintext events each. All80,000 independent physical
deck round trips pass.79,668 literal return-slot/equation/distance checks pass,
including2680 ABA windows; three boundary checks cover0/82 aliases, opposite
residues and a length34 wrapped palette. No target input before PASS.
These are given-key controls,0 blind/full fitted-recovery gate credit.

The target census has469 full returns,369 body-only returns, five ABA windows
(all body). No message-boundary crossing, raw row reordering or holdout claim.

| N | Full violations | Body-only violations | Body ABA violations |
| --- | --- | --- | --- |
|27 |164 |128 |2 |
|30 |128 |97 |2 |
|31 |116 |85 |2 |
|34 |88 |65 |2 |

The independent per-card occurrence-list checker reproduces every witness,
all count rows and both short certificates. It does not reuse the producer's
last-occurrence loop. WITNESSES/RESULT/ROOT_CHECK retain exact positions.

This closes the declared family rather than another keyword list.68's
literal failures remain historical, with no rerun. No multiplier/head-map/
framing expansion follows this screen. Other deck actions remain open.

## Reproduction

Python3.12 standard library only. The one canonical payload is SHA256-pinned;
no source pack, truth fixture, broad search or old solver is loaded.

```powershell
python scripts/tier1_head_feedback_returns.py prepare
python scripts/tier1_head_feedback_returns.py actual
python scripts/check_head_feedback_returns.py
```

Receipts are write-once. For fresh reproduction after the operational deadline,
import the unchanged driver, set OUT to a NEW workspace generated/reproduction
directory and DEADLINE to a future timezone-aware UTC limit; call prepare(),
then actual() only on PASS. For the checker, execute its unchanged source with
the original __file__ and only its operational OUT assignment pointing at the
new receipt directory, or reproduce the exact per-card occurrence-list
algorithm against those receipts. Do not overwrite
original receipts or alter seeds/palette/update rules. MANIFEST pins executed
source snapshot, checker source, inputs and compact outputs. Root's checker
is separate implementation verification; no Tier2 review/map promotion.
