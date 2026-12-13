"""Read-only verification of the frozen abstention, with no ticket calls."""
import time
from once import (preflight, sealed, framing, evidence, gate, read, write, pin,
                  digest, dumps, OUT, DATA, NAMES, Path, now)


def step(x,a,b,t,prev,fault=None):
    # Rotate two 41-element rings, exchange at odd dial positions,
    # then walk the remaining 82 signs from the clock origin.
    ring = list(range(41))
    bit = x%2
    first = t+a*(1+bit)+(fault=='first')
    col = ring[(x//2+first)%41]
    dial = t%41
    for _ in range(col):
        dial = (dial+b)%41
    flip = (dial%2==1) != (fault=='flip')
    bit = 1-bit if flip else bit
    last = (col+a+bit*b+(fault=='last'))%41
    z = 2*last+bit
    available = [i for i in range(83) if i!=prev]
    if fault=='deletion':
        available.reverse()
    origin = (17*t+(fault=='clock'))%82
    rotated = available[origin:]+available[:origin]
    return rotated[z], [col,dial,int(flip),bit,last,z,origin,rotated[z]]


def trace(body,key,wire,chart,m):
    a,b,h = key
    assert len(body)==len(wire) and body[0]==h and wire[0]==66
    signs = [66]
    rows = []
    for t,x in enumerate(body[1:],1):
        y,info = step(x,a,b,t,signs[-1])
        assert y==wire[t]
        signs.append(y)
        rows.append(info)
    assert signs==wire
    coords = set()
    for y,tri in zip(signs,m['trigrams'][1:]):
        value = chart[y]
        for r,c in reversed(tri['coordinates']):
            value,d = divmod(value,5)
            assert m['rows'][r][c]==d and (r,c) not in coords
            coords.add((r,c))
        assert not value
    assert len(coords)==3*len(wire)
    return rows


def main():
    _,tables = preflight()
    wire,chart,raw = framing()
    start = read(OUT/'start.json')
    assert start['inputs']==evidence(wire,chart,raw)
    assert start['driver']==pin(Path(__file__).with_name('once.py'))
    out = sealed()
    assert not out.get('cap') and out['cpu']<=180
    t0 = time.process_time()
    count = gate.audit.verify(wire,out,tables)
    assert out['offer'] is None and out['distinct']==29
    assert out['winners']==[[7,8,h] for h in range(29)]
    messages = read(DATA/'messages.json')['messages']
    tails = set()
    scores = set()
    hashes = []
    for key in out['winners']:
        body = gate.audit.invert(wire,key)
        assert gate.audit.forward(body,key)==wire==gate.running.emit(body,key)
        trace_rows = [trace(b,key,row,chart,messages[name]) for b,row,name in zip(body,wire,NAMES)]
        hashes.append(digest(dumps(trace_rows)))
        tails.add(tuple(bytes(b[1:]) for b in body))
        pair = tuple(gate.audit.score(body,tables[l]) for l in ('EN','FI'))
        assert max(pair)==out['best']
        scores.add(pair)
    assert len(tails)==len(set(hashes))==1
    suffix, = tails
    diagnostics = {}
    for lang,size in [('EN',26),('FI',29)]:
        diagnostics[lang] = dict(
            head_forced=[max(b[:3])>=size for b in suffix],
            outside_by_body=[sum(v>=size for v in b) for b in suffix],
            suffix_windows_outside=sum(max(b[i:i+4])>=size for b in suffix
                                       for i in range(len(b)-3)))
    replay_cpu = time.process_time()-t0
    faults = {}
    for fault in ('first','flip','last','deletion','clock'):
        faults[fault] = sum(step(x,7,8,t,row[t-1],fault)[0]!=row[t]
                            for b,row in zip(suffix,wire) for t,x in enumerate(b,1))
        assert faults[fault]>0
    # Exercise the tie-list comparison locally, without running a selector.
    expected = [[7,8,h] for h in range(29)]
    assert out['winners'][:-1]!=expected==out['winners']
    result = dict(utc=now(),seal=pin(OUT/'seal.json'),checked=count,
                  offer=False,verified_keys=len(hashes),panels=9*len(hashes),
                  glyphs=1027*len(hashes),physical_cells=3*1027*len(hashes),
                  trace_sha256=hashes[0],diagnostics=diagnostics,scores_EN_FI=sorted(scores),
                  replay_cpu=replay_cpu,fault_mismatches=faults)
    print(result)
    if not (OUT/'audit.json').exists():
        write(OUT/'audit.json',result)
    else:
        saved = read(OUT/'audit.json')
        assert all(saved[k]==v for k,v in result.items() if k not in ('utc','replay_cpu'))


if __name__=='__main__':
    main()
