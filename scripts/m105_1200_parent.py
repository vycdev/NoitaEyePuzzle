"""Stricter959 matched parents: all9 first49 cells fixed, plus known block laws.

This module never reads Eye data on import. The future job supplies its packet
only after the fresh owner gate passes; selftest uses an invented glyph packet.
"""
import ast,collections,copy,ctypes as C,itertools,json,random,sys
from m105_1200_common import *
from m105_1200_stat import geometry,components
LENGTHS=[98,102,117,101,136,123,118,119,113]
OFF=[sum(LENGTHS[:i]) for i in range(9)]
OPEN=[24,24,24,5,9,5,20,20,20]
G=BULK/'assets'
def digest(x):return hashlib.sha256(json.dumps(x,separators=(',',':'),sort_keys=True).encode()).hexdigest()
def lcp(a,b):return next((i for i,(x,y) in enumerate(zip(a,b)) if x!=y),min(len(a),len(b)))
names={'pattern','equivalent','independent_blocks','masks','certificate','Hit','arr','library','native_blocks','generate'}
nodes=[n for n in ast.parse((ROOT/'scripts/efrt959_nulls.py').read_text()).body if isinstance(n,(ast.FunctionDef,ast.ClassDef)) and n.name in names]
exec(compile(ast.Module(body=nodes,type_ignores=[]),'frozen959_parent_functions','exec'),globals())
_old_masks=masks
def masks(parent,hits,extra_pairs=()):
    mask,fixed=_old_masks(parent,hits,extra_pairs)
    for b in range(9):fixed[OFF[b]:OFF[b]+49]=[1]*49
    return mask,fixed

def parents(ct,seeds):
    hits=independent_blocks(ct);assert native_blocks(ct,'938_943')==hits
    rows=[]
    for seed in seeds:
        n,c=generate(ct,seed,hits=hits)
        assert c['label']=='NULL_CERTIFIED',c
        assert all(a[:49]==b[:49] for a,b in zip(ct,n))
        rows.append(dict(ct=n,certificate=c,seed=seed))
    assert len({digest(r['ct']) for r in rows})==len(rows)
    return rows

def synthetic(seed=1200008000):
    rng=random.Random(seed);_,forks,edges=geometry();rows=[[] for _ in range(9)]
    for t in range(49):
        comp=components(9,edges[t])
        while True:
            v={r:rng.randrange(83) for r in set(comp)}
            if any(t and v[comp[b]]==rows[b][-1] for b in range(9)):continue
            if any(v[comp[a]]==v[comp[b]] for (a,b),f in forks.items() if f==t):continue
            if t in [24,25,26,27,32,33,34,35] and v[comp[0]]==v[comp[1]]:continue
            break
        for b in range(9):rows[b].append(v[comp[b]])
    for b,n in enumerate(LENGTHS):
        while len(rows[b])<n:
            x=rng.randrange(83)
            if x!=rows[b][-1]:rows[b].append(x)
    for group,starts in [([0,1,2],[54,57,60]),([3,4,5,6,7,8],[50,52,54,56,58,60])]:
        while True:
            core=[rng.randrange(83)]
            while len(core)<34:
                x=rng.randrange(83)
                if x!=core[-1]:core.append(x)
            if 34-len(set(core))>=6:break
        for b,s in zip(group,starts):
            while True:
                sigma=rng.sample(range(83),83);p=[sigma[x] for x in core]
                if rows[b][s-1]!=p[0] and rows[b][s+34]!=p[-1]:break
            rows[b][s:s+34]=p
    counts=collections.Counter(sum(rows,[]));missing=set(range(83))-set(counts)
    for x in sorted(missing):
        for t in range(100,135):
            old=rows[4][t]
            if counts[old]>1 and rows[4][t-1]!=x and rows[4][t+1]!=x:
                rows[4][t]=x;counts[old]-=1;counts[x]+=1;break
    assert set(sum(rows,[]))==set(range(83))
    assert all(a!=b for row in rows for a,b in zip(row,row[1:]))
    return rows

def selftest():
    ct=synthetic();rows=parents(ct,range(1200008100,1200008104));hits=independent_blocks(ct)
    mutant=certificate(ct,ct,list(range(83)),hits);assert mutant['label']=='NULL_BUILDER_FAULT'
    path=G/'parent_control.json';path.write_text(json.dumps(dict(ct=ct),indent=2)+'\n')
    dump('PARENT_PREFLIGHT1200',dict(utc=utc(),status='PASS',synthetic_only=True,parents=[r['certificate'] for r in rows],
                identity_mutant_caught=True,parent_input=pin(path),stronger_law='All9first49 glyphs fixed; same per-body histograms, no doubles, all83labels, exact opening forks and detector isomorphs, >=30changes; no mixing guarantee.'))
    print('PARENT_PREFLIGHT PASS',len(hits),'blocks',flush=True)
if __name__=='__main__':
    if len(sys.argv)==1:selftest()
    else:
        inp=json.loads(Path(sys.argv[1]).read_text());out=parents(inp['ct'],inp['seeds'])
        Path(sys.argv[2]).write_text(json.dumps(out,indent=2)+'\n')
