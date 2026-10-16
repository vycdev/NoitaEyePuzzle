#80 completed: eight fixed keyed wheels fail any shared clock key

Status: completed Tier1 negative, October16,2026; no SIGNAL or recovered text.
This is a necessary-condition test of the exact eight lore output orders below,
not an exclusion of arbitrary deck/GAK ciphers or unknown output permutations.

For output order B and inverse R, the relaxed proposal is
`R(c_m,t)-R(c_m,t-1)=p_m,t+K_t (mod83)` for each message m. Each plaintext
value lies in the same fixed cyclic interval of N consecutive values, N<=34.
K_t is ANY shared additive schedule, without a period restriction; independent
initial message coordinates are permitted. Therefore each aligned column's
nine differences must fit in an N-consecutive cyclic interval. Neither letter
ordering, the key, the initial coordinate nor a crib changes that necessity.

Only c17..c98 are used:82 columns present in allnine, both endpoints after
the15-position header. Allnine are historically exposed; no holdout claim.
The smallest containing interval has size `84-max(circular_gaps)`. A separate
enumeration over all83 possible interval starts checks that formula and every
actual result. No significance test or plaintext-equality assumption is needed.

| Literal output-order word | Maximum required size | First maximizing column |
| --- | ---: | ---: |
| LUMIKKI |71|c95|
| KOLMISILMÄ |72|c95|
| NOITA |69|c95|
| SAMPO |70|c95|
| KALEVALA |69|c69|
| VÄINÄMÖINEN |69|c35|
| ILMARINEN |69|c69|
| LOUHI |71|c95|

B is exactly stable-unique `ord(ch)%83` of each NFC-uppercase word, followed
by unused labels0..82 ascending. There is no output rotation, hash, prekey or
coordinate search. All eight fail every shared additive schedule under this
framing and dense palette. Their original repeated FI29 word masks are a
subset and need no individual trials. Literal-mask records, primers, crib
checks, reading arrays, plaintext re-encryptions and fitted solver runs are0.
Compatibility itself would not have been SIGNAL; here there is none.

The original proposal uses EN27/FI30/EN31/FI34 in their recorded canonical
orders, c0metadata/c1text/header15carry, common clock phase and unknown common
initial coordinate. The gate relaxes both the mask and initial coordinates.
It does NOT cover unknown B, sparse/nonconsecutive letter codes, distinct
per-message schedules/phases, other updates or other framing. Old raw-label
affine results are not transferred to these nonlinear coordinate books.

Four public seeds80300..80303 pass numeric versus physical-circle roundtrips
(4108 events),328 synthetic columns,3486 singleton/pair subsets,3 boundary/full
sets and36 independently offset streams. This earns0 blind/full fitted-key
recovery credit. Controls finished14:03:40UTC; the one actual14:06:21UTC took
0.016s. ROOT_CHECK verifies656 independently minimized columns/5904 differences
and eight all-clock-key certificates. INTERVALS retains all tested columns,
not just the worst witnesses. Executed source/receipts remain unchanged.

## Reproduction

Python3.12 standard library. Pinned inputs, source, receipts and ignored bulk
are in MANIFEST.json. Original commands, each executed once:

```
python scripts/tier1_small_keyed_wheel.py controls
python scripts/tier1_small_keyed_wheel.py actual
python scripts/tier1_small_keyed_wheel.py check
```

For a later fresh reproduction, copy the script to a new named path, change
only OUT to a new empty directory and its operational DEADLINE to a future
authorized time. Record those two edits as a reproduction source; preserve
the original script/snapshot/receipts. Use the same two pinned inputs and
seeds. Run actual only after controls PASS. No dictionary or source pack is
required; the pinned78 source supplies only its pure word/order definitions.

Root owns all implementation; the read-only overlap helper owns no paths.
No private fixture, scratch/truth scan, run_all, download, login, external
posting, research-map entry or Tier2 promotion. Stop this literal output-order
route; no additional words, masks, phases or primers follow from the result.
