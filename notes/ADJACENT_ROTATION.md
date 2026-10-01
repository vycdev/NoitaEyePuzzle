# Adjacent rotation decoder and unknown-order recovery

The rotate-to-selected, swap-top-with-successor mechanism now has a working decoder and exact recovery of an unknown shuffled initial order when numeric plaintext position codes are known. Eight planted training streams recover all 83 order entries and predict all 113 numeric positions of the wholly withheld ninth stream. Twenty additional shuffled-key controls do the same. Hidden plaintext positions remain unresolved: both matched hidden-order SMT calibrations time out, so no Eye rejection or key recovery is claimed.

Run `python scripts/adjacent_rotation_search.py` to regenerate deterministic `results/adjacent_rotation_search.json`. It uses the standard library, writes LF, contains no timings, and takes about 0.1 seconds. Solver telemetry is written to the temporary `noita_adjacent_rotation` directory. Four named calibration records and their original hashes are separately archived in `results/adjacent_rotation_solver.json`.

## Actual reversible rule

Start each message from the same unknown 83-card initial order. A numeric plaintext code p selects the card at relative position p. Emit that card, rotate it to relative position 0, and swap positions 0 and 1. The emitted card consequently sits at relative position 1. Code 1 would immediately emit the previous ciphertext card again, so the tested codebook excludes 1; the plaintext selector codebook otherwise has up to 27 arbitrary positions among 0..82.

The no-repeat implication applies only after the first body event; excluding code 1 globally in this archived probe is an additional designated 82-code family assumption, rather than a consequence of the corpus at first events.

`encode_positions` and `decode_positions` implement these literal deck operations. `absolute_decode` independently maintains absolute card positions, inverse slot labels, and the origin pointer. Both representations agree on every planted body event. This matches root's `swap_top_1` in `scripts/rotation_shuffle_probe.py` and extends the declared-source-order screen to an arbitrary unknown common order.

The leading symbol is treated as a separate marker. All 1,027 body symbols are decoded; original registered window indices are reduced by one. There are 14 pair comparisons and 205 paired columns. Equality of plaintext position codes is a conditional assumption, not a consequence of ciphertext equality patterns. A cyclic-order fit or a small numeric support is not a language codebook or a Noita solution.

## Exact unknown-order recovery with known position codes

Maintain a deck of original indices `[0,1,...,82]`, rather than ciphertext labels. Given the known sequence of p values, every rotation and adjacent swap acts deterministically on these indices. An emission at relative position p names an original initial-order slot I. The observed ciphertext card c then forces `initial_order[I]=c`.

`recover_order_known_positions` takes only ciphertext and numeric position codes for the training streams. It receives no initial key. It checks repeated slot assignments and card injectivity, records the first identifying emission for each recovered slot, and replays all training streams if every slot is identified. Sparse coverage is reported as incomplete, rather than filling arbitrary values or rejecting a valid key.

The baseline seed 8303101 generates a random shuffled initial order and a 27-position codebook excluding 1. Plaintext event classes follow exactly the registered Eye equality graph and body lengths. The first eight streams provide the known numeric position codes and ciphertext. They identify all 83 original slots and recover the exact planted initial order. east5 contributes no recovery inputs. Its 113 ciphertext cards decode to the exact expected position codes. These are random controlled symbols, not claimed natural-language text.

Twenty further seeds 8303200..8303219 test distinct shuffled keys and codebooks. Every control identifies all 83 entries using the first eight streams and decodes the ninth exactly. All identified entries are checked against the true key, and independent relative and absolute simulations roundtrip the full nine streams. This is supervised unknown-key recovery; the known numeric p values are substantially stronger information than knowing only that some windows have equal plaintext.

## Absolute-coordinate formulation and gauge

Let Y[c] be card c's current absolute slot, Z[s] the card at absolute slot s, and T the origin slot. At an emission c:

```
r = Y[c]
p = (r-T) mod83
s = (r+1) mod83
n = Z[s]
Y[c] = s; Y[n] = r
Z[r] = n; Z[s] = c
T = r
```

