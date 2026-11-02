"""Lane1 administrative fold, preserving each handoff without scientific credit."""
from common870 import *
def run():
 p=ROOT/'notes/IDEAS.md';body=p.read_text();receipt=read(D/'PENDING_FOLD.json') if (D/'PENDING_FOLD.json').exists() else dict(files=[]);chunks=[]
 for f in sorted((ROOT/'notes/pending').glob('*_IDEAS_ROWS.md')):
  b=f.read_bytes();commit=subprocess.run(['git','log','-1','--format=%H','--',str(f.relative_to(ROOT))],capture_output=True,text=True,check=True).stdout.strip()
  chunks.append('\n\n## Administrative step870 fold of '+f.stem+'\n\n'+f'Source `{f.relative_to(ROOT)}`; SHA256 `{hashlib.sha256(b).hexdigest()}`; source commit `{commit}`. Retained as supplied, with relative links adjusted; no independent review or new scientific credit.\n\n'+b.decode().replace('](../',']('))
  receipt['files'].append(dict(path=str(f.relative_to(ROOT)),sha256=hashlib.sha256(b).hexdigest(),last_commit=commit))
 if chunks:
  p.write_text(body+''.join(chunks))
  for f in sorted((ROOT/'notes/pending').glob('*_IDEAS_ROWS.md')):f.unlink()
 write(D/'PENDING_FOLD.json',receipt);checkpoint('pending_fold_complete',files=len(chunks))
if __name__=='__main__':run()
