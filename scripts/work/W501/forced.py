"""Known-class opportunity bounds and mechanical positive controls."""
from audit import ceiling
import json
from source import BOOK, Book, FREE, L, MASK, OUT, TMP, encode, rng, write_case
from check import expected
from oracle import law, measurements, positions
from itertools import product

def allocations(count,lengths):
    if len(lengths)==1:
        if count<=lengths[0]:
            yield (count,)
        return
    for i in range(min(count,lengths[0])+1):
        for row in allocations(count-i,lengths[1:]):
            yield (i,)+row

def optimal(k,n):
    g = max(0,k-1)
    return g,min(g,(n-k)//2)-expected(n,k)

def best(rows,masks,move):
    dp = {0:0}
    for hits,m in zip(rows,masks):
        size = [j-i for i,j in m]
        actual = [sum(i<=x<j for x in hits) for i,j in m]
        choices = allocations(sum(actual),size) if move else [actual]
        out = {}
        for ks in choices:
            g,s = map(sum,zip(*(optimal(k,n) for k,n in zip(ks,size))))
            for a,b in dp.items():
                out[a+g]=max(out.get(a+g,-1000),s+b)
        dp = out
    return dp

def natural():
    out = {}
    for n in range(1,14):
        for k in range(n+1):
            g,s = optimal(k,n)
            assert max(i for i,v in enumerate(law(n,k)) if v)==s+expected(n,k)
    for lang in BOOK:
        book = Book(lang)
        records = []
        for i in range(24):
            r = rng(lang+'natural',i)
            info,seqs = book.draw(r,natural=True)
            key,packets = encode(book,r,seqs)
            packet = packets[0]
            cls = key['reserved']
            sites = positions(packet,cls)
            b = ceiling(packet)
            z = dict(t=info['t'],seed=max(b[c][2] for c in cls[:6]),spare=key['spare'][0])
            for move in [False,True]:
                tr = best(sites[:4],MASK[:4],move)
                te = best(sites[4:],MASK[4:],move)
                val = max((v/k for k,v in te.items() if k>=10),default=-2)
                z['move' if move else 'fixed'] = [max(tr),max(te),float(val)]
            records.append(z)
        out[lang]=records
        for mode in ('fixed','move'):
            print(lang,mode,'range',min(x['t'] for x in records),max(x['t'] for x in records),
                  'spare',sum(x['spare'] for x in records),
                  'both,with seed',*[sum(x[mode][0]>=6 and x[mode][2]>0 and x['seed']>=s
                                        for x in records) for s in (0,6)])
    (OUT/'natural.json').write_text(json.dumps(out)+'\n')

def make(r):
    a,b = [],[]
    for j,(n,m) in enumerate(zip(L,MASK)):
        row = []
        hit = {}
        for l,h in m:
            order = r.sample(range(6),6)
            for t,i in enumerate(range(l,h,6)):
                if j==3:
                    hit[i] = order[0] if t%2==0 else order[1+t//2%5]
                else:
                    hit[i] = order[t%6]
        for i in range(n):
            x = hit[i] if i in hit else r.randrange(6,83)
            while x==(row[-1] if row else 66):
                assert i not in hit
                x = r.randrange(6,83)
            row.append(x)
        a.append(row)
        f = FREE[j]
        vals = [row[i] for i in f]
        for _ in range(100000):
            c = row.copy()
            r.shuffle(vals)
            for i,v in zip(f,vals):
                c[i]=v
            if all(x!=y for x,y in zip(c,c[1:])):
                b.append(c)
                break
        assert len(b)==len(a)
    for frame,g,z in measurements(positions(a,set(range(6)))):
        if frame=='A':
            assert g>=6 and z['g']==z['b']>=10
    return a,b

def controls():
    with (TMP/'forced.in').open('w') as f:
        for i in range(24):
            for arm,packet in zip('PN',make(rng('forced',i))):
                write_case(f,'forced'+arm,i,packet)

if __name__=='__main__':
    natural()
    controls()
