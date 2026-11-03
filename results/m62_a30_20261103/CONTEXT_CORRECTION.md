# Historical A27 key counts, read-only clarification

The supplied context's “1–2 legal keys per plant” does not describe the four
K/R gates in `results/marathon62_20261102/GATE_RESULTS.json`:

|Machine|A27 legal keys in four gate plants|A27 admitted keys|
|---|---|---|
|K1|81, 27, 27, 27|54, 27, 27, 27|
|K2|27, 27, 27, 27|27, 27, 27, 27|
|R1|27, 27, 27, 27|27, 27, 27, 27|
|R2|27, 27, 27, 27|27, 27, 27, 27|

This step does not regrade those historical owner gates. They used their frozen
selection and 98%-plus-equivalence rule. The new A30 pilot explicitly requires
at most four legal keys and one plaintext, so its thirty-key/thirty-text results
stop these four machines before any A30 gate or Eye run.
