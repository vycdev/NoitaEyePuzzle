"""CSV-only score replay including every selected packet, plus chart control."""
import csv, hashlib, json, random, time
from itertools import product
import trial570 as t

alphabet='ABCDEFGHIJKLMNOPQRSTUVWXYZÅÄÖ '+''.join(chr(i) for i in range(33,112) if not 65<=i<=90)
assert alphabet==t.A

def source():
    v={k:[] for k in ('east1','west1','east2','west2','east3','west3','east4','west4','east5')}
    with open('data/derived/trigrams.csv') as f:
        for r in csv.DictReader(f):
            v[r['message']].append(int(r['digits_base5'],5))
    order=sorted(set(x for row in v.values() for x in row[1:]))
    assert len(order)==83 and all(x[1]==order[66]==66 for x in v.values())
    return [[order.index(x) for x in row[2:]] for row in v.values()]

def draw(xs,arm,i):
    rand=random.Random(int(hashlib.sha256(('W570|%s|%d'%(arm,i)).encode()).hexdigest(),16))
    def perm(x):
        a=list(x)
        for h in range(len(x),1,-1):
            j=rand.randrange(h)
            a[j],a[h-1]=a[h-1],a[j]
        return a
    if arm=='Title':
        return xs,[''.join(perm(k)) for k in t.keys]
    if arm=='Chart':
        d=perm([k for k in range(83) if k!=66])
        d.insert(66,66)
        return [[d[x] for x in row] for row in xs],t.keys
    result=[]
    for row in xs:
        while True:
            x=perm(row)
            if x[0]!=66 and not any(a==b for a,b in zip(x,x[1:])):
                result.append(x)
                break
    return result,t.keys

def read(x,k,r):
    return ''.join(alphabet[(x[j]+65-ord(ch))%83] for j,ch in
                   zip(t.inverse(len(x),r),k*24))

def scan(xs,menu,case,expected=None):
    best=None
    for j,(k,r) in enumerate(product(menu,t.routes)):
        texts=[read(x,k,r) for x in xs]
        score=0
        for ix,s in enumerate(texts):
            a=0
            for b,c in enumerate(s):
                if not (c.isalpha() or c==' '):
                    a=b+1
                elif b+1-a>score:
                    score=b+1-a
                    start,panel=a,ix
        row=dict(key=k,kind=r,panel=panel,start=start,score=score,texts=texts)
        if expected: assert expected[j]==row
        if best is None or score>best['score']:
            best=dict(row,index=j,case=case)
    return best

def main():
    before=time.monotonic()
    report=json.loads((t.out/'screen.json').read_text())
    xs=source()
    assert xs==t.old.packet()[2]
    actual=scan(xs,t.keys,0,report['actual'])
    checks={}
    for arm in ('N1','Title','Chart'):
        winners=[]
        for i in range(199):
            packet,menu=draw(xs,arm,i)
            win=scan(packet,menu,i)
            if arm=='Chart':
                rr=t.rng('Chart',i)
                pool=list(range(66))+list(range(67,83))
                rr.shuffle(pool)
                pool.insert(66,66)
                assert packet==[[pool[a] for a in x] for x in xs]
                data=t.evaluate(packet,menu)
                assert win==dict(data[win['index']],index=win['index'],case=i)
                assert win['index']==max(range(16),key=lambda j:data[j]['score'])
            else:
                assert (packet,menu)==t.null(arm,i,xs)
            winners.append(win)
        m=min(winners,key=lambda w:(-w['score'],w['index'],w['panel'],w['start'],w['case']))
        hits=sum(w['score']>=actual['score'] for w in winners)
        d=dict(summary=[{k:v for k,v in w.items() if k!='texts'} for w in winners],
               hits=hits,p=(1+hits)/200,top=m)
        if arm!='Chart':
            assert report[arm]==d
        else:
            checks[arm]=d
            print(m['case'],m['key'],m['kind'],m['panel'],m['start'],m['score'],*m['texts'],sep='\n')
        print(arm,hits)
    checks.update(replayed=398,seconds=time.monotonic()-before)
    print(checks['seconds'])
    (t.out/'replay.json').write_text(json.dumps(checks,ensure_ascii=False)+'\n')

if __name__=='__main__': main()
