# Step 2061 · Tier 1 handoff

Kick-and-descend passed the fresh puzzle-sheet gate at 24 scrambled and 48 paired wrong cards, with the space move and site supplied and no known letters. Kicks recovered several stalled decks, and a separate search across all candidate space sites found the planted site on both 16-card scrambles.

| Step | Tier | Hypothesis | Test | Result |
| --- | --- | --- | --- | --- |
| 2061 · BASINREACH pilot | 1 | Two-swap lookahead or kicks widen the basin of whole-message deck descent. | Compare L and K on eight bilingual development sheets and three archived local minima, with top-24 conflict votes and up to 600 CPU s per run. | **PASS.** L read 4/4 at 24 scrambled, 2/4 at 48 paired and 0/3 archived. K read 4/4, 4/4 and 1/3. K was frozen before the fresh draw. [Pilot](../../results/basinreach_2061_20261129/PILOT.json) |
| 2061 · BASINREACH P6 | 1 | The frozen arm repairs fresh 24-card scrambles and 48-card paired starts. | Four new sheets per rung, eight unchanged true controls, two random deck starts, W4 and matched glyph shuffle. | **PASS.** Both rungs read 4/4, with 4/4 and 2/4 identical names. All eight true decks read unchanged and zero of four negative controls yielded a legal key. All eight repairs converged before any kick. [P6](../../results/basinreach_2061_20261129/STAGE2.json) |
| 2061 · BASINREACH extension | 1 | The frozen arm can repair larger errors, and a site sweep can recover the supplied site. | Two sheets per extended rung at 1,200 CPU s each and two all-site descents with 16 scrambled cards and the move supplied. | **PARTIAL.** Reads were 2/2 at 32 scrambled, 1/2 at 48 scrambled, 1/2 at 64 paired and 0/2 from random decks. The planted site uniquely won both all-site sweeps, with exact nine-body reads in 93.504 CPU s total. [Extension](../../results/basinreach_2061_20261129/STAGE3.json) |

| Date | Step | Solver and version | Known letters | Result | Budget |
| --- | ---: | --- | ---: | --- | --- |
| 2026-11-29 | 2061 | Whole-message deck descent with conflict-guided kicks, br2061-v1 | 0 | P6 passed. Exact reads 4/4 at 24 scrambled and 4/4 at 48 paired. Zero of four negative controls yielded a legal key. | Two workers. Pilot 1,305.698 CPU s, P6 2,489.624 CPU s, extension 5,207.900 CPU s. |
