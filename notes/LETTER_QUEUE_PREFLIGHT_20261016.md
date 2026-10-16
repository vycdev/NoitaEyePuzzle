#119 letter queues with one shared holding card

Status: completed Tier1 NOTHING, October16,2026; no actual input/key trials.
Root owns this note, scripts/tier1_letter_queue_preflight.py and
results/tier1_letter_queue_preflight_20261016/ only. Read-only helper owns NONE.
Overall deadline October17 05:46:59UTC unchanged; local bound about one hour.

## Declared mechanism and overlap check

Keep one held card and deal the other82 round-robin into N letter queues.
Fixed plaintext orders are EN27=A-Z+SPACE, FI30=A-Z+ÅÄÖ+SPACE, and those
same orders followed by period/comma/exclamation/question for EN31/FI34.
Queue p contains original deck slots p+1,p+1+N,... up to82. Each plaintext
p takes the front card of its queue as output, removes it, appends the OLD
held card at the back, and holds the emitted card. All queue lengths stay
constant; every alphabet letter is always legal. It is an invertible positional
action. A supplied deck gives a unique plaintext only when the observed card
is one of the N queue fronts; other available cards are invalid outputs.

The tentative small key was one of the established eight NFC-uppercase lore
words, with B=stable-unique(ord(letter)%83), then unused0..82 ascending,
and D0[i]=B[(i+rho)%83]. The first crib letter p0 reads slot p0+1, so the
first observed card determines rho exactly. This would produce976 complete
word/alphabet/first-letter candidates, without fitting actions or a deck.
c0 would be omitted metadata, c1 first plaintext, common reset, header15
carried into the body. Equal common starts would supply compatibility, not
independent plaintext evidence. These keys/framing are not executed if the
mechanism contradicts an already-established hard return fact.

The ledger/map and71's exact note were checked before testing.71 uses
three consecutive cyclically sliding tail slots selected by3p+v; this model
instead has disjoint, unequal queues covering all82 tail slots, without v.
Earlier stationary disjoint homophone pools do not transfer: the shared
holding card moves label membership between queues. This is a declared
creative construction, with no claim of developer provenance or generic
mod101/flatness explanation. Its no-repeat property is built in.

An original-author card cipher at https://000024.org/eflewqewfoo.html describes
plaintext-selected Mancala sowing, but its actual52-card parenthesis matching
and arbitrary initial pile arrangement are different. This queue construction
is our hypothesis, not that author's algorithm or a published83-card variant.
Its public source led to the queue idea; no downloaded source is executed.

## Return-law preflight before key or actual-data access

If output A is currently held, the next event puts A at the BACK of the
selected queue, of length m. Only selecting that queue moves A toward its
front, one place per event. Hence the next A requires at least m+1 output
steps after the current A. This argument is independent of all card labels,
word keys, initial queue contents and the preceding message.

Every N<=41 balanced queue has at least2 cards. Thus A,B,A is impossible.
For EN27, all queues have at least3 cards, so even a gap3 return is impossible.
For the exact four inventories, the minimum return gaps are4/3/3/3.
All83 cards are reachable in principle because every queue is nonempty and
its positional cycle shares the holding slot with every other queue.

The already-recorded body witness W2c21..23=12,21,12 appears in103's note
notes/BLOCK_DISCARD_DECK_20261016.md. This is a historical fact, not a fresh
raw-input test or assumed plaintext equality. If the implementation/control
agrees with the law, it precludes the entire stated queue mechanism for ANY
initial deck/key. No candidate deck, source crib, or canonical message is
needed. No queue-depth, tail/head, stack, shuffle, source or framing repair
will follow this failure within this screen.

## Exact input allowlist

AGENTS.md, notes/IDEAS.md, data/research-map.json,
notes/THREE_CARD_POCKET_PREFLIGHT_20261016.md,
notes/SPRITZ_FEEDBACK_PREFLIGHT_20261016.md and the above103 note only;
own synthetic controls/output/source. No actual corpus, source packet,
private fixture, scratch, truth, historical answer or other result payload.
No run_all, external posting, authentication, Steam utility or new download.
Tier1 has no frozen protocol, independent review or new research-map node.

## Completed outcome

The return law rejects this balanced queue family for EVERY initial deck,
word, rotation or letter-to-queue assignment, and for separate message resets.
Its scope assumes each body symbol is an ordinary emission, with no hidden
interior resets. It does not exclude other deck ciphers, overlapping pockets,
stacks, queue length changes or extra inter-queue shuffles. No new community
theorem or inferred actual plaintext is claimed.

Synthetic checks passed122 action/inverse/orbit cases,3746 pairs of following
actions,450 physical queue events attaining the return bound, and472 events
comparing an immutable positional update with a separate deque implementation.
Four supplied-key English/Finnish texts decode exactly. This earns zero blind
or fitted-key recovery credit. No canonical message/source corpus, literal key
candidate or actual readable plaintext was accessed or produced.

A read-only preflight helper independently derived the same queue-delay law
before the controls. This is Tier1 algebra assistance, not a Tier2 promotion
or a fresh isomorph/held-out test. The historical body witness is reused as
declared; the result adds no new ciphertext fact.

Executed source6502 bytes/SHA256
f0bca35146c415e050aec12224dffb92a80a64e490ed6f40c3d4e717349753a5.
The compact RESULT.json contains all four queue-size vectors, control counts,
wire hashes, exact historical witness and limits. There are no bulk artifacts.
The original invocation was:

    python scripts/tier1_letter_queue_preflight.py

It preserves any existing receipt. To regenerate into a FRESH ignored output
directory without touching that historical receipt, run this Python fragment
from the repository root:

```python
import runpy
from pathlib import Path
ns = runpy.run_path(str(Path('scripts/tier1_letter_queue_preflight.py').resolve()))
ns['main'].__globals__['OUT'] = Path('results/tier1_letter_queue_preflight_20261016/generated/reproduction')
ns['main']()
```

The script's reported source pin still refers to the executed repository file;
only the output destination changes. Do not rerun controls as a new actual
batch, and do not vary queue semantics or keys after the negative result.
