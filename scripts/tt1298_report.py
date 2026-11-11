"""Compact owner-facing report and lane1 handoff from sealed numeric receipts."""
from tt1298_common import *
def report():
    clock('report_before');v=read(R/'VERDICT.json');s0=read(R/'STAGE0.json');request=read(R/'REQUEST_STATUS.json') if (R/'REQUEST_STATUS.json').exists() else None
    requested=bool(request and request.get('requested'));status='was requested' if requested else 'is ready for submission after the final checks'
    labels={'en0':'EN/0%','fi25':'FI/25%','en50':'EN/50%'}
    table='|Rung|Seed|Gap300|Gap2400|Correct/1027|Names/29|Certified|\n|---|---:|---:|---:|---:|---:|---|\n'
    for row in v['runs']:table+=f'|{labels[row["rung"]]}|{row["seed"]}|{row["gap300"]:.1f}|{row["gap2400"]:.1f}|{row["correct"]}|{row["names"]}|{"YES" if row["legal"] else "NO"}|\n'
    rates='|Rung|Gap decrease per doubling, seed1 / seed2 (nats)|Qualifies|\n|---|---:|---|\n'
    for rung in v['rungs']:
        vals=[0 if abs(x['nats_per_doubling'])<1e-6 else x['nats_per_doubling'] for x in rung['runs']]
        rates+=f'|{labels[rung["rung"]]}|{vals[0]:.2f} / {vals[1]:.2f}|{"YES, certified recovery" if rung["qualifies"] else "NO"}|\n'
    elapsed=(dt.datetime.now(dt.timezone.utc)-START).total_seconds();free=min(json.loads(x)['free_bytes'] for x in (R/'CLOCK.jsonl').read_text().splitlines())/1024**3
    note=f'''# TCTIME — step1298, lane3

**Both EN/50% seeds recover the exact synthetic plaintext: 1027/1027 characters and 29/29 names, independently certified.** This rung qualifies through the frozen recovery override, already achieved by 300 seconds. A **48-hour `tctime_1298` job {status}**. Extra time does not rescue EN/0% or FI/25% under this schedule. No Eye input was read, hashed or fitted; zero p83 or owner-gate credit.

{table}
Gaps are true LM minus the selected incumbent's LM, in nats. Times are nominal call budgets, including the original three-second release reserve; grading and checkpoint overhead is outside the calls. Counts include supplied letters; uncertified rows are invalid projections. **Certified** requires independent exact re-encryption of all nine messages and prefix consistency. Both EN/50% endpoints retain their exact first-segment certificate; one fresh second segment also solves, the other does not.

{rates}
OLS uses every 150-second snapshot from 300 through 2400 seconds. Negative decrease means a growing gap. Neither lower rung meets the required 40% reduction in both seeds or supplies a 14-hour closing forecast. This constrains lanes 1–2 only at the **p29 proxy, names unknown**, with this source law and schedule. The plateaus favor a problem with the search design; they do not exclude the family or prove that uninterrupted longer searches must fail. EN/50% shows initialization sensitivity rather than a measured benefit from extra time. Flat zero gaps count as already closed; correcting that reporting degeneracy leaves qualification unchanged.

Stage 0 passes: original source/code pins, both LM archive/native hashes, 16 historical primary rows, and three known-key round trips totaling 3081 characters all agree. The 1200-second EN/50% replay with seed 1283 exactly reproduces **691/1027, 25 names, LM −4254.8021**, uncertified. Native changes only log observational snapshots.

The matched FI/25% shuffle control completes 2400 seconds with **no certificate and no projection accepted by frozen A27v3**. Its Finnish use remains diagnostic; v4 is unavailable, so no validated bilingual readability or owner-gate pass is claimed.

The job has four fresh plants (two EN, two FI) from four works checked for provider IDs, titles and visible aliases against reservations including 1283 v2, 1292 and 1297, plus one shuffle and one C0nd free-move null. Each supplies 511 prefix characters with names unknown. Segment 1 uses original initialization; later odd segments warm from the retained best, while even segments restart fresh. Each segment has 1200 seconds, each case at most **14 worker-hours**, and at most two workers run (42 nominal wall-hours; 48-hour queue cap). Cases stop at independently certified legal keys. Answers remain ignored and ungraded; only their hashes are committed, and the job never opens them. Source discovery used seven category pages, 360 titles and 92 unused candidates before fresh generation.

The actual 180-second kill/restart test plus 15-second resumed run passes: one newly certified finished case is unchanged, two sealed earlier segments are skipped, only unfinished segment 3 resumes, both warm starts match, and every child is reaped. Package verification confirms no fresh production case was run by this executor.

|Date|Step|Solver / law|Known letters needed|Budget|
|---|---|---|---|---|
|2026-11-11|1298|1283 LM annealer / L1249 **p29 proxy**, A27, names unknown|511/1027 succeeds 2/2 on reused EN dev; 0 or 257 supplied: no passes; fresh job ungraded|2×1200s per seed; 2 workers|

Start **2026-11-11T02:47:45Z**; report checkpoint **{elapsed:.1f} awake seconds** under 14400; minimum recorded free disk **{free:.2f} GiB**, launch floor 6 GiB. Children have monotonic inclusive deadlines and are reaped. Bulk/cache/temp: generated/tt1298; job state: results/tctime_1298/generated. Shared ledgers and historical receipts are preserved. Receipts: results/tctime_1298_20261111/.

NEXT: Grade tctime_1298 only after RESULT.json and all six selected outputs are sealed, checking 98% plus exact equivalence and both nulls; no Eye access.
'''
    (ROOT/'notes/TCTIME_20261111.md').write_text(note)
    summary=f'Both EN/50% development seeds recovered all 1027 synthetic characters with certified keys, while doubling the frozen restart budget did not rescue EN/0% or FI/25%. The rule selects the p29 rung with 511 known letters and the six-case tctime_1298 job {status}; fresh answers remain sealed and ungraded, with no p83 or owner-gate credit.'
    pending=f'''# Step1298 lane3 pending Tier1 rows

{summary}

|Date|ID|Hypothesis / expected observation|Test|Result / numerical line|
|---|---|---|---|---|
|2026-11-11|TCTIME1298|More time closes the1283 unknown-name annealer LM gap enough to justify14h/case|p29 EN0/FI257/EN511,2 seeds each,2×1200s, plus matched FI257 shuffle|UNCLEAR for time benefit: EN5112/2 exact by300s; EN0/FI2570/4 certificates; control0 certificates/0 accepted projections. EN511 qualifies by recovery override; long job {status}.|
|2026-11-11|TRACKED_NUMBER1298|Track supplied-letter need without p83 extrapolation|1283 LM annealer / L1249 p29 proxy, A27, names unknown|511/1027 reused EN dev2/2 at2400s(already by300);0/257 no passing rung; fresh4plants+2nulls ungraded. No p83 reduction or owner-gate credit.|

{rates}
Full report:notes/TCTIME_20261111.md. Receipts:results/tctime_1298_20261111/.

NEXT: Grade tctime_1298 after all six outputs and RESULT.json are sealed; certify equivalence and nulls before any further direction.
'''
    (ROOT/'notes/pending').mkdir(exist_ok=True);(ROOT/'notes/pending/step1298_IDEAS_ROWS.md').write_text(pending)
    clock('report_after')
if __name__=='__main__':report()
