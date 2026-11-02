"""Lane1 ledger handoff folding, including handoffs arriving during rebase."""
from common916 import *
def run():
    clock('pending_fold_before');rows=[];ledger=ROOT/'notes/IDEAS.md'
    for p in sorted((ROOT/'notes/pending').glob('*_IDEAS_ROWS.md')):
        b=p.read_bytes();destination=G/'pending_folds'/p.name
        if destination.exists():assert destination.read_bytes()==b
        else:destination.parent.mkdir(parents=True,exist_ok=True);destination.write_bytes(b)
        ledger.write_text(ledger.read_text()+'\n\n'+b.decode().replace('(../','('))
        rows.append(dict(path=str(p.relative_to(ROOT)),sha256=hashlib.sha256(b).hexdigest(),bytes=len(b),original_copy=str(destination.relative_to(ROOT))));p.unlink()
    out=D/'PENDING_FOLD_LATER.json';old=read(out) if out.exists() else [];write(out,old+rows)
    clock('pending_fold_complete',count=len(rows))
if __name__=='__main__':run()
