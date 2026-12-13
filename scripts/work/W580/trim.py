import ctypes as ct
import itertools as it
import time, json
from test import OUT, inputs
from extend import mtf,replay_mtf,gaps

lib=ct.CDLL('generated/work_W580/inverse.so')
lib.inverse.argtypes=[ct.c_char_p,ct.c_int,ct.c_int,ct.c_char_p]

def inverse(x,marker):
    buf=ct.create_string_buffer(len(x)+1)
    n=lib.inverse(x,len(x),marker,buf)
    return list(buf.raw[:n])

def main():
    start=time.perf_counter()
    bodies,raw,meta=inputs()
    assert meta['chart']==list(range(83))
    old=json.loads((OUT/'cuts.json').read_text())['rows']
    rows=[]
    for p,d,r in it.product(range(3),range(26),range(2)):
        cols=[]
        for v,b in zip(raw,bodies):
            y=(bytes([v+1])+b)[d:][::-1 if r else 1]
            decoded=mtf(y,p)
            assert replay_mtf(y,p)==decoded
            cols.append(bytes(2*q for q in decoded))
        grid=[]
        for k in range(84):
            row=[gaps(x,k) for x in cols]
            assert row==[inverse(x,2*k+1) for x in cols]
            if d in (1,2): assert row==old[4*p+2*(d-1)+r]['grid'][k]
            grid.append(row)
        counts=[[sum(map(bool,row)),sum(v in g for v,g in zip(raw,row))] for row in grid]
        rows.append(dict(pipeline=p,raw_start=d,reverse=r,grid=grid,counts=counts))
    for p,ks in it.product(range(3),([0,83],range(84))):
        scores=[(a['counts'][k],a['raw_start'],a['reverse'],k) for a in rows if a['pipeline']==p for k in ks]
        print(p,len(ks),list(map(max,zip(*(s[0] for s in scores)))),[s for s in scores if s[0][0]==9])
    elapsed=time.perf_counter()-start
    for p in range(3):
        data=json.dumps(dict(seconds=elapsed,rows=[a for a in rows if a['pipeline']==p]),separators=(',',':'))
        assert len(data)<2**20
        (OUT/f'trim{p}.json').write_text(data)
    print(elapsed)

if __name__=='__main__': main()
