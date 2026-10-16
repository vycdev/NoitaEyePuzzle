# Head-label feedback swap68

Status: completed October16,2026; NOTHING in the exact2656-key menu.
The pre-computation plan is retained; outcome follows at the end.
Root owns this note, scripts/tier1_head_feedback_swap.py and
results/tier1_head_feedback_swap_20261016/. No concurrent implementation.
Local screen ends13:00UTC; actual cap300s, overall October17 05:46:59UTC unchanged.
Tier1 deterministic complete literal keys, no unknown-key fitting or gate restart.

## Complete rule and exact assumptions

One numeric initial83-card deck B is keyed by exactly the established eight
NFC-uppercase lore words: LUMIKKI, KOLMISILMÄ, NOITA, SAMPO, KALEVALA,
VÄINÄMÖINEN, ILMARINEN, LOUHI. Map stable-unique ord(ch)%83, then append unused
0..82 ascending. Allow cyclic rotation rho0..82. One word plus one scalar;
no hash/RNG dictionary, new spellings, additional shuffle or guessed entries.
Use unchanged EN27/FI30/EN31/FI34 characters/order. Reset same B/rho per message;
c0metadata/c1text,15 header events carried through ordinary state updates.

For plaintext index p, current head identity h=D[0] selects
j=1+((h+p) mod82). Swap slots0,j and emit the new head. Decoder locates the
observed card in the PRE-event deck at j, rejects j=0, then computes
p=(j-1-h) mod82. Accept iff p<N, swap0,j and output alphabet[p]. All positions
are zero-based;82 here is the number of nonhead choices, not the deck size.
No free plaintext actions or state filling. Stop at first invalid symbol,
preserving the position/diagnostic prefix rather than repairing output.

Nonzero j guarantees no adjacent ciphertext repeats for ANY plaintext. A
changing head can reach beyond the fixed N+1-slot bound on plain head swaps;
full83-label coverage must also pass fresh controls. Shared starts follow only
from identical plaintext/book/reset. Because head LABELS affect transitions,
arbitrary relabelings need not preserve state isomorphs. No automatic claim
about all observed isomorphs, flatness or mod101; these remain test obligations
if a readable candidate appears. This is a proposed mathematical mechanism,
not an attributed developer cipher or community novelty claim.

Exact overlap check: ledger/map, including fixed top-swap/pull3 and Hutton2.
Hutton selects a plaintext CARD position, shifts to another card and swaps
those two; this model instead selects a numerical action from current head
identity plus small plaintext index and swaps only the head. Earlier fixed
star swaps had <=N+1 reachable slots; head-label feedback changes the slot
set after every event. Do not reopen their key menus or stopped fitters.

## Controls before Eye input

Four public random initial83-card decks, seeds68300..68303 and the inventories
above; after shuffling pin heads0/82 in the firsttwo controls, leaving the
other heads random. Head82 is a valid card, distinct from0 despite its mod82
residue alias. The first four unchanged54 tablet first98 texts are known prefixes;
append the fixed phrase THESE ARE THE SECRETS in the source's L/S format.
Use a second message sharing24 source characters plus that same fixed tail.
Literal encoder versus an independently updated inverse-position decoder must
recover every plaintext character and replay every ciphertext/state. Require
all uncribbed tail text, >=24 characters and >=12 span per control.
Additionally use20,000 seeded random plaintext characters per control: require
all83 labels, no adjacent repeats and exact full encode/decode. Stop before
Eye access on ANY correctness/coverage/usefulness failure, no threshold tune.
Given-key implementation controls earn0 blind/full fitted-recovery gate credit.

Only after controls: decrypt E1 with each of8*83*4 nominal complete keys,
deduplicating exact cyclic book aliases if any and recording them. No key
derivation from crib guesses is needed: each trial key is already complete.
A key must yield valid small-alphabet text through E1 before decrypting allnine.
For each complete nine-message candidate check ordinary full reencryption,
shared-start compatibility and all15-header/carried-body outputs. Compare
surviving E1 text with the24 unchanged98-character sources; this supplies
crib compatibility, not independent evidence. Inspect every distinct valid
diagnostic prefix without joining messages/gaps. Substantive uncribbed FI/EN
under one rule triggers immediate notice/Tier2; isolated words do not.
No initializer/frame/dictionary/feedback-formula expansion after the run.

## Exact input allowlist and preservation

Instructions/IDEAS/map, this note, notes/ARBITRARY_RIGHT_CHAOCIPHER_PREFLIGHT_20261016.md
for established wordbook construction. Read-only rule/overlap helper owns NONE,
no experiments/payload/network access. No downloaded code or new source review.

- results/tier1_tablet_affine_20261016/generated/MODELS.json,19534B,SHA256
  d6943f7b1578e6d877ed3febf1ca10db9878b0c264dd272069b77a02aec1ce86;
  controls firstfour; actual source comparison only if a complete E1 survives.
- data/derived/messages.json,834847B,SHA256
  b91075cf058a619c1278b83fce58ecc104e37f1cc1649cf203ef0e2f767c7a08,
  only after controls pass. Allnine already exposed; no holdout claim.

No private fixture/scratch/truth, broad scans, run_all, retired83 plaintext
catalog, logins/downloads/external posting/new thread. Executed sources/receipts
immutable; ignored generated bulk pinned with SHA/size and regeneration.
Update ledger/daily five lines, map build/test, staged artifact budget, commit/push.

## Outcome - October16,2026

Four fresh public controls pass exact encoding/decoding/state agreement for
80,800 events, including heads0/82, and all83 output labels on each20,000-char
coverage fixture. Novel source-tail outputs are72/84/72/84 characters,
longest36/42/36/42. Given-key checks earn no blind/full recovery credit.

All eight numeric books are distinct up to rotation, giving664 initial decks
and2656 complete small-alphabet keys. Every key fails E1 no later thanc5:
1710 atc1,759 atc2,63 atc3,122 atc4,2 atc5.0 full E1/allnine keys, source
comparisons, body outputs or ordinary full-message reencryption claims.
All89 distinct diagnostic prefixes/174chars were displayed/read, longest4;
no substantive FI/EN. Root's direct physical-list decoder agrees on all2656
invalid positions/prefixes, checking1259 valid preceding state events.

This closes only these literal books/all rotations/four inventories under
the one declared head-feedback/frame rule. It does not exclude arbitrary
initial decks, another feedback rule or every GAK family. Do not expand this
literal menu, rotate the framing or restart a stopped fitter. No SIGNAL,
Tier2 promotion, independent reviewer campaign or research-map entry.
[Exact pair rows](../results/tier1_head_feedback_swap_20261016/KEY_TRIALS.md),
[reproduction/scope](../results/tier1_head_feedback_swap_20261016/INTERPRETATION.md).
