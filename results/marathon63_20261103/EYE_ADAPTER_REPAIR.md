# Marathon63 adapter serialization correction

The original pushed release was976880df. Its Stage5 adapter read the raw input
once, authenticated its exact source SHA, and passed the nine length, range,
no-double and opening checks. It then stopped before any null construction or
Eye search: the expected92163ee3… value authenticates933's10277-byte serialized
`{"ciphertext": ...}` packet, not the canonical digest of the inner array. The
published933 INPUT_RECEIPT.json explicitly identifies this as `packet_sha256`.

Preserve the original intent and freeze unchanged. Do not read the raw source
again. A new owned continuation reads only the existing local
results/c1k1_eye_run_20261102/generated/EYE_INPUT.json, verifies its bytes against
the exact original933 packet SHA, copies it into this task's generated input,
and independently checks the same framing. It records the canonical array
digest separately. There is one consumed raw read plus one authenticated cached
packet read; no second raw read, other-clone read or historical-answer read.

This correction and its continuation are committed and pushed before that cached
packet is read. Models, domains, source interpretation, budgets, selection,
null seeds and solver files stay exactly as the owner gates. No search preceded
the correction; each of the five original passing machines still has precisely
four null calls followed by at most one Eye call. The original per-model intent
guards remain authoritative. A readable admitted Eye output stops further work.
