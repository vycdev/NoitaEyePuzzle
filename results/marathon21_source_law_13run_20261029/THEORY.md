# Source order, persistent actions and guarded returns

The model is emit, then fixed positional right action: `D_next = D U_a`.
Every production `U_a` is the unchanged TC8 product `S T_a` (eight fixed
transpositions, same key-time generation as304). The source planner sees public
book tokens and mandatory prefix constraints only; it never tests an action
product or output when accepting a donor.

For two decks `E = D Delta`, a paired word `(x,y)` gives
`Delta_next = V_x^-1 Delta V_y`, where `V_x=U_x1 ... U_xm`.
With equal decks at entry, exact remerger at the end of an equal-length edit is
**equivalent** to `V_x=V_y`. Under a common suffix `w`, nonidentity Delta remains
nonidentity, as common ticks conjugate it. Sharing a second passage, repeating a
refrain or restoring the same multiset does not itself merge decks.

The exact source-specific identities were frozen in CATALOG.json. In particular,
adjacent `ab/ba` needs `U_a U_b=U_b U_a`; `abcd/bcda` needs
`U_abcd=U_bcda`; block exchange `AB/BA` needs commuting **block products**, not
pairwise commuting letters. Balanced deletion/reinsertion has the same product
criterion once the clocks realign. A distant exchange additionally transports
through the intervening word: `U_A U_M U_B=U_B U_M U_A`.

These are end-deck identities, not sufficient conditions for the complete49
output mask. With LF4 the three-input registers must also align (at most three
common inputs after an edit). The previous-face guard is ephemeral and is part
of the equality predicate. Equal decks and aligned registers can still emit
different faces if the two previous faces require different ejections.
If the **full** states agree before a common13-token passage, all13 outputs
agree by deterministic induction. Equal decks/registers plus compatible guarded
reads on every tick also suffice. For unequal decks, the exact condition is
that all13 guarded equality indicators equal one.

Write raw positional reads as qL and qR, spare site s, previous faces lastL and
lastR, and vL=D^-1(lastL), vR=D^-1(lastR), with -1 for absence. In D coordinates:
`l = s if qL=vL else qL`,
`j = Delta(s) if Delta(qR)=vR else Delta(qR)`.
The outputs agree exactly iff `l=j`. The probability of a run is the source-path
expectation of the product of these13 indicators, with state and histories
updated at each tick. This formula includes guard-created/erased agreements;
it cannot be reduced to support size without a reader-path law. The full-mask
probability uses the corresponding equality/inequality indicator at all49 ticks.

## Covariance and finite toys

Face relabelling sigma sends `(D,h,last)` to `(sigma D,h,sigma(last))`.
Because the reader depends on plaintext history/positions and the guard only
on face equality, the full transition commutes with sigma. Therefore two copied
passages with synchronized registers and mapped previous faces have one stable
label map. This is the explicitly framed198 criterion, not an unconditional
claim for arbitrary guard boundary faces or mismatched histories. N5--N7 toys
include active guards, especially A4 where disjoint reader/nonreader banks of
size A cannot fit. Production LF4 also retains its public guard unchanged.

TOY_PROTOCOL.json fixes all nine N/A cells,32 equally weighted TC8 tape banks,
both readers, and uniform four-token donor seeds. The corrected explicit donor
expansion and the local source edits define a finite conditional source law;
WORD uses two distinct one-token words with a separator. It is a small analogue
of natural word exchange, not an empirical natural-language distribution.
Every admitted source pair is exhausted. Counts divided by `32 * admissible
seed count` are exact conditional probabilities. They do not estimate N83 rates
or exhaust all keys. Zero probability in one such finite cell only concerns
that cell. The law-level toy kill requires both event masses zero over all cells.
The two machines use pull decks and inverse locations, respectively; all output
and terminal state comparisons are exact. The initial donor-support error and
its pre-screen correction are preserved in TOY_AMENDMENT.json.

## Source bits and target-informed choices

The actual source draws add a four-bit law tag plus a uniform eligible donor
index (ceil(log2 number of eligible starts), recorded for each draw).
The pair(0,1), anchor24, span48, and edit positions are fixed in the conditional
experiment, so they consume no additional **random draw** bits. This is not a
claim that they are free model assumptions: the Eye mask and pair were already
published and informed this experiment. A simple nonoptimal description of the
source model additionally allocates6 bits for the pair among36,7 for the anchor,
7 for span length, and up to12 for two edit-window offsets. Thus a fixed single
span law costs24 plus donor-index bits; a two-window law costs at most36 plus
donor-index bits in this illustrative code. These are explicit description
lengths, not Shannon entropy, likelihood ratios, independent evidence, or bits
recovered from the Eye. Opening-tree rejection also conditions the source law;
its actual attempts and reasons are retained, with no ciphertext conditioning.

Only two bodies' ticks24..71 are replaced. This deliberately strong48-token
shared donor can overwrite inherited source motifs, so all six structure floors
are measured again. Source order identities are rare for a generic nonabelian
bank; a copied tail alone gives no promise of a run. The finite screen stop
excludes none of the broader source-law or cipher families.
