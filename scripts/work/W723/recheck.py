"""Isolated integration check with undefined-behaviour traps. Run after run.sh."""
import json
import subprocess
import tempfile
import time
from pathlib import Path
from boundary import GEN,OUT

# Preserve experiment receipts. The only paths relative to this second root
# are the following input links and fresh W723 output directories.
inputs=['scripts','data/derived/trigrams.csv','data/derived/messages.json','results/work/W671/deck.json']


def science(x):
    if isinstance(x,list):
        return list(map(science,x))
    if isinstance(x,dict):
        omit={'cumulative_seconds','seconds','cumulative_cpu'}
        return {k:science(v) for k,v in x.items() if k not in omit}
    return x


def main():
    before=time.perf_counter()
    with tempfile.TemporaryDirectory(dir=GEN) as td:
        root=Path(td)
        for f in inputs:
            (root/f).parent.mkdir(parents=True,exist_ok=True)
            (root/f).symlink_to(Path(f).resolve())
        subprocess.run(['env','W723_TRAPS=1','sh','scripts/work/W723/run.sh'],cwd=root,check=True)
        files=sorted(p.name for p in OUT.iterdir() if p.is_file())
        assert files==sorted(p.name for p in (root/OUT).iterdir())
        for name in files:
            first,repeat=OUT/name,root/OUT/name
            if name.endswith('.json'):
                assert science(json.loads(first.read_text()))==science(json.loads(repeat.read_text())),name
            else:
                assert first.read_bytes()==repeat.read_bytes(),name
        print('Trapped build reproduced all scientific fields in',len(files),'receipts in',
              time.perf_counter()-before,'seconds')


if __name__=='__main__':
    main()
