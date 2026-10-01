# Affine-action GAK decoder and key recovery

The script now implements a complete affine-action decoder and exact
supervised action-key recovery. Three full nine-message planted controls
recover all 26 actions and their wholly withheld ninth stream. One control
also recovers the unknown shuffled 83-label coordinate map. **No Eye key,
coordinate map, action assignment or plaintext is claimed.**

## Physical coordinates and the unknown initial deck

An action for plaintext class `p` moves an old position `x` to

```text
B_p(x) = a_p*x+b_p  over F_q, q=83 or 101
```

The action is applied before emitting the new top at position zero. Write
`r_p=-b_p/a_p`. Every action has `a_p!=0` and `r_p!=0`; distinct selectors
`r_p` allow a unique one-symbol plaintext decision.

The unknown initial deck is represented by an arbitrary injective lookup
`X[ciphertext_label] -> physical_initial_coordinate`. For q83 it is a
bijection. For q101 it assigns the 83 observed labels to 83 positions, leaving
18 genuine unused coordinates. It is not a numerical affine relabeling of
the displayed eye values.

Naming the initial deck by observed numeric labels and then requiring its
action to remain numerically affine would lose this unknown map and restrict
the mechanism. The code instead preserves the map. Only a **global affine
coordinate normalization** is used. Normalizing two observed labels to
zero/one scales the selectors and shifts the initial-top coordinate; the
recoverer infers that top coordinate rather than fixing it silently.

## State, emitted differences and exact indexes

Let `S_t(x)=u_t*x+v_t` map a current position to its initial coordinate before
zero-based plaintext step `t`. In an unnormalized physical frame the reset
has `u_0=1,v_0=0`. After applying the action,

```text
u_(t+1) = u_t/a_p
v_(t+1) = v_t-u_t*b_p/a_p = v_t+u_t*r_p
X[c_t] = v_(t+1)
Delta_t = v_(t+1)-v_t = u_t*r_(p_t)
```

Consequently, for `t>=1`,

```text
Delta_t/Delta_(t-1) = r_(p_t)/(a_(p_(t-1))*r_(p_(t-1)))
```

The arbitrary coordinate map and shifted unknown initial top mean the
recoverer initially uses only `t>=2`: both differences in those ratios are
between observed successive ciphertext coordinates.

An independent materialized-deck implementation applies each affine
permutation to all q positions, then emits the top. It reproduces the
recurrence output for every symbol of every planted message.

## Recovery given a coordinate map and plaintext supervision

Choose a primitive root `g` of Fq and take discrete logarithms of nonzero
field elements. Put

```text
R_p = log_g(r_p)
A_p = log_g(a_p)
T_p = A_p+R_p
R_current-T_previous = log_g(Delta_t/Delta_(t-1)) mod(q-1)
```

Each known adjacent plaintext pair gives an integer-distance edge between
one `T` vertex and one `R` vertex. A connected bipartite graph recovers all
potentials up to one common additive offset. Its cycle consistency is
checked exactly. No inverses modulo the composite numbers **82** or **100**
are used: the method requires only addition and subtraction.

The offset cancels in `A_p=T_p-R_p`, so multipliers are already determined.
The first observed output difference anchors the remaining selector scale:

```text
r_(second_plaintext) = Delta_1*a_(first_plaintext)
v_0 = X[first_ciphertext]-r_(first_plaintext)
```

All training streams must infer the same `v_0`. The script then re-encodes
and decodes each training stream with the recovered key. A disconnected or
incomplete graph is reported as underidentified, not as a cipher rejection.

The concrete decoder starts with `u=1,v=v_0`, and at each emitted label
computes `r=(X[label]-v)/u`, looks up its unique plaintext class, sets
`v=X[label]`, and updates `u=u/a_p`. A colliding selector codebook is outside
this unique one-symbol decoder; it is not rejected as every possible affine
encoding.

## Independent shuffled-label controls

The controls use the actual nine body lengths, totaling 1,027 symbols, but
their plaintext is planted abstract action IDs, not an Eye plaintext guess.
Eight streams supply supervision. The ninth, east5 of length 113, contributes
no recovery equations and is decoded afterward.

| Control | Seed | Coordinate-map treatment | Recovery |
|---|---:|---|---|
| Random q83 actions | 8302001 | Supplied oracle map after two-label normalization | All 26 actions and held-out stream |
| Random q101 actions | 10102001 | Supplied oracle injective 83-label map after normalization | All 26 actions and held-out stream |
| Unknown q83 map | 8302002 | Recovered from a supervised full-prime translation orbit | All 83 coordinates, 26 actions and held-out stream |

The random action multipliers and nonzero selectors are independent of the
shuffled labeling; selectors are pairwise distinct. For q101, the generator
selects admissible plaintext actions whose next emission belongs to the
83-label subset. There are always admissible choices: 26 distinct selector
targets cannot all lie in the 18 unused coordinates. This is a valid
positive-control generation policy, not a claimed Eye rule.

The first two controls calibrate action-key recovery **given** coordinates.
They do not claim generic simultaneous recovery of an arbitrary unknown map.

The third control deliberately gives the first supervised training message
one repeated plaintext action. Its emitted sequence visits every one of
83 cards and then returns to its first. An affine action over F83 with this
orbit must be a nonzero translation: a nontranslation has a fixed point and
its other orbit lengths divide 82. Naming the translation step as one fixes
the remaining global scale, yielding the entire shuffled coordinate map.
Other training streams then recover the remaining random actions. The
recovered map and actions match the true key up to that scale.

This full-prime orbit is an explicitly planted calibration selector. It is
not established in the Eye data and is not used as an Eye crib.

## Reproduction and use

```text
python scripts/affine_gak.py
```

The standard-library script writes deterministic `results/affine_gak.json`.
Saved keys include the coordinate lookup, common initial-top coordinate and
all `(a,b,r)` action parameters. `decrypt_labels(ciphertext,key)` is a working
decoder; `recover_actions(ciphertext,plaintext,coordinates,q)` performs the
supervised recovery and verifies replay.

The separate shared-coordinate affine-window probe may supply necessary
candidate coordinate maps. Such a map would still require an independently
justified action assignment and successful all-nine decoding. Passing an
affine-window test alone does not provide that codebook. This lane has not
fitted arbitrary action parameters or language assignments to the Eye.
