# Reproduce step 1674

Use a clean copy of this step's files and the Python 3.12 environment recorded in the [1665 freeze](../split43_1665_20261123/FREEZE.json). Restore the named packets, roots and deadline bridge using the [1668 procedure](../sealed37_1668_20261123/REPRODUCE.md) if its ignored artifacts are absent. The [1668 packet manifest](../sealed37_1668_20261123/PACKETS.json) records their seeds, sizes and hashes. The English commitments come from that manifest. Retain the evaluator files outside the solver's allowlist. Keep the original receipts and results checkout intact.

In a fresh replay workspace, remove only copied step-1674 receipts from the experiment path before running these commands. The preflight writes a fresh start clock. In the original run the recorded start was 2026-11-23T07:24:58 UTC.

```sh
python -B scripts/sn1674_preflight.py
python -B scripts/sn1674_checks.py
python -B scripts/sn1674_run.py run
python -B scripts/sn1674_audit.py
```

The tiny checks use seed 1674001 and enumerate all keys allowed by the toy packets. There is no suffix-proof deletion pass. The solver inherits the 1665 partition, phases, model extraction and decoder. After an unsuccessful replay it adds one clause built from the failed message's selected move cells. The worker uses the same total per-case cap as its controller and keeps the last two seconds for a final snapshot. The controller uses at most two single-threaded search workers.

Each ignored clause log line contains the failing message and position, required variable move cells as letter, prior slot and next slot, and a certified lower bound on newly removed prefix keys. The lower bound varies all legal domain-compatible rows that the supplied prefixes never apply and that no clause has used up to that point. Tiny controls also count exact exclusions by enumeration. Decision receipts pin the logs and snapshots. Keep the baseline and learned-clause counts separate because the clauses can rule out prefix keys that the solver never visits.
