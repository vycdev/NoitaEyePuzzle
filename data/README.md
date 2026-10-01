# Data provenance and conventions

`raw/` contains unchanged public-source bytes. `raw/manifest.json` is the
source inventory and hash record. Third-party material retains its source
terms and attribution; it is evidence, not original code from this project.
The wiki snapshot identifies revision **84130** and CC BY-NC-SA 3.0.
The exported documents are dated snapshots, not immutable published versions.
Do not execute downloaded PHP, Lua, or Python files.

Primary evidence available here means a researcher's original observations
or extraction. We do **not** have cryptographically authenticated stock
Noita executable bytes.
Continued research now includes a fresh static audit and isolated CPU
emulation of the user's installed executable. Its file hash, version metadata,
disassembly and scope are recorded in `results/game_assets.json` and
`results/native_initializer_emulation.json`. A later read-only audit in
`results/mechanism_probe.json` matches the full size/SHA1 and every chunk
of the installed executable, developer executable and WAK to the named
cached Steam depot manifest. Its signature section is empty, so this is
cached-record consistency rather than verified Valve-signed provenance.
The `.detour` sections coexist with that complete record match; their
presence alone does not establish a local patch. Xkeeper's original
constants remain reported game data.
Agreement with ngraham's transcription verifies consistency, not independent
provenance: both may descend from the same reverse-engineering work.
The local initializer independently constructs all150 of these words, across
nine branches and three coordinate inputs. This strengthens the corpus check
without authenticating every game version or finding a body decoder.

`python scripts/corpus.py` validates every archived file's hash and derives:

- `derived/messages.json`: lossless rows, relative eye coordinates, orientation
  values, triangle membership, and numeric trigram sequences.
- `derived/trigrams.csv`: one trigram per row, zero-based indices.
- `derived/source_audit.json`: exact cross-checks and dimensions.

Integer decoding: combine `[lo, hi]` as `lo + 2**32 * hi`; discard the low
base-7 zero digit; extract remaining base-7 digits minus one; follow the
source's chunk and character reversals. Here symbols 0..4 are rendered eyes
and 5 is a newline. This **storage encoding** is distinct from the
**hypothesized cipher alphabet** obtained using triangular base-5 values.

For an upper/lower row pair, at columns `3k..3k+2`, the orthodox digits are
upward `(upper[3k], upper[3k+1], lower[3k])`, downward
`(lower[3k+2], lower[3k+1], upper[3k+2])`. Interpret `(a,b,c)` as
`25*a + 5*b + c`. Every physical eye belongs to exactly one triangle.
Partial final pairs are validated rather than padded.

`x2 = 2*column + row%2` gives half-spacing relative coordinates; no actual
world pixel scale or seed coordinates are inferred from this convention.
Natural ordering follows the constant groups: E1,W1,E2,W2,E3,W3,E4,W4,E5.
Statistics never treat a boundary between messages as a successor transition.
