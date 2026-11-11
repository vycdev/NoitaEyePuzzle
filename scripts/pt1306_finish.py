"""Compact PDTIES receipts and reproduction notes; no shared-ledger edits."""
from pt1306_common import *

def run():
    clock('closeout_before');assert read(R/'REPLAY.json')['passed']
    for p in read(R/'PINS.json')+read(R/'CODE_FREEZE.json')['pins']:assert pin(ROOT/p['path'])==p
    bulk=[pin(p) for p in sorted(G.rglob('*')) if p.is_file() and p.name not in ('.gitignore','finish.log')]
    dump('BULK_MANIFEST',dict(root=str(G.relative_to(ROOT)),files=bulk,total_bytes=sum(p['bytes'] for p in bulk),tracked=False))
    files=sorted(ROOT.glob('scripts/pt1306_*'))
    dump('FINAL_CODE_PINS',[pin(p) for p in files if p.is_file()])
    (R/'REPRODUCE.md').write_text('''# PDTIES1306 reproduction

The committed PROTOCOL and CODE_FREEZE preceded the pilot and new Eye feature profile. Pilot/Stage0 and main seed phases are separate. The archived START is 2026-11-11T06:38:58Z; all UTC elapsed was charged against9000 seconds. A new campaign must use a new START and owned output directory, preserving these frozen receipts. The code has one native worker and no native threading; Python numerical libraries are limited to one thread before import.

Original preparation reserved the four public works with `pt1306_sources.py`, performed a final provider/title/linked-alias check including TCTIME1298, and wrote the frozen protocol/pins. `pt1306_setup.py` rebuilds the public geometry and restores missing source bodies from only the reserved URLs with exact body-hash checks; it does not choose new works. The first category page was exhausted; the successful reservation used category pagefrom=M. No plant was generated on the failed discovery attempt.

Run with `/Users/vycdev/eyeloop/venv/bin/python -B` (the login shell does not expose `python`):

1. `scripts/pt1306_setup.py`
2. `scripts/pt1306_build.py`
3. `scripts/pt1306_run.py stage0`
4. `scripts/pt1306_run.py pilot`
5. `scripts/pt1306_run.py main`
6. `scripts/pt1306_analyze.py`
7. `scripts/pt1306_replay.py`
8. `scripts/pt1306_finish.py`

Do not rerun source reservation against metadata now containing this campaign and interpret its expected self-reservation as a failure. Source bodies, random packet samples, per-plant binary feature counts, native executable and audit bulk belong only under generated/pt1306. The manifest records hashes rather than committing those files. Native inputs are public source vectors and the selected class geometry, never Eye ciphertext. Eye input is only data/derived/messages.json, inherited1274 TIES and1279 geometry; no Eye key or language fit exists.

The native code copies the frozen1274 source/key distributions, adds W16, and implements1279's full-copy lexicographic projection followed by two different-letter physical edits. Independent Python uses the actual1279 source and predecessor key definitions under the same unbiased SplitMix64 draws, then pushes inverse card locations and decrypts. All15 Stage0,120 pilot and108 main samples are checked, including odd-index second books. Every binary arm independently reproduces count moments, and all120 pilot samples reproduce feature histograms exactly.

The primary estimator was frozen as run-bin marginal precision, with backoff chosen from pilot effective-packet counts before Eye feature measurement. In this cohort all laws retain run1/run2; run3-4/run5+ back off to nonredundant overall precision. Distance/position/anchor are diagnostic feature bins, not later classifier tuning. HARD uses the requested minimum point estimate across the30 retained law/source/language models; W16 adds12 sensitivities, C0nd12 controls. Working95 intervals use packet Kish effective sample size and Wilson bounds; no exact or simultaneous coverage theorem is asserted. Finer feature conditioning remains a separate task.

SOFT_TIES.json has all98 cells, per-model precision/working95 and unchanged class indices0..650. Model metadata indexes the calibration rows. HARD_TIES.json has17 source-branch-exact, already-redundant cells, zero new merges. The graph control samples17 aligned cells on the same pairs and distance bins, without replacement or equal-glyph conditioning; its class reductions are independently flood-fill replayed. No-double output constraints do not prohibit plaintext aa. Necessary shared-state disequalities and exact chart closure are checked; no new legal-key certificate is claimed.

Housekeeping: fact55 plus one constraint in EYE_FACTS; new pending/step1306_IDEAS_ROWS only. README, AGENTS, IDEAS and research-map files are untouched by this task. Run scripts/check_artifact_budget.py after staging only task-owned paths, then commit/push; rebase if another lane advances main.
''')
    stamp=clock('closeout_checkpoint',main_plants=read(R/'SUMMARY.json')['main_plants'],bulk_bytes=sum(p['bytes'] for p in bulk),all_checks_passed=True)
    dump('CLOSEOUT',dict(completed=True,utc=stamp['utc'],charged_awake_seconds=stamp['charged_awake_seconds'],awake_cap_seconds=9000,max_compute_workers=1,all_own_native_children_reaped=True,helper_processes_remaining=0,historical_pins_unchanged=True,private_or_historical_eye_answers_accessed=False,eye_key_fit=False,eye_decoder=False,readable_eye_text=False,owner_gate_changed=False,shared_ledger_or_map_edited=False,other_lane_paths_written=False,artifact_budget='Run after staging; receipt ARTIFACT_BUDGET.txt',bulk_bytes=sum(p['bytes'] for p in bulk)))
if __name__=='__main__':run()
