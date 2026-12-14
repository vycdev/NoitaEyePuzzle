"""Reproduce the W745 filter at W752 paths, retaining its input checks."""
import sys
import os
import json
from pathlib import Path
sys.path.insert(0,'scripts/work/W745')
import prepare745 as w
G = w.G = w.prior.G = Path('generated/work_W752')
O = w.O = w.prior.O = G/'replay' if os.getenv('W752_REPLAY')=='1' else Path('results/work/W752')
if __name__ == '__main__':
    w.split()
    for name,keys in [('rebuild',['cells','totals']),
                      ('split',['split','remaining_intervals','max_width','hashes'])]:
        got=json.loads((O/(name+'.json')).read_text())
        ref=json.loads(Path('results/work/W745/'+name+'.json').read_text())
        assert all(got[k]==ref[k] for k in keys)
    rows=(G/'order').read_text().splitlines()
    start='24 338790 338790'
    rows.remove(start)
    (G/'priority').write_text('\n'.join([start]+rows)+'\n')
