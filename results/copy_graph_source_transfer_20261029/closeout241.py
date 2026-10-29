"""Editorial closeout only; never changes frozen scientific modules or results."""
from common241 import *
clock('stage5_before_editorial_closeout')
verify('FREEZE.json');verify('CLOSED_OUTPUTS.json');
if not (OUT/'PRIORITY.jsonl').exists():
    (OUT/'PRIORITY.jsonl').write_text(json.dumps(dict(stage='regeneration driver',priority=read('START.json').get('priority','inherited; not recorded')))+'\n')
r=read('RESULTS.json');report=ROOT/'notes/COPY_GRAPH_SOURCE_TRANSFER_20261029.md';s=report.read_text()
anchor='**Procedural qualification:**'
summary='**Transfer conclusion:** among A–E, the unchanged TC curve meets all three thresholds only for C. A, B, D and E miss; O3 meets them for B and C, while Q4 misses every condition, including I. Thus the independent-source calibration does not transfer generally to the five source arms.\n\n'
assert anchor in s and summary not in s;s=s.replace(anchor,summary+anchor,1)
s=s.replace('All writes, temporary data and caches stay in this repository.', 'The own-worker nice+10 requests were denied by the sandbox; computation remained serial at inherited priority, as recorded in [PRIORITY.jsonl](../results/copy_graph_source_transfer_20261029/PRIORITY.jsonl). All writes, temporary data and caches stay in this repository.')
s=s.replace('freeze SHA-256 `', 'protocol SHA-256 `'+pin(OUT/'PROTOCOL.json')['sha256']+'`; freeze SHA-256 `',1)
s=s.replace('No production selection rule changed.', 'The report-export rehearsal also corrected a case-sensitive check of the valid Step241 title; the renderer already exported successfully. Five expected corruption controls reject a wrong quota, cyclic lineage, duplicate destination, corrupt key and corrupt ciphertext; [NEGATIVE_PROVENANCE_CONTROLS.json](../results/copy_graph_source_transfer_20261029/NEGATIVE_PROVENANCE_CONTROLS.json) and [IMPLEMENTATION_NOTES.json](../results/copy_graph_source_transfer_20261029/IMPLEMENTATION_NOTES.json) preserve these checks. No production selection rule changed.')
s=s.replace('Actual stratum sizes determine all denominators.', 'All486 bootstrap intervals also agree with a separate multinomial-weight recount. Actual stratum sizes determine all denominators.')
report.write_text(s)
text='''# Step241 Tier1 handoff (lane4)

|Hypothesis|Expected observation|Test|Result|Numerical receipt|
|---|---|---|---|---|
|A copy-graph curve identifies added-copy quotas under independent natural suffixes.|At least26/32 within±.07 at each c=.2/.3/.4.|32 I training and32 heldout groups, six quotas, fixed TC curve.|UNCLEAR: synthetic source capability, no cipher SIGNAL.|TC32/30/29; O3 with TC curve32/30/28; Q4 28/17/6 per32.|
|The independent-source curve transfers to all five historical source arms.|Each A–E arm meets all three fixed thresholds with unchanged calibration.|32 paired test groups per arm, all quotas and TC/O3/Q4;4,032 production packets total.|NOTHING for general A–E transfer; C passes under TC.|TC A2/8/8, B25/29/22, C32/29/29, D3/11/10, E0/0/0 per32; O3 passes B/C; Q4 misses all.|

The calibration and complete transfer tables passed independent physical, graph, detector, provenance, fit and count audits, and no Eye text was sought or recovered. An accidental preproduction read exposed old224 numerical tables before sealing, so delayed-exposure compliance and historical blinding are not claimed; the report is notes/COPY_GRAPH_SOURCE_TRANSFER_20261029.md and supplies no Eye estimate, likelihood, bits, weights or source exclusion.
'''
(ROOT/'notes/pending/step241_IDEAS_ROWS.md').write_text(text)
(OUT/'PROTOCOL.json.sha256').write_text(pin(OUT/'PROTOCOL.json')['sha256']+'\n')
clock('stage5_editorial_closeout_checkpoint')
freeze('CLOSEOUT.json',['RESULTS.json','FREEZE.json','CLOSED_OUTPUTS.json','PRIORITY.jsonl','CLOCK.jsonl','EXPOSURE.json'],report=pin(report) if str(report) in read('ACCESS.json')['read_exact'] else dict(path=str(report),bytes=report.stat().st_size,sha256=sha(report.read_bytes())),pending=dict(path='notes/pending/step241_IDEAS_ROWS.md',sha256=sha(text.encode())),editorial_additions_only=True,scientific_modules_unchanged=True,shared_ledgers_untouched=True,Eye_evaluations=0)
