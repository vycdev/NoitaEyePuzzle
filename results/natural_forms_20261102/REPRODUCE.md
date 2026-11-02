# Reproduce step907

All commands run from the repository root on macOS with clang++, node and the
owner's Python3.12 venv (numpy/scipy). No installation was needed. Set TMPDIR,
Python bytecode and numerical thread limits as runtime907/common901 do; all new
bulk/cache writes remain under this step's ignored generated/ directory. One
numerical worker is used; K_N1's node child is sequential and single-threaded.
The one catalog overlap with control used a second worker. Do not rerun in the
completed generated folders: preserve their receipts, or reproduce in a new
isolated task directory with identical frozen inputs.

1. The byte-identical scientific copies and transitive loaded key-code hashes
   are listed in PINS.json. Compile them with:
   `/Users/vycdev/eyeloop/venv/bin/python results/natural_forms_20261102/runtime907.py`
2. Public source fetching is in fetch907.py. Exact pinned source regeneration:
   `PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python -c 'import json,urllib.request,hashlib; from pathlib import Path; p=Path("results/natural_forms_20261102"); b=json.loads((p/"BOOKS.json").read_text()); [(Path(q["path"]).write_bytes(urllib.request.urlopen(q["url"]).read()), None) for q in b["sources"].values()]; assert all(hashlib.sha256(Path(q["path"]).read_bytes()).hexdigest()==q["sha256"] for q in b["sources"].values())'`
   The URLs name commit 59b18c5af5845728c275d5b7178ad0d024172b1f.
   GENRES.md was written before any card.
3. Prefix every Python invocation with `PYTHONDONTWRITEBYTECODE=1`.
   Run run907.py with `precheck`, `control`, `pilot`, `power`, `confirmation`, in
   that order. Each command uses the same venv Python path as above. Then run
   recount907.py and close907.py. Catalog and split counts are in CATALOG.json;
   catalog907.py reconstructs them without computing cards.
4. Seeds are SHA256 of literal tags in the code under 907|. The I_ARC inherited
   factory's internal 901| prefix is redirected to 907| before RNG use. The
   accepted control uses 907|controlr1|; the initial failed construction retains
   907|control| outputs in generated/control_failed_build0. It earns no credit.
   REPAIRS.md explains the ordinal adapter and conservative time charge.
   The English epistles confirmation uses a |repair1 seed namespace after a
   pre-card greedy null-packing failure; the same matching contract now has a
   bounded backtracking fallback, exercised in NULL_REPAIR_BACKTRACK_CHECK.json.
   Completed annals cells are reused exactly, without regrading or new seeds.
5. Bulk packets store public plaintext, known random keys, synthetic ciphertext,
   null construction coordinates, document/verse coordinates and all observer
   rows. Native forward encryption invokes the independently implemented inverse
   on every body. Recount uses an independent Python 24-mer/union-find map and
   direct post-fork lag loops, source reconstruction from pinned public JSON,
   re-encryption and replay of the unchanged report-only CMm5 predicate.
6. Summaries and final labels are rebuilt exclusively from saved rows. Statistical
   units are distinct document starts, each repeated across four keys. The power
   model assumes a fixed floor, transferable pilot design effect and zero null
   rate; it does not account for between-book uncertainty or overlapping starts.
   Intervals/sign flips cluster the keys by text set, not by whole document.
7. CLOCK.jsonl charges all UTC elapsed time as awake (this Mac does not sleep).
   generated/machine.jsonl sums conservative wall seconds for numerical stages,
   including source construction, serialization, native builds, failed work and
   recount. Overlap is added without discount. The cap is 3600 numerical seconds
   and 12600 awake seconds. The final manifest records generated SHA256/size. The initial inherited
   machine clock shows a60s bootstrap placeholder before its ledger exists;
   the final ledger explicitly includes a60s miscellaneous overhead reserve.
   A validation-only tuple/list correction is logged in RECOUNT_REPAIR.json;
   the complete observer recount is repeated without altering experiment rows.

No actual Eye message file, private fixture, historical unknown answer, other
active lane results (906/908), shared ledger/map, game data or external account
is an input. Copied frozen factory code retains its exact permitted dependency
paths; those read-only dependencies are explicitly hashed in PINS.json. No
other clone is written. Nothing here fits unknown keys or claims readable Eye
plaintext, recovery-gate credit, SIGNAL, family exclusion or planner weights.
