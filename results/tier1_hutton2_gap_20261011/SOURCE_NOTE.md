Status: completed Tier1 NOTHING; one LUMIKKI pair, all9 outputs actually read.

# First-tile feedback

The [published implementation](https://raw.githubusercontent.com/GirkovArpa/hutton/master/hutton.js)
adds the fixed alphabet value of the current first tile to the periodic key
shift in version2, before substitution and the input/output swap. The source
was rechecked as text on October11,2026; no downloaded code was executed.
The base82/canonical-gap83 carrier and one LUMIKKI word for both key roles are
our adaptation, without a Noita source, authoring or preferred-style claim.

This trial reuses only six pure functions from the pinned Hutton1 source.
Its AST adds1+index_P(A[0]) at the two shift sites, original lines40 and75.
Initial alphabet, fixed82 inventory, nonzero gap83 channel and framing are
unchanged: c0 metadata, c1..c15 header, c16 body with carried state; reset once
per message. Pre-swap first-tile feedback changes the transition rule.

Before Eye access,332 full/empty and166 carried-body roundtrips,332 IV
translations, four published classic controls, halt and invalid-input checks
passed. Hand-derived adapted vectors:0L with IV0 gives0,1,0; LL gives0,73,12.
After the first L, the first tile is w and the second shift is36 modulo82.
These controls check feedback timing and a swap involving position0; they
are supplied-key controls, not unknown-key recovery calibration.

The first prepare attempt stopped on an incorrect expected source-line guard
(77 instead of75). That guard was corrected before fixtures or Eye access;
no prepared output existed and no cipher/key execution was counted. The
executed wrapper and adapted AST remained unchanged after successful prepare.

All9 FULL/header15/BODY outputs were read with case/spacing/punctuation intact:
0 coherent FI/EN passages,1,027 full/892 body slots,0 INVALID/STATE_UNKNOWN,
9 ordinary full and9 ordinary body re-encryptions. Printability and inverse
consistency are expected under complete82, not SIGNAL. NOTHING rejects this
literal pair only. Conditional outer-translation isomorphism requires matching
inner state/key phase/plaintext; actual plaintext equality is unassumed.
Flatness and mod101 are unexplained; all nine inputs were already exposed.

Root owns the wrapper and named result directory; the ledger recorded scope
and exact allowlist before computation. No scorer/null/fitted key/parameter
menu/reviewer/map entry. Regenerate in a fresh directory using RESULT.json's
prepare/run/read/finalize commands, actually reading outputs before choosing
a verdict. Ignored execution snapshots/transcripts have size/SHA-256 pins.
