# Source-only disjoint donor arithmetic

Coordinates below are plaintext positions. These statements make no assertion
about a cipher's response to the copied letters.

For donor k, let d_k distinct bodies each contain one intact occurrence of a
common length ell_k block. Assume distinct start clocks within that donor,
physical disjointness across donors, mismatch separators around maximal copy
runs, and no additional literal 24-string matches between different donor
columns, different donors, or residual text. These last assumptions concern
literal strings, and do not follow merely from assigning different donor IDs.

At settling s in {0,3}, an original equality run qualifies iff its length is
at least 24+s. Its first s coordinates are discarded. Every retained donor
column is then a complete graph on d_k positions. Different columns cannot
connect under the assumptions. Thus, summing only eligible donors,

    J = sum_k (ell_k-s)
    R = sum_k d_k*(ell_k-s)
    histogram[d] = sum_{k:d_k=d} (ell_k-s)
    M = sum_k choose(d_k,2).

Here M counts pair/offset intervals with strict positive-overlap merging. It
is not the graph surplus R-J. For degrees 2 through 5, 2J <= R <= 5J and
largest <= 5. Degree-two donors give exactly R=2J. At s3, an unextended donor
of length 26 contributes nothing, whereas length 27 contributes 24 columns.

For clipping and coincident clocks, consider one donor with occurrence starts
p_i and surviving prefix lengths ell_i. Let E={i:ell_i>=24+s}. For each donor
column u>=s, let E_u={i in E:ell_i>u}. The retained edges at that column connect
all pairs with distinct starts. This is a complete multipartite graph, whose
parts are equal-start groups. If at least two parts are nonempty, it is
connected and makes one class of size |E_u|. With only one part, it has no
edges and contributes no class. Summing these column contributions gives
the exact clipped R, J and histogram. M is the number of pairs i<j for which
p_i != p_j and min(ell_i,ell_j)>=24+s. Under the stated disjointness assumptions,
the same 2J<=R<=5J bound holds after clipping, with possible zero contributions.

The same-clock prohibition is separate. A pair at equal start clocks supplies
no shifted edge, but an intact 24-letter copy beginning strictly after its
first fork violates no24. The prohibition is checked on the untrimmed source;
s3 is not a way to legalize a forbidden same-clock run.

The arithmetic fails for literal text when overlapping placements overwrite
or join donors; different donor passages overlap in book coordinates or
repeat the same literal text; periodic donors connect different columns;
or transitive cross-offset paths join otherwise distinct groups. Equal
individual letters do not create an observer edge unless they participate
in a qualifying contiguous run. Coincident offsets can delete edges, and
adjacent copies without a mismatch separator can form a larger maximal run.
Consequently a degree-five assignment is a bound on its forced copy graph,
not a certificate that the full literal observer has largest<=5.

DONOR_BOUNDS.json records exhaustive supplied-span checks and full literal
controls of the formulas, including 23/24 and 26/27 eligibility boundaries,
equal starts and partial clipping. No donor arrangement is optimized or packed.
