# Fixed sparse ASCII ranks in the period-four collision model

The first three forward Eye bodies, east1/west1/east2, exclude the declared
numeric rule with the exact frozen rank set `Q={0,33,...,58}`:

```text
raw_i = a*(p_i+p_(i-1)) + k_(i mod4)       (mod83)
c_i   = raw_i + [raw_i == c_(i-1)]        (mod83)
p_i in Q; a != 0
```

No repeated-word premise, common initial state, language score, or guessed
plaintext enters this proof. The first visible marker is separate. The result
concerns the original forward numeric body coordinates and the same key phase
at each message's body start. It supplies no original generator, key or decoder.

The operation is H6 in GarethLowe's [primary research notebook](https://github.com/GarethLowe/Noita-Eyes/blob/claude/bootstrap-files-extract-myxfgl/NOTEBOOK.md).
The notebook's scale-one syllable model is not a creator attribution or a
choice of this character codebook. This test enlarges the common nonzero scale
to all 82 choices and declares the sparse ASCII prior independently. The older
consecutive-code [producer and result](COLLISION_PERIOD.md) remain unchanged.

## Necessary relaxation and exact finite coverage

Write `sign_i=(-1)^i`, `s=a^-1`, and `r_(m,i)=sum_(j<=i) sign_j*c_(m,j)`.
A collision correction after the first symbol can occur only where
`c_i=c_(i-1)+1 mod83`. Its negative alternating prefix sum is included in
`e_i in [-number_even_opportunities,+number_odd_opportunities]`. The first
correction and arbitrary initial plaintext enter a free message offset.
Every valid source encoding therefore satisfies

```text
s*(r_(m,i)+e_(m,i)) - sign_i*p_(m,i) = b_m+F_i       (mod83).
```

The test permits any common `F_i` at each position, rather than enforcing the
period-four key integral. It chooses each prefix `e` independently, discarding
correction-path consistency. Both changes enlarge the family. The center set
is exactly

```text
C_(m,i) = {s*(r_(m,i)+e)-sign_i*p : p in Q, e_min<=e<=e_max}.
```

For this sparse Q, `Q-Q` is every residue of Z83. Because zero belongs to every
prefix correction interval, all binary center-difference constraints are full
Z83; the earlier pair certificates cannot exclude this codebook.

The new test instead fixes `b_east1=0` as an additive gauge and enumerates every
ordered pair `(b_west1,b_east2)` in `Z83^2`, for every one of 82 inverse scales.
Each of the 98 positions shared by all three messages requires

```text
C_east1,i intersect (C_west1,i-b_west1) intersect (C_east2,i-b_east2) != empty.
```

All 564,898 candidates fail. The saved first contradictory positions show that
prefixes of 33 through 73 body symbols suffice, depending on scale. No timeout,
heuristic branch, motif equality or actual period-four key fitting is used.
Unsatisfiability of this superset excludes the stated source rule with Q,
including independent initial plaintext/cipher states for each message.

Each scale's portable certificate stores the first empty position for all 6,889
phase pairs, in grid order `west_shift*83+east_shift`. Base64 encodes runs of a
two-byte little-endian positive count followed by a one-byte position. SHA256
of the expanded grid and its rejection histogram accompany the covering proof.
The verifier reconstructs ordinary modular sets and checks the saved empty
intersection separately for every candidate; it does not trust a solver status.
RLE is deterministic and requires only Python's standard library.

## Controls and reproduction

The independently frozen Q is declared before generating four actual
nine-message collision encodings at the existing diagnostic scales 1, 2, 12, 82.
Scale 1 is the notebook variant; the other three are calibration only. A common
key `[17,3,42,69]` and independent initial states produce 4,108 outputs across
the exact nine body lengths, with 12, 10, 8, 6 collisions respectively. Known true
prefix centers satisfy every nine-stream center set. Complete trio enumeration
retains the true gauged phase pair in all four controls; its other surviving
phases are only necessary witnesses, not recovered keys or plaintext.

An ordinary-set implementation checks every first-failure entry against the
bitmask enumeration in 144 tiny cases over moduli 3, 5, 7: 4,944 phase assignments,
78 feasible cases and66 infeasible cases. These are generic center arithmetic
controls, not an additional Eye alphabet search. A separate inconsistent
two-row center fixture rejects all 25 phases and checks the negative path.

```text
python scripts/collision_sparse_trio_probe.py
```

The deterministic producer reads only `data/derived/messages.json`, requires
no game installation or optional dependency, and writes UTF-8 with LF. Its
result records the input SHA256 and producer SHA256. A run takes about 3.3
seconds on the current host; timing is absent from the deterministic artifact.

Result SHA256: `e003d9f56f0c9793daaeffc1cb0743dd0b22f332f88abcd164ef174b63a6f2e0`.
Producer SHA256: `acb3ce88e9e6414bbd9a7e543015bf5d386d47390bee9f70122e249f1a20d07e`.

The proof closes this exact numeric sparse-ASCII prior for this collision rule.
Unknown codebooks, syllable/noncharacter units, other triangle orders,
independent key phases, different collision rules or other traversals remain
outside its scope. No Eye plaintext or reencryption claim follows.
