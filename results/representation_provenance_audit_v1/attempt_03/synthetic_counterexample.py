"""Synthetic-only oracle for global fractionation across a digit-axis boundary."""
from itertools import permutations, product

PERMS = tuple(permutations(range(3)))

def digits(n):
    return (n // 25, (n // 5) % 5, n % 5)

def permuted_stream(body, perm):
    return [digits(n)[j] for n in body for j in perm]

def widths(n, period, first):
    w = first or period
    at = 0
    while at < n:
        take = min(w, n-at)
        yield at, take
        at += take
        w = period

def decode_block(stream, token_start, width):
    d = stream[3*token_start:3*(token_start+width)]
    a, b, c = d[:width], d[width:2*width], d[2*width:]
    return [25*x + 5*y + z for x,y,z in zip(a,b,c)]

def global_decode(bodies, axes, period, first):
    streams = [permuted_stream(body, axis) for body,axis in zip(bodies,axes)]
    stream = sum(streams, [])
    total = sum(map(len,bodies))
    return [v for at,w in widths(total,period,first)
            for v in decode_block(stream,at,w)]

def global_interior(bodies, axes, period, first):
    streams = [permuted_stream(body, axis) for body,axis in zip(bodies,axes)]
    stream = sum(streams, [])
    spans=[]; at=0
    for body in bodies:
        spans.append((at,at+len(body))); at += len(body)
    out=[]
    for start,width in widths(at,period,first):
        end=start+width
        if any(lo <= start and end <= hi for lo,hi in spans):
            out.extend(decode_block(stream,start,width))
    return out

def local_decode(bodies, axes, period, first):
    out=[]
    for body,axis in zip(bodies,axes):
        stream=permuted_stream(body,axis)
        out.extend(v for at,w in widths(len(body),period,first)
                   for v in decode_block(stream,at,w))
    return out

def run():
    bodies=[[1],[25]]
    axes=[(0,1,2),(2,0,1)]
    global_vec=global_decode(bodies,axes,2,0)
    local_vec=local_decode(bodies,axes,2,0)
    assert global_vec == [6,0]
    assert local_vec == [1,5]
    assert global_vec != local_vec
    checked=0
    for axes_pair in product(PERMS,repeat=2):
        for period in (1,2,3):
            for first in range(period):
                allvec=global_decode(bodies,axes_pair,period,first)
                interior=global_interior(bodies,axes_pair,period,first)
                assert set(interior) <= set(allvec)
                checked += 1
    return {'status':'PASS_SYNTHETIC_ONLY','cases':checked,
            'body_values':bodies,'axes':[[0,1,2],[2,0,1]],
            'period':2,'first_block_width':0,
            'global_vector':global_vec,'independent_body_vector':local_vec,
            'global_streams':[[0,0,1],[0,1,0]],
            'global_flat_stream':[0,0,1,0,1,0],
            'global_rows':[[0,0],[1,0],[1,0]],
            'interior_subset_checked':True,
            'actual_data_read':False}

if __name__=='__main__':
    import json
    print(json.dumps(run(),sort_keys=True))
