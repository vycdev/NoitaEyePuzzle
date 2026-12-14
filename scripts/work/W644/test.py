"""Run from repository root with python3 -B scripts/work/W644/test.py."""
import csv, hashlib, itertools, json, random, re, sys, time
from pathlib import Path
sys.path[:0] = ['scripts/work/W214', 'scripts']
from source import load_books
from work.W060.solver import ALPHABET, LENGTHS as BODY_LENGTHS
LENGTHS = tuple(n-1 for n in BODY_LENGTHS)
import corpus

OUT = Path('results/work/W644')
BULK = Path('generated/work_W644')
A, B = (7,3,7,4,9), (4,0,11,8,5)
def menu():
    for a,b,exchange,s,h in itertools.product('FRC','FRC',range(2),(1,-1),'xy'):
        def variant(r,k):
            return {'F':r,'R':r[::-1],'C':(sorted(r)[2],)*5}[k]
        u,v = variant(A,a),variant(B,b)
        if exchange:
            u,v = v,u
        yield a+b+str(exchange)+('+' if s==1 else '-')+h, (u,v,s,h)

def ring(src,key,decode=True):
    u,v,s,h = key
    mem = [66]*12
    dst = bytearray()
    for t,z in enumerate(src):
        d = mem[(t-1-u[t%5])%12]+s*mem[(t-1-v[t%5])%12]
        w = (z-d if decode else z+d)%83
        mem[t%12] = w if decode==(h=='x') else z
        dst.append(w)
    return bytes(dst)

def replay(src,name,decode=True):
    # Reconstruct distances directly from note names.
    rows = []
    for notes,k in zip(['G D# G E A','E C B G# F'],name):
        r = [1+'C C# D D# E F F# G G# A A# B'.split().index(n) for n in notes.split()]
        rows.append(r if k=='F' else r[::-1] if k=='R' else [sorted(r)[2]]*5)
    if name[2]=='1':
        rows.reverse()
    out = []
    history = src if (name[-1]=='y')==decode else out
    for i,z in enumerate(src):
        p,q = (i-r[i%5] for r in rows)
        left = history[p] if p>=0 else 66
        right = history[q] if q>=0 else 66
        delta = left-right if name[3]=='-' else left+right
        out.append((z+(-1 if decode else 1)*delta)%83)
    return bytes(out)

