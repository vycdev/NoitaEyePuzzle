# Wholeword common-difference test

The first-eight test returned **UNKNOWN_LIMIT**. It recovered no codebook or
plaintext and established no model exclusion. An independent checker accepted
the saved result's input, configuration and UNKNOWN shape. All nine Eye
Messages remain unsolved.

The fixed hypothesis is

    c_i = f(q_i - q_(i-1) mod83), q_i in Q={0,33,...,58}.

One function f is shared by all eight bodies. Each body has a separate,
unrestricted preceding-memory seed for its first event. The textual marker is
omitted from the body. There is no assumed first rank, shared seed, coordinate
gauge, plaintext template or language score.

The 906 interior outputs contain all 83 labels. This freshly checked premise
forces f to be bijective. The solver therefore uses 83 shared inverse variables
D_c=f^-1(c), 914 rank variables and 906 equations q_i-q_(i-1)=D_(c_i). Repeated
cipher labels share their inverse value everywhere. All ranks remain in Q;
rank values may repeat. No equation crosses a body reset.

This is stronger than the separate successor/predecessor graph screens in
[the earlier note](PLAINTEXT_DIFFERENCE_UNION.md): a graph witness does not
supply one inverse table and complete consistent rankwords. The wholeword
stage freshly projects the input and imports no previous graph witness or
numerical result as a constraint.

## Calibration and actual outcome

Five fixed small controls passed independent checks. Two planted cases have
complete model witnesses, two cases have complete contradiction proofs, and
the one-node positive control correctly returns UNKNOWN. Four literal tiny
oracles enumerate 1920 inverse/first-rank possibilities in total; the capped
case reuses the known positive truth. These controls establish the declared
implementation's small-case correctness, not an Eye decoding.

The actual solver applies snapshot ternary support propagation, singleton
AllDifferent rules and deterministic inverse-variable branching. Its immutable
limits are 50000 entered nodes, 1000000 propagation tasks, 20000000 ternary row
checks, 5000000 AllDifferent domain inspections, 250000 strict domain updates
and 8MiB of retained proof/result bytes. Both drivers additionally limit
complete records to 8MiB and traced Python allocation to 512MiB; this is not RSS.

The producer reports 427 entered nodes and 56524 proof events before reaching
the retained-proof byte ceiling. Those are captured telemetry, not an
independently replayed execution trace. The incomplete proof prefix is omitted
and the saved record has neither a witness nor an exclusion proof. The search
did not exhaust its tree or establish that the model is impossible.

The independent post reads the first eight bodies afresh and validates the
saved record with its separate verifier. It executes neither the producer
core nor its search. For UNKNOWN it checks status and resource shape only;
there is no mathematical exclusion to replay. ROOT independently checks
receipt provenance and scope after its own inspection marker.

Only header plus eight physical CSV rows are numerically decoded. The whole
3714-byte input hash includes the ninth suffix opaquely. This stage neither
decodes nor models the ninth message.

## Preserved evidence

The public certificate is
[plaintext_difference_wholeword_actual_certificate.json](../results/plaintext_difference_wholeword_actual_certificate.json),
SHA256 `064e7c1932bf2794e96eb2f886993a3a66eb7f3b5a843efd2b0307f2bcf88553`,
9939 bytes. It preserves the full core record, independent audit, selected
input receipt and source/authority links. Its accepted ROOT terminal is
SHA256 `3ae229f9b8ac3f21b6c7b58b025e4840f3afef04fa9a1a60eaa05dc3f399856a`,
6000 bytes.

The combined checkpoint archive preserves 48 files: 13 scientific sources,
two outside source reviews, eight ROOT helpers, 24 authority/result records
and the public certificate. Five numerical bodies remain opaque in the
portable default check:

```text
python scripts/plaintext_difference_wholeword_checkpoint_archive.py
```

That command checks complete bytes, UTF8, 17 Python ASTs and authority links.
It does not execute archived science, reproduce proof arithmetic, rerun a
search or open the raw CSV. The archive contains no private fixture or ninth
payload. Byte integrity and captured process claims are distinct from
independent mathematical verification performed during the original stages.

## Further constraints

A separate [source-only mathematical note](PLAINTEXT_DIFFERENCE_CAPACITIES.md)
derives exact inverse-difference degree capacities and coupled restrictions
for fourteen transitions involving rank0. These constraints were not in the
consumed solver. A future test must define and independently check their new
implementation before interpreting another actual-input result. Merely
increasing this attempt's cap would not add constraint information.

Any future complete contradiction would exclude only this fixed-Q,
common-function, separate-first-seed model. A compatible table/rankword would
still require mechanism selection, meaningful content and independent
all-nine verification. Neither is established here.
