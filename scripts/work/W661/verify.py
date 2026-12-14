"""Standalone verification. Run from root with python3 -B scripts/work/W661/verify.py."""
import csv
import json
from time import perf_counter


def product(a,b):
    v = 0
    for bit in reversed(bin(b)[2:]):
        if bit=='1':
            v ^= a
        a <<= 1
    return v


def check(name,cert,raw):
    frame,order,encoding,endian = name.split('-')
    w = 7 if encoding=='value' else 9
    streams = []
    for row in raw.values():
        cells = row[1 if frame=='B' else 2:]
        if order=='R':
            cells = cells[::-1]
        z = ''
        for x in cells:
            words = [format(int(x['value']),'07b')] if w==7 else [
                format(int(y),'03b') for y in x['digits_base5']]
            z += ''.join(word if endian=='hi' else word[::-1] for word in words)
        streams.append(z)
    gaps = [(len(b)-len(streams[0]))//w for b in streams]
    assert all(len(b)==len(streams[0])+w*i and i>=0 for b,i in zip(streams,gaps))
    delta = [int(x,2)^int(streams[0],2) for x in streams]
    y = delta[gaps.index(4)]^(delta[gaps.index(3)]<<w)
    total = 0
    k = cert['k']
    for d,c,q in zip(gaps,delta,cert['weights']):
        r = 0
        for _ in range(d):
            r = (r<<w)^y
        r ^= c
        assert r%(1<<k)==0
        total ^= product(r,int(q,16))
    assert total==1<<k
    if k:
        t = cert['witness']
        u,b,end = [int(t[key],16) for key in ('input','bias','end')]
        dim = t['dim']
        assert u.bit_length()+k==dim+1
        for stream in streams:
            s = 0
            for bit in stream:
                s = ((2*s)%(2**dim))^b^(int(bit)*u)
            assert s==end
    return k


if __name__=='__main__':
    start = perf_counter()
    names = 'east1 west1 east2 west2 east3 west3 east4 west4 east5'.split()
    raw = {n:[] for n in names}
    with open('data/derived/trigrams.csv') as f:
        for t in csv.DictReader(f):
            v = raw[t['message']]
            assert int(t['index'])==len(v) and int(t['digits_base5'],5)==int(t['value'])
            v.append(t)
    assert {int(x['value']) for row in raw.values() for x in row[1:]}==set(range(83))
    with open('results/work/W661/affine.json') as f:
        arms = json.load(f)['arms']
    assert set(arms)=={'-'.join((f,o,c,e)) for f in 'BP' for o in 'FR'
                       for c in ('value','digits') for e in ('hi','lo')}
    for name,cert in arms.items():
        print(name,check(name,cert,raw))
    print('All certificates verified',perf_counter()-start)
