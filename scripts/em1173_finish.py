"""Finish ledger/report/checks after the independently successful corrected replay."""
from em1173_common import *
from em1173_close import report
from em1173_resources import main as resources
assert read(R/'REPLAY1173.json')['status']=='PASS'
fr=read(R/'DECODER_FREEZE1173.json');changed=[]
for old in fr['code']:
 now=pin(ROOT/old['path'])
 if now!=old:changed.append(dict(before=old,after=now))
assert all(x['after']['path'] in ('scripts/em1173_replay.py','scripts/em1173_close.py') for x in changed)
write(R/'REPLAY_AMENDMENT1173.json',dict(status='AUDIT_ONLY_AFTER_UNGATED_DISPOSITION',files=changed,reason='Confirmed CAPPED zero-byte raw output is skipped during independent replay. Closeout report documents correction. Proposal engines, LM, solver, budgets, inputs, seals and grades unchanged.',initial_failed_receipt=pin(G/'logs/independent_replay.monitor.json'),corrected_pass_receipt=pin(G/'logs/independent_replay_corrected.monitor.json'),Eye_read=False))
resources();report();ledger=(ROOT/'notes/IDEAS.md').read_bytes();verified=[]
for row in read(R/'LEDGER_FOLD1173.json')['files']:
 marker=f'<!-- FOLDED1173 {Path(row["path"]).name} {row["sha256"]} -->\n'.encode();at=ledger.index(marker)+len(marker);assert hashlib.sha256(ledger[at:at+row['bytes']]).hexdigest()==row['sha256'];verified.append(row['path'])
write(R/'LEDGER_FOLD_POSTEDIT1173.json',dict(status='PASS',files=verified,verified_after_final_ledger_edits=True))
mapchecks();resources();clock('stage5_complete');checkpoint('stage5 independent replay report shared ledger map and closeout')
