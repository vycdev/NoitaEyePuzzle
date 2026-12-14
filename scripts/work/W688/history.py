"""Public text only. From repository root run python3 -B scripts/work/W688/history.py."""
import hashlib
import json
import subprocess
from pathlib import Path

G = Path('generated/work_W688')
R = Path('results/work/W688')
G.mkdir(parents=True, exist_ok=True)
R.mkdir(parents=True, exist_ok=True)
API = 'https://api.github.com/repos/gummikana/poro'
RAW = 'https://raw.githubusercontent.com/gummikana/poro'
SHORT = 'b18bd501 d8290a6b fd625d35 d6b5388e 1036cad2 873a488a fa1c1e61'.split()
FILES = ['source/utils/'+x for x in ('random/random.h','random/random.cpp','vector_utils/vector_utils.h')]


def read(name, url, may_miss=False):
    path = G/name
    if not path.exists():
        r = subprocess.run(['curl','-q','-sSL','--max-filesize','750000','--max-time','35',
                            '--retry','2','--write-out','%{http_code}',url],
                           stdout=subprocess.PIPE,check=True)
        status = int(r.stdout[-3:])
        if status == 404 and may_miss:
            return None
        if status != 200:
            raise OSError((status,url,r.stdout[:100]))
        path.write_bytes(r.stdout[:-3])
    return path.read_bytes()


def pin(data):
    if data is None:
        return None
    h = hashlib.sha1(b'blob '+str(len(data)).encode()+b'\0'+data).hexdigest()
    return dict(blob=h,sha256=hashlib.sha256(data).hexdigest(),bytes=len(data))


def sources(s):
    out = {}
    for f in FILES:
        b = read(s[:8]+'_'+Path(f).name, f'{RAW}/{s}/{f}', True)
        out[f] = pin(b)
    print(s, [v['blob'][:8] if v else '-' for v in out.values()],flush=True)
    return out


if __name__ == '__main__':
    refs = {}
    for short in SHORT:
        c = json.loads(read(short+'.json',f'{API}/commits/{short}'))
        s = c['sha']
        assert s.startswith(short) and len(s)==40
        par = c['parents'][0]['sha']
        refs[s] = dict(parent=par, date=c['commit']['committer']['date'],
                       authored=c['commit']['author']['date'],tree=c['commit']['tree']['sha'],
                       changed={f['filename']:f['sha'] for f in c['files'] if f['filename'] in FILES})
        print(s,par,refs[s]['date'],c['commit']['message'][:160],flush=True)
    snapshots = {}
    for s, d in refs.items():
        for v in (s,d['parent']):
            if v not in snapshots:
                snapshots[v] = sources(v)
        for f,b in d['changed'].items():
            assert snapshots[s][f]['blob']==b
    link = 'https://raw.githubusercontent.com/lamia-zamia/Noita_eyes/d375c4a636961beb160977677d9aa7b39a09809b/noita_research_handoff/HANDOFF.md'
    handoff = pin(read('handoff.md',link,True))
    (R/'source.json').write_text(json.dumps(dict(refs=refs,files=snapshots,handoff=handoff,
                           community_url=link,raw=RAW,api=API),indent=2)+'\n')
