"""Anonymous public text, only pinned ancestry. Run from repository root with -B."""
import hashlib
import json
from pathlib import Path
import subprocess
import time

G = Path('generated/work_W712')
R = Path('results/work/W712')
OA = Path('results/outside_asr_1347_20261117')
NAMES = ['CardCreator','card-creator','MemoBinTester','CardBackGenerator']
CUT = '2020-11-01T00:00:00Z'
API = 'https://api.github.com/repos/gummikana/'
RAW = 'https://raw.githubusercontent.com/gummikana/'
heads = {r['repo'].split('/')[1]:r['head'] for r in
         json.loads((OA/'semantic_review.json').read_text())['ordinary_repositories']}
G.mkdir(exist_ok=True,parents=True)
R.mkdir(exist_ok=True,parents=True)
if not (G/'.gitignore').exists():
    (G/'.gitignore').write_text('*\n')


def save(path, data):
    path.write_text(json.dumps(data,ensure_ascii=False,separators=(',',':'))+'\n')


def oid(kind, data):
    return hashlib.sha1(f'{kind} {len(data)}\0'.encode()+data).hexdigest()


def read(path,url):
    if not path.exists():
        r = subprocess.run(['curl','-q','-sSf','--max-time','35','--max-filesize',
                        '800000','--retry','2',url],stdout=subprocess.PIPE)
        if r.returncode:
            raise OSError((url, r.returncode))
        assert len(r.stdout)<=800000
        path.write_bytes(r.stdout)
    return path.read_bytes()


def history(repo):
    head = heads[repo]
    commits = json.loads(read(G/(repo+'.json'),API+repo+'/commits?sha='+head+'&per_page=100'))
    info = {c['sha']:[c['commit']['committer']['date'],c['commit']['tree']['sha'],
                      [p['sha'] for p in c['parents']]] for c in commits}
    stack,seen = [head],set()
    while stack:
        sha = stack.pop()
        if sha not in seen:
            stack.extend(info[sha][2])
            seen.add(sha)
    assert seen==set(info) and len(info)==len(commits)
    return info


def tree(repo, top):
    data = json.loads(read(G/(top+'.json'), API+repo+'/git/trees/'+top+'?recursive=1'))
    assert data['sha']==top and not data['truncated']
    bydir, trees, out = {}, {'':top}, {}
    for e in data['tree']:
        path = e['path']
        folder,_,base = path.rpartition('/')
        mode, sha = e['mode'].lstrip('0'),e['sha']
        key = base.encode() + (b'/' if e['type']=='tree' else b'')
        bydir.setdefault(folder,{})[key]=mode.encode()+b' '+base.encode()+b'\0'+bytes.fromhex(sha)
        if e['type']=='tree':
            trees[path]=sha
        else:
            assert path not in out
            out[path]=[sha,e.get('size'),mode]
    for folder, sha in trees.items():
        raw = b''.join(v for k,v in sorted(bydir.get(folder,{}).items()))
        assert oid('tree',raw)==sha
    return out


def census(repo):
    log=history(repo)
    print(repo,len(log),'commits',flush=True)
    links={}
    for c,(date,t,_) in log.items():
        if date>=CUT:
            continue
        for path,(blob,size,mode) in tree(repo,t).items():
            rec=links.setdefault((path,blob),[size,mode,[]])
            assert rec[0]==size
            rec[2].append(c)
    save(G/(repo+'.paths'),[[p,b]+v for (p,b),v in links.items()])
    print(repo,len(links),'path versions',len({b for _,b in links}),'blobs',flush=True)
    return log


if __name__=='__main__':
    start=time.monotonic()
    logs={repo:census(repo) for repo in NAMES}
    save(R/'ancestry.json',logs)
    print('elapsed',time.monotonic()-start)
