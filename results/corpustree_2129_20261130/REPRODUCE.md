# Step 2129 reproduction

Use Python 3.12 with the archived python-sat backend and the macOS guard pinned by the step 2125 and 2128 freezes. The stage checks read the pinned step 2103 scripts and build from the lane 1 clone. Clang compiles the first width-independent proof path inside this step's ignored `generated/` directory. No files in the archive clone are written.

| Stage | Command |
| --- | --- |
| Archived practice replay and relabelling | `python -B scripts/ctr2129_precheck.py` |
| Corpus starts, toy brute force and bank selection | `python -B scripts/ctr2129_harvest.py` |
| Native proof qualification | `python -B scripts/ctr2129_native.py` |
| Verify archived verdict transport with compressed packets | `python -B scripts/ctr2129_verify.py transport` |
| Verify seed order and corpus witnesses | `python -B scripts/ctr2129_verify.py bank` |
| Freeze and run the harvested practice controls | `python -B scripts/ctr2129_controls.py` |
| Check the frozen stage status and, if admitted, screen published glyphs | `python -B scripts/ctr2129_eye.py` |
| Recount the saved verdict journal | `python -B scripts/ctr2129_verify.py eye` |

Run these research commands in a fresh task receipt directory with a current start clock. Preserve the delivered receipts. To regenerate the ignored bank from the delivered source pins without replacing any committed receipts, put the exact public assets at the paths in [SOURCES.json](SOURCES.json), make sure the task-local `generated/bank.sqlite` path is empty, and run `python -B scripts/ctr2129_verify.py regenerate`. It verifies the reconstructed ordered pattern hash against [BANK_AUDIT.json](BANK_AUDIT.json). The SQLite file hash may also depend on the SQLite build.

The [opening tree](TREE.json) is in published leaf order. Every branch requires a different next letter or space at its exact split. The source rank stream uses a seeded coprime stride in each catalogue and a seeded round-robin order across catalogues. The [freeze](FREEZE.json) gives the order, plant and decoy seeds. Each pattern is a row-major 270-byte sequence with space set to 26 and non-space labels numbered by first occurrence. A candidate ID is `CTR2129-` followed by the SHA-256 of those 270 bytes. The first source witness is indexed by its catalogue and rank. Character offsets start at zero in the decoded and header-stripped book body or in the recovered editorial lines joined with newlines.

The language and scope counts use source positions before the labelled permutations. Each nine-unit set gives 72 assignments, accounting for the two groups of three sibling leaves and the two singleton siblings. The catalogue collapses duplicate literal heads before joint renaming. For a language-pool match, the witness uses at least two books. The recorded source manifests distinguish the initial zero-yield menu, the expansion, and the unvisited part of the enlarged catalogue.

The two guard children use one thread each. The native prefix checks reproduce the archived size-independent contradictions. A candidate that passes those checks goes to the archived range formula with the original cap and the declared interval. The packed transport restores the complete published or synthetic sheet within its assigned worker before each call.

## Screen continuation

The original worker screened the complete prefix recorded in [FROZEN_PREFIX.json](FROZEN_PREFIX.json). Archive any in-flight part of the next batch with the untouched original journal. To reproduce the switch in a fresh run, carry that prefix snapshot to `FROZEN_PREFIX.json`, rename the original checkpoint stream to `FROZEN_CHECKPOINTS.jsonl` and the original call stream to `generated/eye_calls_frozen.jsonl`. Then run `python -B scripts/ctr2129_component_audit.py` and `python -B scripts/ctr2129_eye_resume.py`. The continuation copies only the completed prefix into its verdict journal and starts new calls at the first following frozen sequence number.

The [continuation freeze](CONTINUATION_FREEZE.json) pins the archived site constraint and its qualification receipts. The new proof identifies two readers forced to one site for every placement of an offset component. The archived checker still evaluates every case that needs more than the early contradictions. The original source bank, controls, size bounds, per-call cap and first-2,000 rule remain pinned by the first freeze.
