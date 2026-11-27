# The protected-read guard remains unresolved

The single frozen Eye reading found **no repeated glyph between consecutive fan depths** at any of the five opening forks. Unguarded Separator16 violated the check in only **1/50** pilot sheets, below the frozen **25/50** threshold for exploratory consistency. The verdict is **UNRESOLVED**. No readable text appeared. [Frozen rule](../results/protectedreads_1963_20261128/RULE.json) · [Eye receipt](../results/protectedreads_1963_20261128/STAGE2.json)

The one variant stripped the frame glyph and started the body clock at zero. A fork after a shared prefix of length `d` contributes the glyph sets at body clocks `d`, `d+1` and `d+2`. The check compares both neighboring pairs of sets across all descendants. The table counts ordered body pairs across different immediate children at each of the two depth comparisons. [Frozen fork shapes](../results/protectedreads_1963_20261128/RULE.json)

| Prefix length | Immediate children | Cross-branch pairs | All descendant pairs | Eye overlaps |
| ---: | --- | ---: | ---: | --- |
| 2 | E1/W1/E2 · W2/E3/W3/E4/W4/E5 | 72 | 162 | None |
| 5 | W2 · E3/E4/W4/E5 · W3 | 36 | 72 | None |
| 9 | E3 · E4/W4/E5 | 12 | 32 | None |
| 20 | E4 · W4 · E5 | 12 | 18 | None |
| 24 | E1 · W1 · E2 | 12 | 18 | None |
| **Total** | **Five forks** | **144** | **302** | **None** |

With distinct fixed readers and a common reset, an identical glyph prefix determines a common deck state. If the space derangement fixes `R` and `R+1`, the three descendant sets lie in that state's images of `R`, `R+1` and `R+2`, even along consecutive spaces. Non-adjacency of `R` makes each consecutive pair disjoint. At a nonbranching shared prefix the comparison either has a single glyph in its earlier layer and follows from zero doubles, or duplicates the first comparison at its child fork. A single overlap would exclude the guard exactly. [Step 1960 shortlist](../results/trailer_1960_20261128/SHORTLIST.md) · [Facts 43 and 45](EYE_FACTS.md) · [Step 1782 fork-local count](DIVOFF_20261125.md)

| Matched arm | Pilot sheets with overlap | Fresh sheets with overlap | Fresh Wilson 95% interval |
| --- | ---: | ---: | ---: |
| Guarded Separator16 | 0/50 (0%) | 0/20 (0%) | 0–16.1% |
| Unguarded Separator16 | 1/50 (2%) | 0/20 (0%) | 0–16.1% |
| W4 | 0/50 (0%) | 0/20 (0%) | 0–16.1% |

Step 1961's synthetic template replayed to its pinned digest. All arms shared the same source per draw, including the 20% late space schedule. The extension added matched space opportunities in the fork at clock 2 and in the window-free W2 and W3 branches at clocks 5 and 6. Both Separator16 arms used width 16 with the same universal no-double filter. Every sheet kept the nine lengths, exact opening tree, zero doubles and all 18 window locations and equality patterns. The two checkers agreed on all **150 pilot** and **60 practice** sheets. All **200** extra guarded messages and **540** practice-sheet messages round-tripped. [Step 1961 generator](MARKEDCARDS_20261128.md) · [Pilot](../results/protectedreads_1963_20261128/STAGE0.json) · [Practice](../results/protectedreads_1963_20261128/STAGE1.json)

**Lanes 1–2, UNRESOLVED.** Optionally require the 16 space sites to avoid `R ∪ (R+1)` modulo 83, leaving `C(29,16)` support choices and a 629.14-bit key, 22.86 bits below the 652-bit reference. [Hand-off](../results/protectedreads_1963_20261128/STAGE3.json)

The run began **2026-11-27 at 22:30:00 UTC**. The pilot rule and the passing gate were pushed in sequence before the single pinned Eye read. The four stages used **12.34 research CPU seconds** on one worker. The checker, seeds and shortlist are preserved. The only generated scratch was the 15 KiB synthetic template, removed after its digest was recorded. [Start](../results/protectedreads_1963_20261128/START.json) · [Eye access](../results/protectedreads_1963_20261128/EYE_ACCESS.json)
