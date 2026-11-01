import sys; print('STEP808_DOCUMENTARY_FOLD_STARTED', flush=True); import faulthandler; faulthandler.enable()
import datetime,hashlib,json,signal
from pathlib import Path
signal.alarm(0);signal.setitimer(signal.ITIMER_REAL,0)
D=Path(__file__).resolve().parent
ROOT=D.parents[1]
ledger=ROOT/'notes/IDEAS.md'
text=ledger.read_text()
folded=[]
for p in sorted((ROOT/'notes/pending').glob('*_IDEAS_ROWS.md')):
    b=p.read_bytes()
    if not b.strip():continue
    marker='<!-- verbatim pending fold: '+p.name+' -->'
    assert marker not in text
    text+='\n\n'+marker+'\n'+b.decode()
    if not text.endswith('\n'):text+='\n'
    folded.append(dict(path=str(p.relative_to(ROOT)),bytes=len(b),sha256=hashlib.sha256(b).hexdigest()))
ledger.write_text(text)
for item in folded:(ROOT/item['path']).unlink()
receipt=dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),first_push_rejected=True,rebase='SUCCESS_NO_CONFLICT',rebased_audit_commit='8d142d42',first_push_after_rebase='SUCCESS',folded_new_ready_pending_documentarily=folded,scientific_dependency_on_809=False,historical807_scientific_access=False,science_remains_stopped=True)
(D/'DELIVERY_FINAL.json').write_text(json.dumps(receipt,sort_keys=True,indent=2)+'\n')
with (D/'CHECKPOINTS.jsonl').open('a') as out:out.write(json.dumps(dict(stage='after_rebase_documentary_fold_before_final_delivery_checks',utc=receipt['utc']),sort_keys=True)+'\n')
print(json.dumps(dict(folded=[x['path'] for x in folded],scientific_dependency=False)),flush=True)
