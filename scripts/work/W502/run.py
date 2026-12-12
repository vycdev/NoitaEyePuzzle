"""Run from repository root with python3 -B. See WORK_W502 for protocol."""
import hashlib
import json
import random
import subprocess
import sys
import time
from collections import Counter, defaultdict
from pathlib import Path
from itertools import product

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'W346'))
from controls import (ROOT,PANELS,NAMES,load_corpus,load_atlas,protected_positions,
                      free_intervals,no_doubles)

OUT=ROOT/'results/work/W502'
BULK=ROOT/'generated/work_W502'
LENS=(98,102,117,101,136,123,118,119,113)
M=protected_positions(list(map(range,LENS)),load_atlas()[0])
RUNS=[free_intervals(n,m) for n,m in zip(LENS,M)]
FREE=[[i for a,b in runs for i in range(a,b)] for runs in RUNS]
EDGES=[[i for a,b in runs for i in range(a,b-1)] for runs in RUNS]
BASE=list(range(83))

def rng(arm,i):
    return random.Random(int.from_bytes(hashlib.sha256(f'W502|{arm}|{i}'.encode()).digest(),'big'))

def load():
    bodies=load_corpus()
    assert tuple(map(len,bodies))==LENS
    data=json.loads((ROOT/'data/derived/messages.json').read_text())['messages']
    for name,row in zip(NAMES,bodies):
        msg=data[name]
        cells=[]
        for a,b in zip(msg['rows'][::2],msg['rows'][1::2]):
            assert len(a)+len(b) in (2*len(a),2*len(a)-1)
            for i in range(0,len(a),3):
                chunk=a[i:i+3]+b[i:i+3][::-1]
                if len(chunk)==6:
                    x,y,z,u,v,w=chunk
                    cells.extend([25*x+5*y+w,25*u+5*v+z])
                else:
                    x,y,w=chunk
                    cells.append(25*x+5*y+w)
        assert cells==msg['values'] and tuple(cells[1:])==row
    chart=sorted(set().union(*map(set,bodies)))
    return chart,[bytes(chart.index(v) for v in row) for row in bodies]

def packet(rows):
    return b'\xfe'.join(b'\xfd'.join(bytes(row[a:b]) for a,b in runs)
                         for row,runs in zip(rows,RUNS))+b'\xff'

def score(packets):
    lines=subprocess.check_output([str(BULK/'merge')],input=b''.join(packets)).splitlines()
    assert len(lines)==len(packets)
    return [list(map(int,l.split())) for l in lines]

def replay(blob):
    # Dict of starts -> (end, ID) in original coordinates. Greedy independent sets
    # found right-to-left for scoring, left-to-right for actually rewriting.
    words=[(i,) for i in BASE]
    parts=blob[:-1].split(b'\xfe')
    spans=[{i:(i+1,t) for i,t in enumerate(row) if t!=253} for row in parts]
    result=[0,0,0]
    for token in range(83,99):
        cand=defaultdict(lambda:defaultdict(list))
        for j,s in enumerate(spans):
            for i,(k,t) in s.items():
                if k in s:
                    end,u=s[k]
                    cand[t,u][j].append((i,end))
        def count(intervals):
            stop=10**9
            n=0
            for i,e in sorted(intervals,reverse=True):
                if e<=stop:
                    n+=1
                    stop=i
            return n
        options=[]
        for (x,y),by in cand.items():
            train=[count(v) for j,v in by.items() if j<6]
            if len(train)>=2:
                options.append((-sum(train),words[x]+words[y],words[x],words[y],x,y))
        if not options:
            break
        _,w,_,_,x,y=min(options)
        words.append(w)
        freq=[0]*9
        for j,intervals in cand[x,y].items():
            s=spans[j]
            for i,e in sorted(intervals):
                if i not in s: continue
                k,t=s[i]
                assert t==x and s.pop(k)==(e,y) and tuple(parts[j][i:e])==w
                s[i]=(e,token)
                freq[j]+=1
            assert freq[j]==count(intervals)
        result.extend([x,y,*freq])
        used=sum(n>0 for n in freq[6:])
        result[1]+=used>0
        result[2]+=used>=2
    result[0]=sum(len(p)-p.count(253)-len(s) for p,s in zip(parts[6:],spans[6:]))
    for p,s in zip(parts,spans):
        assert bytes(v for i in sorted(s) for v in words[s[i][1]])==p.replace(b'\xfd',b'')
    return result

