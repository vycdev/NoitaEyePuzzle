"""Archive task-owned ledgers for a clean inter-lane rebase; no search code."""
from m68c982_common import *
def main():
 boundary('3 serial research checkpoint before rebase');rows=[]
 for filename in ['MACHINE982.jsonl','CERTIFICATES982.jsonl']:
  p=OUT/filename
  if not p.exists():continue
  dest=GEN/('PRE_REBASE_'+filename);assert not dest.exists();raw=p.read_bytes();dest.write_bytes(raw);data=[json.loads(x)for x in raw.splitlines()]
  if filename.startswith('MACHINE'):
   p.write_text(json.dumps(dict(name='archived_pre_rebase_machine',wall_seconds=sum(x['wall_seconds']for x in data)))+'\n')
  else:p.write_text(''.join(json.dumps(x)+'\n'for x in data if x['witnesses']))
  rows.append(dict(original=str(p.relative_to(ROOT)),archive=str(dest.relative_to(ROOT)),sha256=sha(dest),bytes=len(raw),records=len(data)))
 save(OUT/'LEDGER_ARCHIVES982.json',rows)
def merge():
 for filename in ['MACHINE982.jsonl','CERTIFICATES982.jsonl']:
  old=GEN/('PRE_REBASE_'+filename);current=OUT/filename
  if not old.exists():continue
  raw=old.read_bytes();later=current.read_bytes().splitlines(keepends=True)
  if filename.startswith('MACHINE'):later=[r for r in later if json.loads(r)['name']!='archived_pre_rebase_machine']
  else:
   previous=set(raw.splitlines());later=[r for r in later if r.rstrip(b'\n')not in previous]
  current.write_bytes(raw+b''.join(later))
 save(OUT/'LEDGER_MERGE982.json',dict(status='PASS',description='Original pre-rebase raw ledgers plus subsequent events; archived aggregate excluded from full machine ledger.'))
if __name__=='__main__':merge()if len(sys.argv)>1 and sys.argv[1]=='merge'else main()
