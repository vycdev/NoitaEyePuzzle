# Sparse arithmetic collision theorem (prospective, step827)

Let p be prime, 2<=N<=p, S=[0,N-1], H=[N,p-1], h=p-N.
Coordinates are residues represented in [0,p-1]; steps are 1..p-1.
The following proof is general, not inferred from the validation census.

For b, let u=b^{-1} mod p and T_b={u*z mod p:z in H}. Decompose T_b
into maximal cyclic intervals [a,a+L-1] of consecutive clock positions.
The interval's predecessor and successor are outside T_b, L>=1, and L<=h.
Associate the record

    (b,a,L,x=b(a-1) mod p,y=b(a+L) mod p,k=L+1).

These are precisely the non-direct first-return arcs. Indeed the raw b-cycle
is t -> t+1 in this clock. A maximal hidden interval has visible endpoints
x,y and exactly L hidden intermediates. Conversely any return taking k>1
steps has just such a maximal interval, since both endpoints are visible.
Primality and b!=0 give one full p-cycle; N>=2 prevents x=y and ensures k<p.
The intervals partition T_b, so their number is at most h and their total
length is h. This constructs arcs by visiting hidden coordinates, not by
testing first hits at every visible start.

Bucket the records by (x,y). For each nonempty bucket B_xy, adjoin the single
direct step delta=(y-x) mod p. It is nonzero. It is not already a shortcut
in the bucket: if kb=b mod p, then k=1 mod p, impossible for 2<=k<p.
Different shortcut records in a bucket have different steps because F_b is
a function. The bucket is therefore a clique on {delta} union its shortcut
steps; each pair has explicit collision witness (x,y,k_b,k_d), with k_delta=1.

NECESSITY: a collision of distinct b,d cannot have both first-return lengths
one, since x+b=x+d would give b=d. At least one arc is a shortcut, hence its
bucket exists. Each other participant is either its direct delta or another
record in that same bucket. SUFFICIENCY follows from the endpoint/hidden-run
proof. Thus the conflict graph is EXACTLY the union of these explicitly
constructed cliques, and the buckets retain every colliding start/destination.
No scan of N starts for each step pair is needed by this predicate.

There are R<= (p-1)h records. A bucket has m<=h shortcut steps: at fixed x,
each shortcut step has its distinct first hidden point x+b in H. Therefore
the total number W of pair/start/destination witnesses satisfies

    W=sum_buckets binom(m+1,2) <= (h+1)R/2 <= (p-1)h(h+1)/2.

Sorting each T_b gives deterministic O(p*h*log(h+1)+p*log p+W) arithmetic
work, O(p*h+W) sparse storage, and O(p^2) additional work/storage if all
absent pairs must be emitted. Modular inverses can use Euclid; p*log p here
is an arithmetic-operation allowance, not a bit-complexity claim. For dense
H this need not beat an N-scan; the useful regime is h small. At h=0 there
are no records/buckets, F_b(x)=x+b, and distinct steps never collide. Hidden
runs create shortcuts whose effective displacement is another legal step.

## Consecutive-interval form when 2h<p

For b=s with 1<=s<h, the hidden runs are indexed by r=0..s-1:

    L=1+floor((h-1-r)/s), x=N+r-s,
    y=(N+r+L*s) mod p, a=b^{-1}(N+r) mod p.

They follow the ordinary increasing residue classes in H. Their predecessors
are visible (N-s>=0); their successors wrap into [0,s-1], which is visible.
No other runs exist because these residue classes partition H. The runs for
p-s are their reversed arcs: (x,y,L) -> (y,x,L), with clock start recomputed
as (p-s)^{-1}(y+(p-s)) mod p. For h<=b<=p-h every hidden point is isolated:
the difference of two points in H has absolute value <=h-1, and can be
congruent to b only if b<h or p-b<h. Each z in H then gives the run

    L=1, x=z-b, y=z+b-p, a=b^{-1}z mod p.

The x,y formulas lie in S by the stated inequalities. For h=0 use the empty
case, and for h=1 all steps are in the isolated range. No sparse-interval
formula is asserted when 2h>=p, or for a nonconsecutive visible set. The
clock-bucket theorem itself works for any specified visible set of size>=2.
In the native p101/N83 case this interval formula uses
2*sum(s,s=1..17)+66*18=1188 records, rather than 8300 visible map states or
410850 pair-state tests. This is a prospective analytic count, not an outcome.

## Symmetries and non-symmetries

For any S, deleting a cycle after reversal reverses the deleted cycle too,
so F_{-b}=F_b^{-1}. A collision x->y for b,d yields y->x for -b,-d,
with the same hop lengths. For this fixed consecutive S, R(z)=N-1-z mod p
preserves S and H, and R(z+b)=R(z)-b. Thus
F_{-b}(R x)=R(F_b(x)); a witness also becomes (R x,R y) for -b,-d.
Combining gives the same-step witness (R y,R x). On unordered step pairs
the only claimed nontrivial action is {b,d}->{p-b,p-d}, of order two.
Every orbit and every witness image will be retained and checked.

No nonzero coordinate translation preserves fixed proper S: invariance under
such a translation in a prime group would imply invariance along its full
p-cycle, making S empty or full. A translated set/rule is isomorphic but is
not the same fixed-S model. An arbitrary supplied bijection of visible names
also only conjugates maps and transports witnesses; it preserves equality,
not necessarily the literal modular addition description in the new names.

## Explanation and scope

Each witness is typed DIRECT_SINGLE (hop lengths1,2), DIRECT_LONG (1,>=3),
SINGLE_LONG (2,>=3), or BOTH_LONG (>=3,>=3). BOTH_SINGLE for distinct steps
is impossible since 2b=2d mod odd p. Each edge's signature is the sorted set
of its witness types; these disjoint signature classes give an exact edge
partition/count sum. Bucket-size counts and length-pair counts supplement it.
This is a structural classification of the already fixed mechanical rule.
It supplies neither a different model, an alphabet optimization, a likelihood,
recovered bits nor recovery credit. Native exact alpha stays capped/UNKNOWN,
42..52 unchanged. The 98%-plus-equivalence owner gate is unused.
