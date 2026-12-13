import link as c
import json,time,subprocess,sys
from collections import Counter


def reorder(words,i):
    r=c.rng('order',i)
    out=[]
    for v,l in zip(words,[4,0]):
        w=v[:]
        z=w.pop(l)
        r.shuffle(w); w.insert(l,z)
        out.append(w)
    return out


def make(name,i,x,words):
    if name=='N':x=c.shuffled(x,i)
    if name=='text':words=c.scrambled(words,i)
    if name=='order':words=reorder(words,i)
    m=[(a,b) for a,b in c.menu(words) if len(c.transfers(a,b)['outside'])>=4]
    data=[len(m)]
    for row in x:data.extend([len(row)]+row)
    for (s,_),(t,_) in m:
        u=sorted(set(s+t))
        data.extend([len(s),len(s+t),len(u)]+[u.index(v) for v in s+t])
    return ' '.join(map(str,data))+'\n',x,m


def run(name):
    start=time.monotonic()
    x=c.base.eyes();words=c.source()
    args=['generated/work_W621/null']+(['defer'] if name=='text' else [])
    proc=subprocess.Popen(args,stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True)
    records=[]
    for i in range(1000):
        line,_,m=make(name if i else 'original',i,x,words)
        proc.stdin.write(line);proc.stdin.flush()
        hit,n,tests=map(int,proc.stdout.readline().split())
        if i==0:assert hit==164
        else:records.append((len(m),hit,n,tests))
        if i%50==0:print(name,i,sum(z[1]>=0 for z in records),time.monotonic()-start,flush=True)
    proc.stdin.close();assert proc.wait()==0
    data=dict(records=records,hits=sum(z[1]>=0 for z in records),eligible=Counter(z[0] for z in records),
              seconds=time.monotonic()-start)
    (c.OUT/f'null_{name}.json').write_text(json.dumps(data)+'\n')
    print(name,data['hits'],data['seconds'])


if __name__=='__main__':
    for name in sys.argv[1:]:run(name)
