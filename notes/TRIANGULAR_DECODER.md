# Repeat-free 83-symbol channel and radix82 bytes

No Eye plaintext was recovered in this bounded decoder test. All 672 frozen
order/traversal/seed/byte-framing settings fail to produce a complete printable
UTF-8 payload, directly or after validated compression, across all nine
messages. Four full byte-message recovery controls pass, including a wholly
withheld ninth message and reencryption.

## Concrete mechanism

The orthodox triangular reading provides ordered numeric symbols 0..82, and
the messages contain no immediate repeated symbol. A simple representation
layer can produce both facts without a letter substitution or a changing
deck: delete the previous symbol from the ordered alphabet and use the rank
of the next symbol in the remaining 82-symbol list as a radix82 digit.

For previous symbol `s` and digit `d in 0..81`, the encoding is

`c = d + [d>=s]`.

Its exact inverse is

`d = c - [c>s]`, provided `c!=s`.

For example, after symbol 10 the digit 10 emits symbol 11. Symbol 10 cannot be
emitted immediately again. The state is only the previous visible symbol;
after one output it is fully observed. This is an enumerative rank-deletion
transducer, followed by ordinary byte packing, rather than a fitted feedback
table or a free cipher alphabet. The byte hypothesis permits all 82 digit
values, so it does not assume a small consecutive letter-code alphabet.

The glyph values are taken directly from `data/derived/messages.json`, whose
SHA-256 is frozen in the artifact. Numeric values uniquely determine the
three base5 orientation digits, so numeric reencryption preserves each
triangle. The test uses no motif/equal-plaintext assumptions or source-table
fitting.

## Frozen decoder family

There are two fixed alphabet orders: the numeric order and its complement
`82-c`. The latter also follows from complementing the eye directions and
renormalizing the resulting 42..124 interval. Arbitrary shuffled orders are
outside this experiment.

Each order is tested in forward and reverse traversal. Four explicit framing
policies distinguish the initial marker and the channel seed:

1. The first value of the entire traversed array is the seed.
2. The marker is separate, and the first traversed body value is the seed.
3. The marker is separate and supplies the channel's external seed.
4. The marker is separate and an external seed is unknown.

In the fourth policy, every unknown seed is covered by at most two first-digit
possibilities. For first output `c`, the first digit is either `c` or `c-1`,
depending on which side of `c` the seed lies. All later state is observed
ciphertext. This covers the unknown seed without fitting subsequent digits.

Each normalized digit stream is tested under 42 byte packings:

- Whole-stream radix82 integer, using big- or little-endian byte order.
- Fixed groups of 2,3,4,6 radix digits for 1,2,3,4 bytes respectively, with
  each possible block phase and either byte order.
- A four-byte/five-digit analogue, restricted to byte blocks representable
  below `82^5`, with all five phases and both byte orders.

For nonzero phases the leading partial group is represented explicitly;
any trailing partial group is also represented. Their byte width is the
minimum capacity needed for that number of radix digits. Every input digit
is used. These prefix/tail choices are declared framing conventions, not
established developer choices or padding deductions. The whole-integer form
uses the minimum nonempty byte length; byte leading-zero conventions remain
ambiguous outside that rule.

Every successful byte packing is inverted to the original radix digits and
the entire original numeric message, including seed and marker bookkeeping.
Packing overflows eliminate a setting only for that stated byte width.

Raw payloads are checked for printable UTF-8, with tab/newline/carriage-return
allowed and a minimum 20-byte length. Gzip, zlib, bzip2, and xz headers trigger
bounded decompression. A compression result is accepted only if the stream
reaches its end, has no unused trailing data, stays below a 1 MiB output cap,
and produces complete printable UTF-8. Other binary formats, raw headerless
compression, additional encryption, character encodings, block widths and
padding conventions are not tested.

## Eye outcome

The finite family contains `2*2*4*42=672` settings. The test examines 2760
per-message seed paths; 600 encounter packing overflow. A setting may stop
after a message has no valid packing under any seed class, because it cannot
then decode all nine messages with those common parameters.

There are zero complete nine-message printable-text candidates. The highest
mean ASCII-printable byte proportion is approximately 0.436, after selecting
the better permitted seed class per message. This score is only a diagnostic;
no probability or language claim is attached to it. One West3 path has a
zlib-looking header, but decompression does not validate it.

The result does not exclude rank deletion as a representation layer by itself:
every repeat-free walk can be ranked this way. Likewise, arbitrary bytes
obtained by radix conversion are a capacity realization, not recovered
content. What fails here is the specified combination with the fixed orders,
framing choices and directly readable or validated compressed text. No full
Eye key, marker meaning or plaintext has been identified.

## Actual plaintext recovery controls

Nine explicit ASCII messages calibrate four concrete constructions:

| Construction | Reencrypted symbols across nine streams |
|---|---:|
| Forward rank deletion, whole big-endian byte integer | 874 |
| Forward rank deletion, 3-byte/4-digit blocks | 933 |
| Complemented reverse-body rank deletion, whole little-endian bytes | 881 |
| Forward rank deletion, whole big-endian stored-gzip carrier | 1133 |

Each control searches the frozen decoder family using only the first eight
complete training plaintexts to select matching parameters. It then decodes
the entire ninth message with those same parameters, checks every expected
byte, and reencrypts the full numeric streams. These are supervised finite
parameter recovery controls; they do not claim blind recovery of an arbitrary
alphabet key. They establish actual full-byte recovery for the proposed
mechanism, rather than merely accepting a small-support fit.

The gzip control uses a fully specified stored-deflate member with fixed
header, block and footer bytes, so its construction does not depend on
compressor-version heuristics. It checks compressed-text detection with a
real positive. Separately, all `83*82=6806` one-step seed/digit cases are
checked against an explicitly materialized alphabet with the seed removed.

## Reproduction

```text
python scripts/triangular_decoder_probe.py
```

The deterministic stdlib run takes about one second and writes
`results/triangular_decoder_probe.json` with explicit UTF-8/LF bytes. The
artifact contains the four recovered control parameter sets and full control
texts, all Eye candidate counts, header checks and leading diagnostic scores.
No game execution, GUI, Git mutation, source refresh, account-file access,
shared test-runner edit, or external posting is used.
