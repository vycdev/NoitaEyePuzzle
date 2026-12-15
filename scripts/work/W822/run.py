"""Run controls, comparisons, then the two checked menus. Run from repository root."""
import math
import subprocess
import time
from collections import Counter
from prepare import GEN, KEYWORDS, core, save, sha


def run(packet,remaining):
    start = time.monotonic()
    blob = subprocess.check_output(['./screen',str(packet),*map(str,remaining)],cwd=GEN)
    lines = (GEN/'counts.txt').read_text().splitlines()
    info = dict(packet=packet,matched_bytes=len(blob),sha256=sha(blob))
    groups = {}
    read = []
    for line in lines:
        kind,*rest = line.split()
        if kind=='counts':
            info['prefix'] = dict(zip(('visits','splits','leaves','forward_replays'),map(int,rest)))
        elif kind=='cpu':
            info['cpu'] = list(map(float,rest))
            for i,t in enumerate(info['cpu']):
                remaining[i] -= t
                assert remaining[i]>0
        elif kind=='read':
            w,rev,b,frame,k,layout,panel,*ranks = map(int,rest)
            abc = core.alphabet(27 if layout<2 else 30,KEYWORDS[k])
            text = ''.join(abc[j] for j in ranks)
            print('READ',packet,w,rev,b,frame,k,layout,panel,text,flush=True)
            read.append([w,rev,b,frame,k,layout,panel,text])
        else:
            n,e1,all_,bars = map(int,rest[:4])
            h = {int(t):int(k) for item in rest[4:] for t,k in [item.split('=')]}
            assert sum(h.values()) == n and h.get(0,0) == all_
            if kind.startswith('literal/'):
                groups[kind] = dict(n=n,complete=all_,bars=bars,first=h)
            else:
                groups[kind] = dict(n=n,e1=e1,all=all_,bars=bars,first=h)
    settings = 167*8
    split = 2*settings*32*9
    stride = 8*2049
    assert len(blob)==split+settings*stride
    assert len(read) == blob[1:split:2].count(255)
    assert sum(row['n'] for name,row in groups.items() if name.startswith('length/')) == 2046*settings
    assert sum(row['n'] for name,row in groups.items() if name.startswith('literal/')) == 32*9*settings
    # Alternative period test. Collect all duplicate 82-slot sequences, and
    # require the same first conflicts and slot identities, including long keys.
    unique = {}
    roots = Counter()
    duplicates = []
    for j in range(2049):
        L = int(math.log2(j+2))
        if j<2046:
            word = tuple((j+2-(1<<L))>>i&1 for i in range(L))
        else:
            word = tuple(ord(c)%2 for c in KEYWORDS[5+j-2046])
            L = len(word)
        seq = (word*82)[:82]
        u,p = unique.setdefault(seq,(j,L))
        if u!=j:
            duplicates.append((u*8,j*8))
        if j<2046:
            roots[L,p] += 1
    for (L,p),count in roots.items():
        assert groups[f'length/{L}/{p}']['n']==count*settings
    for offset in range(split,len(blob),stride):
        row = blob[offset:offset+stride]
        assert all(row[u:u+8]==row[v:v+8] for u,v in duplicates)
    info.update(unique=len(unique),read=read,wall=time.monotonic()-start)
    assert info['prefix']['forward_replays'] == sum(groups['long/'+str(i)]['e1'] for i in (5,6,7))+groups['width/37']['e1']
    print(packet,info['cpu'],len(read),{k:v for k,v in groups['width/37'].items() if k!='first'},
          max(groups['width/37']['first']),info['prefix'],flush=True)
    if packet:
        info['summary'] = {key:row for key,row in groups.items() if key.startswith(('width/','long/'))}
        info['literal'] = {k:sum((Counter(row['first']) for key,row in groups.items()
                           if key.startswith('literal/') and int(key.split('/')[1]) in keys),Counter())
                           for k,keys in [('short',range(5)),('long',range(5,8))]}
    else:
        info['groups'] = groups
    return info


if __name__=='__main__':
    s = subprocess.check_output(['./control'],cwd=GEN,text=True)
    print(s,flush=True)
    save('control',dict(rows=s.splitlines()))
    left = [600.,600.]
    controls = [run(j,left) for j in range(1,17)]
    save('comparisons',dict(packets=controls,total_cpu=[600-t for t in left]))
    eyes = run(0,[1500.,1500.])
    save('eyes',eyes)
