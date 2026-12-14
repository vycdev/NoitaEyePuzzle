from test import (physical, menu, replay, ring, load_books, best, draw, show,
                  LENGTHS, OUT, BULK)
import json, random, hashlib, time

def pack(row):
    # 3 bytes per coefficient. Even 136 * 82**2 + 82 < 2**24.
    return int.from_bytes(b''.join(v.to_bytes(3,'little') for v in row),'little')

def build(name):
    zero=replay(bytes(136),name)
    taps=[]
    for phase in range(5):
        e=bytes(int(t==phase) for t in range(136))
        taps.append(pack([(a-b)%83 for a,b in zip(replay(e,name),zero)]))
    return pack(zero),taps

def pulses(src,model):
    offset,taps=model
    q=offset+sum(a*b for a,b in zip(src,taps))
    b=q.to_bytes(816,'little')
    return bytes((x+256*y+65536*z)%83 for x,y,z in zip(b[0::3],b[1::3],b[2::3]))[:src[5]]

def split(p):
    return [
            pack([z if not t%5 else 0 for t,z in enumerate(p[k:])]) for k in range(5)]+[len(p)]

def gaps(row):
    stops=[-1]+[i for i,v in enumerate(row) if v>=30]+[len(row)]
    return max(b-a-1 for a,b in zip(stops,stops[1:]))

def main():
    start=time.monotonic()
    report=json.loads((OUT/'test.json').read_text())
    names=[r['names'][0] for r in report['rows']]
    keys=dict(menu())
    models=[build(n) for n in names]
    pkt,_,_=physical()
    results={}
    for lang,book in load_books().items():
        for n in names[:6]:
            wire=[split(ring(book[i][:w],keys[n],False)) for i,w in enumerate(LENGTHS,1)]
            runs=[max(gaps(pulses(p,m)) for p in wire) for m in models]
            assert runs[names.index(n)]==max(LENGTHS)
            results[lang+n]=[max(runs[6:]),max(r for a,r in zip(names,runs) if a!=n)]
    maxima=[]
    winner=(-1,)
    for arm in 'NR':
        for i in range(200):
            if not i:
                src=pkt
            elif arm=='N':
                src=list(draw(pkt,i))
            else:
                ranks=[z for z in range(83) if z!=66]
                rng=random.Random(int(hashlib.sha256(f'W644|R|{i}'.encode()).hexdigest(),16))
                rng.shuffle(ranks)
                ranks.insert(66,66)
                src=[p.translate(bytes(ranks+list(range(83,256)))) for p in pkt]
            inputs=list(map(split,src))
            high=-1
            for n,m in zip(names,models):
                out=[pulses(p,m) for p in inputs]
                score=max(map(gaps,out))
                if arm=='R':
                    assert out==[ring(p,keys[n]) for p in src] and best(out)[0]==score
                    if i and score>winner[0]:
                        winner=score,i,n,show(out)
                high=max(score,high)
            if arm=='N' or not i:
                assert high==report['maxima'][i]
            else:
                maxima.append(high)
    path=BULK/'control.txt'
    path.write_text(str(winner[:3])+'\n'+winner[-1]+'\n')
    doc=dict(K=results,maxima=maxima,winner=winner[:3],atleast10=sum(z>=10 for z in maxima),
             sha256=hashlib.sha256(path.read_bytes()).hexdigest(),size=path.stat().st_size,
             seconds=time.monotonic()-start)
    (OUT/'control.json').write_text(json.dumps(doc,indent=2)+'\n')
    print(results,doc['winner'],doc['atleast10'],doc['seconds'])
if __name__=='__main__':
    main()