There are two stores into each inverse array per event, four total. The slot labels and card positions remain inverse bijections. The origin remains the pre-swap selected slot, so the emitted card is now one step past the origin. This detail is essential to the update convention.

A global rotation of absolute slots changes both Y and T by the same amount and leaves every decoded p invariant. Fixing the initial coordinate of card label 0 to zero is a valid gauge; also fixing T to zero would force that card to be initially on top and is invalid. The baseline control has `Y0[0]=0` and initial pointer 4. All 83 rotations of its absolute coordinate frame are explicitly replayed and give the same withheld plaintext positions.

## Exact array SMT and calibration

The optional hidden-position model uses QF_AUFBV with 7-bit card and slot values. Initial Y values for all 83 cards are bounded below 83, distinct, and satisfy `Y0[0]=0`; T0 is separately bounded and free. The inverse Z array is constrained by `Z0[Y0[c]]=c` for every card. Bounded distinct Y entries exhaust the 83 valid slots, so those inverse equations cover every valid Z slot. Unused array indices 83..127 are never accessed. Shared initial arrays and T reset every message.

Each body event selects r and its neighbor, computes p, forbids p=1, and updates the two arrays as above. Redundant bounds on selected slots and neighbor cards preserve the valid-domain invariant. To avoid subtraction wrapping modulo 128, the position calculation widens to 8 bits before computing `(r+83-T) mod83`; its unreduced value lies between 1 and 165. The final remainder is at most 82 and safely narrows to 7 bits. Successor wrap is handled explicitly at slot 82.

When requested, a Boolean rank-membership array supplies a common codebook, with at most 27 true entries among the 82 admissible positions. Every computed p must belong to that array. The 14 window pairs impose direct equalities on computed p values. No true order, true codebook, true position values, or fitted neighbor table enters hidden-position runs.

Known numeric position supervision enables the exact initial-index elimination before SMT. If its first eight streams determine the entire order, the subsequent array formula uses that logically deduced order as constants. This is a consequence of supplied position codes, not an oracle key. The optional output distinguishes a supplied fixed order from a recovered order and records the supervised message names.

| Calibration | Initial order supplied | Known numeric positions | Code bound | Budget | Result |
| --- | --- | --- | ---: | ---: | --- |
| Matched plant, fixed-order diagnostic | yes | none | 27 | 10 seconds | SAT, all 1,027 events replay |
| Matched plant, supervised order elimination | no | first eight streams | 27 | 10 seconds | SAT, all 83 order entries recovered; all nine streams replay |
| Matched plant, hidden positions and order | no | none | 27 | 30 seconds | unknown: timeout |
| Matched plant, equality-only hidden positions and order | no | none | none | 30 seconds | unknown: timeout |

These runs used the existing isolated Z3 5.1.0 package. Formula construction adds roughly a second outside the 30-second check budget. Fixed-order SAT validates encoding and replay. Known-position recovery validates the genuine key-recovery method. Neither establishes generic simultaneous hidden-order/hidden-position recovery. The matched hidden-position positive has not been recovered, so no Eye solver run is used to infer rejection.

Reproduction commands:

```
python scripts/adjacent_rotation_search.py --solver-case plant --fixed-planted-order --max-symbols 27 --timeout-ms 10000
python scripts/adjacent_rotation_search.py --solver-case plant --known-planted-positions --max-symbols 27 --timeout-ms 10000
python scripts/adjacent_rotation_search.py --solver-case plant --max-symbols 27 --timeout-ms 30000
python scripts/adjacent_rotation_search.py --solver-case plant --timeout-ms 30000
```

Optional SAT outputs include the candidate initial order and decoded numeric positions. Those outputs are independently checked by literal deck decoding, absolute-coordinate decoding, re-encoding, registered equalities, and the requested support bound. Even a future Eye SAT fit would remain a mechanism-capacity result until an independently justified language codebook and successful decoding of all nine messages are obtained. Timeouts supply no negative evidence.
