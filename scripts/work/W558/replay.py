"""Recompute the statistic by precomputed maps on inverse permutations."""
import csv, hashlib, json, random, time
from collections import Counter
import trial as T

A='ABCDEFGHIJKLMNOPQRSTUVWXYZÅÄÖ '+''.join(chr(i) for i in range(33,112) if not 65<=i<=90)
assert A==T.A
names=['GEORGEMELONS','GEORGE MELONS']
specs=[(n,b,r) for n in range(2) for b in range(2) for r in range(2)]
shifts={A.index(c) for c in names[1]}|{0}
tables={}


def build():
    for back in (0,1):
        for z in shifts:
            for j in range(83):
                row=[]
                for i in range(83):
                    # remove j, then place the removed card at the specified edge
                    rank = 82*back if i==j else i-int(j<i)+1-back
                    row.append((rank-z)%83)
                ref=list(range(83))
                v=ref.pop(j)
                ref.insert(82*back,v)
                ref=ref[z:]+ref[:z]
                assert all(ref[p]==i for i,p in enumerate(row))
                tables[back,z,j]=bytes(row)+bytes(173)


def inputs():
    panels={}
    with open('data/derived/trigrams.csv') as f:
        for r in csv.DictReader(f):
            if int(r['index']):
                panels.setdefault(r['message'],[]).append(int(r['digits_base5'],5))
    order=sorted(set().union(*panels.values()))
    assert all(v[0]==66 for v in panels.values())
    return [[order.index(i) for i in v[1:]] for v in panels.values()]


def permute(seq,g):
    v=list(seq)
    for i in range(len(v),1,-1):
        j=g.randrange(i)
        v[i-1],v[j]=v[j],v[i-1]
    return v


def sample(key,g):
    pool=list(key)
    out=''
    while pool:
        j=g.randrange(len(pool))
        out+=pool[j]
        pool[j]=pool[-1]
        pool.pop()
    return out


def draw(data,arm,i):
    g=random.Random(int(hashlib.sha256(('W558|%s|%d'%(arm,i)).encode('ascii')).hexdigest(),16))
    if arm=='Keyword':
        return data,[sample(k,g) for k in names]
    if arm=='Paired':
        k=''.join(permute(names[0],g))
        return data,[k,k[:6]+' '+k[6:]]
    if arm=='Chart':
        d=permute([x for x in range(83) if x!=66],g)
        d.insert(66,66)
        return [[d[x] for x in panel] for panel in data], names
    assert arm=='N1'
    packet=[]
    for panel in data:
        while True:
            x=permute(panel,g)
            if x[0]!=66 and not any(a==b for a,b in zip(x,x[1:])):
                packet.append(x)
                break
    return packet,names


def replay(xs,keys,static=False):
    runs=[]
    outputs=[]
    divs=[]
    for n,b,r in specs:
        word=keys[n]
        deck=''
        for c in word+A:
            if c not in deck:
                deck+=c
        initial=bytes(deck.index(c) for c in A)
        offsets=[A.index(word[i%len(word)]) for i in range(136)]
        best=[0]
        texts=[]
        changes=[]
        for i,panel in enumerate(xs):
            pos=initial
            text=''
            start=0
            change=None
            for t,x in enumerate(panel):
                j=pos[x]
                z=offsets[t]
                if static and change is None and j!=initial[x]:
                    change=t
                c=A[j-z]
                text+=c
                pos=pos.translate(tables[b,z*r,j])
                if c.isalpha() or c==' ':
                    if t-start+1>best[0]:
                        best=[t-start+1,i,start,text[start:]]
                else:
                    start=t+1
            texts.append(text)
            changes.append(change)
        runs.append(best)
        outputs.append(texts)
        divs.append(changes)
    j=max(range(8),key=lambda j:runs[j][0])
    return dict(keys=keys,runs=runs,best=j,score=runs[j][0],changes=divs if static else None),outputs


def positive():
    results=[]
    for p in T.verse():
        for j,s in enumerate(T.menu(names)):
            offset=0
            packet=[]
            true=[]
            starts=[]
            for length in T.LENS:
                while True:
                    line=p[offset:offset+length-1]
                    assert len(line)==length-1
                    x=T.inverse(line,*s,encrypt=True)
                    if T.legal(x):
                        break
                    offset+=1
                starts.append(offset)
                packet.append(x)
                true.append(T.render(line))
                offset+=len(x)
            rec,out=replay(packet,names)
            assert out[j]==true and rec['score']==135
            results.append([j,starts,[a[0] for a in rec['runs']]])
    return results


def main():
    start=time.monotonic()
    build()
    data=inputs()
    original=json.loads((T.DEST/'screen.json').read_text())
    actual,texts=replay(data,names,True)
    assert actual==original['actual'] and texts==original['plaintext']
    print('distinct',len(set(sum(texts,[]))))
    report={'positive':positive(),'maps':len(tables)}
    print('positive',[(j,max(x[:j]+x[j+1:])) for j,_,x in report['positive']])
    for arm in ['N1','Keyword','Chart','Paired']:
        scores=[]
        top=None
        for i in range(199):
            xs,keys=draw(data,arm,i)
            assert all(T.legal(x) for x in xs)
            rec,out=replay(xs,keys)
            if arm in original:
                assert rec==original[arm]['records'][i]
            else:
                direct,decoded=T.evaluate(xs,keys)
                assert decoded==out and [list(t) for t in direct['runs']]==rec['runs']
            s=rec['score']
            scores.append(s)
            j=rec['best']
            if top is None or s>top[0][0]:
                top=[[s,i,j],out[j]]
                winning=keys
        if arm in original:
            assert top==original[arm]['top']
        else:
            T.show(top[0],T.menu(winning)[top[0][2]],top[1])
        ge=sum(x>=actual['score'] for x in scores)
        print(arm,Counter(scores),ge)
        report[arm]=dict(scores=scores,top=top,keys=winning,ge=ge)
    report['seconds']=time.monotonic()-start
    print(report['seconds'])
    (T.DEST/'replay.json').write_text(json.dumps(report,ensure_ascii=False)+'\n')

if __name__=='__main__':
    main()
