"""Recompute the changed runos of the deterministic extensions only.

All scans reset at a runo. Check byte identity of the other runos, queries
and control inputs and replace just the two affected result blocks. The
primary C scan and every randomized copy are always regenerated in full.
"""
from test import *

prior=B.parent
assert not legacy
ids=(23,49)
def parts(path):
    lines=path.read_bytes().splitlines(keepends=True)
    # vowel chart + nine queries + control count + 48 triples
    header=lines[:155];j=len(header)
    assert int(header[10])==48
    blocks=[]
    for r in range(100):
        end=j+1+int(lines[j])
        blocks.append(b''.join(lines[j:end]));j=end
    assert len(lines)-j==99
    return b''.join(header),blocks,lines[j:]
u,a,w=parts(prior/'cases')
v,b,z=parts(B/'cases')
assert u==v and w==z and tuple(i for i in range(100) if a[i]!=b[i])==ids
(B/'delta').write_bytes(v+b[23]+b[49])
nine='switch rotate recheck merge mergecheck distance split'.split()
def index(name,line):
    x,y=map(int,line.split()[:2])
    return x*50+y-1 if name in nine else x
def readblocks(name,path):
    blocks=[[] for _ in range(100)]
    for line in path.read_bytes().splitlines(keepends=True):blocks[index(name,line)].append(line)
    return list(map(b''.join,blocks))

sources={'verify':'refine','enumerate':'classes','gridverify':'classgrid','localcheck':'local'}
parents={'verify':'splitcheck','refine':'splitcheck','gridverify':'classes','classgrid':'classes','localcheck':'classgrid','local':'classgrid'}
src=Path('scripts/work/W618')
for name in nine+'splitcheck refine verify classes enumerate classgrid gridverify local localcheck free freecheck'.split():
    code=(src/(sources.get(name,name)+'.cpp')).read_text()
    old='for(int r=0;r<100;r++)'
    assert code.count(old)==1
    code=code.replace(old,'for(int r : {23,49})')
    opts=['-DCHECK'] if name in ('verify','gridverify','localcheck') else ['-DENUMERATE'] if name=='enumerate' else []
    subprocess.run(['clang++','-std=c++17','-O3',*opts,'-I',src,'-x','c++','-','-o',B/('delta_'+name)],input=code.encode(),check=True)
    argv=[B/('delta_'+name)]
    if name in parents:argv.append(B/(parents[name]+'.delta'))
    with (B/'delta').open('rb') as f,(B/(name+'.delta')).open('wb') as g:
        subprocess.run(argv,stdin=f,stdout=g,check=True)
    original=readblocks(name,prior/(name+'.out'))
    updated=readblocks(name,B/(name+'.delta'))
    assert all(not block for i,block in enumerate(updated) if i not in ids)
    for i in ids:original[i]=updated[i]
    (B/(name+'.out')).write_bytes(b''.join(original))
    print(name,flush=True)
