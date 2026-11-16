# Reproduction and limits

Use the existing Python 3.12 environment with `z3-solver`. No additional package is required. From the repository root:

```sh
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python scripts/oc1342_reproduce.py
```

This creates a fresh directory below ignored `generated/oc1342/`, copies or rebuilds the public source inputs, and verifies the exact 248-character control-fragment hashes. It does **not** launch a solver. This preparation command was checked during the task without a network request or an extra solver worker.

```sh
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python scripts/oc1342_reproduce.py --run
```

This creates another fresh directory, then runs the tiny correctness cases, the 30-second single/pair pilot, and the separately frozen 25-second actual-geometry companion. It assigns a new clock budget and never overwrites original results. It is a reproduction, not fresh recovery-gate evidence or a regrading of historical caps. Machine load can change capped outcomes. No Eye input loader is present.

`protocol.json` freezes the experiment before plants. `prepilot_correction.json` fixes only a pre-plant result-printer API error. `control_correction.json` preserves the original driver and the capped known-key/latent-prefix diagnostic; subsequent separate witness checks supply the complete text and key. The unknown-key model bytes, unknown-input packets, budgets and outputs remain unchanged. Resumption checks exact input JSON equality before reusing any result.

The initial 136/117 pair has Eye-sized messages and a shared opening but is not one of the published pair geometries. It remains a synthetic sensitivity check. Before generating any companion input, `actual_pair_protocol.json` freezes fresh keys for the published 136/123 lengths/opening5. Its 248 source characters give253 known observations, with6 unknown trailing letters. No cipher symbols are accessed to obtain this already-public shape. The companion's25-second budget fits the original Stage2 deadline and is not an extension of any capped call.

`control_source_pins.json` pins the eight public source bodies, Wikisource revisions where supplied, and both actual normalised control fragments. If a public page or template no longer reproduces a pinned fragment, reproduction stops rather than silently substituting prose. Two controls are tales from different Henry James collections; the other six are longer works. Whole-title lookup found no earlier use in the allowed notes/scripts; corpus-wide alias disjointness was not established. HTML tag removal can separate initial drop-cap letters in the space-preserving controls; the actual fragments are pinned.

`sources.json` describes source coverage precisely. The exact long museum interview is found, but only its archived partial English translation was read. The full Eye Q&A is not verified within the located raw-event parent. The dated promotional candidate has a matching rune poster, but its animation failed native decoding and the alleged giveaway identity remains unverified. Current YouTube timed-text responses were empty; the archived official-talk English VTT was retrieved. Historical C32 speech quotes are not newly audio-verified statements.

`network_manifest.json` and `bulk_manifest.json` record sizes and SHA-256 values. Direct public GETs use a persistent 2.1-second spacing guard and cached responses; search-tool backend timing was unavailable, including batched queries. Large raw-event media was not downloaded. There was no login, contact, form submission, installation, game access, system/power change or research post.

The task also records its narrow deviations: early results filename enumeration exceeded exact-path discovery scope; one own Python cache file was removed from `scripts/__pycache__`; a Swift build and a serial locator task briefly overlapped. No unrelated result contents, forbidden fixture, historical answer or named running-job data were opened or hashed. Shared ledgers, maps, README and AGENTS were not edited.
