# Fixed-hold marker and reset-phase alternatives

All 83 hold choices are excluded under each of three frozen alternatives,
conditional on the registered equal suffix plaintext actions. Three actual
nine-message controls first verify the transition, signed phase equations,
and survival of their true keys. No Eye key or plaintext is recovered.

The hypotheses are speculative marker/reset rules; there is no authored
selector evidence for choosing them. Only these rules are tested:

| Policy | Cipher events | Reset exponent `s_m` |
|---|---:|---|
| Marker in cipher | 1,036 | 0; common reset, including leading marker output |
| Marker separate, positive phase | 1,027 | exactly `+raw_marker_m` |
| Marker separate, negative phase | 1,027 | exactly `-raw_marker_m` |

The raw markers, in corpus message order, are
`50,80,36,76,63,34,27,77,33`. They are the literal numeric ciphertext
header values; no factoradic/header-text interpretation supplies these
exponents. There is no offset optimization or scan beyond the two declared
signs. The existing separate-marker, common-reset result remains in
`shifted_holdswap_probe.py`; that completed script was not edited.

## Action order and the common-deck gauge

Let `D0` be an arbitrary common initial deck, `h` an arbitrary physical hold,
and `B` an arbitrary permutation of 83 physical positions fixing `h`.
Every plaintext code selects an arbitrary position `p != h`. An event
emits `D[p]`, swaps positions `p,h`, then moves every old position `x` to
`B[x]`. Equivalently, apply the action `B composed swap(p,h)`, then emit
fixed slot `h`.

The phase rule starts message `m` by physically moving the common deck
through `B^s_m`: its card at new position `x` is `D0[B^(-s_m)(x)]`.
Signed powers use the inverse permutation for negative exponents.

Define `Phi(x)=D0[x]`, identifying each physical position with its card in
the common deck. In this label coordinate, `B'=Phi composed B composed
Phi^-1`, `h'=Phi(h)`, and plaintext positions are the arbitrary common
coordinates `Phi(p)`. The initial card positions in message `m` are
`B'^s_m`. The physical hold still contains label `h'`, because `B` fixes
the hold. This is a valid common-deck conjugation, including its prescribed
phase resets. It does not gauge unrelated independent message resets to
one identity deck.

For a known ciphertext and a trial hold label `h'`, begin with the identity
label deck. At each event, find the ciphertext card, record its current
position `x_t`, then swap that position with `h'`; omit `B` from this frame.
Removing `B'^(t+s_m)` from the actual card positions gives exactly this
identity-start frame. Therefore, with zero-based event time,

```text
Phi(p_t) = B'^(t+s_m)(x_t)
```

Equal plaintext selections at events `(a,t),(b,u)` require the signed edge

```text
B'^(t-u+s_a-s_b)(x_a,t) = x_b,u.
```

No time-order sorting or absolute value is taken. The reference-to-other
edge may have a negative exponent. In the marker-in-cipher policy, raw
window action times are `start+k`; in separate-marker policies they are
`start+k-1`. Only relative action columns `k=1..L-1` are compared. Their
entry actions at `k=0` remain unconstrained. This retains the original
full ciphertext-window coordinate map through its first-output suffix
anchor, without reinstating the invalid all-column plaintext assumption.

## Exact graph certificates

Maps 0 through 12 provide 162 equal suffix-action columns. Map 13 supplies
29 additional listed columns, of which 13 (relative 17 through 29) are
already implied by the training class graph; 16 (relative 1 through 16)
are new. Map 13 is not used by the Eye rejection calculation. No common
body-prefix plaintext equality is assumed: different reset phases can
give different plaintext selections for the same initial ciphertext.

For every connected signed-edge component, the inference assigns integer
potentials. The actual permutation-cycle length divides the gcd of every
closed-walk residual. Distinct labels with equal potential modulo that
gcd would be the same card, contradicting injectivity. If the gcd is zero,
an equality of integer potentials already gives the contradiction.
The hold contributes the explicit edge `B'(h')=h'`.

Each stored collision certificate includes original signed edges,
integer potentials, the residual gcd, and two distinct colliding labels.
A separate list-deck implementation reconstructs its ciphertext edges;
the replay checks a connected zero-residual spanning subgraph, recomputes
the gcd, and checks the collision. The result contains every rejected
hold case, with no solver dependency or timeout.

| Policy | Collision certificates | Forbidden initial holds | Exponent range |
|---|---:|---:|---|
| Marker in cipher | 74 | 9 | -40 through 0 |
| Positive phase | 82 | 1 | -60 through 27 |
| Negative phase | 82 | 1 | -54 through 48 |

All collision gcds in these Eye cases are one. All 249 hold cases are
independently replayed. The first-hold rejection follows from `p != h`
and the fixed hold under every allowed phase, rather than an alphabet
or language assumption. Adjacent repeats are also forbidden by this
transition, but none occurs in these raw/body inputs. There is no Eye
plaintext alphabet-size bound in the graph.

## Actual nine-message positives

Seeds `8305301,8305302,8305303` generate separate controls for the three
rules. Each has a shuffled common deck, random physical hold, random
permutation fixing that hold, and one arbitrary shared 26-position
codebook avoiding the hold. The actual message lengths and all 191
registered suffix equality columns are preserved through plaintext-class
unions. The three late-window entry selections are explicitly distinct.
Literal body-prefix shapes are not supplied as plaintext equalities.

The marker-in-cipher control additionally emits the nine literal raw
markers from the common reset; its codebook includes their nine initial
positions. The phase controls use their declared separate marker values
as exponents. Different phase reset decks are constructed as physical
`B^s` movements of the same common deck.

Every output is checked against an independent action-first absolute
card-to-slot simulator. Every signed frame-power coordinate is checked
both with cycle powers and with repeated forward/inverse permutation
steps. The archive stores the planted physical keys, numeric plaintext,
and ciphertext for independent reproduction. All 14 complete cipher
window equality patterns agree under the shared suffix actions.

| Policy | Verified outputs/powers | Physical hold | True hold label | Surviving hold labels | Correct forced `B'` entries |
|---|---:|---:|---:|---|---:|
| Marker in cipher | 1,036 | 0 | 31 | 31 | 59 |
| Positive phase | 1,027 | 52 | 35 | 35 | 62 |
| Negative phase | 1,027 | 9 | 35 | 35 | 50 |

All 3,090 outputs and signed powers pass before any Eye calculation runs.
The three unique true holds survive without supplying the true `B'` or
plaintext to the orbit inference. Forced entries are checked against the
planted permutation afterward. These are actual-model and necessary-graph
calibrations, not full blind decoder recovery.

## Reproduction and limits

```powershell
python scripts/header_phase_holdswap.py
```

This standard-library-only command deterministically regenerates
`results/header_phase_holdswap.json`, including its positives and all Eye
certificates. Output is UTF-8 with LF line endings and contains no runtime,
current-time, optional-dependency, or prior-result fields. An additional
read-only check independently rebuilt all 249 certificates from raw
message arrays and replayed all 3,090 planted emissions and signed powers
without importing the producer.

The result is conditional on equal registered suffix actions and the
specified common fixed-hold action/reset rule. Cipher isomorphs do not
prove those plaintext correspondences. Independent resets, arbitrary
phase offsets, moving-hold permutations, other marker rules, and broader
deck mechanisms remain outside these three exclusions. Passing a graph
in another case would be partial consistency, not a full key or plaintext.
