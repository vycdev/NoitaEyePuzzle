from anylength import scan
from common import *
from inventory import inventory
from time import perf_counter

other=c.CDLL(str(TMP/'anycheck.dylib'))
def replay(z,ends,lens,tags):
    stats=(c.c_longlong*3)()
    hits=ints([0]*20000)
    count=other.audit(len(z),z,len(ends),ints(ends),ints(lens),ints(tags),stats,hits)
    assert count<=10000
    return stats[:],[(hits[i],hits[i+1]) for i in range(count)]

def positive():
    for case in range(24):
        rand=rng('arbitrary-plant',case)
        tags=[0,1,2,3]*4
        rand.shuffle(tags)
        words=[]
        z=[]
        slots=[]
        signs=iter(rand.sample(range(83),83))
        code=[next(signs) for _ in range(4)]
        for t in tags:
            if words:
                words.append(len(words)+4)
                z.extend(next(signs) for _ in range(rand.randint(1,4)))
            words.append(t)
            slots.append(len(z))
            z.append(code[t])
        bad=z.copy()
        bad[rand.choice(slots)]=next(signs)
        assert not inventory(z)[1] and not inventory(bad)[1]
        for y,expected in [(z,[(0,len(words))]),(bad,[])]:
            data=(bytes(y),[len(words)],[3]*len(words),ids(words))
            assert replay(*data)[1]==scan(*data)[1]==expected

def run():
    start=perf_counter()
    positive()
    _,eye,_=eyes()
    data=[]
    for lang in BOOKS:
        b=Book(verse(lang))
        for keys in b.keys:
            for d in [1,-1]:
                for z in eye:
                    stats,hits=replay(z[::d],b.ends,b.lengths,keys)
                    data.append([stats,hits])
                    print(len(data),stats,len(hits),perf_counter()-start,flush=True)
    ref=json.loads((OUT/'anylength.json').read_text())['data']
    assert len(ref)==len(data)==72
    for (s,hits),(x,y,expected) in zip(data,ref):
        assert s[:2]==x[:2] and sorted(hits)==sorted(expected)
    save('anycheck.json',dict(data=data,seconds=perf_counter()-start))

if __name__=='__main__':run()
