"""Publish checksums for reproduction. Never scan outside W821-owned outputs."""
from pathlib import Path
import hashlib
import json
import subprocess
import sys

here = Path(__file__).resolve().parent
gen = Path('generated/work_W821')
out = Path('results/work/W821')
sources = ['scripts/work/'+p for p in [
    'W709/w709lib.py','W720/w720lib.py','W721/w721lib.py',
    'W756/w756lib.py','W756/eyes.py','W756/plants.py','W790/inputs.py',
    'W790/controls.py','W790/common.h','W790/rows.cpp','W790/segments.cpp','W790/audit.py']]
inputs = ['results/work/W671/deck.json','results/work/W756/split.json',
          'data/derived/messages.json','data/derived/trigrams.csv',
          'data/reference_texts/kalevala_finnish_pg7000.txt',
          'data/reference_texts/kalevala_english_pg5186.txt']
files = ['account','eyes_inputs','eyes_literal','eyes_rows','eyes_run','eyes_segments',
         'forks','free_null_rows','free_null_segments','free_run','free_second_rows',
         'free_second_segments','free_tests','free_third_rows','free_third_segments',
         'histories','joins','null_inputs','null_literal','null_rows','null_run',
         'null_segments','practice_rows','practice_segments','rankbound','replay',
         'returns','splits','tiny']
bulk = [gen/k for k in ('rows','segments','free_rows','free_segments')]
bulk += [p/f for p in [gen,gen/'forest'] for f in ('common.h','rows.cpp','segments.cpp')]
bulk += [gen/'in'/Path(item).name for item in inputs if not item.endswith('split.json')]


def info(p):
    data = p.read_bytes()
    return dict(bytes=len(data),sha256=hashlib.sha256(data).hexdigest())


paths = sorted([Path(p) for p in inputs+sources]+bulk+[p.relative_to(Path.cwd()) for p in here.glob('*.py')]
               +[out/(f+'.json') for f in files])
data = {str(p):info(p) for p in paths}
manifest = dict(files=data,python=sys.version,compiler=subprocess.check_output(
    ['c++','--version'],text=True).splitlines()[0])
(out/'manifest.json').write_text(json.dumps(manifest,indent=2,sort_keys=True)+'\n')
sizes = [(out/(f+'.json')).stat().st_size for f in files+['manifest']]
print('results',len(sizes),'total',sum(sizes),'max',max(sizes))
assert max(sizes)<2**20 and sum(sizes)<5*2**20
