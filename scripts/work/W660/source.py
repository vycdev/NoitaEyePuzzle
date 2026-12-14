"""PG7000 verse locations, by signature with one wildcard."""
from collections import defaultdict, Counter
from pathlib import Path
import sys, hashlib, random, json, time
sys.path.insert(0,'scripts')
from work.W637.screen import verses,K
from work.W625.screen import physical,legal
from work.W648.screen import code,pair,PANELS

OUT=Path('results/work/W660')
ARMS=('exact','word')

def save(name,v):
    (OUT/(name+'.json')).write_text(json.dumps(v,ensure_ascii=False,separators=(',',':'))+'\n')

def rng(a,i):
    return random.Random(int.from_bytes(hashlib.sha256(f'W660|{a}|{i}'.encode()).digest(),'big'))

def flags(words):
    ans=''
    for c in ''.join(words):
        ans+=c.lower() if ans.endswith(c) else c
    return ans

def signatures(line):
    if len(''.join(line))>=12:
        yield 'exact',''.join(line)
        for i in range(len(line)):
            if len(''.join(line))-len(line[i])>=12:
                yield 'word',(*line[:i],None,*line[i+1:])

def roster():
    chapters=verses()
    d={i:(n,w) for n,r in enumerate(chapters,1) for i,w in r.items() if w}
    nxt={}
    for r in chapters:
        ids=[i for i in r if i in d]
        nxt.update(zip(ids,ids[1:]))
    def usable(i):
        return i in nxt and len(''.join(d[i][1]+d[nxt[i]][1]))>=20
    ix=defaultdict(list)
    for i,(r,w) in d.items():
        if r!=4 and usable(i):
            for k in signatures(w):ix[k].append(i)
    out={a:[] for a in ARMS}
    for i,(r,w) in d.items():
        if r==4 and usable(i):
            for k in signatures(w):
                for j in ix[k]:
                    if k[0]=='word' and w==d[j][1]:continue
                    if ''.join(d[nxt[i]][1])!=''.join(d[nxt[j]][1]):
                        out[k[0]].append((i,j))
    lines={i:[d[i][1],d[nxt[i]][1]] for rows in out.values() for p in rows for i in p}
    return {a:sorted(v) for a,v in out.items()},lines,d,nxt

def encode(lines,rep=0):
    words=sorted({w for x in lines.values() for row in x for w in row})
    r=rng('text',rep)
    sub={}
    for w in words:
        v=list(w)
        if rep:r.shuffle(v)
        sub[w]=''.join(v)
    return {i:tuple(flags([sub[w] for w in row]) for row in x) for i,x in lines.items()}

if __name__=='__main__':
    t=time.perf_counter()
    arms,lines,d,nxt=roster()
    print(len(d),Counter(n for n,w in d.values())[4],len(lines))
    for a,l in arms.items():
        print(a,len(l),len(set(i for i,j in l)),len(set(j for i,j in l)),len(set(d[j][0] for i,j in l)),l[:4])
    save('pairs',dict(hash=hashlib.sha256(K.read_bytes()).hexdigest(),arms=arms,
                      locations={i:[d[i][0],nxt[i]] for i in sorted(lines)},seconds=time.perf_counter()-t))
