"""Materialize only the exact step515 pinned closure in this task's ignored area."""
import datetime, hashlib, json, pathlib
P=pathlib.Path(__file__).resolve().parent
ROOT=P.parent.parent
ORIGIN=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle-lane8/results/k0_nat_all_books_transfer_completed_20261030/generated/factory')
def save(p,x): p.write_text(json.dumps(x,sort_keys=True,indent=2)+'\n')
def main():
    freeze=json.loads((ROOT/'results/k0_nat_all_books_transfer_completed_20261030/FREEZE.json').read_text())
    dest=P/'generated/factory'; rows=[]
    for name,sha in freeze['factory_pins'].items():
        data=(ORIGIN/name).read_bytes()
        assert hashlib.sha256(data).hexdigest()==sha,name
        out=dest/name;out.parent.mkdir(parents=True,exist_ok=True);out.write_bytes(data)
        rows.append(dict(path=name,bytes=len(data),sha256=sha))
    save(P/'FACTORY_PINS.json',{'origin':str(ORIGIN),'files':rows})
    save(P/'ENVIRONMENT.json',{'python':'/Users/vycdev/eyeloop/venv/bin/python','worker_limit':1,'numerical_threads':1,'start_utc':'2026-10-30T07:42:54Z','deadline_utc':'2026-10-30T10:42:54Z','setup_utc':datetime.datetime.now(datetime.timezone.utc).isoformat()})
    print('copied and verified',len(rows),'exact pinned files')
if __name__=='__main__': main()
