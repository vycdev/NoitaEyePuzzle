# Step 2246 · third-session receipt (reading only, no run)

Window: 2026-12-02 07:06:18 – 07:31:00 UTC (25 minutes reading), writing to the commit.
Preceding sessions: 05:41:19–06:33:57 (53 min) and 06:35:26–06:58:49 (23 min). Window total 110 minutes,
measured reading 101, writing 34 (9 in the first two sessions, 25 here).

## What this session added

Three sources, all read at the depth recorded in `notes/gather/GATHER_2246.md` Table A:

| id | source | why it matters | the one fact taken |
| --- | --- | --- | --- |
| S2246-49 | Wilcox, arXiv:1010.1323 | Hall–Paige was cited second-hand; this is the reduction primary | sufficiency need only be checked for the 26 sporadic groups and the Tits group, so the theorem is assembled from solvable case + reduction + sporadic verification |
| S2246-50 | Wu–Yuan, arXiv:2409.18758 | the phrase "local permutation polynomial" is used in a second, incompatible sense | in their sense *every* permutation polynomial is an LPP for a suitable map; the Latin-square content lives only in Mullen's coordinate-projection sense |
| S2246-51 | Gligoroski–Markovski–Knapskog, arXiv:0808.0247 | the MQQ design primary behind the attack already read | MQQ is a quasigroup of order `2^d` with `d−k` quadratic coordinate Boolean functions of `2d` bits; at 83 no such parameterisation exists |

## Discovery path, and what failed

* arXiv **API** (`export.arxiv.org/api/query`) returned **403** to this environment; `api.semanticscholar.org`
  returned **429**. The arXiv **HTML** search page worked and was used instead
  (`generated/gather2246/web/arxs.html`, `arxq2.html`). Its result list for "local permutation polynomials"
  is: 2606.01037 (a `g_{n,q}` study, not relevant), **2510.09086 = S2243-46** (already covered),
  2502.15647, **2409.18758 (new, read)**, 2408.03382, 2308.01258, 2205.00151 — i.e. the 2024–2026 LPP
  corpus is otherwise exhausted at this step.
* Dénes–Keedwell retry: archive.org item `latinsquaresthei0000dene` (1974) is **lending-restricted**;
  `/fulltext/inside.php` answers "Item not available" for `orthomorphism`, `transversal` and `isotopism`.
  `api.archivelab.org` did not answer at all. The book stays in "found, not read", now with the reason.
* `generated/gather2246/pdf/mgk_unbiased.pdf` is **zero bytes** — a failed earlier download of
  Markovski–Gligoroski–Kocarev. It was never read; the uniformity claim is sourced to S2246-31 instead.
* Noise files left from earlier discovery (`0909.2331`, `1501.01859`, `math_0403004`) are unrelated papers
  (partitions, functional outliers, symplectic quotients) and are not sources.

## Arithmetic introduced (on published statements only; no Eye data)

* `F2246-72`: MQQ public key ≈ `n²/2` coefficients (≈12,880 at `n = 160`) over `GF(2)`, against 16
  coefficients over `F_83` for a bidegree-(3,3) rule and 3 free coefficients for bidegree (2,2). These are
  different currencies; no bound crosses.

No solver, simulation, statistic, fit or render was run. No Eye input file was read, hashed or searched.
