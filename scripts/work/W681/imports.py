"""Follow-up 3. Other specified ways to initialize PM from a word hash."""
import json
import struct
import time
from collections import Counter
import numpy as np
from common import (A, P, N, MASK, S, OUT, OFF, CRCS, ORDERS, both, fold,
                    predecessors, nulls, pm, save, replay, sha, prior_hashes)
from expanded import cover, summarize
import noita_native_rng as port

SALT = 0x0e4bc7e0


def load(name):
    return json.loads((OUT/(name+'.json')).read_bytes())


def versions(h):
    j = h if h <= P else h - 2**32
    yield 'magnitude', abs(j)
    yield 'signed%p', j % P
    yield 'float32%p', int(struct.unpack('f',struct.pack('f',h))[0]) % P
    yield 'upper31', h>>1
    for v, name in [(h,'halve'), (h^SALT, 'xorHalve')]:
        u = v//2 if v >= P else v
        yield name, u
        yield name+'Step', port.step(u)
    for name, u in zip(('modStep','lowStep','oneStep'),fold(h)):
        yield name, port.step(u)
    yield 'seed_map', port.seed_map(h)
    yield 'origin', port.seed_state(h,0,0)
    yield 'perk', port.seed_state(h,1,2)


def remap(g):
    # Equivalent branch form of the seed-map integer corrections.
    thresholds = (0,4,6,25,12,39,52,9,21,64,78,92,104,118,18,32,44,0)
    q = g // 0x0f0f0f0f
    t = g - q + (g != 2**31) + (g == 0)
    if g < q*0x0f0f0f0f + thresholds[q] and not 0xc3c3c3c7 <= g < 0xc3c3c401:
        t += 1
    return (t % 2**32)//2 + (g==MASK)


def coordinate(world,x,y):
    mask = world ^ 0x93262e6f
    u, v = x + mask%4096, y + mask//4096%4096
    e = u*((1<<27)-1) % (1<<32)
    f = int(v*(e+3483.328*v)) if abs(u)>1 and abs(v)<102400 else v*((1<<27)-1)
    words = [e, f%2**32, world]
    for k, shift in enumerate([-13, 8, -13, -12, 16, -5, -3, 10, -15]):
        a, b, c = k%3, (k+1)%3, (k+2)%3
        r = words[c] << shift if shift>0 else words[c] >> -shift
        words[a] = ((words[a]-words[b]-words[c]) ^ r) % 2**32
    return pow(16807, 1+world%4, P) * remap(words[2]) % P


