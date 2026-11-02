"""Rebuild final gate from saved rows, pin output artifacts, write lane-owned report."""
from runtime915 import *
def close():
    clock('CLOSEOUT_BEFORE');t=time.monotonic()
    control=json.loads((P/'CONTROLS.json').read_text());rec=json.loads((P/'RECOUNT.json').read_text())
    rs=[json.loads(s)for s in(G/'control/rows.jsonl').read_text().splitlines()];parents=[r for r in rs if not r['is_null']];nulls=[r for r in rs if r['is_null']]
    counts=lambda rows:{e:sum(bool(r[e])for r in rows)for e in ['CMAP','LATE5','C','no_double']}
    a,b=counts(parents),counts(nulls);ref=control['reference911']['exact95'];errors=[]
    if a!=control['parent']['events']or b!=control['null']['events']:errors.append('SAVED_ROW_COUNTS')
    fail_reasons=[]
    if not ref[0]<=a['CMAP']/1024<=ref[1]:fail_reasons.append('CONTROL_CMAP_OUTSIDE_911_EXACT95')
    if b['CMAP']>2:fail_reasons.append('CONTROL_NULL_CMAP_ABOVE_2')
    label='FAILED_CONTROL'if fail_reasons or errors or rec['status']!='PASS'else'PASS'
    assert label=='FAILED_CONTROL'and not errors and rec['status']=='PASS'
    pins=json.loads((P/'PINS.json').read_text());checks=[]
    for x in pins['copies']:
        checks.append(dict(path=x['copy'],ok=sha(ROOT/x['copy'])==x['sha256']))
    for x in pins['references']:
        checks.append(dict(path=x['path'],ok=sha(ROOT/x['path'])==x['sha256']))
    assert all(x['ok']for x in checks)
    code=[dict(path=str(q.relative_to(ROOT)),sha256=sha(q),bytes=q.stat().st_size)for q in sorted(P.rglob('*'))if q.is_file()and 'generated'not in q.parts and q.suffix in ['.py','.cpp']]
    save('CODE_PINS.json',dict(files=code))
    manifest=[dict(path=str(q.relative_to(ROOT)),sha256=sha(q),bytes=q.stat().st_size)for q in sorted(G.rglob('*'))if q.is_file()and q.name!='machine.jsonl']
    save('GENERATED_MANIFEST.json',dict(files=manifest,total_bytes=sum(x['bytes']for x in manifest),machine_ledger='generated/machine.jsonl remains append-only; copied in FINAL.json'))
    charge('closeout',t)
    now=clock('CLOSEOUT_CHECKPOINT',label=label)
    final=dict(label=label,start_utc=START.isoformat(),report_utc=now['utc'],awake_seconds=now['awake_seconds'],measured_serial_numerical_seconds=machine_seconds(),conservative_numerical_upper_seconds=now['awake_seconds'],max_science_workers=1,max_threads=1,helpers_remaining=0,stage0_control_checkpoint_utc='2026-11-02T15:21:52.945098+00:00',stage0_awake_seconds=242.945098,stage0_cap_seconds=1500,parent=a,null=b,control_fail_reasons=fail_reasons,proposals=0,new_proposals=0,admitted_machines=[],transport_proof_failures_by_family={},power='NOT_REACHED',card_switch=False,pilot_packets=0,main_packets=0,readable_unknown_text=False,gate_credit=False,pin_checks=checks,recount_status=rec['status'],label_rebuilt_from_rows=True,machine_charges=[json.loads(s)for s in MACHINE_LEDGER.read_text().splitlines()])
    save('FINAL.json',final)
    assert final['conservative_numerical_upper_seconds']<3600
    parent,null=control['parent'],control['null'];cp=control['paired']['CMAP'];qual=parent['transported'];total=parent['source_passages']
    report=f'''# Marathon 57 — rival machines on a ciphertext-only map, step915

**FAILED_CONTROL.** No readable unknown text appeared or was sought. The fresh
Newton I_ARC control fails both required admission conditions, so the written
stage 0 stopping rule prohibits proposals, pilot and main. No rival was run and
no machine family is excluded.

Conservative start **2026-11-02 15:17:50 UTC**; hard awake deadline 18:47:50 UTC.
The control finishes **15:21:52.945098 UTC**, {final['stage0_awake_seconds']:.3f}
awake seconds from start, inside the 25-minute stage 0 cap. At report generation,
{final['awake_seconds']:.3f} elapsed UTC seconds are charged awake, and serial
numerical stages total {final['measured_serial_numerical_seconds']:.3f} seconds.
Charging the entire elapsed run as numerical time gives the more conservative
upper bound {final['conservative_numerical_upper_seconds']:.3f} seconds, below
60 minutes. [CLOCK.jsonl](../results/marathon57_20261102/CLOCK.jsonl) and
[FINAL.json](../results/marathon57_20261102/FINAL.json) preserve charges and checks.
One science process/thread ran; no helper remains.

## Frozen instrument and second book

[PINS.md](../results/marathon57_20261102/PINS.md),
[PINS.json](../results/marathon57_20261102/PINS.json) and
[CARD.md](../results/marathon57_20261102/CARD.md) precede every packet.
Fifteen scientific files are byte-identical copies from 913, including
source901 HDR_I = RW_HEADER_W9_H32, its same-key paired null, the I_ARC key
sampler/encoder, independent inverse and core751 discovery. Only the output,
clock and fresh seed namespace915 are adapted. The exact encrypted_map
function from 911 supplies CMAP: ciphertext-only discovery, overlapping-span
merge, and M/R/J/largest/unused/confinement clauses. No plaintext map is used
as CMAP. C = CMAP AND ciphertext LATE5 AND no adjacent doubles. TE is 913's
counted-plaintext-passage exact-offset qualifying transport fraction, report-only.

The second book is fixed before encryption: **Gutenberg 11, Alice's Adventures
in Wonderland**, first eligible English entry in lane 3 small_key_gate BOOKS.json,
135,508 normalized characters. Its raw public text and BOOKS manifest are hashed.
The documented prior RW_HEADER study IDs exclude 11; Newton/Morris are the
known held-out books, while 907/911/913's RW_HEADER control is Newton. This is a
scoped prior-use check, not global book novelty. No Alice packet is generated,
and no I_ARC Morris measurement occurs.

## Required control and its failure

The control is 1,024 fresh Newton sources and 1,024 matched nulls under identical
fresh keys. No source/key is selected by the card. For CMAP, 911's 23/1024 gives
exact two-sided Clopper-Pearson 95% **[{ref[0]*100:.6f}%, {ref[1]*100:.6f}%]**,
so a 1,024-packet control must have **15–34** successes. Null CMAP must be <=2.
C is never compared with a historical plaintext or ciphertext interval.

|Ciphertext event|Parent /1024|Same-key null /1024|
|---|---:|---:|
|CMAP|**{a['CMAP']}**|**{b['CMAP']}**|
|LATE5|{a['LATE5']}|{b['LATE5']}|
|C|{a['C']}|{b['C']}|
|No adjacent doubles|{a['no_double']}|{b['no_double']}|

Parent CMAP={a['CMAP']/1024*100:.6f}%, exact95%
[{parent['interval95']['CMAP'][0]*100:.6f}%, {parent['interval95']['CMAP'][1]*100:.6f}%],
has its point estimate below the frozen reference interval; null CMAP 15 exceeds 2. Both independently
force FAILED_CONTROL. The paired parent-over-null exact one-sided McNemar
p is **{cp['p']}**, with **{cp['wins']} parent-only / {cp['losses']} null-only**
and 10 passing both. Its two-sided p is 0.21875. The control compares with a
historical interval as directed; it is not a formal two-cohort equality test.
C=0 in both cells; its95% upper bound is 0.359594%.

Parents carry **{qual}/{total} = {parent['TE']*100:.6f}% TE**;
nulls carry **{null['transported']}/{null['source_passages']} = {null['TE']*100:.6f}%**.
The null preserves the counted plaintext passages by construction. These
correlated passage counts are diagnostics, not independent binomial trials or
transport impossibility proofs. No packet must transport every passage.
Near-flatness is report-only: parent/null mean occupied labels
{parent['flatness']['labels']['mean']:.6f}/{null['flatness']['labels']['mean']:.6f},
entropy {parent['flatness']['entropy']['mean']:.6f}/{null['flatness']['entropy']['mean']:.6f}
bits, chi-square {parent['flatness']['chi2']['mean']:.6f}/{null['flatness']['chi2']['mean']:.6f},
and IC {parent['flatness']['IC']['mean']:.8f}/{null['flatness']['IC']['mean']:.8f}.
Full means/medians and maximum/minimum occupancy are in
[CONTROLS.json](../results/marathon57_20261102/CONTROLS.json).

## Stopping branch, not a build blocker

There are **0 proposals, 0 new proposals, 0 personas, 0 admissions and 0
transport-proof failures in every family**. No unadmitted proposal exists, so
no invented UNSTARTED idea is added. K_N1 is not run; machine/key prices and
second-method key prices are not applicable. Stage 1's forecast/admission and
main-selection rules are not instantiated after the explicit stop.

The power check and card switch are **not reached**. Although C=0 would satisfy
stage 3's switch condition, stage 0 prohibits reaching that stage. No power claim,
CMAP substitution, pilot/main rate, null count or rival-versus-I_ARC McNemar p
is manufactured. POWER/PILOT/MAIN receipts record the mandatory stop explicitly.
READER_ONLY, NOBODY_MAPS, rival labels and family exclusion receive no credit.
The precise blocker is the owner's **“else FAILED_CONTROL and stop”** rule,
not missing implementation, data or time. No seed reroll or scientific repair
was made. An editorial spacing change briefly caused a closeout-generator syntax
error; the identifier was restored before execution. No packet or scientific
value changed; [REPAIRS.json](../results/marathon57_20261102/REPAIRS.json) records it.

## Independent validation and preservation

All 64 fresh full-size key roundtrips pass before the control; the independent
inverse checks 576 precheck bodies plus 18,432 control bodies. Two injected
faults, cross-packet conjunction and wrong C flag, are explicitly detected and
produce FAILED_CONTROL at the final-label boundary. The primary control has
no integrity errors; its statistical gates fail.

Separate recount covers **{rec['packets_per_cell']['parent']} parents and
{rec['packets_per_cell']['null']} nulls**, the first 128 per cell plus every
remaining CMAP/C positive. An independent sliding-map discovery (separate
from core751's restart scanner), tuple-index plaintext windows, direct return
counts and a new BFS connected-component map agree on **{rec['discovery_passages']}
ciphertext passages** and **{rec['source_passages']} source passages**. Re-encryption
and the independent inverse check {rec['inverse_bodies']} more bodies. Every
summary and the final label rebuild from all 2,048 saved rows, with **zero errors**.
[RECOUNT.json](../results/marathon57_20261102/RECOUNT.json).

All {len(checks)} original/copy dependency checks pass at closeout. Only the owned
results directory, this report and step915 pending rows are written. Bulk/temp/
cache files stay in ignored generated/ with size/SHA256 manifest. Shared IDEAS,
README, AGENTS, research-map and other pending files are untouched; no map build
is run. No Eye file, messages.json, private fixture, scratch/raw/truth, historical
unknown answer, map_transport or order_opening_priors directory is accessed.
No game/Steam/login, download/install, contact/external research post, unrelated
process intervention, system/power settings or logs are used. Synthetic known-key
public-text controls only; no cipher SIGNAL, Tier2 promotion or recovery-gate
credit. The owner's 98%-plus-proven-equivalence recovery gate stays unchanged.

Reproduction and code/bulk hashes:
[REPRODUCE.md](../results/marathon57_20261102/REPRODUCE.md),
[CODE_PINS.json](../results/marathon57_20261102/CODE_PINS.json),
[GENERATED_MANIFEST.json](../results/marathon57_20261102/GENERATED_MANIFEST.json).

NEXT: Audit which ciphertext CMAP components survive the passage-preserving null on these saved synthetic controls, to define a discriminating parent/null card before another rival-machine screen.
'''
    (ROOT/'notes/MARATHON57_20261102.md').write_text(report)
    (ROOT/'notes/pending/step915_IDEAS_ROWS.md').write_text(f'''# Step 915 Tier1 rows

The ciphertext-only baseline fails both its required historical interval and its null-control limit, so no rival machine was proposed or tested. No readable unknown text appeared, and a parent/null card audit is the next useful task.

|Tier / ID|Hypothesis / expected observation|Test / numerical result|Outcome|
|---|---|---|---|
|1 /915-CONTROL|Frozen 913 RW_HEADER/I_ARC source should reproduce 911 ciphertext CMAP and reject paired nulls.|Fresh 1,024 Newton: CMAP11, LATE5 185, C0; paired-null15/0/0; reference CMAP15–34 required, null <=2; CMAP McNemar 1 win / 5 losses, one-sided p=.984375.|FAILED_CONTROL; mandatory stop, no cipher SIGNAL.|
|1 /915-TE|Exact-offset qualifying ciphertext transport diagnoses the baseline without entering the card.|Parent 1642/15326=10.713820%; null 1627/15326=10.615947%; no-double 1024/1024 each; recount{rec['packets_per_cell']['parent']}/{rec['packets_per_cell']['null']} packets, zero errors.|Report-only; no transport-proof failure or family exclusion.|

Zero proposals/new/admissions; no unadmitted proposal exists and no UNSTARTED proposal row is applicable. Power, switch, pilot, main and key prices not reached under the stage 0 stop. [Report](../MARATHON57_20261102.md); compact receipts results/marathon57_20261102/. No shared-ledger/map edits or planner weights.
''')
    print(canonical(dict(label=label,pins=len(checks),recount=rec['packets_per_cell'],report=str(ROOT/'notes/MARATHON57_20261102.md'))))
if __name__=='__main__':close()
