# Absolute output paths for screens33--36

Status: documentation correction,October15,2026; original executed bytes retained.

The executed English/riddle wrappers accept their default absolute output path,
but actual modes later call Path.relative_to(ROOT) without resolving an explicit
relative --out value. Their saved manifest commands therefore need an absolute
--out path when replayed. This affects the command instructions, not the completed
crib results. No source, receipt, manifest or result was rewritten or rerun.

The six adjacent INTERPRETATION.md files now show PowerShell Join-Path commands
that supply absolute output paths. Preparation modes are shown consistently.
Use a fresh destination. Screens33--36 retain their original source hashes.
Screen37 resolves --out before use and does not have this path limitation.
