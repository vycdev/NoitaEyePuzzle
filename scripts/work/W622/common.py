import csv, hashlib, random, sys
from pathlib import Path
from collections import defaultdict

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0,str(ROOT/'scripts'))
import corpus

OUT = ROOT/'results/work/W622'
TMP = ROOT/'generated/work_W622'
NAMES = 'east1 west1 east2 west2 east3 west3 east4 west4 east5'.split()
LENGTHS = [98,102,117,101,136,123,118,119,113]

def rng(arm,i):
    return random.Random(int.from_bytes(hashlib.sha256(f'W622|{arm}|{i}'.encode()).digest(),'big'))

def clean(s):
    return all(x!=y for x,y in zip(s,s[1:]))

def data():
    source = corpus.load()
    flat = defaultdict(list)
    with (ROOT/'data/derived/trigrams.csv').open() as f:
        for name,i,j,d,t,v in csv.reader(list(f)[1:]):
            flat[name].append((int(i),int(j),d,t,int(v)))
    assert set(source)==set(flat)==set(NAMES)
    bodies=[]
    for name in NAMES:
        m=source[name]
        rows=m['rows']
        assert corpus.triangles(rows)==m['trigrams']
        # Route each digit by column residue into the two three-digit numbers.
        rec=[]
        for j in range(0,len(rows),2):
            vals=defaultdict(dict)
            for side,line in enumerate(rows[j:j+2]):
                for k,v in enumerate(line):
                    tri,pos=(((0,0),(0,1),(1,2)),((0,2),(1,1),(1,0)))[side][k%3]
                    vals[2*(k//3)+tri][pos]=v
            for z in range(len(vals)):
                digits=''.join(str(vals[z][pos]) for pos in range(3))
                rec.append((len(rec),j//2,['up','down'][z%2],digits,int(digits,5)))
        assert rec==flat[name]
        assert [x[-1] for x in rec]==m['values']==[x['value'] for x in m['trigrams']]
        bodies.append(m['values'][1:])
    chart=sorted(set(sum(bodies,[])))
    assert len(chart)==83 and list(map(len,bodies))==LENGTHS
    ranked=[[chart.index(x) for x in s] for s in bodies]
    assert all(s[0]==66 and clean(s) for s in ranked)
    return ranked

def shuffle(packet,arm,i,masks=None):
    r=rng(arm,i)
    ans=[]
    for j,s in enumerate(packet):
        free=[k for k in range(1,len(s)) if masks is None or k not in masks[j]]
        u=[s[k] for k in free]
        t=s.copy()
        while True:
            r.shuffle(u)
            for k,x in zip(free,u): t[k]=x
            if clean(t): break
        assert sorted(s)==sorted(t) and t[0]==66
        ans.append(t)
    return ans

def wire(packet):
    return ''.join(' '.join(map(str,[len(s)]+s))+'\n' for s in packet)
