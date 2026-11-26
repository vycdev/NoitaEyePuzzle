# Follow-up sealed 840-letter practice panel

The packet hashes and evaluator commitments reached origin in commit
`8b9c7dc7ec0f11d72928a9d379a7c11c1025588d`. The five packets were still
unread at publication. The sealed seed commitment predates their draw.
The two English and two Finnish books are distinct from all four opened
sources. [Packet commitments](SEALED_INPUTS.json) · [Seed commitment](SEALED_SEEDS.json) · [Source audit](BOOKS.json)

Run the five packets in the committed order on one worker, with 1,500 reader
CPU seconds per case and up to six releases. Allow 3 hours of measured awake
time, including proposal fitting, reading and closeout. The corresponding opened
work measured 2,850 awake seconds. Five full reader allowances can use 7,500
CPU seconds before proposal fitting. Each solver child has a hard 5 GiB
pre-exec footprint limit and requires 6 GiB free disk. [Job settings](SEALED_JOB.json) · [Reader freeze](PANEL_FREEZE.json)

1. In lane 3's checkout, update from origin. Copy only the five files named under
   `packets` in `SEALED_INPUTS.json` and the files under `native_assets` in
   `PANEL_FREEZE.json` from lane 2 into the corresponding ignored paths in
   lane 3. Check the size and SHA-256 of each copy. The pinned source code,
   configuration and handoff receipts come from Git.
2. Use the Mac Python 3.12 puzzle environment and run
   `python -B scripts/fs1817_panels.py solve-sealed` in lane 3. It verifies the
   published intake and code hashes, runs the cases serially and pushes
   `STAGE5_SEALED.json` before evaluation. Stop at the frozen allowance and
   preserve timeout decisions.
3. The evaluator keeps the mode-000 seed and answer files in lane 2. After the
   five decisions reach origin, update lane 2 from origin and copy only the
   pinned reader inputs, outputs and witnesses referred to by those decisions
   from lane 3 to their matching ignored paths in lane 2. Verify each copy
   against the decision. Run `python -B scripts/fs1817_panels.py grade-sealed`
   in lane 2 to verify the pushed decision receipt, then unseal and grade the
   named synthetic evaluator files.
4. Pass requires at least three of the four plants at 1,007 of 1,027 correct
   letters or better, with exact re-encryption of all nine messages and legal
   ciphertext-equivalent witnesses for any residuals. The matched shuffle must
   be proved keyless. This is an 840-supplied-letter synthetic check.

Step 1817 generated and committed the packet hashes and protocol. Lane 3 owns
submission and execution.
