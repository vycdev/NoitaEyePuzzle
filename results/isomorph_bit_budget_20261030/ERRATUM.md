# Stage1 theory audit: preserve the failed LF4 gauge paragraph

The pre-enumeration DESIGN.md and its seal are preserved byte for byte.
Its final gauge paragraph incorrectly applies arbitrary site renaming to LF4.
The choice of the **first** nonreader is part of the physical law; a generic
site permutation does not preserve that choice. The unqualified
`N83_coordinate_gauge_bits_lower_bound` field in STAGE1.json is consequently
valid for TC under the stated conjugacy-closed support, but **withdrawn for
LF4**. It is not an estimated B or an Eye result for either family.

The exact count itself exposes this error: the LF4 C0 count is160, not a
multiple of5!=120. Both independent counters agree on160. No count code,
fixture, seed, result, or frozen theory file was repaired or rerun. The run
was already stopped for the null-direction mismatch. This additional written
theory error is recorded as a second Stage1 reason, not hidden as a numerical
counter failure.

For a checkable correction, let s(R) be the first site outside R. The only
permitted coordinate renamings g between frames R and R' must also obey
g(s(R))=s(R'). For any ordered R', there are (N-A-1)! such g. Across all
(N)_A ordered R' there are N!/(N-A) distinct transformed physical keys,
because D g^-1 distinguishes g. These maps compose between the chosen frames,
have inverses, and preserve all persistent actions, readers, previous-face
guards and named ciphertext/plaintext. Thus each LF4 coordinate-equivalence
class in this specific full support has size N!/(N-A), rather than N!.
At N5/A2 it is40, consistent with C0=160 and CE=120. For TC, the guard is
universally inactive, so all N! renamings remain valid.

For N83, this corrected LF4 cardinality lower bound is
log2(83!)-log2(83-A): about408.092 bits at A27 and408.171 at A30.
These are analytic coordinate freedoms only; they are not N83 B or D estimates,
and they cannot be interpreted as language information to supply. At fixed
R and s, even the smaller subgroup permuting the other N-A-1 sites already
prevents unique raw-key identification. A quotient-key entropy would be a
different, explicitly defined question.

The null-control obstruction does not depend on any gauge argument. If an
asserted observed isomorph fails, the defined CEI is empty for every model.
Here both nulls ALSO have CE=0 even if the observed-isomorph requirement is
dropped, while their C0 counts are480 (TC) and120 (LF4). Hence the particular
witnesses refute a guaranteed smaller-null-B rule under either interpretation.
