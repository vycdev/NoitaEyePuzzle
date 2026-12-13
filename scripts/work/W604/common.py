import sys, random, json, hashlib, subprocess
from pathlib import Path
from collections import Counter
ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / 'results/work/W604'
TMP = ROOT / 'generated/work_W604'
sys.path.insert(0,str(ROOT / 'scripts/work/W117'))
from screen import read_eyes, PANELS, NAMES

def seed(arm,i):
    return int.from_bytes(hashlib.sha256(f'W604|{arm}|{i}'.encode()).digest(),'big')

def legal(row):
    return row[0]!=66 and all(a!=b for a,b in zip(row,row[1:]))

def eyes():
    a,b,pins=read_eyes()
    packets=json.loads((ROOT/'data/derived/messages.json').read_text())['messages']
    assert all(tuple(packets[name]['values'][1:])==a[label] for name,label in zip(NAMES,PANELS))
    ranks=sorted(set().union(*a.values()))
    assert len(ranks)==83 and a==b
    rows=[tuple(map(ranks.index,a[k])) for k in PANELS]
    assert all(r[0]==66 and legal(r[1:]) for r in rows)
    return [r[1:] for r in rows],pins

def shuffled(rows,i):
    rng=random.Random(seed('N',i))
    out=[]
    for row in rows:
        a=list(row)
        while True:
            rng.shuffle(a)
            if legal(a): break
        out.append(tuple(a))
    return out

def pooled(rows,arm,n):
    bag=sum((list(r) for r in rows),[])
    heads=[int(i==0) for r in rows for i in range(len(r))]
    data=[len(bag),n,*bag,*heads]
    for i in range(n):
        s=seed(arm,i)
        data.extend((s>>b)&0xffffffff for b in range(224,-1,-32))
    result=subprocess.check_output([TMP/'pool'],input=' '.join(map(str,data)),text=True)
    lines=result.splitlines()
    assert len(lines)==n
    for line in lines:
        attempts,*vals=map(int,line.split())
        assert Counter(vals)==Counter(bag)
        out=[]
        for r in rows:
            out.append(tuple(vals[:len(r)]))
            vals=vals[len(r):]
        assert all(map(legal,out))
        yield attempts,out
