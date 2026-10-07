# Reset boundaries and repeated LZW output pairs

## Model and indexing

Token positions are zero-based. A reset boundary `b` lies between tokens `b-1` and `b`; internal boundaries satisfy `1 <= b <= n-1` for a body of `n` codes. Each reset starts an independent dictionary. Within each reset-free segment, assume canonical greedy LZW with fixed injective code labels and mandatory append of one new phrase after every nonterminal phrase output. Dictionary freeze/suppression, clears, resets not represented as boundaries, deletion, code reuse, and within-segment relabeling are excluded.

The no-reset theorem applies separately to every segment: a repeated ordered adjacent pair cannot be emitted twice by the canonical greedy encoder. Consequently, each repeated pair occurrence in the saved certificates must either be broken by a reset boundary or lie in a different reset segment.

## Exact interval predicate

Let a repeated ordered pair occur at pair-start positions `i < j`. The occurrences use token pairs `(i,i+1)` and `(j,j+1)`. At least one reset boundary must lie in the inclusive interval

`[i+1, j+1]`.

If no boundary lies there, the first occurrence is not cut at `i+1`, the later one is not cut at `j+1`, and no boundary separates the two intact occurrences between them. They therefore remain the same pair twice in one reset-free segment, contradicting the theorem.

Conversely, any boundary in this interval resolves this pair conflict: at `i+1` it cuts the first occurrence; at `j+1` it cuts the later occurrence; at an interior position it separates two intact occurrences. Thus for pair-uniqueness alone, hitting every such interval is equivalent to a valid segmentation. It is a relaxation of full LZW validity: satisfying these pair constraints does not establish a valid greedy encoding or any plaintext.

For each repeated pair with several starts, impose `[i+1,j+1]` for every ordered choice of starts `i<j`. The minimum number of boundaries is the minimum stabbing set for these closed integer intervals. The standard greedy algorithm sorts by right endpoint and chooses that endpoint whenever the next interval is not already hit; this is optimal for intervals.

## Periodic reset schedules

For period `P` and phase `r`, body-local reset boundaries are positions `b` with `1<=b<=n-1` and `b mod P = r`. A conflict interval `[L,R]` allows the phase set `{b mod P : L<=b<=R}`. For a body, the feasible phase set is the intersection of those sets over all its conflict intervals. A common phase across bodies requires the intersection across every body; if each body may choose its own phase, each body’s phase intersection only needs to be nonempty.

The saved certificate calculation enumerated `P=1..136`, where 136 is the longest declared body. Periods above 136 have at most one internal boundary in any body; the `west4` certificate requires at least two, so no larger period can satisfy the pair condition. The per-body-phase model had a feasible period through 68; the common-phase model through 47.

## Controls and certificate result

The generated control menu used all 254 binary sequences of lengths 1 through 7 and every internal-boundary subset (10,922 segmentations total). For every case, interval hitting agreed with direct segment-by-segment pair uniqueness, and greedy interval stabbing matched the exhaustive minimum. The overlapping example `[0,1,0,1]` has repeated pair `(0,1)` at starts 0 and 2, so its conflict interval is `[1,3]`; a single boundary at 1, 2, or 3 breaks or separates the occurrences.

On the authorized saved repeated-pair certificates, the pair-only lower bound is five internal resets per eight-body orientation. In both forward and reverse certificate sets, the per-body minima are `east3=1`, `east4=1`, `west2=1`, and `west4=2`; the other four bodies have no repeated-pair constraint. Periodic schedules require more resets: the minimum common-phase schedule uses 16 resets forward at `(P,r)=(46,0)` and 21 reverse at `(35,0)`; allowing each body its own phase gives a minimum of 9 total at `P=68` in either orientation. These are necessary pair-condition schedules only, not complete LZW decoders.

The v2 driver saved its result before a TypeError in the final console-summary comprehension, so its process exit code was 1. `COMPLETION_SIDECAR.json` records that exact post-save reporting failure and the saved result hash. No driver rerun occurred. Only the saved repeated-pair result was read; no snapshot, raw corpus, ninth message, private fixture, or source book was accessed.
