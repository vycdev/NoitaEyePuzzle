"""Rebuild only frozen judge assets in a new ignored folder; never overwrite pins."""
from sj1042_common import *
from sj1042_model import Model
from sj1042_books import strip_pg
import gzip,pickle,urllib.request
def main():
    clock('closeout_frozen_model_reproduction_begin');out=G/'reproduction';out.mkdir(exist_ok=True);rows=[]
    for A in [27,30]:
        f=read(R/f'FREEZE_A{A}_1042.json');texts=[]
        for b in read(R/f'MODEL_A{A}_1042.json')['books']:
            p=Path(b['normalized']['path'])
            if p.is_file():assert sha(p)==b['normalized']['sha256'];s=p.read_text()
            else:
                raw=urllib.request.urlopen(b['url'],timeout=45).read();assert hashlib.sha256(raw).hexdigest()==b['raw']['sha256']
                s=normalise(strip_pg(raw),A);assert hashlib.sha256(s.encode()).hexdigest()==b['normalized']['sha256']
            texts.append(s[:b['train_end']])
        model=Model(A,texts);p=out/f'judge_A{A}.pkl.gz'
        with p.open('wb') as stream:
            with gzip.GzipFile(filename='',mode='wb',fileobj=stream,mtime=0,compresslevel=3) as z:pickle.dump(model,z,protocol=5)
        match=sha(p)==f['model']['sha256'];assert match,('frozen model reproduction mismatch',A)
        rows.append(dict(A=A,reproduced=pin(p),expected=f['model']['sha256'],exact_bytes=match))
    write(R/'REPRODUCTION1042.json',dict(status='PASS',rows=rows,original_assets_overwritten=False,
      command='/Users/vycdev/eyeloop/venv/bin/python scripts/sj1042_regenerate.py',
      future_replay='For an authorized later replay, use the same pinned Python3.12 runtime; clock is the current research-window guard. Model construction is deterministic; source and model byte hashes must agree.'))
    clock('closeout_frozen_model_reproduction_complete')
if __name__=='__main__':main()
