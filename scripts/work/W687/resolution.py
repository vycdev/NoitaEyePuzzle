"""Resolution of the fixed 32-clock screen, without recovering any sites."""
from collections import Counter
import math
from random import Random
import time
import primary as p
import source as s


def aliases(packet, other):
    nodes = p.observations(packet)
    columns = p.traversal(other)
    a = {x:tuple(t for t,c in nodes if c==x) for x in p.D[:74]}
    b = {x:tuple(t for t,col in enumerate(columns) for _ in range(col.count(x)))
         for x in p.SHORT[:74]}
    assert a==b
    classes = Counter(a.values())
    count = math.prod(math.factorial(n) for n in classes.values())
    counts = Counter(len(t) for t in a.values())
    return dict(invariant_orders=count,class_sizes=dict(Counter(classes.values())),
                exposures=dict(sorted(counts.items())),head_events=sum(k*v for k,v in counts.items()),
                tail_events=sum(c in p.TAIL for t,c in nodes))


def plants():
    cases = s.read(s.OUT/'calibration.json')['cases']
    records = []
    for row,v in zip(cases,s.seeds()):
        lang,size,i = row['lang'],row['size'],row['i']
        rng = Random(v)
        label=f'W687/primary/{lang}/{size}/{i}/{rng.getrandbits(128)}'
        text,_=s.draw(lang,label)
        key,_=s.make_key(f'SEP{size}',label,lambda:None)
        advance=rng.randrange(1,83)
        physical=s.key_for(p.D,advance,key)
        actual=s.encrypt(physical,text)
        no_move=[[p.D[((key['readers'][x]+t)*advance)%83] for t,x in enumerate(r)] for r in text]
        assert s.prefix_lengths(no_move)==s.PAIRS
        assert p.checked(p.frame(no_move),[p.D])==[179]
        diff={}
        for path,real,base in zip(text,actual,no_move):
            for t in range(32):
                u=tuple(path[:t+1])
                assert diff.setdefault(u,real[t]!=base[t])==(real[t]!=base[t])
        assert len(diff)==179
        score,=p.checked(p.frame(actual),[p.D])
        assert score==row['plant']['score']
        needed=179-score
        assert needed<=sum(diff.values())
        records.append([i,needed,sum(diff.values())])
    return records


def run():
    t0=time.perf_counter()
    p.require_calibration()
    records=plants()
    packet,other=p.eye_packet()
    bounds=aliases(packet,other)
    eye=s.read(s.OUT/'eye.json')['stats']
    needs={k:179-r['score'] for k,r in eye.items()}
    print(bounds,needs)
    p.write('resolution',dict(bounds=bounds,needed=needs,synthetic=records,seconds=time.perf_counter()-t0))


if __name__=='__main__':
    assert __debug__
    run()
