# Exact canonical puzzle bridge, step 1005

For a fixed action keyword, let U_a be the pinned pull permutations and r_a the
injective reader bank. A deck D maps current sites into its coordinate chart;
emitting a binds q(c)=D(r_a), then updates D <- D U_a. A backwards step binds
q(c)=D(U_a^-1(r_a)), then updates D <- D U_a^-1. Distinct letters with the same
backward emission site remain distinct branches.

Choose the same seed as 1003 (body 6, [37,71) in the two wall plants). Set m to
20+floor((37-20)/2)=28: eight unknown letters from the opening, nine from the
seed. This balances unknown bridge lengths, not an assertion of equal measured
branching. The split is frozen before the power pilot. The opening table starts
at the common reset, checks every supplied opening and fixed initial binding,
and extends the anchor forward to m. The seed side starts at an identity deck
in its local chart, completes the entire seed, then extends backward to m.
Only the seed and bridge branch before the join; anchor suffixes wait.

The canonical state of (D,q) is the partial map z=D^-1 q. Unbound public names
stay unbound: assigning them arbitrary sorted sites at this point would lose
legal completions. The bound-name support on each side is determined solely by
which ciphertext positions it has visited (plus fixed bindings on the opening
side), so the intersection is known before enumerating either table. Hash keys
contain z on that intersection, in glyph order, and letter values of every
copy class visited by both sides, in class order. Each side propagates all
supplied copy classes, including copies crossing bridge positions, before
inserting or probing. A collision is checked by exact byte equality.

For a forward row (D_f,q_f) and a seed row (D_b,q_b), put T=D_f D_b^-1. They
meet iff (1) their canonical maps agree on shared names, (2) their copy-class
values agree wherever both are known, and (3) q_f union T q_b is injective and
respects fixed bindings. Conditions (1) and (2) form the indexed equality key;
condition (3) is an exact postfilter. The transform maps the seed chart into
reset coordinates. Merge the class values, transform the seed-ending deck by
T, set the common reset to identity, and resume 1003's complete simultaneous
frontier search over all remaining bodies and the anchor suffix. Initial
openings are already consumed. No unknown name is completed until a full leaf;
all unused initial-site completions are then enumerated exactly as in 1003.

Completeness: take any physical key accepted by 1003 with the same crib/copy
predicate. Its reset prefix is one forward row; transporting its seed entering
deck to the identity chart gives one backwards row. Every physical transition
and shared class preserves that row, and their canonical restrictions agree.
Their union is injective, hence the join retains them. The unchanged complete
suffix search retains its continuation and its unused-name completion. Conversely
an accepted join has a single injective naming in reset coordinates and all
its prefix/seed transitions and class ties hold. The continuation checks every
remaining position under the common reset. Each emitted key therefore belongs
to 1003's accepted set. Charts are unique for a complete key; no additional
quotient or guessed absolute naming is imposed. Full-tuple set controls also
check that no duplicate complete key is introduced.

This is an exact set statement for exhausted searches. A time, memory, disk,
or witness cap remains UNKNOWN and is never absence or a cipher exclusion.
The table has a 64 MiB estimated row-allocation threshold; above it it spills
to owned SQLite storage with a 16 MiB page cache. The disk budget is 2 GiB per
call. Peak process RSS is reported separately; the intended total RSS ceiling
is 384 MiB, checked at search checkpoints. Disk/RSS caps may stop an incomplete
call. No corpus, language score, or planted answer enters the join.
