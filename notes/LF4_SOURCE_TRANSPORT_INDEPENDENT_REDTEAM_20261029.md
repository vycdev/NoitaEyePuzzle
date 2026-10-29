# LF4 source transport independent red team — step 350

**Incomplete pre-pilot implementation; no pilot or main was run.** The requested six-floor boundary fixtures, own block null, disk finalizer and corruption barrier, runtime data-read guard, full reporting and clean study rebuild have not been implemented. This is an unfinished implementation, not a power-gate stop, source verdict, or evidence against LF4. There is no external data blocker: all nine public books were available. No Eye input was read, hashed, fitted or decoded; no recovered Eye text appeared. The fixture sources include readable public-book excerpts.

Started 2026-10-29 22:53:50 UTC. One worker and numerical pools of one were used. Owned paths and the exact input declaration are in [ALLOWLIST.md](../results/lf4_source_transport_independent_redteam_20261029/ALLOWLIST.md); this declaration is not a runtime read guard. The published manifest lists the original lane-13 absolute paths; the exact same hashed files are available in this clone. The generated 341 book-table file itself was absent, so the integer table comparison used the completed factory's manifest output instead. No running-step output was read.

## Work completed and qualification

The new [source sampler](../results/lf4_source_transport_independent_redteam_20261029/source350.py) implements three families, the fixed lengths, the opening tree and distinct uniform letters at forks. Its empirical unigram and all circular transition integer counts agree with the completed reference on all nine books, including the zero-row fallback. The book normalization is independently expressed using the published rule and checked against reference counts; it is not an independently sourced definition. Six throwaway cases (three families × two languages) reproduce the completed factory's plaintext exactly under its original source salt. These are fixture cases, not fresh pilot cases. [Book audit](../results/lf4_source_transport_independent_redteam_20261029/BOOK_AUDIT.json) and [source fixtures](../results/lf4_source_transport_independent_redteam_20261029/SOURCE_FIXTURES.json) provide the checks.

The fixture reference is a copy of step 341's factory with only its input paths redirected to the matching local files; its key primitives are shared. Across those fixtures, each of 27 English or 30 Finnish letter actions was reconstructed from exactly eight recorded swaps and the accepted reader rejection condition was checked. This checks accepted actions, but does not independently establish the distribution of rejection attempts. The independently written pull-deck and inverse-location machines agree on 30,480 small cases and decode/re-encode six full-size packets in both LF4 and K0 arms, 12,324 encoded characters total. [Physical fixtures](../results/lf4_source_transport_independent_redteam_20261029/PHYSICAL_FIXTURES.json) record this.

The new [integer return counter](../results/lf4_source_transport_independent_redteam_20261029/returns350.py) agrees with the completed counter on 12 physical fixture arms for lag counts and opportunities, S2, E8, run histogram and d=24 masks. Small in-memory unit cases exercise zero returns, selected lag boundaries, 2/13/17 runs, no divergence, rational values and full-suffix censoring. These are not the requested disk-reloaded finalizer tests and do not cover the six structural floors. [Return audit](../results/lf4_source_transport_independent_redteam_20261029/RETURNS_AUDIT.json) records the checks.

| Family | Pilot groups | Pilot power | Main groups | E8/floor status |
|---|---:|---:|---:|---|
| Contiguous | 0 | NOT RUN | 0 | INVALID / NOT RUN |
| Unigram | 0 | NOT RUN | 0 | INVALID / NOT RUN |
| Markov | 0 | NOT RUN | 0 | INVALID / NOT RUN |

There are no pilot E8 sign counts, p-values, six-floor/joint counts, S2 summaries, or power forecasts. The fixture measurements must not be substituted for pilot results. The sole endpoint, fair-sign/Holm rule, power gate, nulls and main protocol were not executed or frozen; no recovery gate, key fit, model-weight change or actual-input authorization follows. Historical step 341 stopped all three families at its power gate; that exposed result is not an independent replication.

For the completed partial audits, from the repository root with the stated local dependencies and a new empty generated directory, run sequentially:

```sh
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 UV_THREADPOOL_SIZE=1 PYTHONDONTWRITEBYTECODE=1 NOITA_DATA_ROOT="$PWD"
/Users/vycdev/eyeloop/venv/bin/python results/lf4_source_transport_independent_redteam_20261029/source_audit350.py
node --single-threaded --v8-pool-size=1 results/lf4_source_transport_independent_redteam_20261029/reference_fixture.cjs manifest > results/lf4_source_transport_independent_redteam_20261029/generated/reference_tables.json
/Users/vycdev/eyeloop/venv/bin/python results/lf4_source_transport_independent_redteam_20261029/book_audit350.py
/Users/vycdev/eyeloop/venv/bin/python results/lf4_source_transport_independent_redteam_20261029/physical_audit350.py
/Users/vycdev/eyeloop/venv/bin/python results/lf4_source_transport_independent_redteam_20261029/returns_audit350.py
```

The fixture reference's copied INPUTS.json contains this clone's absolute paths; update those paths to the new clone while retaining and verifying the same hashes before reproducing elsewhere. Generated file sizes and hashes are in [GENERATED_MANIFEST.json](../results/lf4_source_transport_independent_redteam_20261029/GENERATED_MANIFEST.json). There is no whole-study regeneration command because the study pipeline does not yet exist.
