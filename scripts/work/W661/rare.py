"""Conservative calibration of the seven-bit boundary by direct field algebra."""
from time import perf_counter
import json
from packet import load,shuffle
from replay import step_bits
from binary import clock
from run import OUT


def moduli(d):
    for g in range((1<<d)+1,2<<d,2):
        if all(step_bits(bin(g)[2:],p,0) for p in range(3,16,2)):
            yield g


def prepare(g):
    q = 1<<(g.bit_length()-1)
    def times(a,b):
        z = 0
        while b:
            if b&1:
                z ^= a
            b >>= 1
            a <<= 1
            if a>=q:
                a ^= g
        return z
    m = [[times(i,j) for j in range(q)] for i in range(q)]
    inv = [0]+[r.index(1) for r in m[1:]]
    powers = [1]
    for _ in range(136*8):
        powers.append(m[powers[-1]][2])
    # For each symbol value record the seven field-valued lane contributions
    # in consecutive bytes. Track bit 0 is the least significant byte.
    lane = [sum(1<<(8*j) for j in range(7) if x>>j&1) for x in range(83)]
    tab = [[v*powers[8*h] for v in lane] for h in range(136)]
    return g,m,inv,tab,powers


def kernel(mat,m,inv):
    pivots = []
    for j in range(8):
        p = len(pivots)
        index = next((i for i in range(p,8) if mat[i][j]),None)
        if index is None:
            continue
        mat[p],mat[index] = mat[index],mat[p]
        scale = m[inv[mat[p][j]]]
        mat[p] = [scale[x] for x in mat[p]]
        for i in range(8):
            if i!=p and mat[i][j]:
                table = m[mat[i][j]]
                mat[i] = [a^table[b] for a,b in zip(mat[i],mat[p])]
        pivots.append(j)
    assert pivots[0]==0
    for j in range(1,8):
        if j in pivots:
            continue
        v = [0]*8
        v[j] = 1
        for i,p in enumerate(pivots):
            v[p] = mat[i][j]
        yield v


def find(packet,fields):
    rows = [r[1:] for r in packet]
    for p,m,inv,tab,powers in fields:
        mat = []
        for t in rows:
            v = 0
            for i,x in enumerate(reversed(t)):
                v ^= tab[i][x]
            mat.append([powers[8*len(t)]]+[(v>>(8*j))&127 for j in range(7)])
        dif = [[x^y for x,y in zip(row,mat[0])] for row in mat[1:]]
        for vec in kernel(dif,m,inv):
            g = p
            if p<128:
                g = p^(p<<1)
                vec = [x^(x<<1) for x in vec]
            s = vec[0]
            cols = vec[1:]
            words = [0]
            for j,x in enumerate(cols):
                if x in words:
                    x ^= g
                    cols[j] = x
                if x in words:
                    break
                words += [v^x for v in words]
            if len(set(words))!=128:
                continue
            codes = [format(x,'08b') for x in words]
            ends = set()
            for row in rows:
                bitstream = ''.join(codes[x] for x in row)
                t = step_bits(bitstream,g,s)
                assert t==clock(bitstream,g,s)
                ends.add(t)
            assert len(ends)==1
            return [g,s,ends.pop(),cols]
    return None


if __name__=='__main__':
    start = perf_counter()
    _,rows = load()
    fields = [[prepare(g) for g in moduli(d)] for d in [7,6]]
    assert list(map(len,fields))==[18,9]
    eye = [find(rows,f) for f in fields]
    assert eye[0] is None and eye[1][0]==0xa9
    print('eye',eye,flush=True)
    def divide(v):
        assert not step_bits(bin(v)[2:],3,0)
        z = 0
        while v:
            b = v&-v
            v ^= b^(b<<1)
            z ^= b
        return z
    def quotient_check(g,s,t,cols):
        assert divide(g)==103 and len({*cols})==7
        for row in rows:
            stream = ''
            for x in row[1:]:
                v = 0
                for j,c in enumerate(cols):
                    if x>>j&1:
                        v ^= divide(c)
                stream += format(v,'08b')
            assert step_bits(stream,103,divide(s))==divide(t)
    quotient_check(*eye[1])
    c,(s,m,t) = json.loads((OUT/'allwidth.json').read_text())['8']['hits']['169']
    assert m==0
    quotient_check(169,s,t,c)
    out = {'eye':eye}
    for arm,k in [('N',1),('M',24)]:
        draws = []
        for i in range(199):
            pack = shuffle(rows,i,k,arm)
            draws.append([find(pack,f) for f in fields])
        count = sum(any(z) for z in draws)
        split = [sum(bool(v) for v in group) for group in zip(*draws)]
        out[arm] = dict(witnesses=draws,count=count,split=split,lower=(1+count)/200)
        print(arm,count,split,perf_counter()-start,flush=True)
    out['seconds'] = perf_counter()-start
    (OUT/'rare.json').write_text(json.dumps(out,indent=2)+'\n')