def check(h):
    x = struct.unpack('<i',h.to_bytes(4,'little'))[0]
    # Exact nearest-even conversion to binary32 by rounding the 24-bit significand.
    grid = 1 << max(h.bit_length()-24,0)
    q, r = divmod(h,grid)
    rounded = grid*(q+int(2*r>grid or (2*r==grid and q%2)))
    out = [abs(x), x%P, rounded%P, h//2]
    for w in (h,h^SALT):
        z = int(w*0.5) if w>=2147483647 else w
        out.extend([z, 16807*z%P or P])
    for z in [h%P,h%(1<<31),h%N+1]:
        out.append(z*16807%P or P)
    return out+[remap(h),coordinate(h,0,0),coordinate(h,1,2)]


def validate_port():
    # Published vectors embedded in noita_native_rng.py. No external artifacts.
    states = [(1,0,0,275022572),(1,100,100,234958562),(12345,42,-7,1174086813),
              (987654321,1000,-1000,1918711439),(1,159,4,2028909396),
              (1,7680,14336,225594700),(123456789,0,0,487650050),
              (123456789,7680,14336,526979861)]
    for w,x,y,s in states:
        assert port.seed_state(w,x,y) == s == coordinate(w,x,y)
    draws = [(0,0,[53,965,14867,765]),(1,1,[25,288,17432,805]),
             (1000,500,[3,120,60284,983]),(1045,-1623,[85,611,1250,140]),
             (-250,-3000,[60,973,96261,464]),(7680,14336,[34,312,66120,769]),
             (5000,1000,[82,314,40756,884]),(-3694,1000,[4,761,78373,19]),
             (5000,-610,[31,523,86315,904]),(-3694,-610,[24,235,82722,952])]
    for k,(x,y,expected) in enumerate(draws):
        w = 123456789 if k<6 else 1
        rng = port.NativeRng(w,x,y)
        s = coordinate(w,x,y)
        assert s == rng.state
        for n,v in zip((100,1000,100001,1001),expected):
            lo = int(n in (100,1000))
            s = pm(s)
            assert rng.draw(lo,n-1+lo) == v == lo+int(n*(s*4.656612875e-10))
    boundaries = {0, 1, P-1, P, P+1, 2*P, MASK, 0xc3c3c3c7,0xc3c3c400,0xc3c3c401}
    for i, t in enumerate(port.DIDDLE):
        for v in (0,t):
            boundaries.update(g for g in [i*252645135+v+j for j in (-1,0,1)] if 0<=g<=MASK)
    for h in boundaries:
        assert list(dict(versions(h)).values()) == check(h)
    return dict(published_states=len(states), published_draw_series=len(draws),
                boundary_checks=len(boundaries))


def run():
    t0 = time.perf_counter()
    controls = validate_port()
    origins = load('origins')['groups']
    methods = list(dict(versions(1)))
    rows = []
    by_hash = []
    for i, part in enumerate(origins):
        for k, v in enumerate(part[2]):
            for e,h in enumerate(both(v)):
                actual = list(dict(versions(h)).values())
                assert actual == check(h)
                rows.append(actual)
                by_hash.append((i,CRCS[k],ORDERS[e],h))
    table = np.array(rows,dtype='<u4')
    assert table.shape == (9600,14)
    invalid = np.argwhere((table==0)|(table>=P)).tolist()
    valid = np.unique(table[(table>0)&(table<P)])
    states = cover(valid)
    wanted = predecessors(S, OFF)
    found = []
    for d, s in wanted.items():
        for i,j in np.argwhere(table==s).tolist():
            replay(s,d,S)
            found.append([by_hash[i],methods[j],s,d])
    assert bool(found) == (S in states)
    # Positive checks through every adapter, different offsets by column.
    plants = []
    x = np.array(nulls(),dtype=np.uint32)
    scores = summarize(states,x)
    reverse = set()
    for d in OFF:
        required = (x.astype(np.int64)*pow(A,-d,P)) % P
        reverse.update(np.flatnonzero(np.isin(required,valid,kind='sort')).tolist())
    assert sorted(reverse)==scores['null_indices']
    for j in range(len(methods)):
        idx,d = j*101, OFF[j]
        s = check(by_hash[idx][-1])[j]
        y = s*pow(A,d,P)%P
        assert int(table[idx,j]) == s and y in states
        replay(s,d,y)
        plants.append([idx,methods[j],d,s,y])
    prior = list(prior_hashes())
    c = Counter(len(origins[i][1]) for i,_,_,_ in by_hash)
    raw = sum(k*v for k,v in c.items())*len(methods)*len(OFF)
    report = dict(controls=controls,methods=methods, raw_routes=raw,
                  table_shape=table.shape, digest=sha(table.tobytes()), illegal=invalid,
                  column_distinct={name:np.unique(t).size for name,t in zip(methods,table.T)},
                  W671_seeds=np.intersect1d(valid,prior).size,
                  W671_targets=np.intersect1d(states,cover(prior,range(10))).size,
                  plants=plants, seeds=len(valid), coverage=scores, hits=found,
                  elapsed_s=time.perf_counter()-t0)
    save('imports.json',report)
    print({k:v for k,v in report.items() if k not in ('methods','plants','coverage')})
    print({k:v for k,v in scores.items() if k!='null_indices'})


if __name__ == '__main__':
    run()
