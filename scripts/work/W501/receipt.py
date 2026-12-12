"""Generate compact manifest and call summaries after run.sh."""
import hashlib, json
from pathlib import Path
from source import BOOK, OUT, TMP
from check import stats
import platform

def fingerprint(path):
    b = path.read_bytes()
    return dict(bytes=len(b),sha256=hashlib.sha256(b).hexdigest())

def run():
    data = {}
    for stem in ('plants','late','eye','late_eye','forced_known','forced_primary','forced_late','matched','late_matched'):
        d = {}
        for arm,a in stats(stem,False).items():
            d[arm] = dict(packets=len(a),calls=[i for i,x in enumerate(a) if x['call']],
                          complete=sum(len(x['picked'])==6 for x in a),
                          eligible=sum(x['te'][0]>=10 for x in a),
                          attempts=sum(x['attempts'] for x in a),
                          worst=max(x['worst'] for x in a),
                          valid_nulls=sum(x['valid'] for x in a))
        data[stem] = d
    paths = [TMP/x for x in ('plants.in','eye.in','forced.in','matched.in','tiny.txt')]
    paths += [Path('data/derived')/x for x in ('messages.json','trigrams.csv')]
    paths += [Path('data/reference_texts/kalevala_'+name+'.txt') for name in BOOK.values()]
    paths += [Path('results/eye_passage_context_atlas_20261029/ATLAS.json')]
    receipt = dict(command='bash scripts/work/W501/run.sh',python=platform.python_version(),
                   files={str(p):fingerprint(p) for p in paths},scores=data)
    (OUT/'receipt.json').write_text(json.dumps(receipt,indent=2)+'\n')

if __name__=='__main__':
    run()
