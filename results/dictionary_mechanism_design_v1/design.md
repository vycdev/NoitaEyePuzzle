# Dynamic dictionary prefix-capacity design

## Frozen candidate model

Use a standard LZW-style decoder independently reset for each body. The initial dictionary has `m` singleton entries at indices `0,...,m-1`; visible labels map injectively to dictionary indices by one shared, fixed map. A body emits one dictionary index per phrase, with no clear/end/control tokens, fixed-width or unbounded indices, and the ordinary LZW update after each phrase after the first: append `previous_phrase + first(current_phrase)` at the next unused index. The standard exceptional code equal to the next unused index is accepted and decoded as `previous_phrase + first(previous_phrase)` (the KwKwK case). The model does not require any plaintext language.

This convention is a substantive assumption: if visible labels are not direct indices under a shared injective map, or resets/controls/initialization vary, this particular capacity test does not apply unchanged.

## Source-free necessary condition

For a body reset, immediately before one-based output position `i >= 2`, exactly `i-2` dictionary entries have been added, so `next = m+i-2`. A valid code is either an existing index `< next` or the single KwKwK index `next`; hence every code at that position is at most `m+i-2`. At position 1, the code must be an initial entry `<m`.

Let `U(t)` be the set of distinct visible labels that occur in positions 1 through `t` of any body that is at least `t` codes long. For each label in `U(t)`, choose one such occurrence at position `i<=t`. Its mapped index lies in `0,...,m+i-2`, hence in `0,...,m+t-2`. Injectivity therefore gives

`|U(t)| <= m+t-1`, equivalently `m >= |U(t)| - t + 1`, for every `t>=2`.

For `t=1`, all first-position labels must map into the initial alphabet, giving `m >= |U(1)|`. These are prefix-union/Hall capacity bounds; they remain valid under an unknown shared injective label-to-index map. They are necessary only, not sufficient for LZW parsing or any plaintext claim.

Tiny logical illustration: with `m=3`, a code 4 at position 2 is impossible (`next=3`), while code 3 is the permitted KwKwK boundary. This illustration is arithmetic only, not an executed test.

## Primary algorithm reference

Terry A. Welch, “A Technique for High-Performance Data Compression,” *Computer* 17(6), June 1984, pp. 8–19. The original algorithm is indexed here: [Duke-hosted paper PDF](https://courses.cs.duke.edu/spring03/cps296.5/papers/welch_1984_technique_for.pdf). Its decompression pseudocode labels the undefined-code special case and creates the next entry from the previous phrase plus the first character of the current phrase. The [Go standard-library LZW reader source](https://go.dev/src/compress/lzw/reader.go) is a secondary implementation cross-check, not the source of the algorithm attribution.

## Scope / next decision

No puzzle input or source book was accessed, and no executable control was run. Before any future data use, freeze the exact visible-label domain, numeric-index convention, reset boundary, `m`, controls, and prefix set; compute the source-free lower bounds first. A bound below the chosen `m` is only compatibility. A bound above `m` rejects only this exact model.
