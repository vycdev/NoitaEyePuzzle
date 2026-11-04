# Rebuild and audit step990

Python3.12, NumPy, Apple clang21 and Node are the existing local dependencies.
Use /Users/vycdev/eyeloop/venv/bin/python when python is absent from shell PATH.
No package installation is needed. Run from the repository root. Every explicit
temporary/cache/bulk path is under this run's ignored generated directory.

Owner input allowlist: ~/noita_game/README.md, current/noita.exe,
current/data/data.wak, oct2020/noita.exe and oct2020/data/data.wak. Static reads
only. PINS990.json records all hashes and sizes. The copied archives, extracted
members, native catalogs, text menus, binary tables and source books must stay
ignored. Never commit a game executable/archive, extracted table or full menu.

In an empty generated directory, scripts/m70_990_extract.py verifies pins, copies
the owner files and rebuilds selected assets; --extract-only uses existing owned
archive copies. Consumer copies come from the exact lane2/3 paths in PINS990;
no write to those clones occurs. If unavailable, rebuild the pinned981/976
engines and984 null/982 cross-check library from their committed source recipes
and run fresh gates: a changed consumer hash cannot inherit an old gate.

scripts/m70_990_sources.py inventories committed source metadata, then chooses
two pilot and four gate books per alphabet. It strips Gutenberg START/END,
lowercases NFC text and retains only the exact A27 or A30 letters/space. Frozen
historical book URLs, original/normalized hashes and chosen IDs are in
SOURCES990.json. The historical audit must restore those exact bytes, rather
than select replacement books from a later inventory. Freshness checks against
a later registry can invalidate historical credit; do not silently substitute.

Compile the owned sweep with clang++ -O3 -std=c++17 scripts/m70_990_sweep.cpp.
Set TMPDIR to this run's generated/tmp and output basename sweep. The controlled
same-basename build is byte-identical to the original. m70_990_prepare.py
rebuilds all native dictionaries, reversed-label decoys, menu JSON and compact
binary tables. It refuses to overwrite menus once plant answers exist.
PROPOSALS990.json and RUN_FREEZE990.json are the historical commitments.

Historical generation seeds: pilot990100000+1000*j+i; gate990200000+1000*j+i;
hidden real index is Python Random(seed).randrange(real_keys). Source fill seed
is seed+100 and the982 six-history quotient is unchanged. Gate-null seeds are
990300000+8*j+2*i+k. All seeds, caps and output selection are predeclared.

Running m70_990_run.py creates new synthetic calls only after the pushed-freeze
receipt and all hashes pass. The saved run uses a byte-identical null984.dylib
alias of null.dylib; m70_990_resume.py records the original missing-filename
correction and reuses the one completed gate-parent call without repeating it.
The four-plant/eight-null cohort is sealed before grading, with separate answer
files. Actual run and complete output counts are in RECOUNT990.json.

Do not invoke --eye as a routine regeneration command. The eight authorized
Eye calls are completed and must never be repeated under this authorization.
Their outputs, input hashes and null certificates are already sealed. The
standalone m70_990_recount.py audits saved calls, independent tables, sources,
physical paths and consumer witnesses, without a new Eye decode or parsing Eye
values again. It writes RECOUNT990.json. This audit passed before delivery.

The ledger-fold script is a one-shot housekeeping operation and refuses to
insert step990 twice. It folds only committed ready pending files, preserving
original hashes/Git blobs and normalizing their links. The finished ledger,
map and report are the delivery artifacts; they are not fresh experiment data.

The final generated-file SHA256/size manifest is BULK_MANIFEST990.tsv.
Code, hashes, counts and metadata can be committed; copyrighted game members,
menus, executables, archives and complete string tables cannot.
