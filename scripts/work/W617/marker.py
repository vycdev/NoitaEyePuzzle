"""From repository root, python3 -B scripts/work/W617/marker.py."""
from collections import Counter
import hashlib, itertools, json, random, re, sys, time
from pathlib import Path
_original_path = sys.path.copy()
sys.path.insert(0,'scripts/work/W605')
from trial import eyes, books, A, LENGTHS, NAMES, corpus
sys.path[:] = _original_path

OUT = Path('results/work/W617')
TMP = Path('generated/work_W617')
MENU = list(itertools.product(('testme_', 'TESTME_'), 'yx',
                              map(''.join,itertools.permutations('1234'))))


def save(file, obj):
    (OUT/file).write_text(json.dumps(obj,separators=(',',':'))+'\n')


def data():
    originals, chart, wire = eyes()
    src = corpus.load()
    for name,p in zip(NAMES,originals):
        lines = src[name]['rows']
        check = []
        for u,v in zip(lines[::2],lines[1::2]):
            for i in range((len(u)+len(v))//3):
                j = i//2*3
                a,b,c = (u[j],u[j+1],v[j]) if i%2==0 else (v[j+2],v[j+1],u[j+2])
                check.append((a*5+b)*5+c)
        assert p==check and 3*len(p)==sum(map(len,lines))
    assert len(MENU)==96 and sum(map(len,wire))==1018
    return originals,chart,wire


def fifo(m,row,encode=False,trace=False):
    word,f,d = m
    q = [ord(c)%83 for c in word]
    addr = [int(c)-1 for c in d]
    out,states = [],[tuple(q)]
    for i,c in enumerate(row):
        k = q[addr[i%4]]
        a = (c+k if encode else c-k)%83
        q.pop(0)
        q.append(a if (f=='y')==encode else c)
        out.append(a)
        if trace:
            states.append(tuple(q))
    return (out,states) if trace else out


def circle(m,row,encode=False):
    word,f,d = m
    buf = [v%83 for v in word.encode('ascii')]
    sequence = itertools.cycle([int(x) for x in d])
    head,states,out = 0,[tuple(buf)],[]
    for v in row:
        key = buf[(head+next(sequence)-1)%7]
        if encode:
            x,y = v,(key+v)%83
        else:
            x,y = (v+83-key)%83,v
        out.append(y if encode else x)
        buf[head] = x if f=='x' else y
        head = (head+1)%7
        states.append(tuple(buf[head:]+buf[:head]))
    return out,states


def checks():
    for m in MENU:
        for enc in [True,False]:
            a = list(range(83))*4
            z,s = fifo(m,a,enc,True)
            assert circle(m,a,enc)==(z,s) and circle(m,z,not enc)==(a,s)
    for lang,texts in books():
        for j,m in enumerate(MENU):
            hits = Counter()
            for length,txt in zip(LENGTHS,texts):
                x = list(map(A.index,txt[:length-1]))
                assert len(x)==length-1
                y,s = circle(m,x,True)
                assert fifo(m,x,True,True)==(y,s)
                assert fifo(m,y,False,True)==circle(m,y)==(x,s)
                for t in range(len(y)):
                    z = y.copy()
                    z[t] = (y[t]+1)%83
                    u,v = fifo(m,z,False,True)
                    assert circle(m,z)==(u,v) and fifo(m,u,True)==z
                    diff = [k for k,(a,b) in enumerate(zip(x,u)) if a!=b]
                    assert diff[0]==t and u[t]==(x[t]+1)%83
                    join = next((i for i in range(t+1,len(v)) if s[i]==v[i]),None)
                    if join is not None:
                        assert s[join:]==v[join:] and diff[-1]<join
                    hits[len(diff),diff[-1]-t,0 if join is None else join-t] += 1
            yield [lang,j,[[*k,n] for k,n in sorted(hits.items())]]


def shuffle(wire,r,lead,arm='N',keep=0):
    seed = hashlib.sha256(f'W617|{arm}|{r}'.encode()).digest()
    rng = random.Random(int.from_bytes(seed,'big'))
    for p in wire:
        while True:
            tail = p[keep:]
            rng.shuffle(tail)
            z = p[:keep]+tail
            if all(a!=b for a,b in zip([lead]+z,z)):
                assert sorted(z)==sorted(p)
                yield z
                break


def render(p):
    return ''.join(A[i] for i in p)


def score(p,pattern='[A-ZÅÄÖ ]+'):
    return max((len(t) for row in p for t in re.findall(pattern,render(row))),default=0)


def show(idx,packet):
    return '\n'.join([str(idx)+' '+' '.join(MENU[idx])]+list(map(render,packet)))+'\n'


def main():
    start = time.perf_counter()
    TMP.mkdir(exist_ok=True,parents=True)
    OUT.mkdir(exist_ok=True,parents=True)
    save('effects.json',list(checks()))
    print('checks',time.perf_counter()-start,flush=True)
    raw,chart,w = data()
    print('chart 66',chart.index(66))
    actual,rows = [],[]
    for i,m in enumerate(MENU):
        packet = []
        for orig,y in zip(raw,w):
            x,q = fifo(m,y,False,True)
            assert circle(m,y)==(x,q)
            z,s = circle(m,x,True)
            assert s==q and orig[:2]+[chart[v] for v in z]==orig
            packet.append(x)
        actual.append(show(i,packet))
        rows.append([*m,score(packet),score(packet,'[A-ZÅÄÖa-o ]+'),
                     hashlib.sha256(b''.join(map(bytes,packet))).hexdigest()])
    save('actual.json',rows)
    (TMP/'actual.txt').write_text(''.join(actual))
    print('distinct',len(set(a[-1] for a in rows)),flush=True)
    matrix = []
    top = -1
    for r in range(1,200):
        packet = list(shuffle(w,r,chart.index(66)))
        scores = []
        for j,m in enumerate(MENU):
            x = [fifo(m,y) for y in packet]
            s = score(x)
            scores.append(s)
            if s>top:
                top,rj = s,(r,j)
                (TMP/'best.txt').write_text(show(j,x))
        matrix.append(scores)
    save('N.json',matrix)
    print('top null',top,rj,Counter(map(max,matrix)))
    for col in (3,4):
        for i in range(0,96,24):
            print(i,[a[col] for a in rows[i:i+24]])
    print('total seconds',time.perf_counter()-start)


if __name__=='__main__':
    main()
