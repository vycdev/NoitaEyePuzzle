# Frozen paper: framed causal correction, step843

Start 2026-11-01T17:25:05Z. Paper written before numerical outcomes.
For all integers N>A>=2, use coordinate alphabet Z/NZ, source {0,...,A-1},
known reset p=0, known cell phase, and externally supplied body boundary or
source length. The source is any finite word, including epsilon. For each a,
emit c_j=(p+1+a+j*A) mod N, j=0,1,2, and set the next p=c_2.
Only substitutions are allowed: positions and length do not change.

## No doubles and injection

Inside a cell consecutive outputs differ by A mod N, which is nonzero.
Across a cell boundary the next first output minus the preceding last output
is 1+a, in {1,...,A}, and hence nonzero mod N. The first output differs from
reset by the same argument. Epsilon satisfies these claims vacuously. No
restriction is imposed on a corrupted received wire: it may contain doubles
or a reset violation. No-doubles is a property of the clean transmitted wire.

Given the true cell-start p, any uncorrupted coordinate gives
a=(c_j-p-1-j*A) mod N. Its representative is in {0,...,A-1}. Therefore decoding
clean cells in order is injective, and different source lengths have different
wire lengths. At the first divergent cell of equal-length sources p agrees,
and all THREE coordinates differ: their difference is the nonzero source
difference, with magnitude <N. Thus full clean equal-length codewords have
minimum distance at least three. No source-pair enumeration is needed.

## Decoder and induction: the stronger cellwise channel

At each known cell compute r_j=(y_j-p-1-j*A) mod N. Accept precisely when one
residue occurs at least twice and is <A. Reconstruct all three c_j from that
residue, release a after y_2, and update p from reconstructed c_2. Otherwise
report a failed/incomplete decode; never substitute the planted source.

Induction over cells: p=0 is correct before cell0. If p is correct before a
cell containing at most one unrestricted substitution, at least two residues
equal its true a. A changed coordinate cannot still have residue a, since
translation mod N is injective. The unique majority is the true in-range a;
reconstructed c_2 and the next p are correct. This proves exact recovery of
EVERY arbitrary finite source with at most one substitution PER KNOWN CELL,
including no changes and an error at the first output, a cell end, or the final
output. In particular it proves the requested one-substitution-per-body claim.
There is no error propagation from received c_2. This is a theorem for all
lengths, not an inference from the finite catalogues.

Two errors in a cell are outside the guarantee. Prospectively fix only these
two examples: (N,A,a,p)=(3,2,0,0) and (4,3,0,0). Replace the first TWO outputs
by the corresponding first two outputs for a=1, retaining the true third.
The majority becomes 1 and miscorrects the source. These are limitations,
not a new two-error channel or a native-source search.

## Fully paid interface

For L source symbols the wire length is exactly 3L, including L=0. Rate is
1/3 source symbol per wire label, information rate log2(A)/3 bits per label.
The schedule reads a before its first output, and this decoder releases it
after its third output: two subsequent transmitted labels after the branch
label, three observations total. Final source release likewise requires the
last cell's two remaining labels. No hidden trailer or uncharged delimiter is
asserted. Phase modulo3 and body termination/length are external side
information; the wire alone is not claimed self-framing or self-delimiting.

A simple encoder has at most N(1+3A) control states (boundary, or held p/a/
phase). A decoder holding p and zero, one or two residues has at most
N(1+N+N^2) control states; the third residue and emitted output are transient.
These are sufficient finite-memory bounds, not minima. Accounting/output
logs in the experiment are not decoder memory. Source names and the N-label
coordinate chart are supplied. The identity chart is no fitted key; reversal
conjugates the ENTIRE rule, reset, encoder and decoder, and is a legal control.
If arbitrary unknown charts were fitted, their descriptions would cost up to
log2(N!) and log2(A!) bits, respectively. None are recovered here.

## Schedule-relative final-delay necessity

Fix two legal last-source branches following the same already transmitted
history, and fix a common externally known remaining schedule of t positions
and the same boundary/length side information. The encoder is deterministic
and causal. If the two completed wires agree, injection fails; otherwise
their distance is at most t. Unrestricted radius-one substitution balls are
disjoint exactly when their centers have Hamming distance at least3: distance1
shares a center observation; distance2 shares a hybrid (possibly invalid as a
clean wire). Thus universal one-substitution correction requires t>=3.
If the immediate branch label is the first of these positions, at least TWO
further final transmitted positions must remain. Allowing branch-dependent
lengths, extra source-dependent boundary side channels, other schedules or a
valid-only received channel changes the premise. This is no globally optimal
rate, latency or memory assertion. It attains this local necessity under the
specified three-position schedule only.

## Scope and preservation

This is a variable-output-rate, framed, supplied-naming synthetic code, not an
immediate one-label/source cipher, high-rate result, Eye-compatible length
claim, natural-source likelihood, passive-identifiability or family result.
841's standalone witness and nonconcatenation remain historical. This new
stateful construction pays a different interface. No Eye input is accessed.
The owner's 98% plus proven-equivalence recovery gate is unchanged and unused.
