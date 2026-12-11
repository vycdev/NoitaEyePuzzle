"""Load only named definitions, without running historical campaigns or SAT imports."""
import ast, ctypes, json, os, random, re, subprocess, sys, unicodedata
from collections import defaultdict, deque
from hashlib import sha256
from itertools import product
from pathlib import Path
from random import Random

ROOT = Path.cwd()
WORK = ROOT / 'generated/work_W461'
OUT = ROOT / 'results/work/W461'
WORK.mkdir(exist_ok=True, parents=True)
OUT.mkdir(exist_ok=True, parents=True)
os.environ.update(TMPDIR=str(WORK), CLANG_MODULE_CACHE_PATH=str(WORK/'modules'))
sys.path.insert(0,str(ROOT/'scripts'))
from fs1883_geometry import Detector as HistoricalDetector, forks, scan, LENGTHS as L

N, A = 83, 27
SITES = range(A)
IDENTITY = list(range(N))
pins = {}

def load(name, names):
    p = Path('scripts')/(name+'.py')
    pins[str(p)] = sha256(p.read_bytes()).hexdigest()
    tree = ast.parse(p.read_text())
    tree.body = [f for f in tree.body if isinstance(f,(ast.FunctionDef,ast.ClassDef))
                 and f.name in names.split()]
    assert len(tree.body) == len(names.split())
    exec(compile(tree,str(p),'exec'),globals())

load('jp1746_model','Components')
load('wj1969_windows','Detector equalities agrees project')
load('wl2011_model','opening_states arrows closure_conflict check_closure_proof')
load('wi2013_model','aligned_pairs first_conflict law_free coordinates trim_window choose_trim')
load('eg1279_generator','tree_source')
load('cz1759_sources','normalize')
load('nj1775_run','parse_body')
load('nj1775_model','separated marked_bank bank')
load('ss1942_inputs','derive')
load('cd1917_intake','encode')
load('fm1577_common','decrypt')
for filename in ('scripts/fs1883_geometry.py','scripts/eg1279_detect.cpp'):
    pins[filename] = sha256(Path(filename).read_bytes()).hexdigest()

def lcp(a,b):
    return next((i for i,(x,y) in enumerate(zip(a,b)) if x!=y),min(len(a),len(b)))

def ties(ws):
    return set(e for w in ws for e in coordinates(w))

def geometry():
    hist=json.loads(Path('results/windowimply_2013_20261128/STAGE0.json').read_text())
    fix=json.loads(Path('results/fixsize_2041_20261128/STAGE0.json').read_text())
    layout=hist['layout']
    assert layout['lengths']==list(L) and layout['n']==83
    w=[[a,s,b,t,x['width']] for x in fix['windows'] for a,b in [x['bodies']]
       for s,t in [x['starts']]]
    assert w==layout['windows'] and len(w)==18 and len(ties(w))==246
    assert sum(x[-1] for x in w)==281
    for step in reversed(hist['extra_removals']):
        after=ties(w)
        for cut in step['removed_occurrences']:
            i=cut['window']-1
            es=sorted(coordinates(w[i])+list(map(tuple,cut['pairs'])))
            w[i]=[*es[0],len(es)]
            assert coordinates(w[i])==es
        assert ties(w)-after==set(map(tuple,step['lost_unique_pairs']))
    assert len(ties(w))==269
    full=[[a,s-4,b,t-4,n+8] for a,s,b,t,n in w]
    assert len(ties(full))==365 and full==sorted(full)
    assert [x[-1] for x in full]==[x['width'] for x in hist['original_audit']['windows']]
    return full,list(map(tuple,layout['opening_pairs'])),layout['opening_tree']

FULL, PAIRS, NODES = geometry()

def corpus(lang):
    path=Path('data/reference_texts/kalevala_'+{'EN':'english_pg5186','FI':'finnish_pg7000'}[lang]+'.txt')
    pins[str(path)]=sha256(path.read_bytes()).hexdigest()
    body=parse_body(path.read_text(encoding='utf-8-sig'))[1]
    return ['abcdefghijklmnopqrstuvwxyz '.index(c) for c in body[len(body)//4:3*len(body)//4]]

def key(seed):
    # ss1942_inputs.frozen_key Separator16, no strict zip on Python 3.9
    sites=bank('no-adjacent',derive(seed,'plant/bank'))
    rng=Random(derive(seed,'plant/move'))
    q=rng.sample(range(N),N)
    support=rng.sample(range(N),16)
    while True:
        targets=rng.sample(support,16)
        if all(a!=b for a,b in zip(support,targets)):
            break
    move=IDENTITY[:]
    for a,b in zip(support,targets):
        move[a]=b
    return sites,q,[IDENTITY]*26+[move]

def graph_copy(base, windows):
    graph=defaultdict(set)
    for i,s,j,t,n in windows:
        for x,y in zip(range(s,s+n),range(t,t+n)):
            graph[i,x].add((j,y))
            graph[j,y].add((i,x))
    seen=set()
    out=[r[:] for r in base]
    for v in sorted(graph):
        if v in seen: continue
        queue=[v]
        while queue:
            node=queue.pop()
            if node in seen: continue
            seen.add(node)
            i,t=node
            out[i][t]=base[v[0]][v[1]]
            queue.extend(graph[node]-seen)
    return out

def legal(c):
    return (set(sum(c,[]))==set(range(83)) and forks(c)==PAIRS and
            all(a!=b for row in c for a,b in zip(row,row[1:])))

def twins(book,master,windows=FULL):
    base,offsets=tree_source(book,derive(master,'source'),'P')
    plant=project(base,windows)
    assert graph_copy(base,windows)==plant
    assert forks(plant)==forks(base)==PAIRS
    for attempt in range(10000):
        k=key(master+100000*attempt)
        codes=[encode(*k,x) for x in (plant,base)]
        if all(map(legal,codes)):
            for c,x in zip(codes,(plant,base)):
                assert decrypt(c,k[1],k[2],k[0])==x
                assert tuple(map(len,c))==L
            for i,j,d in PAIRS:
                for m in (i,j):
                    assert codes[0][m][:d]==codes[1][m][:d]
            return attempt,offsets,[(codes[0],plant,windows),(codes[1],base,[])]
    raise RuntimeError(master)
