#120 affine rank selection after deleting the previous card

Status: completed Tier1 preflight; no new permutation mechanism, October16,2026.
Root owns this note, scripts/punctured_affine_rank_preflight.py and
results/punctured_affine_rank_preflight_20261016/ only. Read-only helper owns NONE.
Exact inputs are AGENTS.md, IDEAS, research-map and this new model's synthetic
numeric states. No canonical/source/raw/results/private/truth/scratch payloads.
Overall October17 05:46:59UTC deadline unchanged; at most about one hour.

Candidate fixed83-card book B with inverse R: previous x=R(previous output),
q=(p+a*x+k)mod82, y=q+1[q>=x], output B[y]. This selects rank q after deleting
the previous card, guaranteeing no adjacent repeats. Small fixed English/
Finnish letter indices p would be used; no83-character plaintext catalog.
Tentative key material would be the eight established lore numeric books.
A known opening gives q-p=a*x+k mod82: enumerate all82 a values, derive k
from the first equation, and check every remaining equation without fitting
the book or choosing missing key entries. c0 metadata, c1 observed initial
state, c2 first text,14 decoded headers carried to c16. No primer is missing
under that framing. These source/key trials are NOT released yet.

The ledger/map search found stationary previous-card deletion (no head-rank
feedback), dynamic head-swaps, and direct F83 affine feedback; their exact
negative scopes do not directly test this punctured mod82 update. Still,
the proposed family must fit the requested83-card permutation-action model.
For each plaintext letter, x->y must be bijective. A state-merging readout
can be decoded given a previous state but does not satisfy that GAK premise.
Do not silently broaden the selected model if this preflight fails.

Before actual data, exhaust all82*82=6724 (a,b) pairs for
f_b(x)=(a*x+b mod82)+1[(a*x+b mod82)>=x], over all83 x. Check no fixed
points, image size, and exact bijectivity. Compare rank arithmetic with an
independent literal list whose x-th card is removed. For a=1, algebra gives
f_b(x)=x+b+1 mod83; if these are the only bijections, the permutation
candidate is just the already recorded conjugate cyclic wheel, not a new
key/source campaign. Record the finite complete scope and any nonbijective
variants left outside it. Do not perform a statistical structure test.

The absent Steam CSV/Discord access is unrelated to this pure preflight.
No downloads, authentication, external posting, fitted-key gate restart,
source menu expansion, run_all, review or research-map node is authorized.

## Completed finite result

All6724 (a,b) pairs and83 inputs each were exhausted:558092 state evaluations.
Each agrees with an independently constructed literal83-card list with the
previous card removed; all outputs differ from that card. Exactly82 pairs
are bijective: a=1 for each b0..81. All6642 other pairs have a collision, so
they cannot be83-card permutation actions on this declared state.

For a=1, write q=(x+b)mod82. If x+b<82, y=x+b+1; otherwise y=x+b-82.
The endpoint x=82 gives y=b. In all cases y=(x+b+1)mod83. This is precisely
a conjugate additive wheel after the fixed card-label book is restored.
The numeric source confirms the identity for all82*83 inputs. No old wheel
menu is reopened, and no new blanket wheel exclusion is claimed: its previous
negative and partial scopes remain exactly as recorded.

The tentative small-letter inventories were the existing EN27/FI30 orders
(A-Z then SPACE; A-Z then ÅÄÖ then SPACE), optionally followed by .,!?
for EN31/FI34. The candidate lore books and scalar keys were never built or
tried. Nonbijective state-merging versions are different deterministic
transducers and remain UNTESTED, not excluded as ciphers by this result.
The retained deck/action focus does not justify silently switching to them.
No actual input, source packet, complete key or plaintext output was accessed.

The compact RESULT.json retains the complete image-size histogram and the
SHA256 of deterministic first-collision witnesses. Source3143 bytes/SHA256
a5b43eee97bcd3421ecb1a485eeee1b91d0ecaacf507df260f789c74fbcb4086.
No bulk output or downloaded code is used. Original command:

    python scripts/punctured_affine_rank_preflight.py

The command preserves its existing receipt. Reproduce into a FRESH ignored
destination without altering the historical result using:

```python
import runpy
from pathlib import Path
ns = runpy.run_path(str(Path('scripts/punctured_affine_rank_preflight.py').resolve()))
ns['main'].__globals__['OUT'] = Path('results/punctured_affine_rank_preflight_20261016/generated/reproduction/RESULT.json')
ns['main']()
```

This source-only numeric preflight is not an actual Eye batch or fitted-key
gate. It stops the proposed new reversible mechanism before redundant cipher
or source access. Do not add feedback taps, change moduli or fit a new book
as repairs to this screen.

The read-only algebra helper found no objection to the finite conclusion
and warned against generalizing it to other moduli, where nontrivial slopes
can survive. The82-bijection conclusion is specific to this mod82/83 setup.
No additional theorem search or modulus menu follows that scope reminder.
