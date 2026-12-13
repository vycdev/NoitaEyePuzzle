"""Read-only with respect to the solver. Verify only the sealed decision."""
from collections import Counter
import itertools
from pathlib import Path
import sys
import time
sys.path.insert(0,str(Path(__file__).resolve().parent))
import once as o


def load():
    s = o.read(o.OUT/'seal.json')
    assert s['output']==o.pin(o.OUT/'sealed.json')
    assert s['start']==o.pin(o.OUT/'start.json')
    start = o.read(o.OUT/'start.json')
    assert start['wrapper']==o.pin(Path(o.__file__))
    assert start['freeze']==o.pin(o.OLD/'freeze.json')
    gate,books,counts,tables = o.preflight()
    wire,frame = o.framing(gate)
    assert frame==start['frame']
    assert start['request']==gate.digest(gate.dumps(dict(wire=wire,counts=counts)))
    result = o.read(o.OUT/'sealed.json')
    assert not result.get('cap') and result['cpu']<=180
    return gate,books,tables,wire,result


# Each row maps a plaintext rank directly to the next wire label.
# The step is implemented by cycling the unbroken 83-symbol chart past a hole.
def chart(prev,t):
    order = [x for x in range(83) if x!=prev]
    stream = itertools.cycle(order)
    return list(itertools.islice(stream,(17*t)%82,(17*t)%82+82))


def rank_stream(b):
    return [chart(b[t-1],t).index(b[t]) for t in range(1,len(b))]


def blocks(plain,w,a):
    # Use an independently advancing source pointer to read each emitted letter.
    data,trace = [],[]
    prior = []
    for i in range(0,len(plain),w):
        block = plain[i:i+w]
        # Sum cumulative weights by accumulating each letter's positions.
        s = a + sum(k for k,x in enumerate(prior,1) for _ in range(x))
        n = len(block)
        pos = s
        while pos>=n:
            pos -= n
        trace.append([i+1,n,s,pos])
        for _ in block:
            data.append(block[pos])
            pos += 1
            if pos==n:
                pos = 0
        prior = block
    return data,trace


def encode(body,key):
    w,a,h = key
    assert body[0]==h and all(x in range(82) for x in body)
    data,trace = blocks(body[1:],w,a)
    b = [66]
    for t,x in enumerate(data,1):
        b.append(chart(b[-1],t)[x])
    return b,trace


def physical_check(m,wire):
    # Rebuild from emitted values, retaining only the external triangle as supplied.
    raw = [m['values'][0]]+wire
    coords = {}
    for value,tri in zip(raw,m['trigrams']):
        for point,factor in zip(tri['coordinates'],[25,5,1]):
            point = tuple(point)
            assert point not in coords
            coords[point] = (value//factor)%5
    assert len(coords)==3*len(raw)
    assert coords=={(g['row'],g['col']):g['orientation'] for g in m['glyphs']}
    rejected = 0
    for i,v in enumerate(wire,1):
        for point,factor in zip(m['trigrams'][i]['coordinates'],[25,5,1]):
            original = coords[tuple(point)]
            for alt in range(5):
                if alt!=original:
                    changed = m['values'][i]+(alt-original)*factor
                    assert changed!=v
                    rejected += 1
    return rejected


def controls(gate):
    n = 0
    for w,a in gate.running.PAIRS:
        for length in range(1,w+1):
            for residue in range(length):
                block = [0]+list(range(1,w))
                block[0] = (residue-a-sum(i*x for i,x in enumerate(block,1)))%length + 4*length
                body = [28]+block+list(range(81,81-length,-1))
                key = (w,a,28)
                b,trace = encode(body,key)
                assert trace[-1][-1]==residue
                assert gate.running.emit([body],key)==[b]
                assert gate.audit.invert([b],key)==[body]
                n += 1
    return n


def main():
    before = time.monotonic()
    gate,books,tables,wire,out = load()
    offer = out['offer']
    assert offer and out['distinct']==1
    size = gate.audit.verify(wire,out,tables)
    proof, = gate.certificate.certify([wire],[out],[None],books)
    assert proof['exact_agreement'] and proof['verified']
    key = offer['key']
    assert gate.running.emit(offer['text'],key)==wire
    msg = o.read(o.ROOT/'data/derived/messages.json')['messages']
    report = dict(utc=o.utc(),seal=o.pin(o.OUT/'seal.json'),checked=size,
                  exact=proof,controls=controls(gate),panels={})
    for name,row,b in zip(o.NAMES,offer['text'],wire):
        emitted,trace = encode(row,key)
        assert emitted==b
        ranks = rank_stream(b)
        assert gate.running.ranks([b])==[ranks]
        assert Counter(ranks)==Counter(row[1:])
        assert gate.audit.scan(ranks,*key[:2],True)==row[1:]
        rejected = physical_check(msg[name],emitted)
        report['panels'][name] = dict(length=len(row),blocks=trace,
            rejected_changes=rejected,internal66=b[1:].count(66),
            outside={n:sum(x>=n for x in ranks) for n in (26,29,30)},
            penalties={n:sum(max(row[i:i+4])>=n for i in range(len(row)-3))
                       for n in (26,29)})
    report['wall'] = time.monotonic()-before
    o.save('replay.json',report)
    for k,v in report['panels'].items():
        trace = v.pop('blocks')
        print(k,len(trace),trace[-1],v)
    print(report['exact'],report['controls'],report['wall'])


if __name__=='__main__':
    main()
