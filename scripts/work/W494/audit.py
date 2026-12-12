"""Alternative source, reverse history audit and equality-pattern controls."""
import csv
import hashlib
import json
import random
import time
from collections import defaultdict
import trial as t

OLD='EIVÄLTTÄMÄTTÄTIEDÄMITÄTEKEE'


def csv_packet():
    groups=defaultdict(list)
    with open('data/derived/trigrams.csv') as f:
        for row in csv.DictReader(f):
            s=groups[row['message']]
            assert int(row['index'])==len(s)
            s.append(int(row['digits_base5'],5))
    return [groups[n] for n in ('east1','west1','east2','west2','east3','west3','east4','west4','east5')]


def reverse(s,arm,verb):
    a='KORTIT'+'RIIMUJA'
    b='EI'+'VÄLTTÄMÄTTÄ'+'TIEDÄ'+'MITÄ'+verb
    seed,key=(a,b) if arm.startswith('AB') else (b,a)
    alpha='ABCDEFGHIJKLMNOPQRSTUVWXYZÅÄÖ '+''.join(chr(i) for i in range(33,112) if i not in range(65,91))
    deck=sorted(alpha,key=(seed+alpha).find)
    history=[]
    result=[]
    for i,rank in enumerate(s):
        cursor=rank
        for src,dst in reversed(history):
            if cursor==dst:
                cursor=src
            else:
                cursor-=cursor>dst
                cursor+=cursor>=src
        result.append(deck[cursor])
        k=key[i%len(key)] if arm.endswith('+') else key[-1-i%len(key)]
        history.append((rank,82 if arm.endswith('E') else (rank+1+alpha.find(k))%83))
    return ''.join(result),history


def verify(packet,readings,verb):
    best=[0]
    history={}
    for arm,panels in readings.items():
        history[arm]=[]
        for n,s in enumerate(packet):
            text,h=reverse(s[2:],arm,verb)
            assert text==panels[n]
            history[arm].append(h)
            length=0
            for i,c in enumerate(text):
                length=length+1 if c.isalpha() or c==' ' else 0
                if length>best[0]:
                    best=[length,arm,n,i-length+1]
    return best,history


def divergence(texts,hist,rows):
    for ctl,values in rows.items():
        base=ctl[:2]+'+'
        for i,(state,pos,count) in enumerate(values):
            def diffs(d):
                return [k for k,(x,y) in enumerate(zip(d[base][i],d[ctl][i])) if x!=y]
            assert diffs(hist)[0]==state
            changes=diffs(texts)
            assert [changes[0],len(changes)]==[pos,count]


def pulses(packet,readings,b):
    out={}
    for arm,texts in readings.items():
        later=0
        for raw,text in zip(packet,texts):
            for i in range(2,len(raw)):
                y=raw.copy()
                while True:
                    y[i]=(y[i]+1)%83
                    if y[i]!=raw[i-1] and y[i] not in raw[i+1:i+2]:
                        break
                x=t.decode(y[2:],arm,b)
                assert t.first(x,text)==i-2 and t.inverse(x,arm,b)==y[2:]
                later+=x[i-1:]!=text[i-1:]
        out[arm]=later
    return out


def draw(packet,case,kind):
    rng=random.Random(int(hashlib.sha256(('W494|%s|%d'%(kind,case)).encode('ascii')).hexdigest(),16))
    if kind=='chart':
        values=[j for j in range(83) if j!=66]
        rng.shuffle(values)
        values.insert(66,66)
        return [[s[0]]+[values[j] for j in s[1:]] for s in packet]
    out=[]
    for raw in packet:
        while True:
            x=raw[2:]
            rng.shuffle(x)
            body=[66]+x
            if all(body[i]!=body[i-1] for i in range(1,len(body))):
                out.append([raw[0]]+body)
                break
    return out


def main():
    start=time.perf_counter()
    r=json.loads((t.OUT/'trial.json').read_text())
    for arm in t.MENU:
        t.check(arm,OLD)
    packet=csv_packet()
    assert packet==t.inputs()
    out={}
    shown=set()
    def show(label,texts):
        if tuple(texts) not in shown:
            print(label,*texts,sep='\n')
            shown.add(tuple(texts))
    for ss in list(r['readings'].values())+list(r['strongest'].values()):
        shown.add(tuple(ss))
    for b in (t.B,OLD):
        winner,texts=t.grade(packet,b=b,replay=True)
        score,hist=verify(packet,texts,b[-5:])
        assert score==list(winner)
        div=t.comparisons(packet,texts,b)
        divergence(texts,hist,div)
        if b==t.B:
            assert texts==r['readings'] and div==r['divergence'] and score==r['winner']
        out[b[-5:]]=dict(best=score,readings=texts,divergence=div,pulses=pulses(packet,texts,b))
        print(b,score,out[b[-5:]]['pulses'])
        for arm,ss in texts.items():
            show(arm,ss)
    for kind,n in [('N',99),('chart',999)]:
        scores=[]
        for case in range(n):
            x=draw(packet,case,kind)
            pair=[]
            for b in (t.B,OLD):
                winner,texts=t.grade(x,b=b)
                if kind=='N':
                    assert verify(x,texts,b[-5:])[0]==list(winner)
                    if b==t.B:
                        assert list(winner)==r['nulls'][case]
                pair.append((*winner,b[-5:]))
            scores.append(pair)
        out[kind]=dict(scores=scores)
        for size in (1,2):
            bests=[max(pair[:size],key=lambda s:s[0]) for pair in scores]
            target=max(out[v]['best'][0] for v in ['TULEE','TEKEE'][:size])
            idx=max(range(n),key=lambda i:bests[i][0])
            length,arm,panel,offset,v=bests[idx]
            x=draw(packet,idx,kind)
            ss=t.grade(x,[arm],t.B if v=='TULEE' else OLD,True)[1][arm]
            assert verify(x,{arm:ss},v)[0]==[length,arm,panel,offset]
            p=(1+sum(s[0]>=target for s in bests))/(n+1)
            if kind=='N' and size==1:
                assert idx==r['best'] and ss==r['strongest'][arm] and p==r['p']
            print(kind,size,idx,bests[idx],p)
            show(v+arm,ss)
            out[kind][str(size*6)]=dict(best=idx,score=bests[idx],p=p,readings=ss)
    out['seconds']=time.perf_counter()-start
    print(out['seconds'])
    (t.OUT/'audit.json').write_text(json.dumps(out,ensure_ascii=False)+'\n')


if __name__=='__main__':
    main()
