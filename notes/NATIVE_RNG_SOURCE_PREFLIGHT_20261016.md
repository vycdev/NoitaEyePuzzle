#92 position-seeded Noita RNG: source and port preflight

Status: completed Tier1 source/capability check October16,2026; no Eye input or SIGNAL.

Previous70/73/74 constructions used explicit CRC folding into Park--Miller,
not a reproduced coordinate/world-seed initializer. That fact is already
recorded and their completed verdicts stay unchanged. The missing operation
is now located in a community reverse-engineering implementation:
[vitaminmoo/noita-tools](https://github.com/vitaminmoo/noita-tools), pinned
revision `5fc3513393dea45efabf33e57b1a61d03e6a02b8` (September5,2026).
Do not call it authored Noita source or evidence of an Eye seed/key mapping.

Root alone owns this note, a possible small source-derived Python port under
scripts/, and `results/native_rng_source_20261016/`. Read-only helper owns NONE.
Local cap about1h; stop16:50UTC. Hard window October17 05:46:59UTC unchanged.
No actual-input cipher experiment or native binary/game execution in92.
Any later cipher proposal requires its own exact model, crib/controls and
input release; this preflight does not reopen stopped seed/solver campaigns.

Exact read allowlist: instructions/IDEAS/map, notes/{GAME_MECHANISMS_LOCAL,
MECHANISM_SOURCES,AUTHOR_OPERATION_LEADS,CONTINUOUS_SEED_GAK_PREFLIGHT_20261016,
ARBITRARY_LETTER_BANK_PREFLIGHT_20261016,CLOCK_SHUFFLE_GAK_PREFLIGHT_20261016}.md;
the public repository README and crate listing; only these pinned files:

- crates/noita-rng/README.md;
- crates/noita-rng/LICENSE;
- crates/noita-rng/src/rng.rs;
- crates/noita-rng/src/batch.rs (explicit seed-map dependency of rng.rs);
- crates/noita-rng/tests/game_accuracy.rs.

Retrieve source text through the read-only GitHub connector, preserve exact
UTF8 bytes under ignored generated/ and check Git blob SHA1 against the API.
Read seeding/integer-draw code and relevant published vectors before any port.
Do not run the downloaded Rust crate, install dependencies or its build scripts.
If practical, independently port only integer-coordinate initialization and
inclusive integer draws, and check the applicable published state/draw vectors.
Keep out-of-scope floats/distributions/coordinates explicitly unsupported.
No Eye/crib/private fixture, broad raw/results/scratch/truth scan or run_all.

The project's claim of live-game agreement is source testimony. Agreement of
a local port with its published vectors is NOT an independent live-engine or
October2020 verification. Record exactly which operation/inputs are tested.
The keyword-to-world-seed/position relation remains an invented hypothesis
until separately selected; no literal key/action bank follows from source access.

No statistical structure sweep, p-value, blind-key gate credit, Tier2 review,
research-map entry, external posting, Steam login or additional game download.
Commit compact implementation/receipts and regeneration commands only; larger
source/vector copies stay ignored with SHA/size pins and MIT attribution.

## Outcome, October16 at16:05UTC

The limited Python port passes27 published vector groups:49 integer draws,
8 distinct seed states and6 raw-state steps. Another420 serial/fused-tail
algebra checks, singleton-range step consumption and4 unsupported-input
rejections pass. All5 source files match their API Git blob SHA1s exactly.
These checks reproduce provider vectors, not a live or October2020 engine.
The port accepts integer coordinates within +/-1000000 and ordinary inclusive
integer ranges within +/-100000 only. No fractional/distribution APIs or
exhaustive2^32 map comparison was attempted. [Receipts/scope](../results/native_rng_source_20261016/INTERPRETATION.md).

Initial local validation raised IndexError atg=0xffffffff because the port
omitted the upstream threshold table's trailing zero entries. Restoring the
32-entry table fixes it; the failed source is reconstructed from that sole
line change and retained separately. No Eye data or answers entered this fix.

A read-only selector rejects native-RNG replacements of70/73/74 as unchanged
action mechanisms with a new seed expansion. No keyword/coordinate relation
was found. Do not launch that replacement menu or count capability as Eye SIGNAL.
