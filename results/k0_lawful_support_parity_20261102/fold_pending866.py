"""Administrative handoffs arriving with a delivery rebase; no science rerun."""
from common866 import *
p=ROOT/'notes/IDEAS.md';text=p.read_text();record=read(D/'PENDING_FOLD.json');chunks=[]
for f in sorted((ROOT/'notes/pending').glob('*_IDEAS_ROWS.md')):
 b=f.read_bytes();commit=subprocess.run(['git','log','-1','--format=%H','--',str(f.relative_to(ROOT))],capture_output=True,text=True,check=True).stdout.strip()
 chunks.append('\n\n## Administrative rebase fold of '+f.stem+'\n\n'+f"Source `{f.relative_to(ROOT)}`; SHA256 `{hashlib.sha256(b).hexdigest()}`; source commit `{commit}`. Retained as supplied, with relative links adjusted; no independent review or new scientific work.\n\n"+b.decode().replace('](../',']('))
 record['files'].append(dict(path=str(f.relative_to(ROOT)),sha256=hashlib.sha256(b).hexdigest(),last_commit=commit,delivery_rebase=True))
assert chunks, 'nothing to fold'
at=text.index('\n<!-- step863');text=text[:at]+''.join(chunks)+text[at:]
text=text.replace('the two pending handoffs were folded','the pending handoffs were folded');p.write_text(text)
for f in sorted((ROOT/'notes/pending').glob('*_IDEAS_ROWS.md')):f.unlink()
write(D/'PENDING_FOLD.json',record)
q=ROOT/'notes/K0_LAWFUL_SUPPORT_PARITY_20261102.md';q.write_text(q.read_text()+'\nDelivery rebase also brought step868’s pending handoff. It was folded administratively with its reported zero weight changes; no868 science was rerun or independently accepted here. The K0P rows, tables and verdict are unchanged.\n')
v=read(D/'DELIVERY_CHECKS.json');v['delivery_rebase']='Clean rebase on concurrent origin; step868 pending handoff folded, map/tests/artifact check repeated, science unchanged.';write(D/'DELIVERY_CHECKS.json',v)
checkpoint('delivery_rebase_fold_complete',folded=len(chunks))
