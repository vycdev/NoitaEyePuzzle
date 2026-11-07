"""Preflight, preserved-source pins, and unused-book reservation takeover."""
from af1162_common import *
clock('stage0_start')
rows=[];selected='libproc'
for kind,cap,memory,want in [('small',10,1024**3,None),('large',12,1024**3,'MEMORY'),('sleep',3,1024**3,'TIME')]:
    run=child('scripts/af1162_dummy.py',[kind],cap,'preflight_'+kind,memory=memory)
    rr=run['monitor_receipt']
    if rr['monitor']=='self_report':selected='self_report'
    assert rr['reason']==want and rr['reaped'],rr
    if kind=='small':assert rr['returncode']==0 and max(rr['peak_rss_bytes'],rr['wait4_ru_maxrss_bytes'])>=200*1024**2
    rows.append(dict(kind=kind,expected=want,child=run,status='PASS'))
write(R/'MONITOR1162.json',dict(status='PASS',rows=rows,selected=selected,short_read_policy='Three consecutive short reads while child alive; one retry then self-report fallback',self_report='SIGALRM getrusage every2s over inherited pipe; no helper thread',wait4='Sole child reaper; Darwin ru_maxrss recorded in bytes',external_process_commands_used=False))
paths=[str(p.relative_to(ROOT)) for p in sorted((ROOT/'scripts').glob('af1161_*')) if p.suffix in ('.py','.cpp')]
paths += ['scripts/m98_1158_'+s for s in ['models.py','sourcesat.py','nat.py','nulls.py','readability.py','limit.py','stage3.py','stage4.py']]
paths += ['scripts/m96_1141_countgate.py','scripts/tc1154_conditioning.py','scripts/sd1151_sourcesat.py','scripts/sd1151_common.py','scripts/cy1135_measure.py','scripts/m86_1084_nulls.py','scripts/m97_1149_models.py','scripts/fs1076_readability.py','scripts/m74g_1014_v3.py']
write(R/'PINS1162.json',dict(files=[pin(ROOT/p) for p in paths],base_commit=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),stage0_changes='Owned copies only: af1161 module namespace to af1162 and task roots; common removes forbidden process inventory and uses new supervisor; no consumer equation, key/naming draw, CP parameter, or source/null law changed. New supervisor uses libproc/wait4 with self-report fallback.'))
prior=read(ROOT/'results/affname_1161_20261107/RESERVATIONS1161.json')
ladder=read(ROOT/'results/affname_1161_20261107/LADDER1161.json')
assert all(not r['source']['plant_generated'] for r in ladder['rows'])
sources=read(ROOT/'results/affname_1161_20261107/SOURCES1161.json');books=[]
for b in sources['books']:
    for field in ('raw','normalized'):
        old=ROOT/b[field]['path'];assert pin(old)==b[field]
        dst=G/'books'/old.name;dst.write_bytes(old.read_bytes())
    books.append(dict(book=b['book'],title=b['title'],url=b['url'],raw=pin(G/'books'/Path(b['raw']['path']).name),normalized=pin(G/'books'/Path(b['normalized']['path']).name)))
write(R/'SOURCES1162.json',dict(books=books,takeover='1161 fetched/normalized these books but its source children never started; no planted/source-grammar text was generated from any. Takeover authorized by1162; no fresh-source claim against protected1159/1160 reservations.'))
write(R/'RESERVATIONS1162.json',dict(roles=prior['roles'],reserved_ids=prior['used_ids'],used_ids=[],takeover_from=pin(ROOT/'results/affname_1161_20261107/RESERVATIONS1161.json'),no_1161_plant_produced=True,seeds=dict(plants=list(range(1162100000,1162100002)),nulls=list(range(1162150000,1162150002)),gate=list(range(1162400000,1162400004)),gate_nulls=list(range(1162450000,1162450004)),eye_parent=list(range(1162300000,1162300004)),random=list(range(1162250000,1162250008))),freshness='Prior safe inventory retained; protected1159/1160 namespaces never read. No new book IDs selected.'))
old=ROOT/'generated/m98_1158/metrics.dylib';dst=G/'metrics.dylib';dst.write_bytes(old.read_bytes())
write(R/'METRIC_REUSE1162.json',dict(source=pin(old),copy=pin(dst),modified=False))
write(R/'COUNT_REUSE1162.json',dict(source=pin(ROOT/'results/affname_1161_20261107/COUNT1161.json'),numbers=read(ROOT/'results/affname_1161_20261107/COUNT1161.json'),recounted=False))
(ROOT/'notes/AFFNAME2_20261107.md').write_text('# AFFNAME2 step 1162\n\nStart 2026-11-07T02:48:22Z; hard deadline 06:18:22Z. Every elapsed second is charged awake. Stages 0–3 use synthetic data only. Owned files are scripts/af1162_*, generated/af1162/, results/affname2_1162_20261107/, this report and notes/pending/step1162_IDEAS_ROWS.md.\n\n1161 imported the Eye packet once but started no solver; this rerun does not reuse a target verdict.\n')
clock('stage0_complete',monitor=selected,preflights='3/3PASS',books=prior['used_ids'])
checkpoint('stage0 libproc preflight pins and unused-book takeover')
