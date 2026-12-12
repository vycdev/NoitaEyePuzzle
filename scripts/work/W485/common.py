"""W461 adapter. All writes redirected before executing any definitions."""
import ast, json, random, re, sys, time, types
from collections import Counter, defaultdict
from hashlib import sha256
from pathlib import Path
from statistics import mean

BASE=20261203485
OLD=Path('scripts/work/W461')
s=types.ModuleType('w461')
src=(OLD/'source.py').read_text()
assert src.count('work_W461')==1 and src.count('work/W461')==1
exec(compile(src.replace('work_W461','work_W485').replace('work/W461','work/W485'),
             str(OLD/'source.py'),'exec'),vars(s))
WORK,OUT=s.WORK,s.OUT
sys.path.append(str(OLD))
import replay
for name in ['source.py','replay.py','audit.py','distance.cpp']:
    p=OLD/name
    s.pins[str(p)]=sha256(p.read_bytes()).hexdigest()
tree=ast.parse((OLD/'audit.py').read_text())
tree.body=[x for x in tree.body if isinstance(x,ast.FunctionDef)
           and x.name in ('distance_detector','restore','circular')]
import subprocess
from ctypes import CDLL,c_int
from random import Random
exec(compile(tree,str(OLD/'audit.py'),'exec'))

def save(path,data):
    path.write_text(json.dumps(data,separators=(',',':'),allow_nan=False)+'\n')
    return dict(bytes=path.stat().st_size,sha256=sha256(path.read_bytes()).hexdigest())

def read(path):
    return json.loads(path.read_text())

def rng(arm,case):
    return Random(int(sha256(f'W485|{arm}|{case}'.encode()).hexdigest(),16))

def book(lang):
    path=Path('data/reference_texts/kalevala_'+dict(EN='english_pg5186',FI='finnish_pg7000')[lang]+'.txt')
    s.pins[str(path)]=sha256(path.read_bytes()).hexdigest()
    runs=re.split(r'(?m)^(?:RUNE [IVXL]+\.| +\w+ runo) *$',path.read_text('utf-8-sig'))[1:]
    assert len(runs)==50
    runs[-1]=runs[-1].split('GLOSSARY' if lang=='EN' else '*** END OF')[0]
    if lang=='EN':
        runs=[r.strip().split('\n',1)[1] for r in runs]
    text=s.normalize(' '.join(runs))
    return ['abcdefghijklmnopqrstuvwxyz '.index(c) for c in text[len(text)//4:3*len(text)//4]]

def margin(raw):
    return [[i,x+4,j,y+4,n-8] for i,x,j,y,n in raw]

def direct(c,w):
    packet=dict(glyphs=c,n=83,lengths=s.L,opening_pairs=s.PAIRS)
    steps=0
    while replay.direct([s.coordinates(v) for v in w],c):
        trial,step=s.choose_trim(packet,w)
        replay.adjudicate(w,c,s.PAIRS,step,trial)
        w=trial
        steps+=1
    groups=defaultdict(dict)
    for i,x,j,y in s.ties(w):
        groups[i,j,y-x][x]=(c[i][x],c[j][y])
    assert not any(s.first_conflict([g[x] for x in sorted(g)]) for g in groups.values())
    return s.ties(w),steps

def structure(raw):
    spans=defaultdict(list)
    for i,x,j,y,n in margin(raw):
        for d in range(n):
            spans[i,x+d,j,y+d].append((n+8,min(d,n-1-d)))
    return spans

def stratum(pair):
    width,depth=pair
    return 2*((width>=30)+(width>=35))+(depth>=4)

def paths(edges):
    # Materialize a separate graph without each queried block.
    pairs=defaultdict(list)
    for e in edges:
        pairs[e[0],e[2]].append(e)
    scores={}
    for pair,queries in pairs.items():
        neighbors=defaultdict(set)
        for block,rows in pairs.items():
            if block==pair: continue
            for i,x,j,y in rows:
                neighbors[i,x].add((j,y))
                neighbors[j,y].add((i,x))
        for i,x,j,y in queries:
            scores[i,x,j,y]=len({k for k,t in neighbors[i,x]&neighbors[j,y]})
    return scores

def boolean(edges):
    # Boolean block rows as packed integers. A_ik A_kj via OR of selected rows.
    a=defaultdict(int)
    for i,x,j,y in edges:
        a[i,j,x]|=1<<y
        a[j,i,y]|=1<<x
    out={}
    for i,x,j,y in edges:
        n=0
        for k in range(9):
            if k in (i,j): continue
            mask=a[i,k,x]
            prod=0
            while mask:
                bit=mask&-mask
                prod|=a[k,j,bit.bit_length()-1]
                mask-=bit
            n+=(prod>>y)&1
        out[i,x,j,y]=n
    return out

def controls():
    e=(0,0,1,1)
    left=[(0,0,2,1),(0,0,3,2),(2,1,3,2)]
    right=[(1,1,4,0),(1,1,5,0),(4,0,5,0)]
    a=left+right+[e]*3
    assert paths(a)==boolean(a)=={h:int(h!=e) for h in a}
    b=a+[(1,1,2,0),(0,0,1,0),(0,1,1,1)]
    for more,want in [([],0),([(1,1,2,1)],1),([(1,1,2,1),(0,0,2,0)],1),
                      ([(1,1,2,1),(1,1,3,2)],2)]:
        assert paths(b+more)==boolean(b+more) and paths(b+more)[e]==want

def pick(groups,scores,kept,arm,master):
    selected=set()
    ranking={}
    for st,edges in sorted(groups.items()):
        r=sorted(edges)
        rng(f'{arm}/{st}',master).shuffle(r)
        r.sort(key=scores.get,reverse=True)
        selected.update(r[:len(kept.intersection(r))])
        ranking[st]=r
    assert len(selected)==len(kept)
    return selected,ranking

def classify(text,windows):
    # Component labels are synthetic cell IDs, never plaintext labels.
    labels=[[1000*i+t for t in range(n)] for i,n in enumerate(s.L)]
    for i,j,d in s.PAIRS:
        labels[j][:d]=labels[i][:d]
    labels=s.graph_copy(labels,windows)
    planted=s.ties(windows)
    def kind(e):
        i,x,j,y=e
        if text[i][x]!=text[j][y]:
            assert e not in planted and labels[i][x]!=labels[j][y]
            return 'false'
        if e in planted: return 'direct'
        return 'forced' if labels[i][x]==labels[j][y] else 'chance'
    return kind
