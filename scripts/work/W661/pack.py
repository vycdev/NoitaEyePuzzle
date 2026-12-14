"""Word and physical-row packing checks with per-segment padding."""
from time import perf_counter
from itertools import product
from collections import Counter
import json
from hashlib import sha256
from binary import deg,solve,eliminant,scan,clock
from packet import corpus,load,rng,menu
from replay import reduce_column,step_bits
from run import OUT,verify

REV = bytes(int(format(j,'08b')[::-1],2) for j in range(256))


def reorder(z,h,reverse,reflect):
    units = [z[i:i+8] for i in range(0,len(z),8)]
    if reflect:
        units = [t[::-1] for t in units]
    if reverse:
        k = h//8
        units = [v for i in range(0,len(units),k) for v in units[i:i+k][::-1]]
    return ''.join(units)


def block(z,h,left,mode,reverse,reflect):
    n = len(z)
    p = (-n)%h
    if mode=='marker':
        p = p or h
        pad = '1'+'0'*(p-1)
    else:
        pad = mode*p
    a = pad[::-1]+z if left else z+pad
    r = reorder(a,h,reverse,reflect)
    b = reorder(r,h,reverse,reflect)
    assert (b[p:] if left else b[:n])==z
    # Second path builds the padded integer and sends each block as bytes.
    x = int(z,2)
    if mode=='marker':
        if left:
            x |= 1<<n
        else:
            x = ((x<<1)|1)<<((-n-1)%h)
        size = (n//h+1)*h
    else:
        size = (n+h-1)//h*h
        filler = ((1<<(size-n))-1)*int(mode)
        x = (filler<<n)|x if left else (x<<(size-n))|filler
    wire = b''.join(((x>>j)&((1<<h)-1)).to_bytes(h//8,'little' if reverse else 'big')
                    for j in range(size-h,-1,-h))
    if reflect:
        wire = wire.translate(REV)
    assert format(int.from_bytes(wire,'big'),f'0{size}b')==r
    return r


def group(raw,dropped,backward,w,bits):
    out = []
    for name,b in zip(corpus.NAMES,bits):
        pairs = raw[name]['trigrams'][dropped:]
        if backward:
            pairs = pairs[::-1]
        sizes = Counter(t['row_pair'] for t in pairs)
        start = 0
        record = []
        for n in sizes.values():
            record.append(b[start:start+w*n])
            start += w*n
        assert start==len(b) and ''.join(record)==b
        out.append(record)
    return out


def controls():
    tested = 0
    for i,(split,h) in enumerate(product([0,1],[8,16,32,64])):
        R = rng('pack',i)
        cfg = (h,i%2,['0','1','marker'][i%3],(i//2)%2,(i//3)%2)
        s,g,t = 79,0x105,173
        bits = []
        for n in [165,181,198,219,237,254,279,293,319]:
            def coded(x):
                z = format(x,f'0{n}b')
                return ''.join(block(y,*cfg) for y in ([z[:48],z[48:]] if split else [z]))
            x = R.getrandbits(n)
            base = step_bits(coded(x),g,s)
            cols = [step_bits(coded(x^(1<<j)),g,s)^base for j in range(100)]
            v,_ = solve(cols,base^t)
            assert v is not None
            b = coded(x^v)
            assert clock(b,g,s)==t and clock(coded(x^v^1),g,s)!=t
            bits.append(b)
        a = verify(bits,scan(bits),8,32)
        assert g in a['hits']
        tested += 1
    return tested


def main():
    start = perf_counter()
    passed = controls()
    print('plants',passed,flush=True)
    c,rows = load()
    raw = corpus.load()
    hist = Counter()
    seen = set()
    retained = []
    arms = Counter()
    for f,ts in [('raw',[[x]+row for x,row in zip(c,rows)]),('body',rows)]:
        for name,bits in menu(ts):
            if 'rank' in name or (f=='raw' and name[0]=='P'):
                continue
            drop = 0 if f=='raw' else (1 if name[0]=='B' else 2)
            w = 9 if 'digits' in name else 7
            key = 'C'+name[1:] if drop==0 else name
            grouped = group(raw,drop,'-R-' in name,w,bits)
            for typ,segments in [('rows',grouped),('whole',[[b] for b in bits])]:
                for cfg in product([8,16,32,64],[0,1],['0','1','marker'],[0,1],[0,1]):
                    v = [''.join(block(b,*cfg) for b in rec) for rec in segments]
                    arms[key]+=1
                    digest = sha256(' '.join(v).encode()).digest()
                    if digest in seen:
                        continue
                    seen.add(digest)
                    _,_,r,step = reduce_column(v)
                    h = eliminant([(len(b),int(b,2)) for b in v])
                    assert h==r^(r<<step) and step
                    hist[deg(r)]+=1
                    if not r or deg(r)>=8:
                        a = verify(v,scan(v),8,32)
                        retained.append([key,typ,cfg,a])
    out = dict(controls=passed,arms=arms,unique=len(seen),hist=hist,retained=retained,
               seconds=perf_counter()-start)
    print(out['unique'],hist,len(retained),out['seconds'])
    (OUT/'pack.json').write_text(json.dumps(out,indent=2)+'\n')


if __name__=='__main__':
    main()