def physical():
    data = corpus.load()
    flat = []
    with open('data/derived/trigrams.csv') as f:
        csvrows = list(csv.DictReader(f))
    for label in corpus.NAMES:
        body = data[label]
        rows = body['rows']
        assert corpus.triangles(rows)==body['trigrams']
        values = []
        for j in range(0,len(rows),2):
            top,bot = rows[j:j+2]
            for k in range(0,len(top),3):
                up,down = top[k:k+3],bot[k:k+3]
                digits = [up[:2]+down[:1]]
                if len(up)==3:
                    digits.append(down[:0:-1]+up[2:])
                for ds in digits:
                    d = ''.join(map(str,ds))
                    rec = csvrows[len(flat)]
                    assert len(d)==3 and list(rec.values())==[label,str(len(values)),str(j//2),
                            'up' if ds is digits[0] else 'down',d,str(int(d,5))]
                    flat.append(d)
                    values.append(int(d,5))
        assert values==body['values']
    assert len(flat)==len(csvrows)
    chart = sorted({v for d in data.values() for v in d['values'][1:]})
    assert len(chart)==83
    packet = [bytes(chart.index(v) for v in data[n]['values'][1:]) for n in corpus.NAMES]
    assert all(p[0]==66 and clean(p) for p in packet)
    assert tuple(len(p)-1 for p in packet)==LENGTHS
    return [p[1:] for p in packet],chart,data

def clean(p):
    return all(a!=b for a,b in zip(p,p[1:]))

def restore(wire,chart,body):
    raw = [body['values'][0],chart[66]]+[chart[z] for z in wire]
    assert raw==body['values']
    rebuilt = [[None]*len(row) for row in body['rows']]
    for val,tri in zip(raw,body['trigrams']):
        for (r,c),d in zip(tri['coordinates'],(val//25,val//5%5,val%5)):
            rebuilt[r][c]=d
    assert rebuilt==body['rows']

def draw(packet,i,arm='N'):
    seed = int.from_bytes(hashlib.sha256(f'W644|{arm}|{i}'.encode()).digest(),'big')
    rng = random.Random(seed)
    for p in packet:
        while True:
            q = list(p)
            rng.shuffle(q)
            if q[0]!=66 and clean(q):
                assert sorted(q)==sorted(p)
                yield bytes(q)
                break

def best(packet):
    return max(((m.end()-m.start(),-i,-m.start()) for i,p in enumerate(packet)
                for m in re.finditer(rb'[\x00-\x1d]+',p)),default=(0,0,0))

def recount(packet):
    ans = (0,0,0)
    for i,p in enumerate(packet):
        length=0
        for t,z in enumerate(p):
            length=length+1 if z<30 else 0
            if length>ans[0]:
                ans=length,-i,length-t-1
    return ans

def preflight():
    books=load_books()
    groups={}
    for name,key in menu():
        u,v,s,h=key
        for n in range(137):
            x=bytes((17*i+n)%83 for i in range(n))
            y=ring(x,key,False)
            assert y==replay(x,name,False) and ring(y,key)==replay(y,name)==x
            for i,z in enumerate(y):
                if u[i%5]==v[i%5] and s==-1:
                    assert z==x[i]
        for book in books.values():
            for j,n in enumerate(LENGTHS,1):
                x=book[j][:n]
                y=replay(x,name,False)
                assert len(x)==n and ring(y,key)==x and ring(x,key,False)==y
                for i in range(n):
                    changed=y[:i]+bytes([(y[i]+1)%83])+y[i+1:]
                    z=ring(changed,key)
                    assert z[:i]==x[:i] and z[i]==(x[i]+1)%83
        signature=tuple(ring(bytes(int(t==i) for t in range(136)),key) for i in range(-1,136))
        groups.setdefault(signature,[]).append(name)
    return list(groups.values())

def show(packet):
    return '\n'.join(''.join(ALPHABET[z] for z in p) for p in packet)

def main():
    start=time.monotonic()
    groups=preflight()
    keys=dict(menu())
    packet,chart,data=physical()
    rows=[]
    actual={}
    maxima=[]
    winner=None
    for i in range(200):
        src=list(draw(packet,i)) if i else packet
        scores=[]
        for group in groups:
            name=group[0]
            text=[ring(p,keys[name]) for p in src]
            assert text==[replay(p,name) for p in src]
            score=best(text)
            assert score==recount(text)
            scores.append(score[0])
            if not i:
                for alias in group:
                    for n,p,x in zip(corpus.NAMES,src,text):
                        assert replay(p,alias)==x and replay(x,alias,False)==p
                        restore(ring(x,keys[alias],False),chart,data[n])
                rows.append(dict(names=group,run=score[0],panel=corpus.NAMES[-score[1]],offset=-score[2],
                                 ordinary=sum(z<30 for p in text for z in p)))
                actual.setdefault(show(text),[]).extend(group)
            elif winner is None or score[0]>winner[0]:
                winner=(score[0],i,name,show(text))
        maxima.append(max(scores))
    doc='\n'.join(','.join(names)+'\n'+txt for txt,names in actual.items())
    doc+='\nNULL '+str(winner[:3])+'\n'+winner[-1]+'\n'
    path=BULK/'read.txt'
    path.write_text(doc)
    report=dict(rows=rows,distinct=len(actual),maxima=maxima,tail=sum(z>=maxima[0] for z in maxima)/200,
                null=winner[:3],bytes=path.stat().st_size,sha256=hashlib.sha256(path.read_bytes()).hexdigest(),
                seconds=time.monotonic()-start)
    (OUT/'test.json').write_text(json.dumps(report,indent=2)+'\n')
    print(len(groups),len(actual),maxima[0],report['tail'],winner[:3],report['seconds'])
if __name__=='__main__':
    main()
