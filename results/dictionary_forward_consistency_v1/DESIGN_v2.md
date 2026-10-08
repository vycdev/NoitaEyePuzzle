# Greedy LZW fixed-label mapping consistency: design

## Scope
Investigate whether one shared injective observed-label to integer-code mapping yields exact LZW phrase constraints beyond repeated adjacent pairs for a finite reset model. This phase uses no archived message data, scratch data, raw/private inputs, or ninth-body data. Only locally generated controls are in scope.

## Inputs reviewed
- `data/research-map.json` (decision map)
- `results/lzw_clear_root_v1/test.py`, `STARTED.json`, `RESULT.json`
- `results/lzw_clear_peer_v1/RESULT_v2.json`
- `results/dictionary_extensions_checkpoint_v1/RESULT.json`
- bounded search of `results` for LZW/dictionary design notes and scripts.

Known prior results: fixed single CLEAR under greedy always-growing LZW is excluded by seven repeated-pair windows with minimum four empty-intersection certificate; the reset-free variant has pair-only lower bound five resets; frozen inventory needs at least 43 initial entries forward at capacity >=83. Do not duplicate these results.

## Candidate consequence
For each reset segment and proposed injective map `f: observed_label -> integer`, run the exact decoder. Let `D_t` be its dictionary before code `c_t`, with next index `n_t`. A code is legal only if `f(c_t) < n_t`, or `f(c_t)=n_t` and the LZW KwKwK condition applies. If `p` is the preceding decoded phrase, the latter requires the current phrase to equal `p + first(p)`. Each ordinary transition then imposes the exact equation `D[n_t] = p + first(current_phrase)`; phrase equality is literal over the unknown seed alphabet. The same `f` must satisfy every body and every reset segment. Thus a candidate map creates equations and disequalities between phrase expansions, not merely index-availability inequalities.

A finite complete consistency search is: enumerate injections from observed labels into a declared finite code-index domain; for each, reset the dictionary to the declared seed phrases at each boundary, decode all segments in order, reject unavailable indices or failed KwKwK, and verify every extension equation. Return all surviving injections and phrase systems, not just the first. This is code-independent only after the code-index domain, seed dictionary, and reset schedule are finite and stated. Without bounds, arbitrarily large initial dictionaries can make observed labels seed entries, so the archived observations alone do not imply a useful finite search.

## Frozen finite menu for generated controls
- Seed dictionary sizes: 2 and 3 single-symbol entries.
- One reset at each generated segment boundary, same seed dictionary across segments.
- Greedy append-only LZW, no freeze/eviction/other opcodes; known generated plaintext is used only by the control oracle.
- Domain for a control with `N` distinct emitted labels and seed size `m`: integer indices `0..m+L-1`, where `L` is emitted-label count; enumerate injective maps only.
- Include known encoder plants with a secret shuffled label map, and generated arbitrary label streams expected to be rejected. Tiny complete enumeration only; no heuristic pruning.
- Record phrase expansion equations, injection counts, accepted maps, oracle match, and limits. No actual corpus run is authorized in this design.

## Decision
Proceed to generated controls only if the exact decoder can be exhaustively enumerated on tiny instances and positive controls preserve at least one mapping. This finite method is a calibration, not an Eye result. The next phase pins execution separately before any controls are generated.


## Design finding before execution
For a single segment with free injective mapping and arbitrary seed phrases, the only immediate invalidity is an out-of-range/unavailable integer code. Every available sequence is decoded by construction; KwKwK handles exactly the next index, and each extension defines a phrase rather than testing a plaintext property. Thus phrase equations alone cannot reject ciphertext without independent restrictions on seed phrases, alphabet, or decoded text. Shared resets can add cross-segment availability constraints, but the first-emission/first-occurrence argument reduces these to index timing and must not be presented as a new Eye exclusion.
