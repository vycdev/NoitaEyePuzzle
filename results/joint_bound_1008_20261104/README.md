# Step1008 artifact guide

The report is `notes/JOINT_TOLERANT_BOUND_20261104.md`. The complete-set proof is
`SOUNDNESS1008.md`. `CAPSET1008.json` freezes all 32 old caps before development.
`REVISION1008.json` preserves development revisions, interruptions and the
5.676-second resource overlap; no failed stream earns recovery credit.
`CONTROLS1008.json` is the final repeated serial suite. Compact pilot, ladder,
gate, Eye, anatomy and recount receipts distinguish exhausted calls from caps.

Dependencies: Python 3.12 standard library, existing NumPy, clang++ C++17, and
Git. All numeric calls use one worker, thread-library limits 1 and repository-local
temporary/cache storage. Every invocation charges the entire UTC elapsed time
plus 5.677 extra setup machine seconds. No package installation is needed.

Ignored `generated/` contains public books, compiled binaries, action tables,
all serialized inputs/outputs, exact answer seals, full physical keys, corrected
cribs, grouped paid positions and interrupted development streams. Its full
SHA-256/size inventory is authenticated by `GENERATED_MANIFEST1008.json`.
The source and call seals provide exact seeds 1008xxxxxx and packet hashes.

For synthetic reproduction in an isolated copy with empty task-generated storage,
first restore only the 16 frozen books with `jb1008_restore.py`. Use a fresh
clock origin for each script while preserving every solver setting and seed:

```
PYTHONDONTWRITEBYTECODE=1 /Users/vycdev/eyeloop/venv/bin/python -c 'import sys,runpy,datetime;sys.path.insert(0,"scripts");import jb1008_common as c;c.START=datetime.datetime.now(datetime.timezone.utc);runpy.run_path("scripts/jb1008_build.py",run_name="__main__")'
```

Apply that same wrapper to `jb1008_controls.py`, `jb1008_caps.py`,
`jb1008_campaign.py` and, only for pilot-passing e values, `jb1008_ladder.py`.
Controls use R4 names; final cap replay uses CAP3 and WIT3 names. The historical
1006 binary/table/packet inputs and complete frozen menus are exactly those
pinned in `PINS1008.json`; the English 1002 menu is read-only in lane 3. Restoring
an absent historical binary from its source can change binary hashes across
compiler/platform versions and must be reported. Timed counters can vary.

Do not call `jb1008_source.py` for reproduction: it reserves new books.
`jb1008_gate.py` and `jb1008_eye.py` require the pushed freeze and fresh-gate
receipts. This reproduction guide does not authorize another gate or Eye run.
The eight-second forest-query allowance returns UNKNOWN/admission to the unchanged
exact consumer; only exhausted joint refutations may prune.

`jb1008_recount.py` independently re-parses each packet and physically rebuilds
every emitted witness, including interrupted development witnesses. The final
report discloses procedural same-executor sealing rather than independent or
OS-enforced blindness. A finite empty menu is not a cipher-family exclusion.

No alphabet passed the frozen exact-text ladder in this task, so no gate/Eye
protocol was pushed and no gate plant or Eye packet was generated.
`jb1008_rule_stop.py` records this rule-based stop. The post-seal
`jb1008_leading_equivalence.py` control certifies the separate first-symbol
ambiguity; it changes no historical grade.
