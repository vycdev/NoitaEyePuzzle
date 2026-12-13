"""Rebuild surrogate packets and independently audit every menu decision."""
from collections import Counter
import json,time,subprocess
import link as c
import replay
import itertools as it


def fresh(arm,i,x,words):
    r=c.rng(arm,i)
    packet=[]
    for row in x:
        y=list(row)
        if arm=='N':
            while True:
                r.shuffle(y)
                if y[0]!=c.base.HEAD and not any(u==v for u,v in zip(y,y[1:])):break
        packet.append(y)
    if arm=='text':
        d={}
        for w in dict.fromkeys(words[0]+words[1]):
            z=list(w); r.shuffle(z)
            d[w]=''.join(z)
        words=[[d[w] for w in seq] for seq in words]
    if arm=='order':
        forms=[]
        for w,l in zip(words,[4,0]):
            y=w[:l]+w[l+1:]
            r.shuffle(y)
            forms.append(y[:l]+[w[l]]+y[l:])
        words=forms
    menu=[]
    for width in (1,2):
        a,f=replay.split(' '.join(words[0]),4,width)
        b,g=replay.split(' '.join(words[1]),0,width)
        if len(set(j for _,j in replay.edges(a,b,f,g)))<4:continue
        seq=list(map(tuple,a+b))
        types=list(dict.fromkeys(seq))
        menu.append([len(a),len(seq),len(types)]+[types.index(v) for v in seq])
    return [len(menu)]+list(it.chain.from_iterable([len(y)]+y for y in packet))+list(it.chain.from_iterable(menu))


def run():
    start=time.monotonic()
    proc=subprocess.Popen(['generated/work_W621/paths'],stdin=subprocess.PIPE,stdout=subprocess.PIPE,text=True)
    words=c.source();rows=c.base.eyes()
    data={}
    for arm in ['N','text','order']:
        records=json.loads((c.OUT/f'null_{arm}.json').read_text())['records']
        stats=Counter()
        for i,(m,goal,_,_) in enumerate(records,1):
            packet=fresh(arm,i,rows,words)
            assert m==packet[0]
            proc.stdin.write(' '.join(map(str,[goal]+packet))+'\n');proc.stdin.flush()
            tests,hits,nodes=map(int,proc.stdout.readline().split())
            assert tests==(1 if goal>=0 else m*72)
            assert hits==int(goal>=0),(arm,i,goal)
            stats.update(tests=tests,hits=hits,nodes=nodes)
            if i%100==0:print(arm,i,time.monotonic()-start,flush=True)
        data[arm]=stats
    proc.stdin.close();assert proc.wait()==0
    data['seconds']=time.monotonic()-start
    print(data)
    (c.OUT/'paths.json').write_text(json.dumps(data,indent=1)+'\n')


if __name__=='__main__':run()