def tiny():
    cases=[]
    for n in range(1,8):
        for v in product([0,1,253],repeat=n):
            row=bytes(v)
            cases.append(b'\xfe'.join([row,row[::-1],row,b'',b'',b'',row,row[::-1],row])+b'\xff')
    for blob,line in zip(cases,score(cases)):
        assert replay(blob)==line
    good=b'\xfe'.join([bytes([1,2])]*9)+b'\xff'
    broken=good.replace(bytes([1,2]),bytes([1,253,2]))
    assert [l[:3] for l in score([good,broken])]==[[3,1,1],[0,0,0]]
    return len(cases)+2

def plants(r,lead,shared):
    def pairs():
        labels=r.sample(BASE,8)
        return list(zip(labels[::2],labels[1::2]))
    common=pairs() if shared else None
    rows=[]
    sites=[]
    for n,edges in zip(LENS,EDGES):
        targets=common or pairs()
        for attempt in range(10000):
            starts=[]
            for i in r.sample(edges,len(edges)):
                if all(abs(i-j)>1 for j in starts):
                    starts.append(i)
                if len(starts)==8: break
            if len(starts)==8: break
        else: raise RuntimeError('plant cap')
        copies=targets*2
        r.shuffle(copies)
        fixed={0:lead}
        for i,(a,b) in zip(starts,copies):
            fixed[i]=a
            fixed[i+1]=b
        row=bytearray()
        for i in range(n):
            if i in fixed:
                row.append(fixed[i])
            else:
                v=r.randrange(83)
                while v in (row[-1],fixed.get(i+1)):
                    v=r.randrange(83)
                row.append(v)
        assert len(fixed)==17 and no_doubles(row)
        assert Counter(tuple(row[i:i+2]) for i in starts)==Counter(targets*2)
        rows.append(bytes(row))
        sites.append(sorted(starts))
    return rows,sites

def shuffle(rows,r):
    out=[]
    for row,free in zip(rows,FREE):
        v=[row[i] for i in free]
        q=bytearray(row)
        while True:
            r.shuffle(v)
            for i,t in zip(free,v): q[i]=t
            if no_doubles(q): break
        out.append(bytes(q))
    return out

def rename(rows,r):
    return [row.translate(bytes(r.sample(BASE,83))+bytes(173)) for row in rows]

def audit(rows,other,arm):
    for row,q,m in zip(rows,other,M):
        assert no_doubles(q)
        if arm=='N':
            assert sorted(q)==sorted(row) and all(q[i]==row[i] for i in m)
        else:
            assert len(set(zip(row,q)))==len(set(row))==len(set(q))

def holm(p):
    order=sorted(range(len(p)),key=p.__getitem__)
    adj=p.copy()
    last=0
    for i,k in enumerate(order):
        last=adj[k]=min(1,max(last,(len(p)-i)*p[k]))
    return adj

def test(rows,name):
    obs=score([packet(rows)])[0]
    assert obs==replay(packet(rows))
    hist={}
    p=[]
    for arm,fn in [('N',shuffle),('R',rename)]:
        batch=[]
        for i in range(999):
            q=fn(rows,rng(name+'-'+arm,i))
            audit(rows,q,arm)
            batch.append(packet(q))
        records=score(batch)
        for k in (0,499,998):
            assert records[k]==replay(batch[k])
        p.append((1+sum(line[0]>=obs[0] for line in records))/1000)
        hist[arm]=[sorted(Counter(line[k] for line in records).items()) for k in range(3)]
    adj=holm(p)
    return dict(name=name,obs=obs[:3],trace=[obs[i:i+11] for i in range(3,len(obs),11)],
                hist=hist,p=p,holm=adj,call=max(adj)<=.05 and obs[2]>=3)

def save(file,data):
    (OUT/file).write_text(json.dumps(data,separators=(',',':'))+'\n')

def main():
    start=time.monotonic()
    chart,eyes=load()
    info=dict(chart=chart,runs=RUNS,tiny=tiny())
    print('checks',info,flush=True)
    records=[]
    for arm in ['pos','neg']:
        for i in range(24):
            rows,sites=plants(rng(arm,i),chart.index(66),arm=='pos')
            rec=test(rows,arm+str(i))
            records.append(dict(rec,sites=sites))
        info[arm]=sum(t['call'] for t in records[-24:])
        print(arm,info[arm],time.monotonic()-start,flush=True)
    save('controls.json',records)
    info['calibrated']=info['pos']>=18 and info['neg']<=2
    info['eye']=test(eyes,'eye')
    info['seconds']=time.monotonic()-start
    print(info['eye'],info['seconds'])
    save('primary.json',info)

if __name__=='__main__': main()
