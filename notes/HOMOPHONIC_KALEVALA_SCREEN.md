# Exact Kalevala source-window screen

**Result: zero complete-message matches. No plaintext or key recovered.**

On 2026-10-04 the screen tested the first eight Eye bodies against fixed
Finnish and English Kalevala snapshots. It considered every eligible
contiguous passage under four normalization policies and both ciphertext
directions. Each body could use its own stationary symbol-to-character map;
several symbols could mean the same character.

| Corpus | Cases | Window comparisons | Full matches |
| --- | ---: | ---: | ---: |
| Finnish Kalevala, Gutenberg 7000 | 64 | 31,146,000 | 0 |
| Crawford's English Kalevala, Gutenberg 5186 | 64 | 45,549,872 | 0 |
| Total | 128 | 76,695,872 | 0 |

A window passes exactly when every repeated ciphertext symbol corresponds to
the same normalized character. This does not require different symbols to
have different meanings. Unlike earlier tests, it assumes neither common
reset states nor identical plaintext in selected nonidentical Eye passages.

These counts are repeated comparisons across bodies, directions and policies,
not independent observations or distinct source passages. No p-value is
claimed. With zero full matches, there is no candidate to promote through
language scoring, a shared-key test or the withheld ninth message.

## What is excluded

Each named corpus/policy/direction/body combination has no complete contiguous
window compatible with stationary decoding of one cipher symbol into one
normalized character. Consequently the common-map subcase also has no such
window. The result does not exclude either language, other editions,
noncontiguous quotations, added framing, different normalization, stateful
ciphers, compression, or syllabic/word-level encodings.

The fixed choices and motivation appear in the
[scientific direction note](SCIENTIFIC_RESEARCH_DIRECTION.md). The
[source manifest](../data/reference_texts/kalevala_manifest.json) records the
download URLs, retrieval times and byte hashes. These current electronic
editions are not claimed to be the author's source files.

## Checks and evidence

The optimized equality-pair predicate passed 33 synthetic checks, including
comparison with a direct mapping oracle, a many-to-one mapping, conflicting
repetitions, reversal, accent normalization and a planted 119-character passage
at the final possible offset. A separate reviewer checked the source and
first-eight reader. ROOT checked the completed result's 128 distinct cases,
per-case offset counts and aggregate totals. No independent full-corpus rerun
is claimed.

The [result](../results/homophonic_kalevala_source_screen.json) is 50,719 bytes,
SHA-256 `d6ebdd63aaa418237cbe95c958739b1c623c6d12a872f332c66df21ac4d44f76`.
The run used screen source SHA-256
`741d8fd10ddacc81ae6f2608509ceabafc81b8d7fc54c6c45adf1ae63aa55b74`
and the unchanged first-eight reader
`26e2fa0604f3888344a88c4b2fe9088459559e9fed321a94efcf927dcd0cc3f6`.
An exclusive start record preceded RAW access. The ninth remained numerically
undecoded; whole-envelope hashing included its opaque bytes.

Reproduction uses only the Python standard library and preserved reference
texts. Give a fresh marker/output pair to avoid overwriting evidence:

```text
python scripts/homophonic_source_screen.py --self-test
python scripts/homophonic_source_screen.py --started scratch/reproduce_kalevala_started.json --output scratch/reproduce_kalevala_result.json
```

Output records include local paths, so cross-machine reproduction should
compare the scientific cases and pinned inputs rather than expect an identical
whole-result hash. This optional study is separate from the older default
`run_all.py` artifact manifest.
