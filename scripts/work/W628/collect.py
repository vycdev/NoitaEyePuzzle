"""Consolidate verified cuts and a reproducible upper plan."""
from main import *

def collect(frame,allocation):
    bans=json.loads((TMP/f'{frame}_sets.json').read_text())
    plan=json.loads((TMP/f'{frame}_move_{allocation}.json').read_text())
    (OUT/f'{frame}_joint.json').write_text(json.dumps(dict(bans=bans,allocation=plan),separators=(',',':'))+'\n')

if __name__=='__main__':
    collect('body',sys.argv[1])
    collect('payload',sys.argv[2])
