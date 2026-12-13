"""Cross-check maxima with demultiplexed substreams."""
from trial import MENU, draw, books, load, L, NAMES, ABC, OUT, ring, render
import json, random, hashlib, time

def streams(key,n):
    driver,o,r,s,f = key
    table = []
    for j in range(5):
        times = [t for t in range(n) if (ord(driver[::r][t%len(driver)])+o)%5==j]
        seed = list(('eyespot_'+chr(j+97))[::s].encode())
        table.append((times,seed))
    return table,f

def decode(row,plan):
    sets,feedback = plan
    p = bytearray(len(row))
    for times,seed in sets:
        if not times:
            continue
        wire = [row[t] for t in times if t<len(row)]
        tape = seed+wire if feedback=='C' else seed.copy()
        for i,c in enumerate(wire):
            x = (c-tape[i])%83
            if feedback=='P':
                tape.append(x)
            p[times[i]]=x
    return bytes(p)

def longest(packet):
    peak = 0
    for p in packet:
        n = 0
        for x in p:
            n = n+1 if x<=29 else 0
            if n>peak:
                peak=n
    return peak

def plant(book,key):
    plain,wire = [],[]
    for text,n in zip(book[9:18],L):
        p = bytearray()
        for b in text:
            w = ring(p+bytes([b]),key,True)[0]
            if w[-1]!=(w[-2] if p else 66):
                p.append(b)
            if len(p)==n-1:
                break
        assert len(w)==n-1
        plain.append(bytes(p))
        wire.append(w)
    return plain,wire

def audit():
    start = time.perf_counter()
    plans = [streams(key,max(L)-1) for key in MENU]
    k = list(books())
    plants = []
    for i,key in enumerate(MENU):
        p,w = plant(k[(i//8+i%2)%2],key)
        scores,correct = [],[]
        for plan in plans:
            guess = [decode(x,plan) for x in w]
            scores.append(longest(guess))
            correct.append(sum(a==b for a,b in zip(b''.join(p),b''.join(guess))))
        assert scores[i]==135 and correct[i]==1018
        plants.append([scores.count(135),max(correct[:i]+correct[i+1:])])
    print('plants',list(map(min,zip(*plants))),list(map(max,zip(*plants))),flush=True)
    ref = json.loads((OUT/'trial.json').read_text())
    rows = [bytes(v[1:]) for v in load().values()]
    top = -1
    null = []
    for arm in ['E','N','labels']:
        for i in range(1 if arm=='E' else 199):
            if arm=='N':
                packet = list(draw(rows,i))
            elif arm=='labels':
                ranks = [x for x in range(83) if x!=66]
                perm = ranks[:]
                random.Random(int(hashlib.sha256(f'W627|labels|{i}'.encode()).hexdigest(),16)).shuffle(perm)
                table = bytes.maketrans(bytes(ranks),bytes(perm))
                packet = [r.translate(table) for r in rows]
            else:
                packet = rows
            scores = []
            for j,plan in enumerate(plans):
                out = [decode(r,plan) for r in packet]
                scores.append(longest(out))
                if arm=='labels' and scores[-1]>top:
                    top,win,read = scores[-1],(i,j),render(out)
                if arm=='E':
                    assert scores[-1]==ref['records'][j]['score']
                    if scores[-1]==10:
                        print(j,[(name,t,render([p[t:t+10]])) for name,p in zip(NAMES,out)
                                 for t in range(len(p)-9) if max(p[t:t+10])<30])
            if arm=='N':
                assert max(scores)==ref['null'][i]
            if arm=='labels':
                null.append(max(scores))
    seconds = time.perf_counter()-start
    print(top,win,sum(x>=10 for x in null),seconds,read,sep='\n')
    (OUT/'audit.json').write_text(json.dumps(dict(plants=plants,labels=null,win=win,seconds=seconds))+'\n')

if __name__=='__main__':
    audit()
