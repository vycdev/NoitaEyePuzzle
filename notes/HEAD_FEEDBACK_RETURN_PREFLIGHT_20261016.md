#69 head-feedback consecutive-return constraint, every initial deck

Status: completed October16,2026; exact family negative for allfour inventories.
Pre-computation plan below retained; outcome follows at the end.
Root owns this note, scripts/tier1_head_feedback_returns.py and
results/tier1_head_feedback_returns_20261016/. Read-only mathematical helper
owns NONE and reads only instructions/ledger/map/68's note/source. No concurrent
implementation. Local screen ends13:10UTC, actual cap30s, overall October17
05:46:59UTC unchanged. Tier1 exact necessary condition, no fitted solver,
statistical p-value, freeze/reviewer/map entry or literal-key expansion.

## Whole declared family and prediction

Use68's exact head swap: for action residue r, h=D[0], choose
j=1+((h+r) mod82), swap0,j and emit newhead. The83 card identities remain the
canonical labels0..82. Initial D is ANY permutation, potentially different per
message. Plaintext characters select fixed residues from ONE cyclic interval
of N consecutive residues in Z/82; allow ANY offset v and any permutation of
characters within that palette, N=27/30/31/34. No other head-label book,
multiplier, shuffle or evolving plaintext palette. This contains68's action
rule for every initial deck, not just the eight literal books.

For consecutive outputs A,B,A with A!=B, just before B the head is A.
The B swap places A at the chosen nonhead position j. The next output A must
select that SAME position. Thus

    (A+r_B) mod82 = (B+r_nextA) mod82,
    r_nextA-r_B = A-B mod82.

Before any computation, the read-only algebra check extends this to EVERY
pair of consecutive occurrences of A at positions s<u (no A between): the
s+1 swap puts A into one fixed slot. It cannot move before u, since selecting
that slot would emit A sooner. Therefore

    r[p_u]-r[p_(s+1)] = A-C[u-1] mod82.

The ABA case has u=s+2. Census BOTH all consecutive-return pairs and the ABA
subset in this single screen; this extension precedes controls/target access.
Never use nonconsecutive occurrences while ignoring an intermediate A.

Two residues in one cyclic length-N interval have circular distance at most
N-1. Every return must have dist82(A,C[u-1])<=N-1, regardless of D/v/plaintext
letter permutation. An implied minimum N is a lower bound on CONSECUTIVE
palette length, not the number of arbitrary noncontiguous letter actions.
Card labels0/82 are distinct but congruent in
this distance; do not merge physical cards or invent an equality constraint.
This is a necessary condition; satisfying it does not provide a key/plaintext.

Report full c1-text returns and body-only returns wholly at/after c16 separately.
A body-only violation is independent of how c0/header initialized the deck,
because the entering body deck was arbitrary. It still assumes all three
outputs follow consecutive events of THIS cipher with one fixed action palette.
No triples crossing message boundaries. No physical-grid row reordering.
If violated, preserve explicit label/position/distance certificate and stop
this family; no affine multiplier/head-map/feedback-menu extension follows.

## Controls before target computation

Fresh public seeds69300..69303, N27/30/31/34, arbitrary shuffled83-card decks
and offsets0/27/58/81. Generate20,000 uniform plaintext indices per fixture.
Check exact inverse, no adjacent repeats, every consecutive-return selected-slot
identity and action-difference equation, and the circular-distance bound.
Require allfour fixtures and at leastone ABA witness per fixture; stop
before target input on failure. Include exact boundary examples for circular
distance(0,82)=0, distance(0,41)=41 and a length34 wrapped palette.
These are given-key implementation checks, no blind/full key-recovery credit.

Only after PASS, inspect allnine already exposed canonical streams once,
remove c0, census consecutive-return pairs and ABA subset. For each N report violating/full/
body-only counts and exact witnesses; zero decryption/crib/source fits. A
violation is a whole-family negative within the stated quantifiers, not SIGNAL.

## Exact input allowlist and preservation

Instructions, notes/IDEAS.md, data/research-map.json, this note,
notes/HEAD_FEEDBACK_SWAP_PREFLIGHT_20261016.md and source-only overlap check
scripts/tier1_head_feedback_swap.py (SHA256
830b1dbb11732a84d94e8b3c3108ec0a801dc1507f6f6d8cad8d29200e63d101).
Only actual payload: data/derived/messages.json,834847B,SHA256
b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08,
after controls PASS. No old fixture/oracle/truth payload, holdout claim,
private fixture/scratch, broad recursive scan, run_all, download/login/posting,
new thread or stopped fitter. Preserve executed source and compact receipts,
ignored generated snapshot with SHA/size/reproduction. Update daily ledger,
README if material, map build/test, staged artifact budget, commit/push.

## Outcome - October16,2026

Fresh controls pass80,000 independent round-trip events and79,668 literal
consecutive-return identities, including2680 ABA cases and wrapped palettes.
No target input was used before these checks. Given-key controls earn no
blind/full fitted-key gate credit.

The one target census finds469 full consecutive returns,369 wholly in bodies,
and five ABA windows (all body). For N27/30/31/34, full violations number
164/128/116/88; body-only violations128/97/85/65. Every inventory fails for
ANY initial deck/offset/letter order in its consecutive action palette.

Shortest readable certificate: W3 c76..c78=37,0,37, circular distance37.
Any length<=34 consecutive palette has maximum distance<=33. Another ABA
certificate is E3 c27..c29=13,60,13, distance35. Both lie wholly after c16.
A longer W2 return c73=23,c76=64,c77=23 has distance41, ruling out any
consecutive palette length<=41. This is NOT a generic42-letter lower bound:
arbitrary noncontiguous action residues can contain far-apart values with
only two letters, and are outside this result.

An independent per-card occurrence-list implementation matches all469
witnesses, all369 body returns and allfour count/certificate rows. These
whole-family negatives supersede68's initial-book-limited negative scope
without rerunning or expanding its2656 literal keys. No plaintext, key fitting,
source/crib comparison, SIGNAL or Tier2 promotion. Do not try more books,
head multipliers, feedback variants or header choices in this branch.
[Proof/scope/reproduction](../results/tier1_head_feedback_returns_20261016/INTERPRETATION.md).
