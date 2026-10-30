"""Administrative-only late-arriving handoff fold, including after a rebase."""
import pathlib,json,hashlib,datetime
D=pathlib.Path(__file__).resolve().parent;ROOT=D.parents[1];ledger=ROOT/'notes/IDEAS.md'
pending=sorted((ROOT/'notes/pending').glob('*_IDEAS_ROWS.md'));receipt=[];data=ledger.read_bytes()
for p in pending:
 b=p.read_bytes();receipt.append(dict(path=str(p.relative_to(ROOT)),bytes=len(b),sha256=hashlib.sha256(b).hexdigest()));data+=b'\n\n<!-- Administrative late fold: '+p.name.encode()+b' -->\n'+b;p.unlink()
if receipt:ledger.write_bytes(data)
name=D/'LATE_LEDGER_FOLD.json';old=json.loads(name.read_text()) if name.exists() else []
old.append(dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),administrative_only=True,research_content_not_used=True,files=receipt));name.write_text(json.dumps(old,sort_keys=True,indent=2)+'\n');print('Administratively folded',len(receipt),'pending handoffs')
