# Frozen framing menu — step950

Base framing is excluded. Rank and truncation are frozen before builds or timing. Each active variant is checked on all six rules. Offsets are pure rotations with zero naming history, not unknown plaintext.

|Rank|Variant|Meaning / physical reason|Key growth|
|---|---|---|---|
|1|K0|The original first face may be ciphertext rather than metadata.|0 bits|
|2|PR|Each east/west pair may share one state and restart at the next pair.|0 bits|
|3|CP|A single continuous sender state may span pair-interleaved bodies.|0 bits|
|4|CE|A continuous sender may write all east bodies before all west bodies.|0 bits|
|5|O1|The shared initial state may be advanced by one unseen rotation (0 or 1).|1 bits|
|6|O9|Each body may start after 0 or 1 unseen pure rotations independently.|9 bits|
|7|EW|Reordering independent reset bodies only permutes a conjunction and its output coordinates.|0 bits|
|8|NR|Removing a leading-82 assertion changes no engine constraint: the 946 engine never asserts a ciphertext value of 82.|0 bits|

EW and NR are MECH_SAME_AS_BASE by the proofs in FRAMING_SPEC.md and are skipped. K0,PR,CP,CE,O1,O9 are distinct framing domains. PR grouping: E1/W1,E2/W2,E3/W3,E4/W4,E5. CP order: E1/W1/E2/W2/E3/W3/E4/W4/E5. CE order: E1/E2/E3/E4/E5/W1/W2/W3/W4. O1 has a common binary initial advance; O9 has nine independent binary advances, including the 0 choices.

Priority is variant rank, then T1,H2,H3,B3,L1,B2. Pilots use one supplied symbol and a30-second stopwatch per search; forecast >900s is TOO_BIG. Truncation and owner-gate selection are exactly MENU_FREEZE.json. All new seeds remain in950000000..950999999.
